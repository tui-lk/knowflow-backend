# knowflow-backend

FastAPI backend for LLM Q&A and RAG knowledge base · work in progress

基于 FastAPI 的大模型问答与 RAG 知识库后端，目前处于学习阶段，按天迭代。

## 这是什么

一个练习 Python 后端与大模型应用开发的仓库：

- **已实现**：REST 接口、Pydantic 数据校验（含嵌套模型）、统一错误响应（`ok/code/msg/errors` 四段式，404/409/413/500 同一格式）、请求日志中间件（方法 / 路径 / 状态码 / 耗时）、调用 DeepSeek 完成问答（全异步）、多轮对话与会话持久化（MySQL）、文本切片（按句打包、相邻重叠 50 字）与 `chunks` 落库、本地 bge 向量化（512 维）与余弦 TopK 检索、**RAG 问答（检索增强 + 引用来源 + 防幻觉提示词）**、按 core / models / services / routers 分层、`documents` 表与 DAO 层（参数化查询、按内容哈希去重）、Token 粗估与历史截断、pytest 测试（函数级 + 接口级，61 个用例）
- **v2.0 已实现**：JWT 认证与接口鉴权、Docker Compose（app / worker / MySQL / Redis）、Redis 限流与 RAG 缓存、混合检索（向量 + MySQL 全文 ngram + RRF）、bge-reranker-base 精排、Celery 异步切片/向量化、PDF 解析上传、`/ui` Web 演示页
- **后续**：重导 `openapi.json` / 代码快照、求职投递与面试准备

## 技术栈

| 组件 | 版本 | 用途 |
|---|---|---|
| Python | 3.13 | 语言 |
| FastAPI | 0.165 | Web 框架 |
| Pydantic | 2.14 | 数据校验与序列化 |
| uvicorn | 0.54 | ASGI 服务器 |
| httpx | 0.29 | 调用大模型 API |
| PyMySQL | 1.2 | MySQL 驱动 |
| sentence-transformers | 6.3 | 文本向量化（`BAAI/bge-small-zh-v1.5`）与重排序（`BAAI/bge-reranker-base`） |
| torch | 2.15 | 本地推理后端（CPU 版） |
| Celery | 5.7 | 异步任务队列（切片 + 向量化） |
| pypdf | 7.3 | PDF 文本提取 |
| Docker | 29.x + Compose v5 | 容器化部署（app + worker + MySQL + Redis） |
| Redis | 8.2 | 接口限流、RAG 答案缓存、Celery broker/result backend |
| PyJWT | 2.15 | JWT 签发与校验（`/auth/*`） |
| python-dotenv | 1.2 | 读取 `.env` 配置 |

## 目录结构

