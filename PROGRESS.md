# 学习进度交接（PROGRESS）

> 用途：换会话/隔天继续时，先读这个文件，就知道学到哪、下一步做什么。
> 最后更新：2026-12-14 19:57

## 一、目标与计划

- **目标**：争取 AI 应用开发实习面试机会（Python 后端 + 大模型应用 + RAG 项目）
- **计划文件**：`C:\Users\86136\Documents\deepseek-harness\default-workspace\AI应用开发实习_25天冲刺训练计划_v2.docx`
- **周期**：2026-11-25（D1）～ 2026-12-19（D25），共 25 天
- **进度**：D1–D18 已完成（v1.0 封版）。12-10 起进入 **v2.0 升级**，当前在分支 `v2`：v2.1–v2.7 全部完成（JWT / 接口认证 / Docker / Redis / 混合检索 / Reranker / Celery + PDF），并完成 `/ui` Web 演示页。**v2.0 + 演示页完成**，下一步求职投递/面试准备
- **每日结构**：4 小时刚性（09:00-11:00 学、11:15-13:15 敲代码）+ 4 小时弹性（14:00-16:00 项目、16:15-17:45 独立编码、19:30-20:30 复盘）
- **新规矩（D7 起）**：每天至少 1 个 commit

## 二、环境（已就绪，别再折腾）

| 项目 | 状态 |
|---|---|
| VS Code | 1.147.0，装在 `C:\Users\86136\AppData\Local\Programs\Microsoft VS Code` |
| Python | 3.13.15，`D:\python\python3.13`（`python` / `py` / `pip` 都可用） |
| 虚拟环境 | **`E:\python学习\fastapi_demo\.venv`**——venv 在 `fastapi_demo` 里，不在仓库根；根目录跑脚本要写 `.\fastapi_demo\.venv\Scripts\python.exe` |
| 扩展 | ms-python.python + Pylance + Python Debugger + Python Environments |
| 工作区 | `E:\python学习`（所有练习都放这儿） |
| Git | 2.55.0，仓库 `E:\python学习`，分支 `v2`（v2 升级完成；`main` 已快进到 `99fcf76`，包含 `/ui` 演示页），身份 `lucky <1932776298@qq.com>` |
| GitHub | 仓库 <https://github.com/tui-lk/knowflow-backend>，已发 **v2.0** Release（Latest，tag `v2.0` → `e4fda47`）；`main` / `v2` 均已推送，最新为 `99fcf76`（含 Web 演示页） |
| WSL2 | 已装（Ubuntu，账号 `linkaiyong`）；WSL 内访问不到 Windows 的 localhost 代理 |
| Docker | Docker Desktop 4.102（**per-user 安装**，路径 `%LOCALAPPDATA%\Programs\DockerDesktop\resources\bin\docker.exe`，不在系统 PATH）；`daemon.json` 配了镜像源 `docker.m.daocloud.io` / `dockerproxy.net`；Compose v5.8 |
| Redis | 由 compose 提供 `redis:7-alpine`，宿主机端口 6379 |
| 网络 | 需开梯子（全局模式）；git 直连 github.com 会 `Connection was reset`，clone 容易失败，必要时用 ZIP 下载 |
| 代理 | Clash 系统代理 `127.0.0.1:7897`（WinINET，写在注册表）；httpx 在 Windows 会读它，且**不跳过 localhost** |
| 项目依赖 | fastapi 0.165 / pydantic 2.14.4 / uvicorn 0.54 / httpx 0.29 / python-dotenv 1.2.4 / celery 5.7 / pypdf 7.3 / python-multipart 0.0.34 |
| 密钥 | `.env` 放仓库根 `E:\python学习\.env`（`load_dotenv` 会从 `fastapi_demo` 往上找），已被 `.gitignore` 忽略 |

## 三、已完成

### D1–D4（略记）
- 环境、语法自测、第二册全部、`textstat.py`（含 `--json`）、`contacts.py`
- D3：自定义异常体系（`ReadError` + 3 子类）、`pathlib`、编码（BOM/GBK）
- D4：HTTP 报文、FastAPI 路由、path/query/body 三种参数、422 结构、Pydantic 模型、`model_dump()`

### D5（2026-11-29）✅ 请求参数校验
1. `Field` 约束：`gt/ge/lt/le`、`min_length/max_length`、`description`；**`Field(gt=0)` 仍然是必填**，要默认值得写 `Field(default=..., ...)`
2. 错误结构：`type`（约束名变体：`string_too_short`/`greater_than`/`greater_than_equal`/`missing`/`too_short`/`list_type`/`json_invalid`/`extra_forbidden`）、`loc`、`msg`、`input`、`ctx`（只有带阈值的约束才有）
3. 一次全报；合格字段不出现；缺字段是 `missing`
4. `response_model`：多余键静默过滤；缺必填字段 → **500**（`ResponseValidationError`，`loc` 以 `response` 开头）；**有默认值的字段缺了会补默认值，不报错**
5. 入口模型 vs 出口模型：角色由**位置**决定（形参注解 = 入口，`response_model=` = 出口），名字不参与
6. 嵌套模型：`items: list[Item]`，`Field(min_length=1)` 用在 list 上 = 元素个数；错误 `loc` 带索引 `["body","items",1,"price"]`
7. 自定义 422：`@app.exception_handler(RequestValidationError)` + `loc_to_str()`，输出 `{"ok":false,"msg":"参数校验失败","errors":[{"field","type","reason"}]}`
8. 状态码：`status_code=201` 写在装饰器上；改完要刷新 `/docs`（否则显示 *Undocumented*）

### D6（2026-12-01）✅ 大模型问答接口
1. `httpx`：`httpx.get/post(url, params=/json=, headers=, timeout=)`、`r.status_code`、`r.json()`
2. API Key：Header `Authorization: Bearer sk-...`（**`Bearer` 后必须有一个空格**）；key 放 `.env`，不进仓库
3. DeepSeek：`https://api.deepseek.com/chat/completions`，`model=deepseek-chat`，`messages` 列表（`system`/`user`/`assistant`），响应取 `choices[0].message.content`，用量看 `usage`
4. Prompt：`system` 定规则放最前；`temperature` 0~2（摘要类 0~0.3）
5. `/ask` 接口：`AskIn(question)` + `AskOut(answer)`；上游非 200 → `HTTPException(502, "模型服务暂时不可用")`；**502 的表象下面是 401**，要看终端 `print("上游出错", ...)`

### D7（2026-12-01）✅ 发布 v0.1
1. 仓库整理：删垃圾文件、写 `README.md`（简介/技术栈/目录/安装运行/接口表/422 格式/环境变量/进度）
2. Git：`add -A`（工作区→暂存区）、`commit -m`（暂存区→历史）、`remote add origin`、`push -u origin main`、`tag -a v0.1` + `push origin v0.1`（**标签不会随 push 自动上传**）
3. GitHub 建仓库（不勾 README/.gitignore/license，避免冲突）、Git 凭据管理器用 Browser 登录授权
4. Release v0.1 发布
5. 独立复现：ZIP → 新目录 → `venv` → `pip install -r requirements.txt` → 建 `.env` → `uvicorn --port 8001` → `/ask` 通过（README 合格）

