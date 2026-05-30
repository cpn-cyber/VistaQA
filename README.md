<div align="center">
  <img src="frontend/src/assets/VistaQA.svg" width="280" alt="VistaQA Logo">
  <br>
  <h1>VistaQA</h1>

  <p><strong>面向论文 PDF 的多模态 RAG 问答系统</strong></p>
  <p>超越文本 RAG，体验图文融合的问答</p>
</div>

## 项目名称由来

VistaQA 由 **Vista** 和 **QA** 两部分组成。QA 来自 Question Answering，表示问答系统；Vista 有“视野、景象、视觉感知”的含义，强调系统看到的不只是文字，而是整份 PDF 中的多模态信息。这个命名对应项目目标：在传统文本 RAG 的基础上，引入版式解析、图片理解、表格识别和文本语义检索，让系统从更完整的文档视角完成图文融合问答。

## 项目简介

VistaQA 是一个围绕论文、报告等 PDF 文档构建的智能问答系统。它不只是把 PDF 当作普通文本处理，而是会先进行版式解析，识别标题、正文、图片、表格等内容块，再结合向量检索和大语言模型完成问答。

系统支持两种文档使用方式：

- **会话文件**：在聊天窗口临时上传 PDF，只服务当前对话。
- **知识库文件**：在知识库中长期保存论文，后续多个对话都可以复用。

在回答问题时，系统会从文档中检索相关片段，生成答案，并给出引用来源。用户可以点击引用跳转到 PDF 原文位置，实现“回答可追溯、依据可查看”的效果。

<img src="./screenshot/上传%20PDF%20后问答.png" width="100%" alt="上传 PDF 后问答" />



## 功能亮点

- **PDF 版式解析**：通过 OCR / 版式解析服务识别论文中的标题、正文、图表和公式区域，并保留 bbox 位置信息。
- **基于版式的分块策略**：不是简单按固定字数切分，而是尽量保留段落和标题结构，让检索内容更完整。
- **图文融合问答**：图片、表格等非纯文本内容会被转换成可检索的语义描述，提升论文图表相关问题的回答效果。
- **知识库管理**：支持创建个人知识库，把论文作为长期资料管理起来。
- **会话级文档问答**：聊天时也可以直接上传 PDF，用于临时分析单篇论文。
- **引用溯源**：回答中的引用编号可以展开查看来源片段，也可以跳转到 PDF 高亮原文。
- **多模型切换**：支持普通文本模型、多模态模型和推理模型，适合不同演示场景。
- **Docker 部署**：通过 Docker Compose 启动前端、后端、数据库、对象存储和反向代理。

## 界面展示

下面的截图按演示路径重新排版：宽屏页面单独展示，避免和竖向问答截图放在同一行时被表格行高撑出空白。

### 首页与模型切换

| 首页空会话 | 模型选择下拉 |
| --- | --- |
| <img src="./screenshot/首页空会话.png" width="100%" alt="首页空会话" /> | <img src="./screenshot/模型选择下拉.png" width="100%" alt="模型选择下拉" /> |

### 知识库管理

<img src="./screenshot/知识库列表详情.png" width="100%" alt="知识库列表详情" />

### 文档问答与引用溯源

| 上传 PDF 后问答 | PDF 高亮原文 |
| --- | --- |
| <img src="./screenshot/上传%20PDF%20后问答.png" width="100%" alt="上传 PDF 后问答" /> | <img src="./screenshot/点击引用后跳到%20PDF%20高亮原文.png" width="100%" alt="PDF 高亮原文" /> |

<img src="./screenshot/回答里的引用弹窗.png" width="100%" alt="回答里的引用弹窗" />

### 解析与分块

| PDF 版式解析展示 | 文档分块展示 |
| --- | --- |
| <img src="./screenshot/PDF%20版式解析展示.png" width="100%" alt="PDF 版式解析展示" /> | <img src="./screenshot/文档分块展示.png" width="100%" alt="文档分块展示" /> |

### 多模型能力

| 多模态图片问答 | 推理模型回答 |
| --- | --- |
| <img src="./screenshot/多模态图片问答.png" width="100%" alt="多模态图片问答" /> | <img src="./screenshot/推理模型回答.png" width="100%" alt="推理模型回答" /> |

### 编辑重试

<img src="./screenshot/编辑旧问题并重新发送.png" width="100%" alt="编辑旧问题并重新发送" />

## 核心流程

### PDF 入库流程

```text
上传 PDF
  -> 保存原始文件到 MinIO
  -> OCR / 版式解析
  -> 提取标题、正文、图片、表格和 bbox
  -> 按 block 进行语义分块
  -> 图片和表格内容增强
  -> Embedding 向量化
  -> 写入 PostgreSQL + pgvector
```

### RAG 问答流程

```text
用户提问
  -> 问题向量化
  -> 在知识库或会话文件中检索相关 chunk
  -> 组织上下文和引用编号
  -> 调用大语言模型生成回答
  -> 前端流式展示答案
  -> 支持引用弹窗和 PDF 原文高亮
```

## 系统架构

```text
浏览器
  |
  v
Nginx :8080
  |
  |-- frontend: Vue 3 + Vite
  |
  |-- backend: FastAPI
        |
        |-- PostgreSQL + pgvector: 用户、会话、文档、chunk、向量
        |-- MinIO: PDF 原文、裁剪图片等文件对象
        |-- PaddleX / OCR API: PDF 版式解析
        |-- LLM / VLM / Embedding / Rerank: 模型能力接入
```

