"""Report generation: terminal output, Markdown, and JSON formats.

Day 3: Enhanced with per-dimension breakdowns, better category grouping,
       and dimension summary sections.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

if TYPE_CHECKING:
    from .reviewer import ReviewResult, Finding

console = Console()

SEVERITY_STYLE = {
    "critical": "bold white on red",
    "high": "bold red",
    "medium": "yellow",
    "low": "dim",
}

CATEGORY_ICONS = {
    "bugs": "\U0001F41B",
    "security": "\U0001F512",
    "style": "\U0001F3A8",
    "performance": "⚡",
}

CATEGORY_LABELS = {
    "bugs": "Bug",
    "security": "Security",
    "style": "Style",
    "performance": "Perf",
}


def _severity_sort_key(severity: str) -> int:
    order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    return order.get(severity, 4)


def _collect_stats(results: list[ReviewResult]) -> dict:
    """Collect aggregate statistics from all results."""
    all_findings: list[Finding] = []
    total_tokens = 0
    total_cost = 0.0
    for r in results:
        all_findings.extend(r.findings)
        total_tokens += r.token_usage
        total_cost += r.cost_estimate

    # Severity counts
    severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    for f in all_findings:
        severity_counts[f.severity] = severity_counts.get(f.severity, 0) + 1

    # Category counts
    category_counts: dict[str, int] = {}
    for f in all_findings:
        category_counts[f.category] = category_counts.get(f.category, 0) + 1

    return {
        "all_findings": all_findings,
        "total_tokens": total_tokens,
        "total_cost": total_cost,
        "severity_counts": severity_counts,
        "category_counts": category_counts,
    }


# ═══════════════════════════════════════════════════════════════
# Terminal output (rich)
# ═══════════════════════════════════════════════════════════════

def print_terminal(results: list[ReviewResult]) -> None:
    """Print review results with rich formatting and dimension breakdowns."""
    stats = _collect_stats(results)
    all_findings = stats["all_findings"]
    total_tokens = stats["total_tokens"]
    total_cost = stats["total_cost"]
    severity_counts = stats["severity_counts"]
    category_counts = stats["category_counts"]

    console.print()
    console.rule("[bold cyan]AI Code Review Report[/bold cyan]")
    console.print()

    # ── Summary Panel ──
    summary_lines = [
        f"Files reviewed: {len(results)}",
        f"Issues found:  {len(all_findings)}",
        f"  Critical: {severity_counts['critical']}  "
        f"High: {severity_counts['high']}  "
        f"Medium: {severity_counts['medium']}  "
        f"Low: {severity_counts['low']}",
    ]

    # Per-dimension breakdown
    if category_counts:
        dim_parts = []
        for cat in ("bugs", "security", "style", "performance"):
            count = category_counts.get(cat, 0)
            icon = CATEGORY_ICONS.get(cat, "?")
            dim_parts.append(f"{icon} {cat}: {count}")
        summary_lines.append("  " + "  ".join(dim_parts))

    summary_lines.append(f"Tokens: {total_tokens:,} (~${total_cost:.4f})")

    console.print(Panel(
        "\n".join(summary_lines),
        title="Review Summary",
        border_style="cyan",
    ))

    if not all_findings:
        console.print("\n[green]No significant issues found![/green]\n")
        return

    # ── Findings grouped by severity ──
    all_findings.sort(key=lambda f: _severity_sort_key(f.severity))

    console.print()
    console.print(f"[bold]Findings Detail ({len(all_findings)} issues)[/bold]")
    console.print()

    for i, f in enumerate(all_findings, 1):
        severity_text = Text(
            f"[{f.severity.upper()}]",
            style=SEVERITY_STYLE.get(f.severity, ""),
        )
        icon = CATEGORY_ICONS.get(f.category, "")
        console.print(
            f"{i}. {severity_text} {icon} [bold]{f.title}[/bold]"
        )
        location = f"{f.file_path}"
        if f.line:
            location += f":{f.line}"
        console.print(f"   Location: {location}")
        console.print(f"   Issue: {f.description[:200]}")
        console.print(f"   Fix: {f.suggestion[:200]}")
        console.print()


# ═══════════════════════════════════════════════════════════════
# Markdown output
# ═══════════════════════════════════════════════════════════════

def print_markdown(
    results: list[ReviewResult],
    output_path: str | None = None,
) -> str:
    """Generate enhanced Markdown report with dimension breakdowns."""
    stats = _collect_stats(results)
    all_findings = stats["all_findings"]
    total_tokens = stats["total_tokens"]
    total_cost = stats["total_cost"]
    severity_counts = stats["severity_counts"]
    category_counts = stats["category_counts"]

    all_findings.sort(key=lambda f: _severity_sort_key(f.severity))

    lines = [
        "# AI Code Review Report",
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "|--------|-------|",
        f"| Files reviewed | {len(results)} |",
        f"| Issues found | {len(all_findings)} |",
        f"| Critical | {severity_counts['critical']} |",
        f"| High | {severity_counts['high']} |",
        f"| Medium | {severity_counts['medium']} |",
        f"| Low | {severity_counts['low']} |",
        f"| Tokens | {total_tokens:,} |",
        f"| Cost | ${total_cost:.4f} |",
        "",
    ]

    # Dimension breakdown
    if category_counts:
        lines.append("### By Dimension")
        lines.append("")
        lines.append("| Dimension | Issues |")
        lines.append("|-----------|--------|")
        for cat in ("bugs", "security", "style", "performance"):
            count = category_counts.get(cat, 0)
            icon = CATEGORY_ICONS.get(cat, "")
            lines.append(f"| {icon} {cat} | {count} |")
        lines.append("")

    # Per-file dimension summaries
    has_details = any(r.dimension_details for r in results)
    if has_details:
        lines.append("### Per-File Dimension Summary")
        lines.append("")
        for r in results:
            short_path = _short_path(r.file_path)
            lines.append(f"**{short_path}**")
            lines.append("")
            for dim, summary in r.dimension_details.items():
                icon = CATEGORY_ICONS.get(dim, "")
                lines.append(f"- {icon} **{dim}**: {summary}")
            lines.append("")

    # Findings table
    if all_findings:
        lines.append("## Findings")
        lines.append("")
        lines.append("| # | Severity | Category | Issue | Location | Suggestion |")
        lines.append("|---|----------|----------|-------|----------|------------|")
        for i, f in enumerate(all_findings, 1):
            location = _short_path(f.file_path)
            if f.line:
                location += f":{f.line}"
            suggestion = f.suggestion[:60].replace("|", "\\|")
            lines.append(
                f"| {i} | {f.severity} | {f.category} | {f.title} | "
                f"{location} | {suggestion} |"
            )
        lines.append("")

        # Detailed findings
        lines.append("## Details")
        lines.append("")
        for i, f in enumerate(all_findings, 1):
            lines.append(f"### {i}. [{f.severity.upper()}] {f.title}")
            lines.append(f"- **Category**: {f.category}")
            location = _short_path(f.file_path)
            lines.append(f"- **Location**: {location}" + (f":{f.line}" if f.line else ""))
            lines.append(f"- **Issue**: {f.description}")
            lines.append(f"- **Fix**: {f.suggestion}")
            lines.append("")
    else:
        lines.append("## No issues found")
        lines.append("")

    md_content = "\n".join(lines)

    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(md_content)
        console.print(f"\n[green]Report saved to: {output_path}[/green]")

    return md_content


# ═══════════════════════════════════════════════════════════════
# JSON output
# ═══════════════════════════════════════════════════════════════

def print_json(
    results: list[ReviewResult],
    output_path: str | None = None,
) -> str:
    """Generate JSON report with dimension details."""
    stats = _collect_stats(results)
    all_findings = stats["all_findings"]

    data = {
        "files_reviewed": len(results),
        "total_findings": len(all_findings),
        "total_tokens": stats["total_tokens"],
        "total_cost": round(stats["total_cost"], 6),
        "severity_counts": stats["severity_counts"],
        "category_counts": stats["category_counts"],
        "results": [
            {
                "file_path": r.file_path,
                "summary": r.summary,
                "token_usage": r.token_usage,
                "dimension_details": r.dimension_details,
                "findings": [
                    {
                        "severity": f.severity,
                        "category": f.category,
                        "title": f.title,
                        "description": f.description,
                        "suggestion": f.suggestion,
                        "file_path": f.file_path,
                        "line": f.line,
                    }
                    for f in r.findings
                ],
            }
            for r in results
        ],
    }
    json_str = json.dumps(data, ensure_ascii=False, indent=2)

    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(json_str)
        console.print(f"\n[green]JSON report saved to: {output_path}[/green]")

    return json_str


def _short_path(path: str, max_len: int = 50) -> str:
    """Truncate long paths for display."""
    if len(path) <= max_len:
        return path
    return "..." + path[-(max_len - 3):]
