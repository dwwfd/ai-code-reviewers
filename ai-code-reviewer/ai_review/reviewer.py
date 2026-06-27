"""Core review engine: sends code to DeepSeek and parses structured findings.

Day 2: Four-dimension specialized prompts (bugs, security, style, performance).
Each dimension uses its own Few-Shot system prompt for higher quality results.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Any

from openai import OpenAI

from .config import ReviewConfig
from .git_reader import FileInfo
from .prompts import DIMENSIONS, DIMENSION_LABELS


@dataclass
class Finding:
    """A single review finding."""
    severity: str          # critical | high | medium | low
    category: str          # bug | security | style | performance
    file_path: str         # which file
    line: int | None       # line number (if identifiable)
    title: str             # one-line summary
    description: str       # detailed explanation
    suggestion: str        # how to fix it


@dataclass
class ReviewResult:
    """Complete review result for one file/chunk."""
    file_path: str
    summary: str           # overall assessment (combined)
    findings: list[Finding] = field(default_factory=list)
    token_usage: int = 0
    cost_estimate: float = 0.0
    dimension_details: dict[str, str] = field(default_factory=dict)


# Day 1 fallback: general-purpose prompt (used when dimensions are disabled)
GENERAL_SYSTEM_PROMPT = """You are an expert code reviewer. Analyze the provided code and identify:
1. **Bugs**: Logic errors, edge cases, wrong assumptions, type errors
2. **Security**: Vulnerabilities, unsafe practices, injection risks
3. **Style**: Naming, structure, readability, PEP 8 / best practices
4. **Performance**: Inefficiencies, unnecessary work, memory concerns

For each finding, provide:
- severity: "critical" | "high" | "medium" | "low"
- category: "bug" | "security" | "style" | "performance"
- file_path: the file being reviewed
- line: approximate line number (or null)
- title: one-line summary
- description: what's wrong and why
- suggestion: concrete fix

If the code looks good, say so — don't invent problems.

