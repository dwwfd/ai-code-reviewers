# Day 2 详细计划：文件收集 + Git 操作

**目标**：理解代码是怎么被读进来的
**时间**：约 4 小时
**核心文件**：[git_reader.py](ai_review/git_reader.py)

---

## 准备

**打开文件**：`ai_review/git_reader.py`

**一句话理解这个文件**：它就是"收集员"——根据你敲的命令，从不同地方把代码搬过来。

---

## 任务 1：理解三种输入模式（30 分钟）

### 1.1 找到入口函数

跳到文件末尾，找到 `get_review_targets()` 函数（第188行附近）：

```python
def get_review_targets(
    diff: str | None,
    path: str | None,
    config,
) -> list[FileInfo]:
```

**这个函数就是"收集员"的大脑。** 它判断你用的是哪种模式。

### 1.2 画三种分支

往下看，代码只有三种情况：

```python
if diff is not None:                           # 你用了 --diff
    → read_git_diff(...)                       # 读 git 改动

if path is not None:                           # 你指定了文件或目录
    → read_files_from_path(...)                # 读文件

if diff is None and path is None:              # 什么都没指定
    → read_files_from_path(当前目录)            # 默认读整个文件夹
```

### 1.3 在纸上画出

```
用户输入                  收集方式
─────────────────────────────────────
ai-review --diff     →  read_git_diff()    读 git 改动
ai-review app.py     →  read_files_from_path() 读指定文件
ai-review ./src      →  read_files_from_path() 读整个目录
ai-review            →  read_files_from_path() 读当前目录（默认）
ai-review --pr URL   →  read_github_pr()   下载 PR diff
```

---

## 任务 2：理解文件怎么过滤的（40 分钟）

### 2.1 哪些代码文件会被审查

找到 `CODE_EXTENSIONS`（第16行附近）：

```python
CODE_EXTENSIONS = {
    ".py", ".js", ".ts", ".go", ".rs", ".java", ...
}
```

**只有这些后缀的文件才会被审查。** `.txt`、`.md`、`.pdf` 都不会。

### 2.2 动手验证

**实验 1**：在项目目录放一个 `.txt` 文件：

```bash
echo "print(1+1)" > test_code.txt
ai-review
```

你会发现 `test_code.txt` 被跳过了，因为它不在 `CODE_EXTENSIONS` 里。删掉它：

```bash
rm test_code.txt
```

**实验 2**：在 `CODE_EXTENSIONS` 里加一行 `.txt`，保存，再跑：

```python
CODE_EXTENSIONS = {
    ".py", ".js", ".ts", ..., ".txt",  # ← 加这个
}
```

再跑 `ai-review`，这次 `test_code.txt` 会被审查。验证完改回来。

### 2.3 理解忽略规则

找到 `_is_code_file()` 函数（第55行附近）。它做了两件事：

1. **先看要不要忽略**：匹配 `ignore_patterns` 的直接跳过
2. **再看要不要包括**：有 `include_patterns` 就只看匹配的，否则看后缀

打开 `.ai-review.toml`，你会看到：

```toml
ignore_patterns = [
    "*.pyc", "__pycache__", ".git", "node_modules", ...
]
```

**这些是自动跳过的，不会去审查 Python 缓存文件、git 文件夹、node_modules 等。**

---

## 任务 3：理解 Git Diff 怎么读的（40 分钟）

### 3.1 什么是 Git Diff

Git diff = **代码改了什么**。比如你改了一行代码，`git diff` 会显示：

```
- old_line    （删了什么）
+ new_line    （加了什么）
```

### 3.2 代码怎么读 diff

找到 `read_git_diff()` 函数（第67行附近）：

```python
def read_git_diff(target, config):
    args = ["diff", "--unified=3"]
    if target is None:
        args.append("HEAD")        # 跟最新提交比较
    ...
    diff_output = _run_git(*args)  # 执行 git diff 命令
```

**本质就是 Python 帮你跑 `git diff` 命令，把结果抓回来。**

### 3.3 动手验证

**实验 1**：故意改一行代码：

打开 `ai_review/__init__.py`，把那行 `"""ai-code-reviewer..."""` 改成 `"""hello"""`，保存但**不要提交**。

然后跑：

```bash
ai-review --diff --verbose
```

你会看到工具抓到了你的改动。

**实验 2**：把改动改回去，再跑一次，会发现"没有改动"。

---

## 任务 4：理解大文件怎么处理的（30 分钟）

### 4.1 找到截断逻辑

找到 `_read_file_safe()` 函数（第147行附近）：

```python
total_lines = len(lines_list)
if total_lines > config.max_file_lines:
    lines_list = lines_list[:config.max_file_lines]  # 只保留前 N 行
    lines_list.append("... (truncated, X more lines)")  # 加一行提示
```

**超过 `max_file_lines`（默认 3000）的文件，只读前面部分，后面截掉。**

### 4.2 动手验证

把 `.ai-review.toml` 里的 `max_file_lines` 改成 `5`：

```toml
max_file_lines = 5
```

然后审查 `reviewer.py`（200+ 行）：

```bash
ai-review ai_review/reviewer.py
```

你会看到只审查了前 5 行。验证完改回 `3000`。

---

## 任务 5：理解 GitHub PR 怎么读的（30 分钟）

### 5.1 找到 PR 函数

找到 `read_github_pr()` 函数（第188行附近）：

```python
def read_github_pr(pr_url, config):
    # 把 https://github.com/xxx/yyy/pull/123
    # 变成 https://github.com/xxx/yyy/pull/123.diff
    ...
    # 下载 diff 内容
    ...
    # 返回 FileInfo
```

**GitHub 每个 PR 地址后面加上 `.diff`，就能直接下载代码改动。不需要登录、不需要 API Key。**

### 5.2 动手验证

在浏览器试试：找一个 GitHub 上的 PR，在 URL 后面手工加 `.diff`，你会看到纯文本的 diff。工具做的就是自动加 `.diff` 然后下载。

---

## 今日要能回答的 3 个问题

1. **用户什么都没指定，只敲了 `ai-review`，工具审查什么？**
   → 审查当前目录下所有代码文件

2. **为什么 `.env` 文件不会被审查？**
   → 因为不在 `CODE_EXTENSIONS` 列表里

3. **一个 5000 行的文件会发生什么？**
   → 只读前 3000 行，后面被截断并提示