```
fastapi_demo/
├── app.py              # 入口：创建 app、注册异常处理器与中间件、收编 8 个 router
├── celery_app.py       # Celery 应用：Redis broker/backend + 任务注册
├── tasks.py            # process_document 任务 + enqueue_process
├── db.py               # 数据库连接统一入口（autocommit=False + DictCursor）
├── core/
│   ├── config.py       # load_dotenv + DEEPSEEK_KEY + DB_* 配置
│   ├── errors.py       # 统一错误响应构造函数（ok/code/msg/errors）
│   ├── exceptions.py   # 422 / HTTPException / 兜底 500 三个处理器
│   └── logging.py      # 日志配置 + 请求日志中间件
├── models/
│   ├── order.py        # EchoRequest / Order / OrderOut / Item / Cart / CheckOut
│   ├── ask.py          # AskIn / AskOut
│   ├── document.py     # DocumentIn / DocumentOut / ChunkOut / EmbedOut
│   ├── search.py       # SearchIn / SearchHit / SearchOut
│   ├── rag.py          # RagIn / SourceOut / RagOut
│   └── chat.py         # ChatIn / ChatOut（多轮）
├── services/
│   ├── ask_service.py        # ask_chat(messages) 通用 + ask_deepseek 单轮特例
│   ├── documents_service.py  # 算哈希、查重、插入，重复抛 DocumentDuplicateError
│   ├── chunk_service.py      # split_text 切片 + chunk_document 读文档切分落库
│   ├── embedding_service.py  # bge 模型懒加载单例 + embed_texts / embed_document
│   ├── pdf_service.py        # PDF 文本提取（校验魔数/加密/空文本层）
│   ├── search_service.py     # 混合检索：向量 + 全文（ngram）→ RRF → reranker
│   ├── rerank_service.py     # bge-reranker-base CrossEncoder 懒加载 + rerank
│   ├── rag_service.py        # 检索 + 拼 Prompt + 调模型 + 返回引用
│   ├── chat_service.py       # 查/建会话、回放历史、存本轮问答
│   └── token_utils.py        # token 粗估与历史截断（trim_messages）
├── dao/
│   ├── documents_dao.py      # 参数化查询：insert / find_by_id / find_by_hash
│   ├── chunks_dao.py         # replace_chunks（同事务删+插）/ list_by_doc / 向量读写 / keyword_search
│   └── chat_dao.py           # sessions / messages 的四个操作
├── routers/
│   ├── demo.py         # /、/hello、/sum、/echo、/echo2
│   ├── order.py        # /order、/checkout
│   ├── ask.py          # /ask
│   ├── documents.py    # 文档上传、PDF 上传、异步处理、任务状态、切片、向量化
│   ├── search.py       # /search
│   ├── rag.py          # /rag/ask
│   └── chat.py         # /chat
├── tests/
│   ├── test_documents.py     # 201 / 409 / 422 / 401 四个用例
│   ├── test_chat.py          # 404 / 422 / 413 / 500 / 401 五个用例
│   ├── test_chunk.py         # 切片函数 6 个用例（纯函数，不碰库）
│   ├── test_chunks_api.py    # 切片接口 200 / 404 / 幂等 三个用例
│   ├── test_embeddings_api.py # 向量化 512 维 / 404 / 未切片 count 0
│   ├── test_search_api.py    # 混合检索命中 / 关键词路 / top_k / 422 / 空库
│   ├── test_search_service.py # RRF 融合 / 去重 / top_k / 两路候选数 / 接 rerank
│   ├── test_rerank_service.py # rerank 排序 / top_k / 空候选不加载模型
│   ├── test_rag.py           # 引用编号 / 空资料不调模型 / 来源透传
│   ├── test_auth.py          # 注册/登录/重复/错密码/无 token
│   ├── test_cache_limiter.py # 限流窗口 / 429 / 缓存读写
│   ├── test_pdf_api.py       # PDF 提取/默认标题/重复/坏文件/413/401
│   ├── test_async_tasks.py   # 202 入队 / 404 / 任务状态 SUCCESS/FAILURE/PENDING
│   ├── test_tasks.py         # 任务状态 processing→ready / failed
│   └── test_ui.py            # /ui 页面与静态资源 200
├── static/
│   ├── index.html      # /ui 演示页：登录、上传、任务进度、检索、RAG
│   ├── style.css
│   └── app.js
├── day06_llm.py        # 调用大模型的最小客户端
├── v25_verify_hybrid.py # v2.5 验收：5 问 Top1 + 两路互补
├── v26_verify_rerank.py # v2.6 验收：混合检索 + reranker，5 问 Top1
├── verify_common.py     # 验收脚本共用：登录拿 token + 清理临时用户
└── requirements.txt    # 依赖清单（pip freeze）
```

仓库根目录另有：`.env`（本地密钥，不进入仓库）、`.env.example`（变量模板）、`sql/`（建表 DDL）、`notes/`（D1–D18 学习笔记）、`learning/`（练习脚本与示例数据）、`Dockerfile` 与 `docker-compose.yml`（容器化部署）。

## 安装与运行

```powershell
cd fastapi_demo

# 1. 建虚拟环境
python -m venv .venv

# 2. 安装依赖
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 3. 在仓库根目录建 .env 并写入密钥（load_dotenv 会从 fastapi_demo 向上查找）
#    DEEPSEEK_API_KEY=sk-xxxxxxxx

# 4. 启动 API
.\.venv\Scripts\python.exe -m uvicorn app:app --reload

# 5. 另开一个终端启动 Celery worker（先保证 Redis 在跑）
#    Windows 用 --pool=solo，Linux/容器用默认 prefork 即可
.\.venv\Scripts\python.exe -m celery -A celery_app worker --loglevel=info --pool=solo
```

首次调用向量化接口时会自动下载模型权重（`BAAI/bge-small-zh-v1.5`，约 100 MB，缓存在 `~/.cache/huggingface`）；首次调用 `/search` 或 `/rag/ask` 还会下载 reranker（`BAAI/bge-reranker-base`，约 1.1 GB）。不需要手动下载。国内直连 HuggingFace 不稳时先设镜像：

```powershell
$env:HF_ENDPOINT = "https://hf-mirror.com"
```

启动后：

- 交互式文档：<http://127.0.0.1:8000/docs>
- OpenAPI JSON：<http://127.0.0.1:8000/openapi.json>
- Web 演示页：<http://127.0.0.1:8000/ui/>（注册/登录 → 上传文本或 PDF → 轮询任务 → 检索/RAG）