### D8（2026-12-03）✅ 拆分 main.py，完成基础分层
1. 结构：`app.py` 只负责创建 app、注册异常处理器、`include_router`×3；业务拆进 `core/`（config、exceptions）、`models/`（order、ask）、`services/`（ask_service）、`routers/`（demo、order、ask）
2. `APIRouter`：和 app 一样有 `.get/.post` 装饰器，但不监听端口，只能被 `app.include_router(router)` 收编；装饰器从 `@app.xxx` 改成 `@router.xxx`，函数体不动
3. 拆层的代价与收益：每个文件要自己 import 依赖（`ask_service.py` 要 `httpx`/`HTTPException`/`DEEPSEEK_KEY`），换来“改订单只开 `routers/order.py`”
4. `@app.exception_handler(...)` 与 `app.add_exception_handler(...)` 等价（前者是后者的语法糖）；处理函数拆到别的文件后，只能用后者显式注册
5. 踩坑：FastAPI 0.165 里 `include_router` 不再把路由复制进 `app.routes`，而是塞 `_IncludedRouter` 占位对象 → `len(app.app.routes)` 是 4+3=7，不是 12；**数路由要用 `app.openapi()["paths"]`**（公开契约，不随版本变）
6. 踩坑：`python -c ...` 用了系统解释器 → `ModuleNotFoundError: No module named 'fastapi'`；要 `.\.venv\Scripts\python.exe -c ...`
7. 验收：`/docs` 8 条；`/sum?a=1&b=2` 200 得 3；`/checkout` 201 得 60/2；`/order` 坏数据仍是自定义 422；`/ask` 200
8. 提交：`1b3eb73 D8: 拆分 main.py 为 core/models/services/routers 分层`（13 文件，+155/−125）

### D9（2026-12-04）✅ MySQL 建表与 CRUD
1. 建库建号：root 建 `knowflow`（utf8mb4）+ 专用账号 `knowflow@localhost`，只授权 `knowflow.*`；密码进 `.env`，不进代码/仓库
2. 连库三件套：`pymysql`（纯 Python 驱动）+ 必须用 `.\.venv\Scripts\python.exe`（系统 python 没装依赖）+ `db_test.py` 里 `SELECT VERSION()/DATABASE()/USER()` 自证链路通
3. 字段设计（和 AI 讨论后定稿）：`id / title / content / content_hash / source / file_type / status / created_at / updated_at`；重复文件靠 `content_hash`（SHA-256 → CHAR(64)）+ UNIQUE 索引识别，哈希在应用层算
4. 类型选择：`BIGINT UNSIGNED` 自增主键；`VARCHAR(n)` 数的是**字符**；`CHAR` 定长（哈希）；`MEDIUMTEXT` 16MB；`DATETIME` 精确到秒（不是 TIMESTAMP）；InnoDB 才有事务/外键/行锁
5. 踩坑：**失败的 INSERT 也消耗自增号**（1062 之后 id 从 1 跳到 3），id 有空洞，别当“第几条”用
6. EXPLAIN 对比：无索引 `type=ALL`、扫 1001 行；建 `idx_title` 后 `type=ref`、1 行、`key_len=802`（=200×4+2）；`LIKE '%xx%'` 前置通配失效（`ALL`）；只查索引列且用前缀 LIKE 时 `Using index`（**覆盖索引**，不回表）
7. 收尾：清测试数据、`ALTER TABLE ... AUTO_INCREMENT = 1`、DDL 落成 `sql/01_documents.sql`
8. 验收：增删改查全跑通；重复插入复现 `ERROR 1062`；能说清什么字段该建索引（常查、区分度高、别给 status 这种低基数列建）

### D10（2026-12-05）✅ DAO 封装、参数化查询、pytest
1. `db.py`：`get_connection()` 统一入口，`autocommit=False`（显式 commit）+ `DictCursor`（查出来是 dict）；函数返回连接，不用全局变量
2. `dao/documents_dao.py`：`insert_document` / `find_by_id` / `find_by_hash`，全部 `%s` 参数化；1062 翻译成自定义 `DocumentExistsError`（类体只要 docstring，`args[0]` 存哈希）
3. 参数化实测：拼接 `' OR '1'='1` 查出全表，参数化返回空；`%` 通配要写进参数值，不能拼进 SQL
4. `services/documents_service.py`：算 SHA-256 → 先查重 → 插入，并发时靠唯一索引兜底，转 `DocumentDuplicateError(existing_id)`
5. `routers/documents.py`：`POST /documents`，成功 201，重复 409，`response_model=DocumentOut` 过滤掉 content/hash 等多余字段
6. pytest：`tests/test_documents.py`，`TestClient` 进程内调 app（不起 uvicorn）；`@pytest.fixture(autouse=True)` + `yield` 清测试数据；3 个用例全过（仅 1 条 starlette/httpx 弃用警告）
7. 踩坑：`get_connection` 少写 `()` → `'function' object has no attribute 'cursor'`；单元素元组漏逗号 `(x)`；`except` 必须写在 `finally` 前

### D11（2026-12-06）✅ 多轮对话与会话持久化
1. 关键认知：**模型无状态**，多轮靠我们把历史 messages 回放；不是模型“记得”
2. 表：`sessions`（id/title/created_at/updated_at）+ `messages`（id/session_id/role/content/created_at）；外键 `ON DELETE CASCADE` 删会话自动删消息；复合索引 `(session_id, id)` 保证按会话取且有序
3. `dao/chat_dao.py`：create_session / get_session / add_message / list_messages；单参数元组必须 `(x,)`，INSERT 取 `lastrowid`，`fetchall()` 必须在 `with` 块内
4. `services/ask_service.py` 重构：抽出通用的 `ask_chat(messages)`，`ask_deepseek(question)` 变成它的特例（薄封装），系统提示词提成 `SYSTEM_PROMPT` 常量共用
5. `services/chat_service.py`：查/建会话 → 取历史 → 拼 `[system, ...history, user]` → 调模型 → 存本轮两条；顺序必须“先取历史再存”，否则问题重复出现
6. `models/chat.py` + `routers/chat.py`：`POST /chat`，`session_id` 可空；不存在返回 404
7. 验收：同一 session 两轮，第二轮答出“你刚才说你叫小林”；不存在的 id 404；消息 4 条按序落库；级联删除生效

### D12（2026-12-07）✅ Token 估算与历史截断
1. Token 认知：模型按 token 计量（中文约 0.6–1 token/字，英文约 4 字符/token，每条消息另有约 4 控制开销）；精确切分要模型自家 tokenizer，DeepSeek 未公开，工程上**粗估 + 留余量**
2. `services/token_utils.py`：`estimate_tokens`（按字符数，偏保守）、`estimate_messages`（每条 +4）、`trim_messages`（保留 system，从最老丢，`and kept` 保证至少留一条）
3. `chat_service.py`：先查问题长度 → 查/建会话 → 取历史 → 拼 → `trim_messages` → 调模型 → 存本轮；`QuestionTooLongError` 带字数
4. `routers/chat.py`：`QuestionTooLongError` → **413 Payload Too Large**
5. 设计冲突修正：`ChatIn.question` 去掉 `max_length`（原 500），长度统一由 service 的 `MAX_QUESTION_TOKENS=2000` 管——否则 422 会先拦住，413 永远打不到；`min_length=1` 保留
6. 验收：多轮记忆正常；3000 字 → 413；空问题 → 422 `string_too_short`；`trim_messages` 62 条→24 条（limit 200）、limit 20 时只剩 system + 问题

