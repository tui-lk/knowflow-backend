# knowflow-backend

FastAPI backend for LLM Q&A and RAG knowledge base · work in progress

基于 FastAPI 的大模型问答与 RAG 知识库后端，目前处于学习阶段，按天迭代。

## 这是什么

一个练习 Python 后端与大模型应用开发的仓库：

- **已实现**：REST 接口、Pydantic 数据校验（含嵌套模型）、统一错误响应格式、调用 DeepSeek 完成问答、按 core / models / services / routers 分层、MySQL `documents` 表与 DAO 层（参数化查询、按内容哈希去重）、pytest 接口测试
- **计划中**：多轮对话、MySQL 持久化、文档切片与向量检索（KnowFlow v1.0）

## 技术栈

| 组件 | 版本 | 用途 |
|---|---|---|
| Python | 3.13 | 语言 |
| FastAPI | 0.165 | Web 框架 |
| Pydantic | 2.14 | 数据校验与序列化 |
| uvicorn | 0.54 | ASGI 服务器 |
| httpx | 0.29 | 调用大模型 API |
| PyMySQL | 1.2 | MySQL 驱动 |
| python-dotenv | 1.2 | 读取 `.env` 配置 |

## 目录结构

```
fastapi_demo/
├── app.py              # 入口：创建 app、注册异常处理器、收编 5 个 router
├── db.py               # 数据库连接统一入口（autocommit=False + DictCursor）
├── core/
│   ├── config.py       # load_dotenv + DEEPSEEK_KEY + DB_* 配置
│   └── exceptions.py   # loc_to_str + 统一 422 处理器
├── models/
│   ├── order.py        # EchoRequest / Order / OrderOut / Item / Cart / CheckOut
│   ├── ask.py          # AskIn / AskOut
│   ├── document.py     # DocumentIn / DocumentOut
│   └── chat.py         # ChatIn / ChatOut（多轮）
├── services/
│   ├── ask_service.py        # ask_chat(messages) 通用 + ask_deepseek 单轮特例
│   ├── documents_service.py  # 算哈希、查重、插入，重复抛 DocumentDuplicateError
│   ├── chat_service.py       # 查/建会话、回放历史、存本轮问答
│   └── token_utils.py        # token 粗估与历史截断（trim_messages）
├── dao/
│   ├── documents_dao.py      # 参数化查询：insert / find_by_id / find_by_hash
│   └── chat_dao.py           # sessions / messages 的四个操作
├── routers/
│   ├── demo.py         # /、/hello、/sum、/echo、/echo2
│   ├── order.py        # /order、/checkout
│   ├── ask.py          # /ask
│   ├── documents.py    # /documents
│   └── chat.py         # /chat
├── tests/
│   └── test_documents.py     # 201 / 409 / 422 三个用例
├── day06_llm.py        # 调用大模型的最小客户端
└── requirements.txt    # 依赖清单（pip freeze）
```

仓库根目录另有：`.env`（本地密钥，不进入仓库）、`sql/`（建表 DDL）、D1–D12 的学习笔记与练习脚本（`01_*.md` ~ `03_*.md`、`day0*_*.py`）。

## 安装与运行

```powershell
cd fastapi_demo

# 1. 建虚拟环境
python -m venv .venv

# 2. 安装依赖
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 3. 在仓库根目录建 .env 并写入密钥（load_dotenv 会从 fastapi_demo 向上查找）
#    DEEPSEEK_API_KEY=sk-xxxxxxxx

# 4. 启动
.\.venv\Scripts\python.exe -m uvicorn app:app --reload
```

启动后：

- 交互式文档：<http://127.0.0.1:8000/docs>
- OpenAPI JSON：<http://127.0.0.1:8000/openapi.json>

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
| POST | `/ask` | 200 | 调用 DeepSeek 完成问答 |
| POST | `/documents` | 201 | 上传文档入库；内容重复返回 409 |
| POST | `/chat` | 200 | 多轮对话；传 `session_id` 续上文，不传则新建会话；问题超长返回 413 |

参数不合格时统一返回 `422`，错误体格式统一为：

```json
{
  "ok": false,
  "msg": "参数校验失败",
  "errors": [{"field": "items[1].price", "type": "greater_than", "reason": "Input should be greater than 0"}]
}
```

## 示例

```powershell
curl.exe -X POST http://127.0.0.1:8000/ask `
  -H "Content-Type: application/json" `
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

后续按 25 天计划推进：D13–D14 统一响应与工程化 → D15–D21 RAG 项目。
