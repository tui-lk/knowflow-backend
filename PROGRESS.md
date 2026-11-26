# 学习进度交接（PROGRESS）

> 用途：换会话/隔天继续时，先读这个文件，就知道学到哪、下一步做什么。
> 最后更新：2026-11-27 01:01

## 一、目标与计划

- **目标**：争取 AI 应用开发实习面试机会（Python 后端 + 大模型应用 + RAG 项目）
- **计划文件**：`C:\Users\86136\Documents\deepseek-harness\default-workspace\AI应用开发实习_25天冲刺训练计划_v2.docx`
- **周期**：2026-11-25（D1）～ 2026-12-19（D25），共 25 天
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

## 三、已完成（截至 2026-11-27 01:05）

- **D1 的一部分**：环境 ✅、基础语法自测（第一册 8 条自检，答对 6 条，第 6、7 条已纠正）
- **第二册全部学完**：函数、文件读写、异常、模块 import
- **第二册 5 道练习整理完成**：`E:\python学习\day02_practice.py`，6 个函数 + `if __name__ == "__main__":` 统一调用，全部跑通（`average([])` → `None`、`load_fruits()` → `['苹果', '香蕉', '橙子']`）
- **Git 仓库已初始化**：`.gitignore`（忽略 `__pycache__/`、`*.pyc`、`.env`、`.vscode/`、`fruits.txt`）+ 第一个 commit
- **D2 验收作品完成**：`E:\python学习\textstat.py` —— 命令行文本统计工具，7 个函数（`read_text` / `count_lines` / `count_words` / `count_chars` / `word_counts` / `top_words` / `main`），5 种情况全部验证：不给参数/正常文件/文件不存在/空文件/中文文件
- **第三册第 1、2 章已学并动手**：`sys.argv`（参数检查 + `sys.exit(1)`）、`lambda` + `sorted(key=)`（top3）
- **第三册第 3 章（JSON）已学并动手**（2026-11-27 凌晨）：`dumps`/`loads`/`dump`/`load`、`ensure_ascii`、`indent` 都跑过；弄清「引号是语法不是数据」（`print(dict)` 显示单引号只是 repr 的约定）
- **第三册练习 3 完成**：`contacts.py`（`save_contacts` / `load_contacts`），三个测试全过：往返、文件不存在返回 `[]`、二次保存覆盖
- **第 4 章 `raise` 概念已理解（未动手）**：裸 `raise` 原样上抛（保留原始 traceback）、`raise X from e` 翻译错误（traceback 显示 direct cause）、`print` 留痕 ≠ 处理
- 已掌握并亲手写过的：`def` / 参数（含 `*args`）/ `return` vs `print` / 默认参数坑 / `with open` / `encoding="utf-8"` / `"w"` vs `"a"` / `try-except` / `import` / `if __name__ == "__main__"` / `enumerate` / 列表推导式 / 字典计数套路 / **生成器表达式 vs 列表推导式（惰性 vs 立即）** / `readlines` + `strip` / `rstrip` / **`sys.argv` + 参数校验** / **`sorted(counts.items(), key=lambda x: x[1], reverse=True)`** / **`json.dump/load` + `ensure_ascii=False` + `indent=2`**
- **复盘写在**：`E:\python学习\notes.txt`（D2 四节结论 + 5 个操作坑 + 15 条高频问题自答 + D2 交付清单）

## 四、未完成（从这里开始：D3，2026-11-27）

1. **练习 4 `parse_score`**（`day03_practice.py` 已建好，还是空的）—— 需求已给齐，只差写：
   - `int(raw)` 失败 → `raise ValueError(f"分数必须是整数，收到：{raw!r}") from e`
   - 不在 0–100 → `raise ValueError(...)`，消息里带实际数值
   - 通过 → `return score`
   - 测 5 个值：`"88"` / `"abc"` / `"101"` / `"-5"` / `" 88 "`（带空格，看 `int()` 会不会拒）