### D13（2026-12-07）✅ 统一错误响应、请求日志、接口测试
1. 统一错误体：`{"ok": false, "code": ..., "msg": ..., "errors": [...]}`，`ok` 恒 `false`、`errors` 恒数组（无明细给 `[]`）；`core/errors.py` 的 `error_response()` 是唯一出口，路由不再手搓 `JSONResponse`
2. `code` 与 `msg` 分工：`code` 给程序分支（按 HTTP 语义分组：`VALIDATION_ERROR` / `NOT_FOUND` / `CONFLICT` / `PAYLOAD_TOO_LARGE` / `INTERNAL_ERROR`），`msg` 给人读、可随时改文案
3. 接管 `HTTPException`：`app.add_exception_handler(StarletteHTTPException, on_http_exception)` 顶掉默认的 `{"detail": ...}`；**必须注册在 Starlette 的父类上**——框架自己对未知路径抛的是父类，注册子类兜不住；`detail` 原样当 `msg`
4. 兜底 500：注册 `Exception` 处理器，`msg` 写死“服务器内部错误”，`str(exc)` 只进日志；异常信息常带路径/SQL/连接串，回给客户端等于递情报
5. 请求日志中间件（`core/logging.py`）：`log_requests(request, call_next)` 记 `方法 路径 -> 状态码 | 耗时`；`perf_counter` 计时，日志写在 `finally` 里（成功失败都记）；`status_code` 初值给 500，因为 `call_next` 抛异常时走不到赋值那行
6. `finally` 里**绝对不能 `return`**：会把异常吞掉，客户端拿到 200、错误凭空消失
7. `logging` 与 `print` 的区别：有级别（INFO/WARNING/ERROR）、有来源（logger 名）、有时间；`logging.basicConfig()` 全局配一次
8. 测试：`tests/test_chat.py` 四个用例（404 / 422 / 413 / 500）；前三个都在调模型之前返回，**不联网、不花钱、不写库**；500 用 `monkeypatch.setattr("routers.chat.chat", boom)` 换掉模块里的名字，再 `TestClient(app, raise_server_exceptions=False)` 才拿得到 500
9. 踩坑：uvicorn 默认**不热重载**，改完代码不重启，`/docs` 还是旧响应；`/docs` 本身是打开时的快照，要刷新
10. 验收：`/nope`（未知路径）与 session 不存在都 404、重复上传 409、超长 413、`/debug/boom` 500，四类返回体结构完全一致；终端日志带状态码和 ms 耗时；`pytest -q` **7 绿**


### D14（2026-12-08）✅ async 改造与并发验证
1. 认知：FastAPI 对 `def` 路由丢**线程池**（默认 40 线程），对 `async def` 直接跑在**事件循环**里；“同步代码会堵死服务”只在 `async def` 里成立。真正要改的理由是线程池有上限，异步能用一个线程挂几千个 IO 等待
2. `ask_service` 全异步：`httpx.AsyncClient` + `async with` + `await client.post(...)`；顺手删掉 `ask_deepseek` 里复制粘贴的那整段请求，改成调 `ask_chat` 的两行薄封装
3. 同步库怎么办：`pymysql` / DAO 都是同步的，不能直接放进 `async def`；用 `await run_in_threadpool(func, 参数...)` 把这小段丢回线程池（第二个位置参数开始才是 `func` 的参数）
4. 忘了 `await` → 返回的是**协程对象**，`response_model` 序列化失败 → 500，报错里带 “coroutine”
5. 并发验证：`asyncio.gather` 同时打 3 次 `/ask`，总耗时 5.7s ≈ 单个请求耗时（串行才会是 3 倍）
6. 踩坑（重要）：Windows 上 `httpx` 通过 `urllib.request.getproxies()` **读注册表里的系统代理**，且**不跳过 localhost** → 本地请求被 Clash 接走、返回 502，服务日志一条都没有；访问本机要 `httpx.AsyncClient(trust_env=False)`。`curl.exe` 只认环境变量代理，所以当时 curl 是通的
7. 验收：`pytest -q` 7 绿；`/ask` 与 `/chat` 两轮真实调用正常；`day14_concurrency.py` 三并发全 200


### D15（2026-12-08）✅ 文本切片与 chunks 落库
1. `chunks` 表：`id / doc_id / idx / content / created_at`；`UNIQUE(doc_id, idx)` 一次管三件事——序号唯一、按文档有序取、当 `doc_id` 的最左前缀索引；`ON DELETE CASCADE` 删文档清片段；外键类型必须和 `documents.id` 完全一致
2. 取舍：`embedding` 列**故意现在不加**——维度要等 D16 选完模型才知道，先加就是猜
3. 切片：按句末标点切（`(?<=[。！？!?；;\n])` 零宽断言，标点留在前一段）→ 贪心装桶到 `chunk_size - overlap` → 再给每片加前一片末尾 `overlap` 字作前缀，保证最终每片 ≤ 400
4. 两阶段实现：先打包再加重叠，重叠逻辑集中一处；`_pack` 遇到超长无标点句先硬切
5. 事务：`replace_chunks` 把「删旧 + 插新」放在**同一连接、同一次 commit**；拆成两个函数就成了两个事务，中途失败会留半套片段
6. 接口 `POST /documents/{id}/chunks`：`async def` + `await run_in_threadpool(chunk_document, doc_id)`，因为 service 里全是同步 pymysql
7. 验证脚本 `day15_verify_chunk.py`：上传 → 切 → 再切 → 查库 → 删文档，5 行 PASS；实测 5 片、343–389 字、重叠正好 50、幂等、级联清空全过
8. 测试分层：`test_chunk.py` 6 个**函数级**用例（纯函数，不碰库）+ `test_chunks_api.py` 3 个**接口级**用例（要库）；全库 **16 绿**
9. 踩坑：全部集中在 PowerShell 5.1 环境（见易错 68–71）

### D16（2026-12-09）✅ 文本向量化
1. 选型：本地 `BAAI/bge-small-zh-v1.5`（512 维）+ `sentence-transformers`；Windows 上 PyPI 的 `torch` 默认 CPU 版，约 200MB，比预想省
2. 加载策略：**懒加载 + 双重检查锁**——第一次请求才 import 并构造模型，之后复用；不能在 app 启动时加载（拖慢启动、白占内存）
3. `normalize_embeddings=True`：向量范数 = 1，之后余弦相似度等价于点积，省一次除法
4. 存储：`embedding BLOB`，`np.float32(vec).tobytes()` = 2048 字节/片；存 JSON 要 8–10 倍空间
5. `embed_document`：先查文档存在（不存在 404）→ 再查片段（没切片返回 `count: 0`）→ 批量 encode → 写回
6. 验收：A「猫在沙发上睡觉」vs B「小猫躺在沙发上打盹」= **0.8664**；A vs C「今天股市大跌」= 0.2597；B vs C = 0.2235 —— 排序正确，且**不能看绝对值**（中文无关句也常 0.2–0.5）
7. 端到端：3 片各 2048 字节、范数 1.0、重算一次**字节级一致**
8. 测试：`test_embeddings_api.py` 3 个（512 维 + 2048 字节 / 404 / 未切片 count 0）；全库 **19 绿**，耗时从 2s 升到 **22s**（本地模型加载的代价）
9. 坑：HF 直连不稳要设 `HF_ENDPOINT=https://hf-mirror.com`；`requirements.txt` 从 D10 起就漏了 `PyMySQL`，今天用 `pip freeze` 重新生成（63 行）才补齐

### D17（2026-12-10）✅ 余弦 TopK 检索
1. 思路：问题 → 向量 → 与全表片段点积 → 降序取前 K；两边都归一化过，点积即余弦
2. `np.vstack` + `np.frombuffer` 把 N 个 blob 堆成 `(N, 512)` 矩阵，一次矩阵乘法算完所有分数（比 for 循环快一个数量级）
3. `np.argsort(-scores)[:top_k]`：升序取负就是降序
4. 接口 `POST /search`：`top_k` 用 `ge=1, le=20` 卡两端防扫爆；`run_in_threadpool` 包住同步的 DB 读取与 encode
5. **评测（今天的重点）**：3 篇编造文档（报销 / 年假 / 代码评审）+ 5 个只能命中一篇的问题 → **5/5 第一名命中**，分数 0.59–0.79
6. 规模问题：现在全表扫 + 内存暴力算，几百片 <1ms；十万片要换 ANN（FAISS / pgvector）——面试必答
7. 测试：`test_search_api.py` 4 个（命中且字段齐全 / `top_k=1` / 422 / 空库 skip）；全库 **23 绿**
8. 坑：`/search` 是全局检索，测试不能假设库是空的 → 空库用例加 `pytest.skip`