Respond as JSON:
{
  "summary": "overall assessment in Chinese",
  "findings": [...]
}
"""


class Reviewer:
    """Send code to LLM and parse review findings.

    Day 2: Supports multi-dimension review. Each dimension (bugs/security/
    style/performance) uses its own specialized Few-Shot prompt.
    """

    def __init__(self, config: ReviewConfig | None = None):
        self.config = config or ReviewConfig()
        self.client = OpenAI(
            api_key=self.config.api_key,
            base_url=self.config.base_url,
        )

        # Pricing per 1M tokens (DeepSeek: ~$0.14 input, ~$0.28 output)
        self.price_per_1m_input = 0.14
        self.price_per_1m_output = 0.28

    # ── Day 2: Multi-dimension review ──

    def review_file(self, file_info: FileInfo) -> ReviewResult:
        """Review a single file across all enabled dimensions.

        Each dimension (bugs/security/style/performance) is reviewed
        independently with its own specialized prompt. Results are merged.
        """
        # Determine which dimensions to use
        dims = [
            d for d in self.config.dimensions
            if d in DIMENSIONS
        ]

        if not dims:
            return self._review_single(file_info, GENERAL_SYSTEM_PROMPT,
                                       file_info.content)

        all_findings: list[Finding] = []
        total_tokens = 0
        total_cost = 0.0
        dimension_summaries: dict[str, str] = {}

        for dim in dims:
            system_prompt, build_user_prompt = DIMENSIONS[dim]
            user_prompt = build_user_prompt(
                file_info.content, file_info.path
            )
            label = DIMENSION_LABELS.get(dim, dim)

            if self.config.verbose:
                print(f"    {label} ...", end=" ")

            result = self._review_single(
                file_info, system_prompt, user_prompt, category=dim,
            )

            all_findings.extend(result.findings)
            total_tokens += result.token_usage
            total_cost += result.cost_estimate
            dimension_summaries[dim] = result.summary

            if self.config.verbose:
                print(f"({len(result.findings)} 发现, "
                      f"{result.token_usage} tokens)")

        # Build combined summary
        summary_parts = []
        for dim in dims:
            if dim in dimension_summaries:
                label = DIMENSION_LABELS.get(dim, dim)
                summary_parts.append(f"{label}: {dimension_summaries[dim]}")
        combined_summary = " | ".join(summary_parts) if summary_parts else "审查完成"

        return ReviewResult(
            file_path=file_info.path,
            summary=combined_summary,
            findings=all_findings,
            token_usage=total_tokens,
            cost_estimate=total_cost,
            dimension_details=dimension_summaries,
        )

    def _review_single(
        self,
        file_info: FileInfo,
        system_prompt: str,
        user_prompt: str,
        category: str | None = None,
    ) -> ReviewResult:
        """Execute a single API call for one dimension."""
        start_time = time.time()

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        for attempt in range(self.config.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.config.model,
                    messages=messages,
                    temperature=0.3,
                    timeout=self.config.timeout,
                )
                break
            except Exception as e:
                if attempt == self.config.max_retries - 1:
                    return ReviewResult(
                        file_path=file_info.path,
                        summary=f"审查失败: {e}",
                    )
                wait = min(2 ** attempt, 30)  # cap at 30s
                if self.config.verbose:
                    print(f"\n      重试 {attempt + 1}/{self.config.max_retries}，"
                          f"等待 {wait}s...")
                time.sleep(wait)

        content = response.choices[0].message.content or "{}"

        # Parse JSON from response
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            data = self._extract_json(content)

        summary = data.get("summary", "无法解析审查结果")
        raw_findings = data.get("findings", [])

        findings = []
        for f in raw_findings:
            findings.append(Finding(
                severity=f.get("severity", "medium"),
                category=category or f.get("category", "style"),
                file_path=f.get("file_path", file_info.path),
                line=f.get("line"),
                title=f.get("title", ""),
                description=f.get("description", ""),
                suggestion=f.get("suggestion", ""),
            ))

        # Token usage & cost
        usage = response.usage
        input_tokens = (
            usage.prompt_tokens if usage and hasattr(usage, 'prompt_tokens') else 0
        )
        output_tokens = (
            usage.completion_tokens if usage and hasattr(usage, 'completion_tokens') else 0
        )
        total_tokens = input_tokens + output_tokens
        cost = (
            input_tokens / 1_000_000 * self.price_per_1m_input
            + output_tokens / 1_000_000 * self.price_per_1m_output
        )

        elapsed = time.time() - start_time
        if self.config.verbose:
            print(f"✓ ({total_tokens} tokens, ${cost:.4f}, {elapsed:.1f}s)", end="")

        return ReviewResult(
            file_path=file_info.path,
            summary=summary,
            findings=findings,
            token_usage=total_tokens,
            cost_estimate=cost,
        )

    # ── Batch review ──

    def review_all(self, files: list[FileInfo]) -> list[ReviewResult]:
        """Review multiple files and return results."""
        results: list[ReviewResult] = []
        total = len(files)

        for i, file_info in enumerate(files, 1):
            if self.config.verbose:
                dim_count = len(self.config.dimensions)
                print(f"\n[{i}/{total}] 审查: {file_info.path} "
                      f"({file_info.lines} 行, {dim_count} 维度)")

            result = self.review_file(file_info)
            results.append(result)

            if self.config.verbose:
                print(f"  => {len(result.findings)} 个发现, "
                      f"{result.token_usage} tokens, "
                      f"${result.cost_estimate:.4f}")

        return results

    # ── JSON parsing helpers ──

    @staticmethod
    def _extract_json(text: str) -> dict[str, Any]:
        """Try to extract JSON from markdown code blocks or raw text."""
        try:
            if "```json" in text:
                start = text.index("```json") + 7
                try:
                    end = text.index("```", start)
                    text = text[start:end]
                except ValueError:
                    text = text[start:]  # no closing ```, take rest
            elif "```" in text:
                start = text.index("```") + 3
                try:
                    end = text.index("```", start)
                    text = text[start:end]
                except ValueError:
                    text = text[start:]

            return json.loads(text.strip())
        except (json.JSONDecodeError, ValueError):
            return {"summary": text[:200], "findings": []}
