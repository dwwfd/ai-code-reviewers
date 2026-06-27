# Day 1 学习笔记：AI 代码审查助手

**日期**：2026-06-25

---

## 一、今天学了什么

**一句话**：理解了一个 CLI 工具从用户输入命令到输出结果的全流程。

---

## 二、核心概念

### 2.1 什么是 CLI 工具

CLI = Command Line Interface（命令行界面）。你平时用的 `pip`、`git` 都是 CLI 工具。

`ai-review` 就是我们自己做的 CLI 工具，用法：

```bash
ai-review 文件名        # 审查一个文件
ai-review --diff        # 审查这次改动的代码
ai-review 文件夹名      # 审查整个目录
```

### 2.2 命令是怎么跑起来的（7 步流水线）

你敲 `ai-review ai_review/reviewer.py --verbose`，电脑做的事：

```
① 接收命令
  → cli.py:main() 函数被调用
  → path = "ai_review/reviewer.py"
  → verbose = True

② 组装配置
  → config.py 读取 .ai-review.toml + 环境变量 + CLI参数
  → 三层覆盖：默认值 ← toml文件 ← 命令行参数

③ 收集文件
  → git_reader.py:get_review_targets()
  → 根据输入类型决定怎么读（文件 / 目录 / git diff / PR）

④ 创建审查器
  → reviewer.py:Reviewer()
  → 连上 DeepSeek API

⑤ 四维审查
  → reviewer.py:review_file()
  → 🐛 Bug检测（找逻辑错误）
  → 🔒 安全审查（找漏洞）
  → 🎨 代码风格（找不规范的写法）
  → ⚡ 性能分析（找慢的地方）
  → 每个维度用自己专属的 Prompt + Few-Shot 示例

⑥ 合并结果
  → 四个维度的发现合并到一个列表

⑦ 打印报告
  → reporter.py:print_terminal()
  → 彩色输出到终端
```

---

## 三、关键代码位置

| 想了解什么 | 打开哪个文件 |
|-----------|------------|
| 命令行参数怎么定义的 | [cli.py](ai_review/cli.py) |
| 配置怎么管理的 | [config.py](ai_review/config.py) |
| 文件怎么读取的 | [git_reader.py](ai_review/git_reader.py) |
| AI 怎么调用的 | [reviewer.py](ai_review/reviewer.py) |
| Bug 检测的 Prompt | [prompts/bugs.py](ai_review/prompts/bugs.py) |
| 安全审查的 Prompt | [prompts/security.py](ai_review/prompts/security.py) |
| 报告怎么生成的 | [reporter.py](ai_review/reporter.py) |

---

## 四、实际操作的命令

```bash
# 第一步：切换到项目目录
cd "C:\Users\ZhuanZ\Documents\New project\ai-code-reviewer"

# 第二步：审查一个文件
ai-review ai_review/reviewer.py --verbose

# 第三步：看审查报告
# 终端上会显示彩色报告，包含：
# - 审查了多少文件
# - 发现了多少问题（critical/high/medium/low）
# - 每个问题的描述和修复建议
# - Token 消耗和费用
```

---

## 五、今天的关键理解

1. **这个工具本质上是"把代码发给 AI，AI 返回问题列表"**
2. **cli.py 是入口，reviewer.py 是大脑，reporter.py 是嘴巴**
3. **四个维度不是一次问 AI 的，是分四次、每次用不同的 Prompt 问**
4. **每审查一个文件大约花费 0.0006 美元（不到 1 分钱）**
