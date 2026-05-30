# RAG 质量评估

这个目录用于评估 VistaQA 的 RAG 检索质量。当前重点评估“检索层”：用户提问后，系统是否能把真正相关的 chunk 召回来。

## 为什么先评估检索

RAG 的回答质量通常受三层影响：

1. 文档解析和分块是否合理。
2. 检索是否召回了正确 chunk。
3. 大模型是否基于证据生成了正确答案。

其中第二层最适合先做自动化评估，因为它可以用 `Recall@K`、`MRR@K`、`NDCG@K` 等指标客观衡量。

## 数据集格式

评估集是 JSON 文件，示例见 `datasets/attention_eval.json`。

```json
{
  "name": "attention_is_all_you_need_retrieval_demo",
  "cases": [
    {
      "id": "attn_001",
      "question": "Transformer 为什么比循环神经网络更容易并行训练？",
      "expected_chunk_ids": ["chunk-id-1", "chunk-id-2"],
      "expected_keywords": [["recurrent", "recurrence"], "parallelization"]
    }
  ]
}
```

- `expected_chunk_ids`：人工标注的标准相关 chunk，用于计算严格的 `Precision@K`、`Recall@K`、`MRR@K`、`NDCG@K`。
- `expected_keywords`：早期 demo 可先用关键词粗略评估。它只能作为辅助，不等价于严格评估。

## 运行方式

进入后端容器：

```powershell
cd C:\Users\13178\Desktop\VistaQA\docker
docker compose up -d --build backend
docker compose exec backend bash
```

查看知识库 ID：

```bash
python -m evaluation.rag_evaluator --list-kbs
```

查看某个知识库下的文档：

```bash
python -m evaluation.rag_evaluator --list-docs --kb-id <你的知识库ID>
```

查看 chunk，方便把标准答案标注到 `expected_chunk_ids`：

```bash
python -m evaluation.rag_evaluator --list-chunks --kb-id <你的知识库ID> --limit 50
```

运行评估：

```bash
python -m evaluation.rag_evaluator \
  --dataset evaluation/datasets/attention_eval.json \
  --kb-id <你的知识库ID> \
  --top-k 5
```

在 Docker 容器里，报告默认输出到 `/app/logs/evaluation_reports/`，宿主机可以在 `docker/mount/backend_logs/evaluation_reports/` 查看；本地直接运行时默认输出到 `evaluation/reports/`。报告会同时生成 JSON 和 Markdown 两种格式。

## 面试里可以怎么说

可以这样表达：

> 我补充了一个检索层评估脚本，用人工标注的问题集来评估 RAG 召回质量。对于已经标注标准 chunk 的样例，可以计算 Precision@K、Recall@K、MRR@K、NDCG@K；在早期没有完整标注时，也支持用 expected_keywords 做关键词覆盖率评估。这样可以判断问题是出在解析分块、向量召回，还是后续大模型生成。
