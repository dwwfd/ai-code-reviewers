"""Configuration management for ai-code-reviewer.

Reads settings from .ai-review.toml (project-local or user-home),
with CLI arguments taking highest priority.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


def _find_config() -> Path | None:
    """Search for .ai-review.toml in current directory, then ancestors, then home."""
    cwd = Path.cwd()
    for parent in [cwd, *cwd.parents]:
        candidate = parent / ".ai-review.toml"
        if candidate.exists():
            return candidate
    home_config = Path.home() / ".ai-review.toml"
    return home_config if home_config.exists() else None


@dataclass
class ReviewConfig:
    """Configuration for a single review run."""

    # Model settings
    model: str = "deepseek-chat"
    api_key: str = field(default_factory=lambda: os.getenv("DEEPSEEK_API_KEY", ""))
    base_url: str = "https://api.deepseek.com"

    # Review dimensions
    dimensions: list[str] = field(
        default_factory=lambda: ["bugs", "security", "style", "performance"]
    )

    # File filtering
    include_patterns: list[str] = field(default_factory=list)
    ignore_patterns: list[str] = field(
        default_factory=lambda: [
            "*.pyc", "__pycache__", ".git", "node_modules", ".venv",
            "*.min.js", "*.min.css", "package-lock.json", "*.lock",
            "*.svg", "*.png", "*.jpg", "*.ico", "*.woff*",
        ]
    )
    max_file_lines: int = 3000  # split files larger than this

    # Output
    format: str = "terminal"  # terminal | markdown | json
    output: str | None = None  # output file path

    # Advanced
    max_retries: int = 3
    timeout: int = 120
    verbose: bool = False

    @classmethod
    def from_toml(cls, path: Path | None = None) -> dict[str, Any]:
        """Load config from toml file, return overrides as dict."""
        path = path or _find_config()
        if path is None:
            return {}

        try:
            import tomllib  # Python 3.11+
        except ImportError:
            try:
                import tomli as tomllib  # type: ignore[no-redef]
            except ImportError:
                return {}

        with open(path, "rb") as f:
            data = tomllib.load(f)
        return data.get("tool", {}).get("ai-review", {})

    @classmethod
    def build(cls, cli_overrides: dict[str, Any] | None = None) -> ReviewConfig:
        """Build config: defaults ← toml file ← CLI args (ascending priority)."""
        kwargs: dict[str, Any] = {}
        toml_data = cls.from_toml()

        # Apply toml overrides
        for key in (
            "model", "dimensions", "ignore_patterns", "include_patterns",
            "max_file_lines", "max_retries", "timeout",
        ):
            if key in toml_data:
                kwargs[key] = toml_data[key]

        # Apply CLI overrides (highest priority)
        if cli_overrides:
            for key, value in cli_overrides.items():
                if value is not None:
                    kwargs[key] = value

        return cls(**kwargs)