2. **第三册第 5 章**：路径与编码（`pathlib` 属性、`__file__`、BOM、`utf-8-sig`）
3. **练习 5 `read_text_safe`**：不存在 / 是目录 / 空文件 → 三种不同异常（用自定义异常）
4. **可选加分**：给 `textstat.py` 加 `--json` 开关（argv + JSON 串起来）
5. **D3 验收**：实现文件读取、写入和异常处理
6. 第 3 章自检 10 条 + 第 4、5 章自检，过一遍

## 五、笔记文件

| 文件 | 内容 | 状态 |
|---|---|---|
| `E:\python学习\01_基础语法.md` | 变量/类型、字符串、列表、字典、条件、循环 + 5 练习 + 8 条自检 | 已学完，待复习 |
| `E:\python学习\02_函数与文件.md` | 函数、文件读写、异常、模块 + 5 练习 + 8 条自检 | 已学完，练习已做完 |
| `E:\python学习\notes.txt` | D2 练习复盘（踩到的坑 + 修正结论 + 惰性/立即规矩） | 已完成 |
| `E:\python学习\03_命令行与数据格式.md` | sys.argv、lambda 与 sorted(key=)、JSON、异常进阶（raise/自定义异常）、pathlib 与编码/BOM + 5 练习 + 10 条自检 | 第 1–3 章已学，第 4 章读到 raise，第 5 章未学 |
| `E:\python学习\day02_practice.py` | 第二册 5 道练习的成品代码 | 已跑通 |
| `E:\python学习\textstat.py` | D2 验收作品：命令行文本统计工具 | 已完成，5 种情况验证通过 |
| `E:\python学习\argv_demo.py` / `read_demo.py` / `scratch.py` | 学 `sys.argv`、读文件、`sorted` 时的一次性实验 | 学习痕迹，可留可删 |
| `E:\python学习\json_demo.py` + `demo.json` | 学 JSON 的四个实验（dumps/loads/dump/load） | 已验证 |
| `E:\python学习\contacts.py` + `contacts.json` | 第三册练习 3：通讯录存读 | 已跑通（3 个测试） |

## 六、容易错的 14 条（复习重点）

1. `int(input())` 忘了转类型 → 字符串参与运算报 TypeError
2. 变量名用了 `sum` / `list` → 覆盖内置函数
3. `{}` 当成元组/列表用 → 它是集合（无序、去重）；`{}` 是空字典，空集合要 `set()`
4. 字符串方法忘接返回值 → `name.strip()` 单独一行等于白写
5. 在 REPL 里找文件里定义的变量 → NameError
6. `__file__` 是自动注入的，REPL 里没有
7. 默认参数 `bucket=[]` → 所有调用共享同一个列表
8. `text.split()` 没接住 → 遍历成了字符而不是单词
9. `d.get("i")` 用了字符串字面量 → 应该用变量 `i`
10. `try` 写在函数里、错在函数外 → 接不住（`try` 要包住出错的那句话）
11. `int("abc")` 是 ValueError 不是 TypeError（类型对、值不对）
12. 改了代码没保存 → `import` 读到磁盘上的旧文件
13. `( ... for ... )` 生成器出了 `with` 再取 → `ValueError: I/O operation on closed file`（惰性的东西不能活过 `with`）
14. `encoding="utf-8"` 写成 `utf=8` → 3.13 会容错规范化，旧版本直接 `LookupError`，别依赖容错

## 七、学习偏好（继续照这个来）

- 要**为什么**，不要只要结论；不接受"一定要 X"这种绝对化表述，要说明前提
- **一步一步**：一次只做一件事，做完停下等确认，别一口气全端上来
- 代码**自己敲**，别直接给最终答案；卡住时给结构和提示
- 遇到报错：先自己读 traceback 最后一行，说出猜测再问
- 讲新概念要配**能跑的例子**，例子输出要实际跑过核对

## 八、下次开场就这么说

> 读 `E:\python学习\PROGRESS.md`，我继续 D2（写 textstat.py）。