## Docker 部署

本地跑 MySQL/Redis 嫌麻烦的话，一条命令起整套（应用 + Celery worker + MySQL + Redis）：

```powershell
copy .env.example .env    # 然后填入 DEEPSEEK_API_KEY / DB_PASSWORD / JWT_SECRET
docker compose up -d --build
docker compose ps         # app / worker / db / redis 都应是 Up，db/redis 显示 healthy
docker compose logs -f app
docker compose logs -f worker
```

- 应用地址：<http://127.0.0.1:8000/docs>，MySQL 映射到宿主机 `3307`；
- **首次启动自动建表**：`sql/` 挂载到 MySQL 的 `docker-entrypoint-initdb.d`，按 `01~04` 顺序执行；
- **模型缓存**：bge 向量模型（约 100 MB）和 reranker（约 1.1 GB）都缓存在 `hf_cache` 卷里，重建容器不用重下；已有缓存时优先本地加载，不走联网元数据检查；
- **异步任务**：PDF 上传后返回 202 + `task_id`，要轮询 `GET /tasks/{task_id}` 看 `PENDING → STARTED → SUCCESS`；
- 常用命令：`docker compose down`（停）、`docker compose down -v`（连数据库数据一起删）。

镜像约 3.2 GB，主要是 `torch` + `transformers`；构建时先装 CPU 版 torch，比 CUDA 版小 3~4 倍。

## 接口

| 方法 | 路径 | 状态码 | 说明 |
|---|---|---|---|
| GET | `/` | 200 | 健康检查 |
| GET | `/hello/{name}` | 200 | path 参数示例 |
| GET | `/sum?a=1&b=2` | 200 | query 参数 + 自动类型转换 |
| POST | `/echo` | 200 | 直接接收 dict |
| POST | `/echo2` | 200 | Pydantic 模型校验示例 |
| POST | `/order` | 200 | `response_model` 输出过滤示例 |
| POST | `/checkout` | 201 | 嵌套模型（`list[Item]`）与求和示例 |
| POST | `/auth/register` | 201 | 注册（用户名唯一，密码 pbkdf2 加盐哈希） |
| POST | `/auth/login` | 200 | 登录，返回 JWT `access_token` |
| GET | `/auth/me` | 200 | 当前登录用户（需 `Authorization: Bearer <token>`） |
| POST | `/ask` | 200 | 调用 DeepSeek 完成问答（需登录） |
| POST | `/documents` | 201 | 上传文本并同步入库；内容重复返回 409（需登录） |
| POST | `/documents/pdf` | 202 | multipart 上传 PDF（≤20MB）→ 解析文本 → 建库 → 入队切片+向量化；返回 `doc_id / task_id / status`（需登录） |
| POST | `/documents/{id}/process` | 202 | 把已入库文档重新入队做切片+向量化，返回 `task_id`；文档不存在 404（需登录） |
| GET | `/tasks/{task_id}` | 200 | 查任务状态：`PENDING / STARTED / SUCCESS / FAILURE`，成功时带 `result`（需登录） |
| POST | `/documents/{id}/chunks` | 200 | 对已入库文档同步切片并落库；重复调用幂等，文档不存在 404（需登录） |
| POST | `/documents/{id}/embeddings` | 200 | 对文档所有片段算向量并写回（512 维，归一化）；未切片返回 `count: 0`（需登录） |
| POST | `/search` | 200 | `{"question": "...", "top_k": 3}` → 混合检索：向量 + MySQL 全文（ngram）各取 20 候选 → RRF → reranker 精排 → top_k；`score` 为 reranker 分数（0~1，需登录） |
| POST | `/rag/ask` | 200 | `{"question": "...", "top_k": 3}` → 基于检索资料作答，返回 `answer` 与 `sources`；同问题 5 分钟内走缓存（`cached: true`）；每用户每分钟 10 次，超限 429 |
| POST | `/chat` | 200 | 多轮对话；传 `session_id` 续上文，不传则新建会话；问题超长返回 413（需登录） |
| GET | `/ui/` | 200 | 静态 Web 演示页（无需登录；页面内再登录） |

出错时所有接口返回同一套格式，404 / 409 / 413 / 422 / 500 都一样：

```json
{
  "ok": false,
  "code": "CONFLICT",
  "msg": "文档已存在，id=20",
  "errors": []
}
```