### D18（2026-12-10）✅ RAG 问答（检索增强 + 引用来源）
1. 流程：`/rag/ask` → `search(top_k)` → 拼「资料 [1][2][3] + 问题」→ 调 DeepSeek → 返回 `answer` + `sources`
2. Prompt 三层规则写死：**只用资料** / 没有就说“资料中没有提到” / 每句标引用编号；`temperature` 保持 0.3
3. **检索为空时不调模型**：直接回“知识库中还没有相关资料”——既省 token，也堵住“凭参数瞎答”
4. 答案与来源分离：`sources` 带 `doc_id / idx / score / content`，前端能点回原文
5. 验证：问住宿费 → “一线城市住宿每晚不超过600元 [1]。”；问“公司创始人是谁” → “资料中没有提到。” 两问全过
6. 测试不调真模型：`monkeypatch.setattr(rag_service, "ask_chat", fake)`，只测 prompt 拼装、空资料短路、来源透传；全库 **26 绿**
7. **KnowFlow v1.0 验收清单全部打通**：导入 / 切片 / 向量化 / TopK / 结合检索作答 / 返回片段 / 多轮 / 落库

### 欠账补课
- **`yield` 生成器**（11-30 补）：调用不执行、`next()` 逐段、`StopIteration`、只能消费一次；`countdown`/`stream_text`/`chunks` 三个练习跑通；`sum(生成器表达式)` 同源
- **装饰器**（12-07 补）：`@deco` ≡ `f = deco(f)`；壳（`wrapper`）定义时不执行、调用时才跑；闭包持有原函数；`*args/**kwargs` 通吃签名；`functools.wraps` 保留 `__name__`/`__doc__`；练习 `day07_decorator.py` 计时装饰器跑通
- **`async/await`**（12-07 补）：`async def` 调用返回协程对象、不执行；`await` 把控制权交还事件循环；`asyncio.gather` 并发等待（两个 1 秒任务总耗时 1 秒）；同步阻塞调用在 async 里会卡死事件循环——项目改造留到 D13/D14
- **模块与包**（12-01 补）：`__init__.py`、绝对导入 vs 相对导入、`python -m pkg.模块`、`if __name__ == "__main__"`、直接跑包内模块报 `ImportError: attempted relative import with no known parent package`

### 已掌握（新增）
`Field` 约束 / `response_model` 过滤 / 嵌套模型 / 自定义 422 / `HTTPException` / `status_code` / httpx 发请求 / `.env` + `load_dotenv` + `os.getenv` / Bearer 认证 / 大模型 messages 结构 / `yield` 生成器 / 包与模块 / `APIRouter` + `include_router` / 分层拆分（core/models/services/routers）/ docstring（模块、函数的第一行三引号字符串，`__doc__` 可读）/ MySQL 建表与类型 / 自增主键与唯一索引 / `EXPLAIN` 执行计划 / 覆盖索引 / `LIKE` 通配与 `WITH RECURSIVE` / 参数化查询与防注入 / DAO 分层 / 1062 转业务异常 / pytest + fixture / `TestClient` / 409 语义 / 多轮对话与历史回放 / 外键 `ON DELETE CASCADE` / 复合索引 `(session_id, id)` / 「通用函数 + 特例薄封装」重构 / 装饰器（闭包、`*args/**kwargs`、`functools.wraps`）/ `async/await` 与 `asyncio.gather` / Token 粗估与历史截断 / 413 语义 / 统一错误响应（`ok/code/msg/errors`）/ 全局异常处理器（注册在 Starlette 父类才兜得住框架 404）/ 兜底 500 且细节不回给客户端 / 请求日志中间件 / `logging` 级别与 `basicConfig` / `monkeypatch` / `raise_server_exceptions=False` / `async def` 路由与线程池的区别 / `httpx.AsyncClient` + `async with` / `run_in_threadpool` 包同步库 / `asyncio.gather` 并发压测 / `trust_env` 与系统代理 / 文本切片（按句打包 + 重叠）/ 事务边界跟着连接走 / `UNIQUE(doc_id, idx)` 的三重作用 / 外键级联 / `run_in_threadpool` 包同步 DAO / 函数级测试 vs 接口级测试 / bge 向量化（512 维 + 归一化）/ 懒加载 + 双重检查锁 / 余弦 = 点积 / float32 BLOB 存储 / 本地模型 vs 云端接口的取舍 / 余弦 TopK 检索 / `argsort(-scores)` 降序 / 矩阵乘法批量算分 / 检索评测（造语料 + 命中率）/ RAG 拼装（检索 → Prompt → 回答）/ 防幻觉 system 规则 / 引用编号 / 依赖注入式测试（monkeypatch 掉模型调用）

### v2 升级记录（2026-12-14，分支 `v2`）

