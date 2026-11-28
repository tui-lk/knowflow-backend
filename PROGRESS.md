# 学习进度交接（PROGRESS）

> 用途：换会话/隔天继续时，先读这个文件，就知道学到哪、下一步做什么。
> 最后更新：2026-11-28 16:00

## 一、目标与计划

- **目标**：争取 AI 应用开发实习面试机会（Python 后端 + 大模型应用 + RAG 项目）
- **计划文件**：`C:\Users\86136\Documents\deepseek-harness\default-workspace\AI应用开发实习_25天冲刺训练计划_v2.docx`
- **周期**：2026-11-25（D1）～ 2026-12-19（D25），共 25 天
- **进度**：D1–D4 已完成（D3 于 11-28 中午补完）；D4 按原计划内容已达标，只是实际只用了 5 小时左右
- **每日结构**：4 小时刚性（09:00-11:00 学、11:15-13:15 敲代码）+ 4 小时弹性（14:00-16:00 项目、16:15-17:45 独立编码、19:30-20:30 复盘）

## 二、环境（已就绪，别再折腾）

| 项目 | 状态 |
|---|---|
| VS Code | 1.147.0，装在 `C:\Users\86136\AppData\Local\Programs\Microsoft VS Code` |
| Python | 3.13.15，`D:\python\python3.13`（`python` / `py` / `pip` 都可用） |
| 扩展 | ms-python.python + Pylance + Python Debugger + Python Environments |
| 工作区 | `E:\python学习`（所有练习都放这儿） |
| Git | 2.55.0，**仓库已初始化**：`E:\python学习`，分支 `main`，身份 `lucky <1932776298@qq.com>`（local），首个 commit `cb02a72` |

历史问题（已解决，备查）：2026-11-24 VS Code 安装目录被失败的更新破坏（残留 `7e7950df89`、`6928394f91`），已删干净重装。

## 三、已完成

### D1–D2
- 环境 ✅；基础语法自测（8 条，答对 6 条）
- 第二册全部学完（函数、文件读写、异常、模块 import）
- `day02_practice.py` 5 道练习（6 个函数）全部跑通
- Git 仓库初始化：`.gitignore`（忽略 `__pycache__/`、`*.pyc`、`.env`、`.vscode/`、`fruits.txt`）+ 第一个 commit
- `textstat.py` 文本模式完成，5 种情况验证通过
- 第三册第 1–3 章（`sys.argv` / `lambda`+`sorted` / JSON）+ `contacts.py`（3 个测试通过）

### D3（2026-11-28 中午补完）✅
1. **练习 4 `parse_score`**（`day03_practice.py`）：`try` 只包 `int(raw)`，范围检查放在 `try` 外（否则会被自己的 `except` 接住）；`raise ValueError(...) from e`；5 个值全测过——`" 88 "` 会被 `int()` 接受（`int` 跳首尾空白）
2. **第 4 章 `raise` 动手**：看懂 traceback（最后一行给人、中间帧给机器）；理解「接住之后不 print 就等于吞掉」
3. **第 5 章 路径**：`pathlib` 属性（`name`/`stem`/`suffix`/`parent`/`parts`/`suffixes`）、`Path / "名字"` 拼接、`glob`、`__file__` → `resolve()` → `parent`；`__file__` 是 **str** 且未规范化；`Path` 是类（`WindowsPath`）不是字符串
4. **第 5 章 编码**：BOM = `EF BB BF`；`utf-8` 读带 BOM 文件多出 `\ufeff`；`utf-8-sig` 吃掉 BOM 但救不了 GBK（主体仍是 UTF-8）；GBK 写纯 ASCII 与 UTF-8 字节完全相同，**测编码必须用中文**
5. **练习 5 `read_text_safe`**：走 `if` 路（`is_dir` → `exists` → `read_text` → 空串判断），三种异常消息都带路径；Windows 上读目录报 `PermissionError`（不是 `IsADirectoryError`）；**空文件返回 `''`，不抛异常**
6. **加分：`textstat.py --json`**：`"--json" in sys.argv` + 推导式剔除开关 + `len(args)!=1` 报用法并 `sys.exit(1)`；组装 dict → `json.dumps(..., ensure_ascii=False, indent=2)`；管道验证 `| python -c "json.load(sys.stdin)"` 解析成功
7. **概念补齐**：`repr` vs `str`；内置函数 / 模块函数 / **方法**（带点的是方法）；`try` 的作用范围；异常接住后三种去向（`print` 给人看 / `raise` 往上 / `pass` 吞掉）
8. **自检**：第三册 10 条过（抽查 7、9 条，已纠正「宽异常顺序」「`resolve` 到底解决什么问题」两处表述）