| 状态码 | `code` | 场景 |
|---|---|---|
| 401 | `UNAUTHORIZED` | 未登录 / token 无效或过期 |
| 403 | `FORBIDDEN` | 无权访问 |
| 422 | `VALIDATION_ERROR` | 参数校验失败，`errors` 里带字段明细 |
| 404 | `NOT_FOUND` | 资源不存在（含访问未知路径） |
| 409 | `CONFLICT` | 重复上传等状态冲突 |
| 413 | `PAYLOAD_TOO_LARGE` | 问题超长 |
| 429 | `TOO_MANY_REQUESTS` | 触发限流（`/rag/ask` 每用户每分钟 10 次） |
| 500 | `INTERNAL_ERROR` | 未捕获异常；细节只进日志，不回给客户端 |

`ok` 恒为 `false`，`errors` 恒为数组（没有字段明细时是 `[]`）。

## 示例

```powershell
# 先登录拿 token（见 /auth/login），再带上 Authorization
curl.exe -X POST http://127.0.0.1:8000/ask `
  -H "Content-Type: application/json" `
  -H "Authorization: Bearer <access_token>" `
  -d "{\"question\":\"what is FastAPI\"}"
```

```json
{"answer":"FastAPI 是一个基于 Python 的现代高性能 Web 框架，用于构建 API……"}
```

## 环境变量

| 名称 | 必填 | 说明 |
|---|---|---|
| `DEEPSEEK_API_KEY` | 是 | DeepSeek 平台申请的 API Key，仅存于本地 `.env`，已被 `.gitignore` 忽略 |

## 进度

| 阶段 | 内容 | 状态 |
|---|---|---|
| D1–D3 | Python 基础、文件与异常、命令行与 JSON | 完成 |
| D4 | HTTP、FastAPI 路由、三种参数位置 | 完成 |
| D5 | Pydantic 校验、`Field`、`response_model`、嵌套模型、自定义 422 | 完成 |
| D6 | httpx、API Key 管理、DeepSeek API、Prompt | 完成 |
| D7 | README、Git 流程、v0.1 发布、独立复现 | 完成 |
| D8 | 拆分 `main.py`：core / models / services / routers 分层 | 完成 |
| D9 | MySQL 建库建表、`documents` 表、CRUD、索引与 `EXPLAIN` | 完成 |
| D10 | DAO 封装、参数化查询、1062 去重转 409、pytest 三个用例 | 完成 |
| D11 | 多轮对话：`sessions` / `messages` 表、`/chat`、历史回放 | 完成 |
| D12 | Token 粗估、历史截断、超长问题 413 | 完成 |
| D13 | 统一错误响应、全局异常处理器（404/409/413/500）、请求日志中间件、`test_chat.py` | 完成 |
| D14 | 全链路 async 改造（`httpx.AsyncClient`、`run_in_threadpool`）、并发验证 | 完成 |
| D15 | 文本切片：`chunks` 表（外键级联 + `UNIQUE(doc_id, idx)`）、`split_text`、`/documents/{id}/chunks` | 完成 |
| D16 | 向量化：`chunks.embedding`（2048 字节 BLOB）、bge-small-zh-v1.5 懒加载、相似度排序验证 | 完成 |
| D17 | 检索：`/search` 余弦 TopK（归一化后点积）、5 问全中第一名 | 完成 |
| D18 | RAG 问答：`/rag/ask`（检索增强 + 引用编号 + 防幻觉）、26 个测试 | 完成 |

### v2.0 升级（在 v1.0 基础上逐步演进）

| 版本 | 内容 | 状态 |
|---|---|---|
| v2.1 | 用户体系 + JWT 认证（`/auth/register`、`/auth/login`、`/auth/me`） | 完成 |
| v2.2 | 业务接口接入认证（无 token 返回 401） | 完成 |
| v2.3 | Docker 化部署（Dockerfile + Compose：app + MySQL） | 完成 |
| v2.4 | Redis 限流（`/rag/ask` 每用户 10 次/分钟）+ RAG 答案缓存（TTL 5 分钟） | 完成 |
| v2.5 | 混合检索：MySQL FULLTEXT（ngram）关键词路 + 向量路 + RRF 融合 | 完成 |
| v2.6 | Reranker：bge-reranker-base 精排（RRF 选 20 条 → CrossEncoder → top_k） | 完成 |
| v2.7 | Celery 异步任务（切片+向量化）+ PDF 解析/上传 + 任务状态查询 | 完成 |
| Web 演示页 | `/ui/` 原生 HTML/CSS/JS：登录、文本/PDF 上传、任务轮询、检索、RAG | 完成 |

后续：重导 `openapi.json` / 代码快照，求职投递与面试准备。