1. **v2.1 JWT**：`sql/04_users.sql`；`core/security.py`（pbkdf2-sha256 20 万次 + HS256）；`core/deps.py`（HTTPBearer → `get_current_user`）；`/auth/register`、`/auth/login`、`/auth/me`
2. **v2.2 接口认证**：`/ask`、`/documents/*`、`/search`、`/rag/ask`、`/chat` 全部要 token；教学示例接口保持公开；测试用 `conftest.py` 的 `client`（带 token）/`raw_client`
3. **目录整理**：练习脚本 → `learning/`、笔记 → `notes/`（`git mv` 保留历史），根目录只剩 4 文件 + 5 目录
4. **v2.3 Docker**：`Dockerfile`（python:3.13-slim、先装 CPU 版 torch、requirements 单独一层）、`docker-compose.yml`（app + mysql:8.0，`sql/` 挂 initdb 自动建表，db healthy 后才起 app）、`.dockerignore`、`.env.example`；镜像 3.2GB；宿主机端口 8000/3307
5. **容器化暴露的坑**：`chunks.embedding` 是 D16 手动 `ALTER TABLE` 加的、没写进 `03_chunks.sql`，全新库直接 `Unknown column 'embedding'` → 已补进建表脚本；教训：**建表脚本必须是唯一事实来源**
6. **v2.4 Redis**：`core/cache.py`（同步 redis，fail-open 降级）、`core/limiter.py`（`INCR` 固定窗口，`/rag/ask` 每用户 10 次/分钟 → 429 `TOO_MANY_REQUESTS`）、RAG 答案缓存 TTL 300s（`cached` 字段）；compose 加 `redis:7-alpine`；全库 **38 绿**
7. **实测**：容器内注册→登录→上传→切片→向量化→RAG 问答全链路通过；同一问题第 2 次起 `cached: true`；同窗口第 11 次起 429
8. **v2.5 混合检索**：`sql/03_chunks.sql` 加 `FULLTEXT KEY ft_content (content) WITH PARSER ngram`（本地 3306 与容器 3307 各手动 `ALTER TABLE` 一次，initdb 不会重跑）；`dao/chunks_dao.py` 加 `keyword_search`（`MATCH(content) AGAINST(%s IN NATURAL LANGUAGE MODE)`）；`services/search_service.py` 拆成 `vector_search` / `keyword_hits` / `rrf_fuse` / `search`，两路各取 20 候选，RRF `k=60`，按 `(doc_id, idx)` 去重，`score=Σ1/(60+rank)`；`/search` 与 `/rag/ask` 自动走混合结果，`score` 从余弦变为 RRF 分数。`v25_verify_hybrid.py`：5 问 Top1 **5/5**；互补样例“QX-7742 的报销流程是什么？”向量路目标第 3 → 关键词路第 1 → RRF 后第 1。pytest **43 绿**；容器已重建并实测 `/search` 200。
9. **旧验收脚本补鉴权**：新增 `verify_common.py`（`verified_client` 上下文管理器：注册临时用户 → 登录 → 给 httpx.Client 加 Authorization → 退出删用户）；`day15_verify_chunk.py`、`day16_verify_embedding.py`、`day17_verify_search.py`、`day18_verify_rag.py` 已改用它，8022 实测全过（day15 5 PASS、day16 6 PASS、day17 5/5、day18 4 PASS）；`day16_probe_embedding.py` / `day16_similarity.py` 不经过接口未动。
10. **v2.6 Reranker**：新增 `services/rerank_service.py`（CrossEncoder `BAAI/bge-reranker-base` 懒加载 + `rerank`；num_labels=1 时 predict 自带 sigmoid，分数 0~1）；`search_service.search` 改为 RRF 选 20 条 → rerank → top_k；接口结构不变，`score` 从 RRF 分数变为 reranker 分数；测试新增 `test_rerank_service.py` 3 个用例、`test_search_api.py` 用 monkeypatch 避免加载 1GB 模型，全库 **46 绿**；`v26_verify_rerank.py` 真模型验收：5 问 Top1 **5/5**、score 0~1 降序、模型缓存后加载 5.34s、单次检索均值 0.591s；`v25_verify_hybrid.py` 加严为 9 项 PASS（RRF 与 reranker 各查一次）。容器已重建并把 1.1GB 模型缓存放进 `hf_cache` 卷，容器内 `/search` 返回 200、top1 score **0.946**（reranker 生效）。
11. **v2.7 Celery + PDF**：新增 `celery_app.py`（Redis 作 broker/result backend，`task_track_started`）、`tasks.py`（`process_document` 切片→向量化，状态 `processing → ready / failed`；`enqueue_process` 返回 task_id）、`services/pdf_service.py`（pypdf 提取文本，校验 `%PDF`/加密/空文本层）；`routers/documents.py` 新增 `POST /documents/pdf`（202，解析→建库→入队）、`POST /documents/{id}/process`（202）、`GET /tasks/{task_id}`（状态/结果，失败不泄露异常）；`documents.status` 增加 `processing/ready/failed`；compose 增加 `worker` 服务；依赖加 celery 5.7 / pypdf 7.3 / python-multipart 0.0.34。测试 **59 绿**；容器重建后实测 PDF 上传→worker→SUCCESS，文档 `status=ready`、1 个 chunk、embedding 2048B，`/search` 命中 score **1.0**。
12. **Web 演示页（/ui）**：`static/index.html`、`style.css`、`app.js`（另一 AI 生成，原生 HTML/CSS/JS，无构建）由 `app.py` 用 `StaticFiles(..., html=True)` 挂到 `/ui`；功能：注册/登录、文本/PDF 上传、任务轮询、检索、RAG。新增 `tests/test_ui.py` 2 个用例，全库 **61 绿**。无头 Edge 走通“注册 → 文本上传 → 任务完成 → 检索 2 条命中”，浏览器异常 0；修复 `setButtonBusy` 把空闲文案当 busyText 导致按钮文字变空的 bug。`/ui` 会 307 到 `/ui/`，页面资源用相对路径、API 用绝对路径。
13. **模型加载优化**：`embedding_service.get_model` / `rerank_service.get_model` 先用 `snapshot_download(..., local_files_only=True)` 判断本地缓存，有缓存就直接从本地快照加载，没有缓存才回退到模型 ID 联网下载；解决容器网络差时 HuggingFace 元数据检查长时间重试、首次搜索卡住的问题。离线验证：embed 8.88s、rerank 5.43s 均可加载。

### 求职现状（2026-12-14）
- 目标岗位：字节跳动国际支付后端日常实习（截止 2027-01-08）；也不限于此，仍投 Python 后端
- 简历已更新到 v2.0 + Web 演示页（2026-12-14）：`E:\求职\简历_林凯涌.docx / .pdf`、`简历_v1.md`；PDF 一页
- 项目材料：`E:\求职\项目说明.md` 已替换为 v2.0 项目总结；`openapi.json`、`代码快照.md` 仍偏 v1.0，待更新
- 12-11 起在 BOSS 投递（期望：Python 后端，广州/深圳）；回音少，2 家回复“简历不符岗位”（疑岗位语言不匹配，JD 多为 Java）
- 简历中没有写 MCP / Agent（项目里还没有），项目说明里也没写

## 四、v2.0 + Web 演示页完成

- **v2.7 / Web 演示页已完成**：见上方 v2 升级记录第 11、12 条；v2.1–v2.7 全部完成，演示页可打开 `/ui/`
- **剩余可选**：重导 `openapi.json` / 代码快照、`docs` 里 409/413/500 的 `responses=` 文档、旧验收脚本维护
- **接下来**：求职投递 / 面试准备

### 欠账清单（到点我来提，不靠你记）

| 欠账 | 现状 | 最晚补课时间 | 为什么必须补 |
|---|---|---|---|
| ~~`yield` 生成器~~ | 已补（11-30） | ✅ | 流式输出要用 |
| ~~模块与包~~ | 已补（12-01） | ✅ | D8 分层要用 |
| ~~装饰器原理~~ | 已补（12-07）：`day07_decorator.py` 计时装饰器跑通 | ✅ | D13 加日志/计时装饰器、面试常问 |
| ~~`async/await`~~ | 已补概念（12-07）；代码改造排 D14 | ✅ | 面试问「为什么 FastAPI 用 async」 |
| ~~测试（pytest）~~ | 已补（12-05 / 12-07）：`test_documents.py` 3 个 + `test_chat.py` 4 个，共 7 个用例 | ✅ | 后面数据库/检索靠手点会漏；面试必问「怎么测试的」 |

### 其他遗留（不影响进度）
1. `textstat.py` 的 `main` 有两份重复逻辑，可合并（一直没做）
2. ~~`app.py` 里 `"internal_code": "SECRET-42"`~~ 已删（12-03）
3. ~~8000/8001 的旧 uvicorn 进程~~ 已清理（12-07 确认无监听）；以后只起自己验证用的临时端口，测完关掉
4. `fastapi_demo/day06_llm.py` 是最小客户端脚本，可考虑移进 `scripts/`
5. git 现在走本地代理 `http://127.0.0.1:7897`（全局 `.gitconfig`）；直连 GitHub 会 `Connection was reset`

## 五、笔记文件

