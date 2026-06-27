# Day 3 详细计划：四维审查 Prompt 设计

**目标**：理解四个 Prompt 为什么分开比一个通用 Prompt 好
**时间**：约 4 小时
**核心文件**：`ai_review/prompts/` 文件夹下全部 4 个文件

---

## 准备

打开这 5 个文件：
- `ai_review/prompts/bugs.py` — Bug 检测
- `ai_review/prompts/security.py` — 安全审查
- `ai_review/prompts/style.py` — 代码风格
- `ai_review/prompts/performance.py` — 性能分析
- `ai_review/reviewer.py` — 看第 43 行的 `GENERAL_SYSTEM_PROMPT`

---

## 任务 1：理解 Prompt 是什么（20 分钟）

### 大白话解释

Prompt = **你对 AI 说的话**。

比如你问 AI："这段代码有什么问题？" → 这就是一个 Prompt。

但这样问，AI 回答很敷衍："代码看起来还行，建议加注释。"

如果你换成专家级的 Prompt：

```
你是资深 Bug 猎人。只看逻辑错误：
- 空列表查索引了吗？
- 除零检查了吗？
- 文件打开后关了吗？
每个问题标注严重程度，给出修复代码。
```

AI 的回答就变成了："第 5 行：空列表直接取索引会崩溃，加一行 if not items: return None。"

**同样的代码，不同的 Prompt，结果天差地别。**

---

## 任务 2：对比通用 vs 专用 Prompt（40 分钟）

### 2.1 找到通用 Prompt

打开 `reviewer.py`，找到第 43 行的 `GENERAL_SYSTEM_PROMPT`。这是 Day 1 用的"一个 Prompt 全搞定"版本。

**它的特点**：一口气让 AI 同时查 Bug、安全、风格、性能。什么都查，什么都查不深。

### 2.2 找到专用 Prompt

打开 `prompts/bugs.py`，找到 `SYSTEM_PROMPT`。

**它的特点**：只让 AI 查 Bug。明确告诉它"忽略安全、忽略风格、忽略性能"。同时给了 3 个真实示例。

### 2.3 动手验证

**实验 1**：用通用 Prompt 跑一次：

临时改 `reviewer.py`，把第 145 行的 `review_file()` 改成不用四维、直接用通用 Prompt（后面会讲到怎么改）。先跑这个命令看输出：

```bash
ai-review demo_bad_code.py --dimensions bugs --verbose
```

看看只用 Bug 维度能找到 demo_bad_code.py 里几个 Bug。

**实验 2**：对比两边的 Prompt 文本，在纸上写下 3 个关键差异：
1. 专用 Prompt 说了什么通用 Prompt 没说？
2. Few-Shot 示例起了什么作用？
3. 为什么专用 Prompt 的结果更精确？

---

## 任务 3：拆解 bugs.py（30 分钟）

### 3.1 找一个 Few-Shot 示例

打开 `prompts/bugs.py`，找到 `--- Example 1 ---`。

这个示例告诉 AI：

```
输入这段代码：
  def get_first_user(users):
      return users[0]

你应该输出：
  严重度: high
  标题: 空列表索引会崩溃
  修复: if not users: return None
```

**这就是 Few-Shot —— 给 AI 看几个"题目+标准答案"，它自己就能照着这个模板审新代码。**

### 3.2 动手验证

给 bugs.py 加一个你自己的示例。在文件里找到最后一行示例的末尾，加上：

```
--- Example 4 ---
Code:
```python
f = open("data.txt")
content = f.read()
print(content)
```
Finding:
```json
{
  "severity": "medium",
  "category": "bug",
  "line": 1,
  "title": "文件打开后未关闭",
  "description": "open() 打开了文件但没有调用 close()。如果这个函数被频繁调用，会耗尽文件句柄。",
  "suggestion": "使用 with open('data.txt') as f: 自动关闭文件"
}
```

保存，然后跑：

```bash
ai-review demo_bad_code.py --dimensions bugs --verbose
```

看 AI 有没有更重视"文件未关闭"这个问题（`demo_bad_code.py` 第 67 行就有这个 Bug）。

---

## 任务 4：对比四个维度各查什么（40 分钟）

### 4.1 只跑一个维度

```bash
ai-review demo_bad_code.py --dimensions bugs --verbose
```

看输出，**只记 Bug 相关的发现**。

```bash
ai-review demo_bad_code.py --dimensions security --verbose
```

看输出，**只记安全相关的发现**。

```bash
ai-review demo_bad_code.py --dimensions style --verbose
```

```bash
ai-review demo_bad_code.py --dimensions performance --verbose
```

### 4.2 填表对比

在纸上画这张表，填上每个维度在 `demo_bad_code.py` 里发现了什么：

| 维度 | 发现了 demo_bad_code.py 里哪些问题 |
|------|----------------------------------|
| 🐛 bugs | |
| 🔒 security | |
| 🎨 style | |
| ⚡ performance | |

### 4.3 对比

四个维度的发现应该**没有重复**。Bug 维度不会报安全问题，安全维度不会报风格问题。这就是拆分的目的——**各管各的，互不干扰**。

---

## 任务 5：理解其他三个 Prompt（40 分钟）

### 5.1 读 security.py

打开 `prompts/security.py`，找出它关注的关键词：

- SQL 注入
- 硬编码密钥
- pickle 反序列化
- 明文密码

这些和 `demo_bad_code.py` 里的安全问题一一对应。

### 5.2 读 style.py

打开 `prompts/style.py`，找它关注什么：

- 变量名是否有意义
- 有没有注释掉的代码
- except: pass 吞异常
- 类型注解缺失

### 5.3 读 performance.py

打开 `prompts/performance.py`，找它关注什么：

- N+1 查询
- 循环里字符串拼接
- list vs set 成员检查
- 循环内重复导入

### 5.4 动手验证

选一个你感兴趣的 Prompt 文件，改一下它的 SYSTEM_PROMPT。比如在 `style.py` 里加一句：

```
- Chinese variable names: variable names in Chinese pinyin should be flagged
```

保存，跑审查，看效果。然后改回去。

---

## 今日要能回答的 3 个问题

1. **为什么四个 Prompt 分开比一个好？**
   → 每个 Prompt 只关注一个领域，带了该领域的 Few-Shot 示例，审查深度和准确率远超通用 Prompt。

2. **Few-Shot 示例起什么作用？**
   → 给 AI 看"这种代码 → 这种问题 → 这样修复"的标准答案，AI 照着模板审新代码。

3. **如果你想让工具审查"可读性"，应该改哪个文件？**
   → 改 `prompts/style.py` 的 SYSTEM_PROMPT，加上可读性相关的检查项。