### D4（2026-11-28）✅
1. **HTTP 骨架**：实测原始请求/响应报文（起始行 / 头 / 空行 / 体）；`Content-Length` 按字节算（中文 7 字符 = 13 字节 + BOM 3 = 16）；方法支持由**服务器程序**决定（`http.server` 只认 GET，POST 回 501）
2. **路由 = 地址 → 函数**：没登记就 404；`@app.get/post` 装饰器登记；`/docs` 与 `/openapi.json` 自动生成
3. **三种参数位置**：path（`/hello/{name}`，占位符名 = 函数参数名）、query（`/sum?a=1&b=2`，`int` 注解自动转换）、body（`POST` 的 JSON）
4. **422 校验**：`detail` 里 `type` / `loc`（`["query","a"]` vs `["body","a"]`）/ `msg` / `input`（`null` 表示没传）
5. **Pydantic 模型**：`class X(BaseModel)` 字段注解 + 默认值 → 校验 + `model_dump()` + `/docs` 真字段（`additionalProp1` 消失）；函数里拿到的是实例，用 `data.a` 而不是 `data["a"]`
6. **角色分工**：uvicorn（门房）/ FastAPI（路由+解析+JSON+文档+校验）/ `app.py`（你的规则）/ venv（项目独立依赖）
7. **工程习惯**：venv 创建、`pip freeze > requirements.txt`、`--reload`、`.venv` 不进仓库
8. **一份数据的四种形态**：客户端对象 → JSON 文本 → UTF-8 字节 → 服务端 dict → Pydantic 实例

### 已掌握（新增）
`pathlib` 属性与 `/` 拼接 / `__file__`+`resolve()`+`parent` / **cwd 与脚本目录的区别** / 相对路径三条规则（资源文件锚 `__file__`、用户参数原样用、别硬编码 `E:\...`）/ BOM 与 `utf-8-sig` / `repr` / 方法调用 / `json.dumps` vs `dump` / argv 开关解析

## 四、D5 从这里开始（2026-11-29）
- **计划原文**：11/29｜D5：Pydantic、数据校验、请求体、响应模型、状态码；验收成果：**完成请求参数校验**
- **状态**：D5 已于 11-28 傍晚提前开始（`Field` 约束待讲），11-29 继续
- **开场流程**：① 10 分钟抽查今天自学的内容（`self` 怎么传、`super()` 什么时候必须用、空类和异常类的区别）② `Field` 约束（`gt/le/min_length`、必填与默认、`description`）③ `response_model` 输出过滤 ④ 嵌套模型 ⑤ 自定义 422 ⑥ 状态码 `status_code=201`
- **遗留可选项（不影响进度）**：
  1. `textstat.py` 的 `main` 有两份重复逻辑，可合并成「解析参数 → 读文件 → 只输出分岔」
  2. ~~自定义异常~~ —— **已完成（11-28 晚）**：`ReadError` + 三个子类（`FileMissingError` / `NotAFileError` / `EmptyFileError`），`main` 里一个 `except ReadError` 统一接住
  3. `app.py` 里 `"you sent"` 键名带空格，应改成 `you_sent`
  4. `async def` 还没碰（后面讲并发/调模型时再补）

### 欠账清单（到点我来提，不靠你记）

| 欠账 | 现状 | 最晚补课时间 | 为什么必须补 |
|---|---|---|---|
| **模块与包** | 没拆过自己的文件，没用过 `__init__.py` / 相对导入 | **D7 晚**（D8 要分层） | D8 把 `app.py` 拆成 `router/service/dao` 时必须会 |
| **`yield` 生成器** | 只知道生成器表达式惰性，没写过 `yield` 函数 | **D6 前** | D6 调大模型 API，流式输出要用 |
| **装饰器原理** | 只会用 `@app.get`，不知内部 | **D10 前** | D13 加日志/计时装饰器、面试常问 |
| **`async/await`** | 完全没碰 | **D12 前** | 面试问「为什么 FastAPI 用 async」；同步也能跑但要知道取舍 |
| **测试（pytest）** | 全部手动验证，没有自动化测试 | **D8–D10 之间** | 后面数据库/检索靠手点会漏；面试必问「怎么测试的」 |

## 五、笔记文件