| 文件 | 内容 | 状态 |
|---|---|---|
| `E:\python学习\notes\01_基础语法.md` | 变量/类型、字符串、列表、字典、条件、循环 | 已学完，待复习 |
| `E:\python学习\notes\02_函数与文件.md` | 函数、文件读写、异常、模块 | 已学完 |
| `E:\python学习\notes\03_命令行与数据格式.md` | `sys.argv`、lambda/sorted、JSON、异常进阶、pathlib 与编码 | 全册学完 |
| `E:\python学习\README.md` | 项目说明（GitHub 首页展示） | 已补 Web 演示页、v2 全部功能与 61 个测试说明 |
| `E:\python学习\learning\textstat.py` | D2 验收作品 + `--json` | 可用 |
| `E:\python学习\learning\day02_practice.py` / `day03_practice.py` | 练习 | 已跑通 |
| `E:\python学习\learning\day03_paths.py` / `day03_encoding.py` | 路径 / 编码实验 | 已跑通 |
| `E:\python学习\learning\day06_yield.py` | `yield` 三个练习 | 已跑通 |
| `E:\python学习\learning\day06_httpx.py` | httpx 请求本地服务三例 | 已跑通 |
| `E:\python学习\learning\day07_decorator.py` | 计时装饰器练习（wraps + args/kwargs + perf_counter） | 已跑通 |
| `E:\python学习\learning\day14_concurrency.py` | 3 并发打 `/ask` 的验证脚本（`trust_env=False` 绕开系统代理） | 已跑通（200×3，5.7s） |
| `E:\python学习\learning\pkg_demo\` + `pkg_demo_main.py` | 包与模块练习 | 已跑通，已提交 |
| `E:\python学习\fastapi_demo\app.py` | 创建 app、注册 3 个异常处理器 + 日志中间件、include_router×8、`/ui` 挂静态页 | D8 拆完，D13 加中间件与处理器，后加 `/ui` |
| `E:\python学习\fastapi_demo\static\` | `index.html` / `style.css` / `app.js`（原生 HTML/CSS/JS，无构建）：登录、文本/PDF 上传、任务轮询、检索、RAG | 新增（另一 AI 生成，已联调） |
| `E:\python学习\fastapi_demo\celery_app.py` / `tasks.py` | Celery 应用（Redis broker/backend）+ `process_document` 任务（切片/向量化/状态）+ `enqueue_process` | v2.7 新建 |
| `E:\python学习\fastapi_demo\services\pdf_service.py` | PDF 文本提取：校验 `%PDF`、加密、空文本层 | v2.7 新建 |
| `E:\python学习\fastapi_demo\core\` | `config.py`（load_dotenv + DEEPSEEK_KEY + DB_* 五项）、`errors.py`（error_response 统一出口）、`exceptions.py`（loc_to_str + 422/HTTPException/500 三个 handler）、`logging.py`（basicConfig + 请求日志中间件） | D8 建，D9 加 DB 配置，D13 加 errors/logging |
| `E:\python学习\fastapi_demo\db.py` | `get_connection()`：autocommit=False + DictCursor | D10 新建 |
| `E:\python学习\fastapi_demo\db_test.py` | 连库探针：打印 VERSION/DATABASE/USER | D9 新建，可删 |
| `E:\python学习\sql\01_documents.sql` | `documents` 建表 DDL（含唯一索引 + idx_title） | D9 新建 |
| `E:\python学习\sql\02_sessions_messages.sql` | `sessions` / `messages` 建表 DDL（外键 + 级联 + 复合索引） | D11 新建 |
| `E:\python学习\sql\03_chunks.sql` | `chunks` 建表 DDL（唯一键 `(doc_id, idx)` + 外键级联 + FULLTEXT `ft_content` ngram） | D15 新建，v2.5 加全文索引 |
| `E:\python学习\fastapi_demo\models\` | `order.py`、`ask.py`、`document.py`、`chat.py`（ChatIn / ChatOut） | D8/D10/D11 |
| `E:\python学习\fastapi_demo\services\` | `ask_service`（`ask_chat` 通用 + `ask_deepseek` 特例）、`documents_service`、`chunk_service`（`split_text` 切片 + `chunk_document` 落库）、`embedding_service`（bge 懒加载，优先本地快照 + `embed_texts` / `embed_document`）、`pdf_service`（PDF 文本提取）、`search_service`（向量 + 关键词 + RRF → reranker）、`rerank_service`（bge-reranker-base 懒加载，优先本地快照 + `rerank`）、`chat_service`、`token_utils`（估算 + 截断） | D8 起，D15 chunk，D16 embedding，D17 search，v2.5 混合检索，v2.6 reranker，v2.7 PDF，后加本地缓存加载 |
| `E:\python学习\fastapi_demo\dao\` | `documents_dao.py`；`chunks_dao.py`（`replace_chunks` 同事务删+插 / `list_by_doc` / `keyword_search`）；`chat_dao.py`（会话 + 消息四个函数） | D10 起，D15 加 chunks_dao，v2.5 加 keyword_search |
| `E:\python学习\fastapi_demo\routers\` | `demo` / `order` / `ask` / `documents`（含 PDF/任务状态）/ `chat` / `search` / `rag` / `auth` 共八个 `APIRouter` | D8/D10/D11，v2.7 扩 documents |
| `E:\python学习\fastapi_demo\tests\` | `test_documents.py` 4 + `test_chat.py` 5 + `test_chunk.py` 6（函数级）+ `test_chunks_api.py` 3 + `test_embeddings_api.py` 3 + `test_search_api.py` 6 + `test_search_service.py` 4（函数级）+ `test_rerank_service.py` 3（函数级）+ `test_rag.py` 3 + `test_auth.py` 5 + `test_cache_limiter.py` 4 + `test_pdf_api.py` 6 + `test_async_tasks.py` 5 + `test_tasks.py` 2 + `test_ui.py` 2，共 **61 个用例** | D10 起；D18 时 26，v2.1–v2.7 补到 59，加 UI 到 61 |
| `E:\python学习\fastapi_demo\day15_verify_chunk.py` | 切片端到端验证脚本：上传→切→再切→查库→删，打印 PASS/FAIL | 已跑通（5 行 PASS） |
| `E:\python学习\fastapi_demo\day16_probe_embedding.py` / `day16_similarity.py` / `day16_verify_embedding.py` | 模型探针 / 三句话相似度 / 向量化端到端验证 | 已跑通（512 维、0.8664 > 0.2597、6 行 PASS） |
| `E:\python学习\fastapi_demo\day17_verify_search.py` | 检索评测脚本：3 篇文档 + 5 个问题，看命中率 | 已跑通（5/5 第一名命中） |
| `E:\python学习\fastapi_demo\day18_verify_rag.py` | RAG 验收脚本：答对带引用、无资料不瞎编 | 已跑通（4 行 PASS） |
| `E:\python学习\fastapi_demo\v25_verify_hybrid.py` | v2.5 验收：5 问 Top1 5/5 + 两路互补样例 | 已跑通（9 行 PASS，含 reranker 复验） |
| `E:\python学习\fastapi_demo\v26_verify_rerank.py` | v2.6 验收：混合检索 + reranker 真模型，5 问 Top1 + score 校验 + 耗时 | 已跑通（10 行 PASS） |
| `E:\python学习\fastapi_demo\verify_common.py` | 验收脚本共用：临时用户注册/登录 + Authorization + 退出自动删用户 | 新增，day15–day18 已接入 |
| `E:\python学习\fastapi_demo\day06_llm.py` | 调用 DeepSeek 的最小客户端 | 已跑通 |
| `E:\python学习\fastapi_demo\requirements.txt` | 依赖快照（pip freeze） | 已含 celery / pypdf / python-multipart |

## 六、容易错的（复习重点）

1. `int(input())` 忘了转类型 → 字符串参与运算报 TypeError
2. 变量名用了 `sum` / `list` → 覆盖内置函数
3. `{}` 是空字典，空集合要 `set()`
4. 字符串方法忘接返回值 → `name.strip()` 单独一行等于白写
5. 在 REPL 里找文件里定义的变量 → NameError
6. `__file__` 是自动注入的，REPL / `python -c` / `exec` 里没有
7. 默认参数 `bucket=[]` → 所有调用共享同一个列表（但 pydantic 模型里 `= []` 安全，会复制）
8. `text.split()` 没接住 → 遍历成字符
9. `d.get("i")` 用了字符串字面量 → 应该用变量
10. `try` 要包住出错的那句话
11. `int("abc")` 是 ValueError 不是 TypeError
12. 改了代码没保存 → 运行的还是旧文件
13. 生成器出了 `with` 再取 → `ValueError: I/O operation on closed file`
14. `encoding="utf-8"` 写成 `utf=8` → 3.13 容错，旧版本 `LookupError`
15. **f-string 漏写 `f`** → `{path}` 原样打印
16. **`print(dict)` 打印的是 repr，不是 JSON** → 给程序读必须 `json.dumps`
17. **`Path` 对象直接塞进 dict 再 `json.dumps`** → `TypeError`
18. **列表推导式漏写 `if`** → `'bool' object is not iterable`
19. **`sys.exit(1)` 后面的代码永不执行**，而且不报错
20. **Windows 上 `open()` 一个目录报 `PermissionError`**；空文件返回 `''` 不抛异常
21. `read_text` / `write_text` 不写 `encoding` → 用系统默认（GBK）
22. `open` 后 `write` 失败会留空文件；`Path.write_text` 不会
23. **`Field(gt=0)` 不是「默认 0 且 >0」，是「必填且 >0」**
24. **默认值不参与校验**：`Field(default=0, ge=1)` 不传就悄悄给 0（要 `validate_default=True`）
25. **`sum()` 不能加单个数字** → `TypeError: 'float' object is not iterable`；`sum(生成器)` 里 `for` 写在括号内
26. **循环里 `total = ...` 会覆盖上一轮** → 用 `total = total + ...`，且初始化放循环外
27. **`response_model` 缺无默认值的字段 → 500**（不是 422）；`loc` 首项是 `response`
28. **`Bearer` 后面少一个空格** → `f"Bearer{key}"` → 401
29. **把 key 写进代码/提交** → 必须 `.env` + `.gitignore`
30. **`str | None = Field(default=None)`** 时，`None` 会跳过长度等约束
31. **cmd 里单引号不是引号**（PowerShell 才是）→ curl 的 JSON 丢了引号变 `json_invalid`
32. **命令行传中文给 curl** → 参数按 GBK 编码，服务端按 UTF-8 解析失败；中文改用 `/docs` 或 httpx
33. **直接运行包内模块** → `ImportError: attempted relative import with no known parent package`，改用 `python -m pkg.module`
34. **`/docs` 是打开时的快照**：改完 `status_code` / 路由不刷新页面，会看到 *Undocumented*
35. **`httpx.post` 的 body 用 `json=` 不是 `params=`**（`params` 拼进 URL）
36. **`python -c ...` 用了系统解释器** → `ModuleNotFoundError: No module named 'fastapi'`；项目里一律 `.\.venv\Scripts\python.exe`
37. **数 `app.routes` 不等于路由数**：FastAPI 0.165 的 `include_router` 只塞 `_IncludedRouter` 占位，`len()` 会少算；数路由用 `app.openapi()["paths"]`
38. **装饰器不能跨文件挂**：`@app.exception_handler` 拆到别的文件里就没法用了，改成 `app.add_exception_handler(异常类, 处理函数)`
39. **`Field(...)` 一出现就必须显式写 `default=`**：`Field(description="...")` 会把字段变回必填
40. **`.env` 最后一行没换行** → 往里追加内容会粘在上一行屁股后面（用编辑器加最稳）
41. **`DB_USER` 多打一个字母** → `Access denied ... (using password: YES)`，看着像密码错，其实是用户名错
42. **PowerShell 快速编辑模式**：鼠标在窗口里点过一下，键盘输入被吞、一个字不回显；按 `Esc` 恢复
43. **失败的 INSERT 也消耗 `AUTO_INCREMENT`** → 1062 之后 id 直接跳号，id 有空洞，别当“第几条”用
44. **`LIKE '%xx%'` 前置 `%` 用不上 B+ 树索引**（`EXPLAIN` 里 `type=ALL`）；前缀已知（`'xx%'`）才能走 `range`
45. **`VARCHAR(200)` 是 200 个字符不是字节**；`DATETIME` 只精确到秒，同一秒内的 UPDATE 看不出 `updated_at` 变化
46. **`SELECT *` 用不上覆盖索引**：要的列不在索引里就得回表，`Extra` 里不会出现 `Using index`
47. **`get_connection` 少写 `()`** → `'function' object has no attribute 'cursor'`
48. **单元素参数元组漏逗号**：`(x)` 是标量，`(x,)` 才是元组；两个占位符时直接 TypeError
49. **`except` 必须写在 `finally` 前面**；`finally` 里的 `close()` 无论成败都会执行
50. **pytest 用例共用真数据库** → 必须 fixture 清理，否则第二次跑就撞唯一索引
51. **`TestClient` 在进程内直接调 app**，不用起 uvicorn、不占端口，比分端口快得多
52. **409 是“冲突”不是“请求错”**：重复上传、状态冲突用它；字段校验不过才是 422
53. **模型没有记忆**：多轮对话是我们把历史 messages 再发一遍，不是模型记住了
54. **`fetchall()` 必须在 `with conn.cursor()` 块内**，游标一关就取不到结果
55. **先取历史、再存本轮**，否则问题会在历史里出现两遍
56. **assistant 的回复也要存**，不存下一轮模型看不到自己说过什么，回答会自相矛盾
57. **Token 是估算的**：按字符数会高估英文、贴近中文；精确切分要用模型自家 tokenizer，估不准时宁可高估
58. **两个长度上限会打架**：schema 的 `max_length` 会先拦成 422，service 的 `MAX_QUESTION_TOKENS` 永远到不了；长度只放一处
59. **422 是格式错，413 是内容太大**：空字符串 → 422；3000 字 → 413
60. **`trim_messages` 的 `and kept`**：保证至少留一条，宁可超软预算也不能让模型收不到问题
61. **uvicorn 默认不热重载**：改完代码不重启，`/docs` 里还是旧响应；开发期启动要加 `--reload`
62. **兜底 500 注册在 `Exception` 上；框架自己的 404 要注册在 Starlette 的 `HTTPException` 父类上**——注册 FastAPI 那个子类兜不住未知路径
63. **`finally` 里 `return` 会把异常吞掉** → 客户端拿到 200，错误凭空消失
64. **`TestClient` 默认 `raise_server_exceptions=True`**，会把服务端异常重新抛给测试代码 → 测 500 必须 `TestClient(app, raise_server_exceptions=False)`
65. **500 的 `msg` 不能带 `str(exc)`** → 泄露路径/SQL/连接串；细节只进日志
66. **虚拟环境在 `fastapi_demo\.venv`，不在仓库根**：在根目录跑脚本要写 `.\fastapi_demo\.venv\Scripts\python.exe`，写 `.\.venv\...` 会 `CommandNotFoundException`（这条已经错过三次）
67. **Windows 上 httpx 会读注册表的系统代理，且不跳过 localhost**：本地请求被 Clash 转走后返回 502，服务端日志里一条都没有；访问本机用 `httpx.AsyncClient(trust_env=False)`，或设 `NO_PROXY=127.0.0.1,localhost`
68. **PowerShell 里 `<` 不是重定向**（那是 cmd 语法，PowerShell 把 `<` 预留了）→ 用 `cmd /c "程序 < 文件"`，或 `Get-Content 文件 | 程序`
69. **PowerShell 5.1 的 `Get-Content` 默认按 GBK 读**：读 UTF-8 的 `.sql`（含中文注释）会变 `???`，MySQL 报 1064 语法错；加 `-Encoding UTF8`，或让 mysql 自己 `source`（不走 PowerShell 管道）
70. **mysql 命令行客户端打不开中文路径的 `.sql`**：`Failed to open file ... error: 2`，文件明明在；复制到 ASCII 路径（`$env:TEMP`）再 `source` 才行
71. **mysql 客户端通常不在 PATH**：`C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe`，用全路径调用
72. **HuggingFace 直连不稳**：`import` 前先 `os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"`，模型自动从镜像下载并缓存
73. **本地模型把 pytest 从 2s 拖到 22s**：测试进程也要加载模型；真实项目会给这类用例打 `slow` 标记默认跳过
74. **`requirements.txt` 漏依赖是静默故障**：D10 起一直缺 `PyMySQL`，换机器装完才炸 `ModuleNotFoundError`；`pip freeze > requirements.txt` 能一次补齐（63 行）
75. **`/search` 是全局检索，测试不能假设库是空的**：数据在就跳过“空库返回空”的用例，用 `pytest.skip` 而不是让它因环境失败
76. **余弦相似度只看排序、不看绝对值**：中文无关句也常在 0.2–0.5，0.6 就已经算命中；用"第一名是不是对的那篇"当验收标准
77. **模型天生爱“帮忙补充”**：RAG 的 system prompt 必须写死“只用资料、没有就说没有”，否则它会拿训练知识编答案
78. **测试里不要调真模型**：`monkeypatch` 掉 `ask_chat`，测的是拼装与短路逻辑；真调既慢又贵还不稳定
79. **建表脚本是唯一事实来源**：手动 `ALTER TABLE` 加的列必须同步回 `.sql`，否则全新库/容器一跑就 `Unknown column`（`embedding` 列就是活例）
80. **Docker Desktop 是 per-user 安装**：`docker.exe` 在 `%LOCALAPPDATA%\Programs\DockerDesktop\resources\bin`，不在系统 PATH；旧终端要重开或手动补 PATH，凭据助手 `docker-credential-desktop` 也要在 PATH 里
81. **Docker Hub 直连会超时**：在 `%USERPROFILE%\.docker\daemon.json` 加 `registry-mirrors`，重启 Docker Desktop 生效
82. **initdb 只在空数据卷时执行**：改完 `sql/` 必须 `docker compose down -v` 重建，否则表结构不会更新
83. **`docker compose` 输出走 stderr**：PowerShell 管道里会被当成错误，`$LASTEXITCODE` 也可能非 0，看文字 “Built/Started” 判断成功
84. **固定窗口限流有边界问题**：紧挨分钟边界发两次 10 个请求能全过（实测遇到）；要严格限流得用滑动窗口/令牌桶
85. **限流器要 fail-open**：Redis 挂了应放行并记 warning，而不是让整个服务 500
86. **全文索引写进建表脚本还不够**：initdb 只在空数据卷执行，已有库必须手动 `ALTER TABLE chunks ADD FULLTEXT INDEX ...`；改完 `sql/03_chunks.sql` 后本地库和容器库都要补
87. **InnoDB 全文相关度分数不是余弦**：实测只有 `1.88e-9` ~ `5.66e-9` 这种量级，和向量分数不可比；所以 RRF 只吃排名，不吃原始分数
88. **中文全文检索要 `WITH PARSER ngram`**：默认 ngram_token_size=2，单字查询可能查不到；`MATCH(content) AGAINST(...)` 只返回命中的行
89. **关键词路能捞未向量化的片段**：向量路只查 `embedding IS NOT NULL` 的行；RRF 用 `(doc_id, idx)` 去重，两路都命中时分数相加（k=60）
90. **CrossEncoder 默认已经 sigmoid**：`num_labels=1` 时 `predict` 返回 0~1，别再套一层，否则分数全挤到 0.5~1
91. **reranker 只吃候选**：先 RRF 选 20 条再 rerank，不要对全表切片重排；CPU 推理 20 条约 0.6s/次
92. **`score` 语义又变了**：v2.6 后 `/search`、`/rag/ask` 的 `score` 是 reranker 分数，不是 RRF；前端/RAG 若要原始分需另加字段
93. **测试里不要加载 1GB 模型**：`test_search_api.py` 用 monkeypatch 把 `search_service.rerank` 换成 identity；真模型只在 `v26_verify_rerank.py` 验收时加载
94. **HuggingFace 下载要走代理**：本机 `huggingface_hub` 的 httpx2 不吃 Windows 注册表代理，1.1GB 模型会卡在 0 字节；设 `HTTP_PROXY/HTTPS_PROXY=http://127.0.0.1:7897`（再加 `HF_HUB_DISABLE_XET=1`）才下得动
95. **`UploadFile` / `Form` 依赖 `python-multipart`**：漏装时 FastAPI 启动就报错，不是等请求才 422
96. **PDF 上传是异步的**：返回 202 + `task_id`，不要按 201 处理；要轮询 `GET /tasks/{task_id}` 到 `SUCCESS / FAILURE`
97. **Celery worker 在 Windows 用 `--pool=solo`**：容器/Linux 用默认 prefork；compose 里 `--concurrency=1` 避免模型被加载多份
98. **`celery -A celery_app` 找的是模块里的 `app` 别名**：只定义 `celery_app` 变量会找不到，所以 `celery_app.py` 末尾有 `app = celery_app`
99. **任务失败不要把异常回给客户端**：`/tasks/{id}` 对 `FAILURE` 只给 `state`，`result` 设 None；细节看 worker 日志
100. **任务状态和文档状态是两套**：Celery 的 `state` 是 `PENDING/STARTED/SUCCESS/FAILURE`，`documents.status` 是 `uploaded/processing/ready/failed`；排查时两边都看
101. **静态页用 `StaticFiles` 挂 `/ui`**：`html=True` 时访问 `/ui` 会 307 到 `/ui/`；页面里 CSS/JS 用相对路径，API 用 `/auth/...` 绝对路径；目录用 `Path(__file__).parent / "static"`，容器里才找得到
102. **按钮 loading 文案要按状态传**：前端 `setButtonBusy(button, isBusy, text)` 第三个参数按当前状态传；之前写成 4 参（busyText, idleText），恢复时把空闲文案传成 undefined，按钮文字会被清空
103. **模型缓存优先本地加载**：`snapshot_download(..., local_files_only=True)` 判断本地快照；有缓存就直接从本地加载，避免网络差时 HfHub 元数据检查长时间重试（容器首次搜索卡住的根因）

