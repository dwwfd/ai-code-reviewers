# 🤖 AI Code Reviewer

> Catch bugs, security vulnerabilities, and anti-patterns before they merge — powered by DeepSeek.

A CLI tool that reviews code across **four dimensions**: bugs, security, style, and performance. Give it a file, directory, git diff, or GitHub PR — get a structured review report in seconds.

## Features

- **Four-dimension review**: Bug detection · Security audit · Code style · Performance analysis
- **Multiple input modes**: Single file · Directory · Git diff · GitHub PR
- **Specialized AI prompts**: Each dimension has its own Few-Shot prompt tuned for that category
- **Rich terminal output**: Color-coded severity, category icons, structured tables
- **Multiple output formats**: Terminal (rich) · Markdown · JSON
- **Cost tracking**: See exactly how many tokens and how much each review costs ($0.002-0.01 typical)
- **Error resilience**: Exponential backoff retry, graceful tool failure handling

## Quick Start

### Prerequisites

- Python 3.10+
- DeepSeek API key (get from [platform.deepseek.com](https://platform.deepseek.com))

### Install

```bash
git clone https://github.com/ZhuanZ/ai-code-reviewer.git
cd ai-code-reviewer
pip install -e .
```

### Configure

```bash
# Create .env with your API key
echo "DEEPSEEK_API_KEY=sk-your-key-here" > .env
```

### Usage

```bash
# Review a single file
ai-review app.py

# Review a directory
ai-review ./src

# Review git changes (uncommitted)
ai-review --diff

# Review changes vs main branch
ai-review --diff main

# Review a GitHub PR
ai-review --pr https://github.com/owner/repo/pull/123

# Save report to file
ai-review app.py -o review-report.md

# JSON output (for CI/CD pipelines)
ai-review --diff -f json -o review.json

# Review only specific dimensions
ai-review --dimensions bugs,security app.py

# Verbose mode (see progress and token usage)
ai-review ./src --verbose
```

### Example Output

```
──────────────────────────── AI Code Review Report ────────────────────────────
┌────────────────────────────── Review Summary ───────────────────────────────┐
│ Files reviewed: 3                                                            │
│ Issues found:  12                                                            │
│   Critical: 0  High: 2  Medium: 6  Low: 4                                    │
│   bugs: 4  security: 2  style: 5  performance: 1                            │
│ Tokens: 8,542 (~$0.0017)                                                     │
└──────────────────────────────────────────────────────────────────────────────┘

[1/12] [HIGH] 🔒 Hardcoded API key found
   Location: config.py:15
   Issue: API key 'sk-abc...' is hardcoded in source code...
   Fix: Use os.getenv('API_KEY') and store in .env file
...
```

## How It Works

```
User input (file/diff/PR)
       │
       ▼
  File Collector ── reads git diff, directory, or PR
       │
       ▼
  Four-Dimension Review (parallel sequential)
  ├── 🐛 Bug Detection    (Few-Shot prompt, logic errors)
  ├── 🔒 Security Audit   (OWASP Top 10, injection, secrets)
  ├── 🎨 Style Check      (PEP 8, naming, readability)
  └── ⚡ Performance      (N+1 queries, allocations, complexity)
       │
       ▼
  Report Generator ── Terminal / Markdown / JSON
```

## Tech Stack

| Component | Technology | Why |
|-----------|-----------|-----|
| LLM | DeepSeek (deepseek-chat) | Best Chinese support, $0.14/1M input tokens |
| CLI | Click + Rich | Clean CLI, beautiful terminal output |
| Code reading | Git subprocess | No extra deps, works on any git repo |
| PR integration | GitHub .diff endpoint | No auth needed for public repos |

## Project Structure

```
ai-code-reviewer/
├── ai_review/
│   ├── cli.py              # Click CLI entry point
│   ├── git_reader.py       # Git diff, file scanning, PR download
│   ├── reviewer.py         # Core review engine, API calls
│   ├── reporter.py         # Terminal / Markdown / JSON output
│   ├── chunker.py          # Large file chunking at code boundaries
│   ├── streaming.py        # Progress streaming
│   ├── config.py           # .ai-review.toml config management
│   └── prompts/            # Four specialized review prompts
│       ├── bugs.py         # Bug detection (Few-Shot)
│       ├── security.py     # Security audit (OWASP Top 10)
│       ├── style.py        # Code style (PEP 8)
│       └── performance.py  # Performance (N+1, allocations)
├── pyproject.toml
├── .ai-review.toml         # Default config
└── README.md
```

## Configuration (.ai-review.toml)

```toml
[tool.ai-review]
dimensions = ["bugs", "security", "style", "performance"]
ignore_patterns = ["*.pyc", "__pycache__", ".git", "node_modules"]
max_file_lines = 3000
timeout = 120
max_retries = 3
```

## License

MIT