| 文件 | 内容 | 状态 |
|---|---|---|
| `E:\python学习\01_基础语法.md` | 变量/类型、字符串、列表、字典、条件、循环 + 5 练习 + 8 条自检 | 已学完，待复习 |
| `E:\python学习\02_函数与文件.md` | 函数、文件读写、异常、模块 + 5 练习 + 8 条自检 | 已学完，练习已做完 |
| `E:\python学习\notes.txt` | D2 练习复盘 | 已完成（D3 复盘待补） |
| `E:\python学习\03_命令行与数据格式.md` | sys.argv、lambda 与 sorted、JSON、异常进阶、pathlib 与编码 + 5 练习 + 10 条自检 | **全册学完**，自检通过 |
| `E:\python学习\day02_practice.py` | 第二册 5 道练习 | 已跑通 |
| `E:\python学习\day03_practice.py` | `parse_score` + `read_text_safe`（练习 4、5） | 已跑通，4 个用例验证 |
| `E:\python学习\textstat.py` | D2 验收作品 + D3 加了 `--json` | 文本/JSON 两种输出都验证 |
| `E:\python学习\day03_paths.py` | 路径练习：`__file__` 属性 + 相对/绝对对比 | 已在两个 cwd 下验证 |
| `E:\python学习\day03_encoding.py` | 编码练习：plain/bom/gbk 三文件读写对比 | 已跑通 |
| `E:\python学习\fastapi_demo\` | D4 起的后端项目：`.venv` + `app.py`（4 条路由）+ `requirements.txt` | 服务可启动，`/docs` 全通 |
| `E:\python学习\argv_demo.py` / `read_demo.py` / `scratch.py` | 一次性实验 | 学习痕迹，可留可删 |
| `E:\python学习\json_demo.py` + `demo.json` | JSON 四实验 | 已验证 |
| `E:\python学习\contacts.py` + `contacts.json` | 第三册练习 3 | 已跑通 |

## 六、容易错的（复习重点）

1. `int(input())` 忘了转类型 → 字符串参与运算报 TypeError
2. 变量名用了 `sum` / `list` → 覆盖内置函数
3. `{}` 是空字典，空集合要 `set()`
4. 字符串方法忘接返回值 → `name.strip()` 单独一行等于白写
5. 在 REPL 里找文件里定义的变量 → NameError
6. `__file__` 是自动注入的，REPL / `python -c` / `exec` 里没有
7. 默认参数 `bucket=[]` → 所有调用共享同一个列表
8. `text.split()` 没接住 → 遍历成字符
9. `d.get("i")` 用了字符串字面量 → 应该用变量
10. `try` 要包住出错的那句话，包错地方接不住
11. `int("abc")` 是 ValueError 不是 TypeError
12. 改了代码没保存 → 运行的还是旧文件
13. 生成器出了 `with` 再取 → `ValueError: I/O operation on closed file`
14. `encoding="utf-8"` 写成 `utf=8` → 3.13 容错，旧版本直接 `LookupError`
15. **f-string 漏写 `f`** → `{path}` 原样打印出来
16. **`print(dict)` 打印的是 repr，不是 JSON**（单引号、元组圆括号）→ 给程序读必须 `json.dumps`
17. **`Path` 对象直接塞进 dict 再 `json.dumps`** → `TypeError: Object of type WindowsPath is not JSON serializable`，先取 `.name` 或 `str()`
18. **列表推导式漏写 `if`** → `for a in sys.argv[1:] != "--json"` 变成遍历布尔值：`'bool' object is not iterable`
19. **`sys.exit(1)` 后面还缩进在同一 `if` 块里的代码** → 永不执行，而且不报错
20. **Windows 上 `open()` 一个目录报 `PermissionError`**，不是 `IsADirectoryError`；空文件返回 `''` 也不抛异常
21. `read_text` / `write_text` 不写 `encoding` → 用系统默认（中文 Windows = GBK）
22. `open` 后 `write` 失败**会留一个空文件**；`Path.write_text` 报错则不留

## 七、学习偏好（继续照这个来）

- 要**为什么**，不要只要结论；不接受“一定要 X”这种绝对化表述，要说明前提
- **一步一步**：一次只做一件事，做完停下等确认
- 代码**自己敲**，别直接给最终答案；卡住时给结构和提示
- 报错先自己读 traceback 最后一行，说出猜测再问
- 讲新概念要配**能跑的例子**，例子输出要实际跑过核对
- **先教后练（2026-11-28 新增，硬要求）**：每步固定四拍 ——
  ① 我讲：每个新东西一句话说明“是什么、从哪来”（内置函数 / 模块函数 / 方法 / 新语法 / 关键字）
  ② 你动手：写完自己跑，贴原始输出
  ③ 我核对：指出语法错 / 逻辑错 / 概念错
  ④ 你确认后才进入下一步
  没给「新东西清单」的题可以直接打回。
- 例子分三段标：**【代码】/【命令】/【输出】**，别混在一起

## 八、下次开场就这么说

> 读 `E:\python学习\PROGRESS.md`，我继续 D5。
