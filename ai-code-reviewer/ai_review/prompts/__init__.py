"""Prompt templates for the four review dimensions.

Each dimension has:
- A specialized SYSTEM_PROMPT with Few-Shot examples
- A build_user_prompt() function that formats the user message
"""

from __future__ import annotations

from typing import Callable

from . import bugs, security, style, performance

# Map dimension name → (system_prompt, build_user_prompt_fn)
DIMENSIONS: dict[str, tuple[str, Callable[[str, str], str]]] = {
    "bugs": (bugs.SYSTEM_PROMPT, bugs.build_user_prompt),
    "security": (security.SYSTEM_PROMPT, security.build_user_prompt),
    "style": (style.SYSTEM_PROMPT, style.build_user_prompt),
    "performance": (performance.SYSTEM_PROMPT, performance.build_user_prompt),
}

# Human-readable labels for each dimension
DIMENSION_LABELS: dict[str, str] = {
    "bugs": "🐛 Bug 检测",
    "security": "🔒 安全审查",
    "style": "🎨 代码风格",
    "performance": "⚡ 性能分析",
}

__all__ = ["DIMENSIONS", "DIMENSION_LABELS", "bugs", "security", "style", "performance"]