## 七、学习偏好（继续照这个来）

- 要**为什么**，不要只要结论；不接受“一定要 X”这种绝对化表述
- **一步一步**：一次只做一件事，做完停下等确认
- 代码**自己敲**；卡住时给结构；但**规格必须给全**（字段名、类型、约束、默认值、路由签名、测试数据），给一半比不给更浪费时间
- **先教后练（硬要求）**：每个新东西一句话说明「是什么、从哪来」，再动手
- 报错先自己读 traceback 最后一行
- 讲新概念配**能跑的例子**，例子输出必须实际跑过
- 例子分三段标：**【代码】/【命令】/【输出】**
- **回答要简洁**：概念确认题只答「对/不对」+ 一句补充，别长篇
- **状态码 / 断言 / 异常都要讲来路**：凡让写 409、422、`assert`、自定义异常，先说清「它是什么、标准里怎么定义、这次为什么选它」，再给代码；只给结论不给理由 = 没教
- **讲法固定**：先类比（生活里对应什么）→ 再具体例子（输入/输出）→ 完整代码（含 import、上下文）→ 相关坑与边界。不写“显然/就是/直接”
- **每段代码前标「前提」**：假设了什么（数据类型、约定、我编的演示值），不让人猜；演示里编的名字（如 `work`）必须说明是假的
- **改实现要先问**：用户已经理解过的版本，不要擅自替换；要换先说明理由
- **不要先跑代码再贴**：先给代码，用户说跑才跑
- **版本控制相关操作要在终端里自己敲**，讲清每条的用途

## 八、下次开场就这么说

> 读 `E:\python学习\PROGRESS.md`，v2.0 + Web 演示页做完了，我继续准备求职材料。

**当前状态（2026-12-14 18:47）**：在分支 `v2`；v2.1–v2.7 + `/ui` 演示页完成；`python -m pytest -q` **61 绿**；容器在跑，app / worker / db / redis（端口 8000/3307/6379）；`/ui/` 可访问，无头 Edge 走通“注册 → 文本上传 → 任务完成 → 检索”，浏览器异常 0；embedding / rerank 已优先本地缓存加载；最新 commit 见 `git log -1`。

v2.0 + 演示页已完成；下一步：重导 `openapi.json` / 代码快照、更新简历、投递与面试。
