# KnowFlow

[![CI](https://github.com/tui-lk/knowflow-backend/actions/workflows/ci.yml/badge.svg)](https://github.com/tui-lk/knowflow-backend/actions/workflows/ci.yml)

面向企业知识库的 RAG 问答后端：FastAPI + MySQL + Redis + Celery，支持文档上传与 PDF 解析、混合检索、重排序、带引用来源的问答和多轮会话。

## 核心能力

- **文档入库**：文本与 PDF 上传、SHA-256 去重、同步/异步切片与向量化。
- **检索链路**：MySQL FULLTEXT ngram 关键词检索 + 向量检索 → RRF 融合 → `bge-reranker-base` 精排。
- **RAG 问答**：检索片段编号后注入 Prompt，限制模型只依据资料作答并返回引用来源；无资料时不调用模型。
- **多轮对话**：`sessions` / `messages` 持久化会话历史，按 token 粗估截断上下文。
- **认证与访问控制**：注册/登录、JWT、Bearer 鉴权；文档与会话均有 `owner_id`，按用户隔离，跨用户访问统一返回 404；统一四段式错误响应（`ok / code / msg / errors`）。
- **性能与异步**：Redis 限流（`/rag/ask` 每用户每分钟 10 次）与 RAG 答案缓存（5 分钟 TTL）；Celery 异步处理切片、向量化和 PDF 任务。
- **交付方式**：Docker Compose（app / worker / MySQL / Redis）、Web 演示页 `/ui/`、pytest 测试套件。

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
| PyJWT | 2.15 | JWT 签发与校验 |
| python-dotenv | 1.2 | 读取 `.env` 配置 |

## 目录结构

```text
fastapi_demo/
├── app.py                  # FastAPI 入口，注册中间件、异常处理器、8 个 router 与 /ui 静态页
├── celery_app.py           # Celery 应用：Redis broker/backend + 任务注册
├── tasks.py                # process_document 任务 + 绑定所有者的签名 task token
├── db.py                   # 数据库连接入口（autocommit=False + DictCursor）
├── core/                   # 配置、错误响应、异常处理器、日志中间件
├── models/                 # Pydantic 请求/响应模型
├── services/               # 文档、切片、向量化、混合检索、rerank、RAG、会话、token 工具
├── dao/                    # documents / chunks / sessions / messages 的参数化 SQL
├── routers/                # auth、documents、search、rag、chat、ask 等路由
├── tests/                  # 69 个 pytest 用例（函数级 + 接口级 + 服务级 + 归属隔离）
├── static/                 # /ui 演示页（登录、上传、任务轮询、检索、RAG）
├── v25_verify_hybrid.py    # 混合检索验收脚本
├── v26_verify_rerank.py    # reranker 验收脚本
├── verify_common.py        # 验收脚本共用：注册/登录临时用户
└── requirements.txt        # 运行与测试依赖
sql/                        # MySQL 建表 DDL（00_users → 01_documents → 02_sessions_messages → 03_chunks）
Dockerfile                  # 应用镜像
docker-compose.yml          # app + worker + MySQL + Redis
.env.example                # 环境变量模板
```

## 本地运行

```powershell
cd fastapi_demo

# 1. 建虚拟环境
python -m venv .venv

# 2. 安装依赖
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 3. 在仓库根目录创建 .env，并按需填入 DEEPSEEK_API_KEY、DB_*、JWT_SECRET

# 4. 启动 API（默认 http://127.0.0.1:8000）
.\.venv\Scripts\python.exe -m uvicorn app:app --reload

# 5. 另开一个终端启动 Celery worker（先保证 Redis 在跑）
.\.venv\Scripts\python.exe -m celery -A celery_app worker --loglevel=info --pool=solo
```

首次调用向量化接口会下载 `BAAI/bge-small-zh-v1.5`（约 100 MB）；首次调用 `/search` 或 `/rag/ask` 还会下载 `BAAI/bge-reranker-base`（约 1.1 GB）。模型缓存在 `~/.cache/huggingface`。

- Swagger UI：<http://127.0.0.1:8000/docs>
- OpenAPI JSON：<http://127.0.0.1:8000/openapi.json>
- Web 演示页：<http://127.0.0.1:8000/ui/>

## Docker Compose

```powershell
copy .env.example .env    # 必须填入 DB_PASSWORD、DB_ROOT_PASSWORD、JWT_SECRET；DEEPSEEK_API_KEY 可选
docker compose up -d --build
docker compose ps
```

- 应用：<http://127.0.0.1:8000/docs>，Web 演示页：<http://127.0.0.1:8000/ui/>
- MySQL 映射到宿主机 `3307`；首次启动通过 `docker-entrypoint-initdb.d` 自动执行 `sql/`.
- `00_users.sql` 先建用户表，`01_documents.sql` / `02_sessions_messages.sql` 再建立归属外键。
- `DB_PASSWORD`、`DB_ROOT_PASSWORD`、`JWT_SECRET` 均为必填且没有默认值；缺配置时 Compose 直接报错。`JWT_SECRET` 至少 32 字符，`DB_PASSWORD` 至少 8 字符。
- 模型缓存在 `hf_cache` 卷；`docker compose down -v` 会同时删除数据库与缓存卷。

## 接口

| 方法 | 路径 | 状态码 | 说明 |
|---|---|---|---|
| GET | `/` | 200 | 健康检查 |
| POST | `/auth/register` | 201 | 注册（用户名唯一，密码加盐哈希） |
| POST | `/auth/login` | 200 | 登录，返回 JWT `access_token` |
| GET | `/auth/me` | 200 | 当前登录用户 |
| POST | `/ask` | 200 | 调用 DeepSeek 完成问答（需登录） |
| POST | `/documents` | 201 | 上传文本并入库；同一用户重复内容返回 409 |
| POST | `/documents/pdf` | 202 | 上传 PDF（≤20MB）→ 解析 → 入库 → 入队切片 + 向量化 |
| POST | `/documents/{id}/process` | 202 | 重新入队切片 + 向量化 |
| GET | `/tasks/{task_id}` | 200 | 查询任务状态：`PENDING / STARTED / SUCCESS / FAILURE`；仅接受绑定当前用户的签名 task token |
| POST | `/documents/{id}/chunks` | 200 | 同步切片并落库（幂等） |
| POST | `/documents/{id}/embeddings` | 200 | 生成并写回 512 维归一化向量 |
| POST | `/search` | 200 | 混合检索：关键词 + 向量 → RRF → reranker → top_k；仅检索当前用户的文档 |
| POST | `/rag/ask` | 200 | 基于当前用户的资料作答，返回 `answer` 与 `sources`；缓存键包含用户 id |
| POST | `/chat` | 200 | 多轮对话；`session_id` 只能续接自己的会话，不传则新建 |
| GET | `/ui/` | 200 | Web 演示页 |

错误统一返回：

```json
{
  "ok": false,
  "code": "CONFLICT",
  "msg": "文档已存在，id=20",
  "errors": []
}
```

常见错误：`401 UNAUTHORIZED`、`403 FORBIDDEN`、`404 NOT_FOUND`、`409 CONFLICT`、`413 PAYLOAD_TOO_LARGE`、`422 VALIDATION_ERROR`、`429 TOO_MANY_REQUESTS`、`500 INTERNAL_ERROR`。

## 数据归属与隔离

- `documents.owner_id` 与 `sessions.owner_id` 外键指向 `users.id`（`ON DELETE CASCADE`）；所有创建接口从 JWT 解析当前用户 id，不接收客户端传入的 owner。
- 文档的 `process` / `chunks` / `embeddings` 操作及会话续聊都按 `id + owner_id` 查询；B 访问 A 的资源与资源不存在一样返回 **404**，不泄露资源是否存在。
- 内容去重是 `(owner_id, content_hash)` 唯一：不同用户可以上传相同正文，互不冲突，也拿不到对方文档 id。
- 向量检索与关键词检索的 SQL 都通过 `documents.owner_id` 过滤；RAG 的检索和 Redis 答案缓存键也包含 owner，B 不会命中或读到 A 的资料。
- Celery 的 task id 返回为 HMAC 签名 token（绑定 owner）；`GET /tasks/{task_id}` 校验签名与当前用户，旧式裸 task id、篡改或别人的 token 均返回 404。

> **升级提示**：本修改变更了建表结构。新库直接按 `sql/` 顺序初始化即可；如果沿用旧数据卷，必须先备份、为已有 `documents` / `sessions` 回填 `owner_id`，再添加 NOT NULL 与唯一索引；本地演示数据可以直接重建数据库卷。

## 环境变量

| 名称 | 说明 |
|---|---|
| `DEEPSEEK_API_KEY` | 可选；DeepSeek API Key（本地 `.env` 已被 gitignore） |
| `DB_HOST` / `DB_PORT` | MySQL 地址与端口（默认 `127.0.0.1` / `3306`） |
| `DB_USER` / `DB_NAME` | **必填**，MySQL 用户与数据库名 |
| `DB_PASSWORD` | **必填**，至少 8 字符，无默认值 |
| `DB_ROOT_PASSWORD` | Docker Compose **必填**，MySQL root 密码 |
| `JWT_SECRET` | **必填**，至少 32 字符，无默认值；缺失或过短时导入配置即失败 |
| `JWT_EXPIRE_MINUTES` | Token 有效期，默认 120 分钟 |
| `REDIS_URL` | Redis 连接地址，默认 `redis://127.0.0.1:6379/0` |

## 测试

- 测试文件位于 `fastapi_demo/tests/`，共 **69 个 pytest 用例**，覆盖认证、文档/切片/向量化接口、PDF 与异步任务、混合检索与 RRF、reranker、RAG、会话与错误处理，以及跨用户归属隔离（文档/会话/task token/检索缓存）和必填密钥配置校验。
- 另有 `v25_verify_hybrid.py`、`v26_verify_rerank.py` 两个端到端验收脚本，用于验证混合检索和 reranker 排序结果。

## CI

- GitHub Actions 在每次 push 到 `main` 和 pull request 时运行 `.github/workflows/ci.yml`。
- CI 用 MySQL 8 与 Redis 7 服务容器，按 `sql/00_users.sql` → `03_chunks.sql` 初始化 schema，然后运行 `python -m pytest -q`。
- CI 中使用的密码、JWT secret 仅用于临时测试数据库；真实环境请使用随机值并放入 `.env`。Hugging Face 模型缓存会在 Actions cache 中复用。

## 版本记录

| 版本 | 内容 |
|---|---|
| v2.1 | 用户体系 + JWT 认证 |
| v2.2 | 业务接口接入认证 |
| v2.3 | Docker 化部署（app + MySQL） |
| v2.4 | Redis 限流 + RAG 答案缓存 |
| v2.5 | FULLTEXT ngram + 向量 + RRF 混合检索 |
| v2.6 | bge-reranker-base 精排（RRF 选 20 条 → CrossEncoder → top_k） |
| v2.7 | Celery 异步任务 + PDF 解析上传 + 任务状态查询 |
| Web 演示页 | `/ui/` 原生 HTML/CSS/JS：登录、上传、任务轮询、检索、RAG |