## 技术栈

| 模块 | 技术 |
| --- | --- |
| 前端 | Vue 3、Vite、Tailwind CSS、PDF.js |
| 后端 | FastAPI、SQLAlchemy、SSE |
| 数据库 | PostgreSQL、pgvector |
| 文件存储 | MinIO |
| 文档解析 | PaddleX / PaddleOCR 版式解析 |
| 文档处理 | PyMuPDF、Block Chunking |
| 模型调用 | OpenAI 兼容接口 |
| 部署 | Docker Compose、Nginx |

## 模型配置

当前项目通过 OpenAI 兼容接口接入模型。这样做的好处是：后端只需要统一使用 `base_url + api_key + model_name`，就可以切换不同厂商或不同模型。

| 类型 | 作用 | 示例模型 |
| --- | --- | --- |
| 对话模型 | 普通问答和 RAG 回答生成 | qwen-plus |
| 多模态模型 | 图片输入与视觉问答 | qwen-vl-plus |
| 推理模型 | 复杂问题分析和推理 | qwen3-max |
| 视觉模型 | PDF 图片内容理解 | qwen3-vl-flash |
| 摘要模型 | 表格、文档片段摘要 | qwen-flash |
| Embedding 模型 | 文本向量化 | text-embedding-v4 |
| Rerank 模型 | 检索结果重排序 | gte-rerank-v2 |

## 快速启动

### 1. 进入 Docker 目录

```powershell
cd C:\Users\13178\Desktop\VistaQA\docker
```

### 2. 启动服务

```powershell
docker compose up -d
```

### 3. 查看容器状态

```powershell
docker compose ps
```

正常情况下，`postgres`、`minio`、`backend`、`frontend`、`nginx` 都应该处于 `Up` 状态。

### 4. 打开页面

```text
http://localhost:8080
```

如果前端代码有改动，需要重新构建前端镜像：

```powershell
docker compose build --no-cache frontend
docker compose up -d --force-recreate frontend nginx
```

## RAG 质量评估

项目补充了检索层评估脚本，用来判断用户提问后系统是否召回了正确的文档 chunk。评估支持两种标注方式：

- **严格标注**：在评估集中填写 `expected_chunk_ids`，计算 `Precision@K`、`Recall@K`、`MRR@K`、`NDCG@K`。
- **轻量标注**：在评估集中填写 `expected_keywords`，先观察召回结果是否覆盖关键概念，适合早期 demo。

进入后端容器后可以运行：

```powershell
cd C:\Users\13178\Desktop\VistaQA\docker
docker compose up -d --build backend
docker compose exec backend bash
```

查看知识库 ID：

```bash
python -m evaluation.rag_evaluator --list-kbs
```

运行示例评估：

```bash
python -m evaluation.rag_evaluator \
  --dataset evaluation/datasets/attention_eval.json \
  --kb-id <你的知识库ID> \
  --top-k 5
```

在 Docker 容器里，评估报告默认生成到 `/app/logs/evaluation_reports/`，对应宿主机目录是 `docker/mount/backend_logs/evaluation_reports/`。详细说明见 `backend/evaluation/README.md`。



## 示例问题

### 文档问答

```text
给我讲讲 Transformer 模型架构
```

```text
这篇论文的核心贡献是什么？
```

```text
Self-Attention 和 Multi-Head Attention 分别是什么？
```

### 视觉理解

```text
这张图展示的是 Transformer 中的哪一个注意力机制？请按图中的箭头顺序解释从 Q、K、V 到输出的计算过程，并说明 Scale、Mask、Softmax、MatMul 各自的作用。
```

### 推理问题

```text
假设 Transformer 的输入序列长度从 n 变成 2n，自注意力机制的计算量会怎么变化？为什么？
```

## 项目结构

```text
VistaQA/
├── docker/
│   ├── docker-compose.yaml      # 一键启动所有服务
│   ├── config.yaml              # 模型、OCR 等配置
│   ├── .env.docker              # 数据库和 MinIO 环境变量
│   ├── init-scripts/            # PostgreSQL 初始化脚本
│   └── mount/                   # 数据持久化目录
├── backend/
│   ├── main.py                  # FastAPI 入口
│   ├── routers/                 # API 路由
│   ├── services/
│   │   ├── OcrAndChunk/         # OCR 解析与文档分块
│   │   ├── chat/                # RAG 上下文、提示词、检索封装
│   │   └── document/            # 文档处理、向量化、内容增强
│   ├── crud/                    # 数据库操作
│   └── models/                  # ORM 数据模型
├── frontend/
│   ├── src/views/               # 页面组件
│   ├── src/components/          # 聊天、PDF、知识库等组件
│   └── src/services/            # 前端 API 封装
├── screenshot/                  # 当前版本演示截图
└── nginx.conf                   # 反向代理配置
```



## 后续优化方向

- 增加本地 OCR 解析能力，降低对外部 OCR 服务的依赖。
- 接入更完整的 rerank 流程，提升召回结果质量。
- 增加文档解析结果的调试页面，直接展示 parse 和 chunk 可视化结果。
- 支持更多文件格式，例如 Word、PPT、Excel 等。
- 优化长文档下的检索速度和上下文压缩策略。
