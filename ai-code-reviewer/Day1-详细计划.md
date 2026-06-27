# Day 1 详细计划：CLI 入口 + 配置系统

**目标**：看懂命令是怎么从终端跑到代码里的
**时间**：约 4 小时
**核心文件**：[cli.py](ai_review/cli.py) + [config.py](ai_review/config.py)

---

## 准备：打开终端和文件

**第一步**：在 VS Code 里按 `Ctrl+`` 打开终端，输入：

```bash
cd ai-code-reviewer
```

**第二步**：在左侧文件树打开这两个文件：
- `ai_review/cli.py`
- `ai_review/config.py`

---

## 任务 1：看命令怎么进来的（30 分钟）

### 1.1 找到入口

打开 `cli.py`，跳到第 83 行，找到这行：

```python
def main(
    path: str | None,
    diff: str | None,
    ...
```

**这就是入口。你敲的任何 `ai-review` 命令，最终都是调用这个函数。**

### 1.2 看参数从哪来

往上看，第 32-82 行，找到这些：

```python
@click.argument("path", required=False, default=None)   # ← 第32行
@click.option("--diff", "-d", ...)                       # ← 第34行
@click.option("--pr", ...)                                # ← 第39行
@click.option("--verbose", "-v", ...)                     # ← 第74行
```

**这些就是命令行的参数定义。** 你敲 `ai-review app.py --verbose`：
- `app.py` → 存到 `path` 变量
- `--verbose` → 把 `verbose` 变量设成 `True`

### 1.3 动手验证

在 `main()` 函数第一行（第83行下面）加一行打印：

```python
def main(path, diff, pr, ...):
    print(f"DEBUG: path={path}, verbose={verbose}")  # ← 加这行
    # ... 后面的代码不变
```

保存，然后终端跑：

```bash
ai-review hello.py --verbose
```

你会看到终端打印出你传入的参数。**这就证明你理解了参数是怎么传进来的。**

验证完后删掉这行调试代码。

---

## 任务 2：跟踪完整流程（40 分钟）

### 2.1 用纸画调用链

在 `cli.py` 的 `main()` 函数里，从头到尾读一遍，在纸上画出步骤：

```
main() 被调用
  │
  ├── 第113行: cli_overrides = {...}     ← 把 CLI 参数打包
  │
  ├── 第124行: config = ReviewConfig.build(...) ← 组装配置
  │
  ├── 第128行: if verbose: print(...)    ← 打印"收集文件中..."
  │
  ├── 第131-139行: if pr / else         ← 决定用哪种方式收集文件
  │     ├── read_github_pr()           ← 如果是 --pr
  │     └── get_review_targets()       ← 如果是 --diff 或 文件路径
  │
  ├── 第141-145行: if not files         ← 没找到文件就提示退
  │
  ├── 第152行: reviewer = Reviewer(config) ← 创建审查器
  │
  ├── 第153行: results = reviewer.review_all(files) ← 审查！
  │
  └── 第156-162行: 输出结果
        ├── print_json()      ← 如果 --format json
        ├── print_markdown()  ← 如果 --format markdown
        └── print_terminal()  ← 默认
```

### 2.2 动手验证

在每一步后面加一句 `print("第X步完成")`，保存，跑一遍：

```bash
ai-review ai_review/__init__.py --verbose
```

你会看到每一步按顺序打印出来。**这就证明你理解了整个流程的先后顺序。**

验证完后把调试打印删掉。

---

## 任务 3：理解配置覆盖（40 分钟）

### 3.1 三层配置是什么

打开 `config.py`，找到 `build()` 方法（第83行附近）。配置有三层：

```
第一层：代码里的默认值     ← ReviewConfig 类里的 = 号后面
第二层：.ai-review.toml    ← 项目配置文件
第三层：命令行参数          ← 你敲的 --model --dimensions 等
```

**后面的覆盖前面的。** 比如：
- 默认 `max_retries = 3`
- .ai-review.toml 里写了 `max_retries = 5` → 变成 5
- 命令行又指定了 `--max-retries 10` → 最终是 10

### 3.2 动手验证

**实验 1**：打开 `.ai-review.toml`，把 `max_retries` 从 `3` 改成 `1`。

然后故意写错 API Key（临时改 `.env` 文件里的 key 随便加个字母），跑：

```bash
ai-review ai_review/__init__.py --verbose
```

你会看到只重试了 1 次就放弃了。

**实验 2**：再把 `.ai-review.toml` 里的 `dimensions` 改成只留 `["bugs"]`：

```toml
dimensions = ["bugs"]
```

跑审查，你会看到只审查了 Bug 这一个维度。

**实验 3**：改回原来的配置。

---

## 任务 4：看懂审查维度怎么控制的（30 分钟）

### 4.1 维度是什么

审查分四个维度：`bugs`、`security`、`style`、`performance`

在 `config.py` 第 46 行附近：

```python
dimensions: list[str] = field(
    default_factory=lambda: ["bugs", "security", "style", "performance"]
)
```

**这就是默认开启全部四个维度。**

### 4.2 动手验证

只审查 Bug 和安全，跳过风格和性能：

```bash
ai-review ai_review/reviewer.py --dimensions bugs,security --verbose
```

对比全开的输出，看有什么区别。

---

## 任务 5：三种输出格式对比（30 分钟）

### 5.1 跑三次

```bash
# 终端模式（默认，彩色）
ai-review ai_review/__init__.py

# Markdown 模式（可以保存为文件）
ai-review ai_review/__init__.py -f markdown

# JSON 模式（给程序读的）
ai-review ai_review/__init__.py -f json
```

### 5.2 看区别

| 格式 | 适合谁看 | 特点 |
|------|---------|------|
| terminal | 你自己 | 彩色、有表格、有图标 |
| markdown | 同事 / GitHub | 可以贴到 PR 评论里 |
| json | 其他程序 | CI/CD 流水线可以自动解析 |

---

## 今日检查清单

| # | 任务 | 完成？ |
|---|------|--------|
| 1 | 找到 `main()` 函数，理解参数怎么进来的 | ☐ |
| 2 | 用纸画出 main() 的调用链 | ☐ |
| 3 | 改 `.ai-review.toml` 配置，验证覆盖效果 | ☐ |
| 4 | 只开两个维度跑审查 | ☐ |
| 5 | 跑三种输出格式，对比区别 | ☐ |

---

## 今日要能回答的 3 个问题

1. **你敲 `ai-review app.py --verbose`，电脑做的第一件事是什么？**
   → cli.py 的 main() 被调用，path="app.py", verbose=True

2. **用户参数、toml 文件、代码默认值，谁优先级最高？**
   → 命令行参数最高，然后 toml，最后默认值

3. **如果只想审查 Bug，不改安全/风格/性能，命令怎么写？**
   → `ai-review app.py --dimensions bugs`
