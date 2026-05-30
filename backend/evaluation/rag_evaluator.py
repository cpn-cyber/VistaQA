"""Evaluate VistaQA retrieval quality.

This module focuses on the retrieval layer of RAG. It compares retrieved chunks
with manually labeled expected chunks and/or expected keywords, then writes JSON
and Markdown reports.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import math
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable


logger = logging.getLogger(__name__)


@dataclass
class EvalCase:
    """One retrieval evaluation case."""

    case_id: str
    question: str
    expected_chunk_ids: list[str]
    expected_keywords: list[str | list[str]]


def _as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def load_dataset(path: Path) -> tuple[str, list[EvalCase]]:
    """Load evaluation cases from a JSON file."""

    raw = json.loads(path.read_text(encoding="utf-8"))
    dataset_name = raw.get("name") or path.stem
    cases = raw.get("cases", raw if isinstance(raw, list) else [])
    if not isinstance(cases, list):
        raise ValueError("dataset must be a JSON list or contain a 'cases' list")

    parsed: list[EvalCase] = []
    for index, item in enumerate(cases, 1):
        question = (item.get("question") or "").strip()
        if not question:
            raise ValueError(f"case #{index} is missing question")

        parsed.append(
            EvalCase(
                case_id=str(item.get("id") or f"case_{index}"),
                question=question,
                expected_chunk_ids=[str(v) for v in _as_list(item.get("expected_chunk_ids"))],
                expected_keywords=_as_list(item.get("expected_keywords")),
            )
        )

    return dataset_name, parsed


def exact_retrieval_metrics(retrieved_ids: list[str], expected_ids: list[str]) -> dict[str, float] | None:
    """Compute binary relevance metrics when expected chunk ids are available."""

    if not expected_ids:
        return None

    expected = set(expected_ids)
    relevances = [1 if chunk_id in expected else 0 for chunk_id in retrieved_ids]
    hit_count = sum(relevances)

    precision = hit_count / len(retrieved_ids) if retrieved_ids else 0.0
    recall = hit_count / len(expected) if expected else 0.0

    mrr = 0.0
    for rank, relevant in enumerate(relevances, 1):
        if relevant:
            mrr = 1.0 / rank
            break

    dcg = sum(rel / math.log2(rank + 1) for rank, rel in enumerate(relevances, 1))
    ideal_hits = min(len(expected), len(retrieved_ids))
    idcg = sum(1.0 / math.log2(rank + 1) for rank in range(1, ideal_hits + 1))
    ndcg = dcg / idcg if idcg else 0.0

    return {
        "precision": precision,
        "recall": recall,
        "mrr": mrr,
        "ndcg": ndcg,
        "hit_count": float(hit_count),
    }


def _keyword_group_hit(text: str, group: str | list[str]) -> bool:
    if isinstance(group, str):
        terms = [group]
    else:
        terms = [str(term) for term in group]
    return any(term.lower() in text for term in terms if term)


def keyword_metrics(retrieved_items: list[dict[str, Any]], expected_keywords: list[str | list[str]]) -> dict[str, Any] | None:
    """Compute a lightweight keyword coverage metric.

    expected_keywords supports strings and alternative groups:
    ["self-attention", ["recurrent", "recurrence"]]
    """

    if not expected_keywords:
        return None

    retrieved_text = "\n".join(
        str(item.get("retrieval_text") or item.get("content") or "") for item in retrieved_items
    ).lower()

    hits = [_keyword_group_hit(retrieved_text, group) for group in expected_keywords]
    hit_count = sum(1 for hit in hits if hit)
    return {
        "hit": hit_count > 0,
        "coverage": hit_count / len(expected_keywords),
        "hit_count": hit_count,
        "total": len(expected_keywords),
    }


def mean(values: Iterable[float]) -> float | None:
    values = list(values)
    if not values:
        return None
    return sum(values) / len(values)


def compact_chunk(item: dict[str, Any]) -> dict[str, Any]:
    """Keep report output readable."""

    text = str(item.get("retrieval_text") or item.get("content") or "")
    return {
        "chunk_id": item.get("chunk_id"),
        "doc_id": item.get("doc_id"),
        "file_name": item.get("file_name"),
        "chunk_type": item.get("chunk_type"),
        "score": item.get("score"),
        "preview": text[:220].replace("\n", " "),
        "metadata": item.get("metadata") or {},
    }


async def evaluate_dataset(
    dataset_path: Path,
    kb_id: str | None,
    session_id: str | None,
    doc_ids: list[str] | None,
    top_k: int,
) -> dict[str, Any]:
    """Run retrieval evaluation and return a serializable report."""

    from crud.database import SessionLocal
    from services.retrieval_service import UnifiedRetrievalService

    dataset_name, cases = load_dataset(dataset_path)
    retrieval = UnifiedRetrievalService()
    case_results: list[dict[str, Any]] = []

    try:
        with SessionLocal() as db_session:
            for case in cases:
                retrieved = await retrieval.search(
                    case.question,
                    db_session,
                    kb_id=kb_id,
                    session_id=session_id,
                    doc_ids=doc_ids,
                    top_k=top_k,
                )
                retrieved_ids = [str(item.get("chunk_id")) for item in retrieved]
                exact = exact_retrieval_metrics(retrieved_ids, case.expected_chunk_ids)
                keyword = keyword_metrics(retrieved, case.expected_keywords)

                case_results.append(
                    {
                        "id": case.case_id,
                        "question": case.question,
                        "expected_chunk_ids": case.expected_chunk_ids,
                        "expected_keywords": case.expected_keywords,
                        "exact": exact,
                        "keyword": keyword,
                        "retrieved": [compact_chunk(item) for item in retrieved],
                    }
                )
    finally:
        retrieval.close()

    exact_cases = [item["exact"] for item in case_results if item["exact"] is not None]
    keyword_cases = [item["keyword"] for item in case_results if item["keyword"] is not None]

    summary = {
        "dataset": dataset_name,
        "case_count": len(case_results),
        "top_k": top_k,
        "scope": {
            "kb_id": kb_id,
            "session_id": session_id,
            "doc_ids": doc_ids or [],
        },
        "exact_labeled_case_count": len(exact_cases),
        "keyword_labeled_case_count": len(keyword_cases),
        "precision_at_k": mean(item["precision"] for item in exact_cases),
        "recall_at_k": mean(item["recall"] for item in exact_cases),
        "mrr_at_k": mean(item["mrr"] for item in exact_cases),
        "ndcg_at_k": mean(item["ndcg"] for item in exact_cases),
        "keyword_hit_rate_at_k": mean(1.0 if item["hit"] else 0.0 for item in keyword_cases),
        "keyword_coverage_at_k": mean(item["coverage"] for item in keyword_cases),
    }

    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "summary": summary,
        "cases": case_results,
    }


def format_score(value: Any) -> str:
    if value is None:
        return "-"
    if isinstance(value, float):
        return f"{value:.3f}"
    return str(value)


def write_reports(report: dict[str, Any], output_dir: Path, base_name: str) -> tuple[Path, Path]:
    """Write JSON and Markdown reports."""

    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{base_name}.json"
    md_path = output_dir / f"{base_name}.md"

    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(render_markdown_report(report), encoding="utf-8")
    return json_path, md_path


def render_markdown_report(report: dict[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        f"# RAG Retrieval Evaluation - {summary['dataset']}",
        "",
        f"- Generated at: `{report['generated_at']}`",
        f"- Top K: `{summary['top_k']}`",
        f"- Cases: `{summary['case_count']}`",
        f"- Scope: `kb_id={summary['scope']['kb_id']}`, `session_id={summary['scope']['session_id']}`, `doc_ids={summary['scope']['doc_ids']}`",
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "| --- | ---: |",
        f"| Exact labeled cases | {summary['exact_labeled_case_count']} |",
        f"| Keyword labeled cases | {summary['keyword_labeled_case_count']} |",
        f"| Precision@K | {format_score(summary['precision_at_k'])} |",
        f"| Recall@K | {format_score(summary['recall_at_k'])} |",
        f"| MRR@K | {format_score(summary['mrr_at_k'])} |",
        f"| NDCG@K | {format_score(summary['ndcg_at_k'])} |",
        f"| Keyword Hit Rate@K | {format_score(summary['keyword_hit_rate_at_k'])} |",
        f"| Keyword Coverage@K | {format_score(summary['keyword_coverage_at_k'])} |",
        "",
        "## Cases",
        "",
        "| Case | Question | Recall@K | MRR@K | Keyword Coverage | Top retrieved chunks |",
        "| --- | --- | ---: | ---: | ---: | --- |",
    ]

    for item in report["cases"]:
        exact = item.get("exact") or {}
        keyword = item.get("keyword") or {}
        top_chunks = "<br>".join(
            f"{idx + 1}. `{chunk.get('chunk_id')}` {chunk.get('file_name')} score={format_score(chunk.get('score'))}"
            for idx, chunk in enumerate(item.get("retrieved", [])[:3])
        )
        question = str(item["question"]).replace("|", "\\|")
        lines.append(
            "| {id} | {question} | {recall} | {mrr} | {coverage} | {chunks} |".format(
                id=item["id"],
                question=question,
                recall=format_score(exact.get("recall")),
                mrr=format_score(exact.get("mrr")),
                coverage=format_score(keyword.get("coverage")),
                chunks=top_chunks or "-",
            )
        )

    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- Exact metrics require `expected_chunk_ids` in the dataset.",
            "- Keyword metrics are a lightweight fallback for early demos. They do not replace manual relevance labels.",
            "- If a score is `-`, the dataset did not provide labels needed for that metric.",
            "",
        ]
    )
    return "\n".join(lines)


def list_kbs() -> None:
    from sqlalchemy import select

    from crud.database import SessionLocal
    from models.models import KnowledgeBase

    with SessionLocal() as db_session:
        rows = db_session.execute(
            select(KnowledgeBase.id, KnowledgeBase.name, KnowledgeBase.description).order_by(KnowledgeBase.created_at.desc())
        ).all()
    print("knowledge_bases:")
    for kb_id, name, description in rows:
        print(f"- {kb_id} | {name} | {description or ''}")


def list_docs(kb_id: str | None, session_id: str | None) -> None:
    from sqlalchemy import select

    from crud.database import SessionLocal
    from models.models import Document

    with SessionLocal() as db_session:
        stmt = select(Document.id, Document.file_name, Document.status, Document.kb_id, Document.session_id).order_by(
            Document.created_at.desc()
        )
        if kb_id:
            stmt = stmt.where(Document.kb_id == kb_id)
        if session_id:
            stmt = stmt.where(Document.session_id == session_id)
        rows = db_session.execute(stmt).all()
    print("documents:")
    for doc_id, file_name, status, row_kb_id, row_session_id in rows:
        status_value = getattr(status, "value", str(status))
        print(f"- {doc_id} | {file_name} | {status_value} | kb={row_kb_id} | session={row_session_id}")


def list_chunks(kb_id: str | None, session_id: str | None, doc_ids: list[str] | None, limit: int) -> None:
    from sqlalchemy import select

    from crud.database import SessionLocal
    from models.models import Chunk, Document

    with SessionLocal() as db_session:
        stmt = (
            select(Chunk.id, Chunk.chunk_type, Chunk.retrieval_text, Chunk.doc_id, Document.file_name)
            .join(Document, Chunk.doc_id == Document.id)
            .order_by(Chunk.created_at.asc())
            .limit(limit)
        )
        if kb_id:
            stmt = stmt.where(Chunk.kb_id == kb_id)
        if session_id:
            stmt = stmt.where(Chunk.session_id == session_id)
        if doc_ids:
            stmt = stmt.where(Chunk.doc_id.in_(doc_ids))
        rows = db_session.execute(stmt).all()

    print("chunks:")
    for chunk_id, chunk_type, retrieval_text, doc_id, file_name in rows:
        chunk_type_value = getattr(chunk_type, "value", str(chunk_type))
        preview = (retrieval_text or "").replace("\n", " ")[:160]
        print(f"- {chunk_id} | {chunk_type_value} | doc={doc_id} | {file_name} | {preview}")


def parse_args() -> argparse.Namespace:
    default_out_dir = os.getenv("RAG_EVAL_OUT_DIR")
    if not default_out_dir:
        default_out_dir = "/app/logs/evaluation_reports" if Path("/app/logs").exists() else "evaluation/reports"

    parser = argparse.ArgumentParser(description="Evaluate VistaQA RAG retrieval quality.")
    parser.add_argument("--dataset", type=Path, help="Path to evaluation dataset JSON.")
    parser.add_argument("--kb-id", help="Evaluate or inspect a knowledge base.")
    parser.add_argument("--session-id", help="Evaluate or inspect a session document scope.")
    parser.add_argument("--doc-id", action="append", dest="doc_ids", help="Restrict to a document id. Can be repeated.")
    parser.add_argument("--top-k", type=int, default=5, help="Number of chunks to retrieve for each query.")
    parser.add_argument("--out-dir", type=Path, default=Path(default_out_dir), help="Report output directory.")
    parser.add_argument("--list-kbs", action="store_true", help="List knowledge bases and exit.")
    parser.add_argument("--list-docs", action="store_true", help="List documents and exit.")
    parser.add_argument("--list-chunks", action="store_true", help="List chunks and exit.")
    parser.add_argument("--limit", type=int, default=30, help="Limit for list commands.")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logs.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    if args.list_kbs:
        list_kbs()
        return
    if args.list_docs:
        list_docs(args.kb_id, args.session_id)
        return
    if args.list_chunks:
        list_chunks(args.kb_id, args.session_id, args.doc_ids, args.limit)
        return

    if not args.dataset:
        raise SystemExit("--dataset is required unless using a list command")
    if not args.kb_id and not args.session_id and not args.doc_ids:
        raise SystemExit("provide --kb-id, --session-id, or --doc-id so evaluation has a retrieval scope")

    report = asyncio.run(
        evaluate_dataset(
            dataset_path=args.dataset,
            kb_id=args.kb_id,
            session_id=args.session_id,
            doc_ids=args.doc_ids,
            top_k=args.top_k,
        )
    )
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = f"{report['summary']['dataset']}_top{args.top_k}_{timestamp}"
    json_path, md_path = write_reports(report, args.out_dir, base_name)

    print("evaluation finished")
    print(f"- json: {json_path}")
    print(f"- markdown: {md_path}")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
