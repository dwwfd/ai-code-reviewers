"""审查引擎：将代码发送给 DeepSeek，解析返回的结构化审查结果。

支持四维专用提示词（Bug、安全、风格、性能），每个维度使用独立的 Few-Shot 提示词。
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
    """单条审查发现。"""
    severity: str          # 严重程度：critical | high | medium | low
    category: str          # 类别：bug | security | style | performance
    file_path: str         # 所属文件
    line: int | None       # 行号（可能为空）
    title: str             # 问题标题
    description: str       # 问题详情
    suggestion: str        # 修复建议


@dataclass
class ReviewResult:
    """单个文件的完整审查结果。"""
    file_path: str
    summary: str           # 综合评估（各维度合并）
    findings: list[Finding] = field(default_factory=list)
    token_usage: int = 0
    cost_estimate: float = 0.0
    dimension_details: dict[str, str] = field(default_factory=dict)


# 通用提示词（当四维审查被禁用时作为后备方案）
GENERAL_SYSTEM_PROMPT = """你是一位资深代码审查专家。请分析提供的代码，从以下四个方面找出问题：
1. **Bug**：逻辑错误、边界情况、错误假设、类型错误
2. **安全**：漏洞、不安全实践、注入风险
3. **风格**：命名、结构、可读性、PEP 8 规范
4. **性能**：低效、不必要的计算、内存问题

每条发现包含：
- severity: "critical" | "high" | "medium" | "low"
- category: "bug" | "security" | "style" | "performance"
- file_path: 被审查的文件路径
- line: 大致行号（不确定填 null）
- title: 一句话概括（中文）
- description: 问题描述和原因
- suggestion: 具体修复方案

如果代码没有问题，就说没问题——不要编造问题。

以 JSON 格式回复：
{
  "summary": "整体评估，用中文，1-2 句话",
  "findings": [...]
}
"""


class Reviewer:
    """审查器：将代码发送给 LLM，解析返回的审查结果。

    支持多维度审查。每个维度（Bug/安全/风格/性能）
    使用独立的 Few-Shot 专用提示词。
    """

    def __init__(self, config: ReviewConfig | None = None):
        self.config = config or ReviewConfig()
        self.client = OpenAI(
            api_key=self.config.api_key,
            base_url=self.config.base_url,
        )

        # DeepSeek 价格：输入约 $0.14/百万token，输出约 $0.28/百万token
        self.price_per_1m_input = 0.14
        self.price_per_1m_output = 0.28

    # ── 多维度审查 ──

    def review_file(self, file_info: FileInfo) -> ReviewResult:
        """审查单个文件，遍历所有启用的维度。

        每个维度（Bug/安全/风格/性能）使用独立的专用提示词独立审查，
        最后合并所有结果。
        """
        # 确定要使用哪些维度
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

        # 合并各维度的摘要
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
        """执行单次 API 调用，审查一个维度。"""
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
                wait = min(2 ** attempt, 30)  # 最多等待 30 秒
                if self.config.verbose:
                    print(f"\n      重试 {attempt + 1}/{self.config.max_retries}，"
                          f"等待 {wait}s...")
                time.sleep(wait)

        content = response.choices[0].message.content or "{}"

        # 从 AI 回复中解析 JSON
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            data = self._extract_json(content)

        summary = data.get("summary", "无法解析审查结果")
        raw_findings = data.get("findings", [])

        findings = []
        for f in raw_findings:
            # 如果指定了审查维度，强制使用该维度作为类别
            # 防止 AI 在风格审查中返回 Bug 类别的发现
            if category:
                final_category = category
            else:
                final_category = f.get("category", "style")
            findings.append(Finding(
                severity=f.get("severity", "medium"),
                category=final_category,
                file_path=f.get("file_path", file_info.path),
                line=f.get("line"),
                title=f.get("title", ""),
                description=f.get("description", ""),
                suggestion=f.get("suggestion", ""),
            ))

        # Token 用量和费用计算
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

    # ── 批量审查 ──

    def review_all(self, files: list[FileInfo]) -> list[ReviewResult]:
        """批量审查多个文件，返回所有结果。"""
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

    # ── JSON 解析辅助 ──

    @staticmethod
    def _extract_json(text: str) -> dict[str, Any]:
        """从 markdown 代码块或原始文本中提取 JSON。"""
        try:
            if "```json" in text:
                start = text.index("```json") + 7
                try:
                    end = text.index("```", start)
                    text = text[start:end]
                except ValueError:
                    text = text[start:]  # 没有闭合的 ```，取后面全部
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
