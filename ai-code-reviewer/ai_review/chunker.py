"""Intelligent code chunking for large files.

When a file exceeds the token limit, split it at natural boundaries
(function/class definitions) rather than arbitrary line counts.
"""

from __future__ import annotations

import re

# Patterns for detecting code boundaries in various languages
BOUNDARY_PATTERNS = [
    # Python: def, class, async def
    re.compile(r"^(def |class |async def )", re.MULTILINE),
    # JavaScript/TypeScript: function, class, export
    re.compile(r"^(function |class |export |const \w+ = \()", re.MULTILINE),
    # Go: func, type
    re.compile(r"^(func |type )", re.MULTILINE),
    # Rust: fn, struct, impl, trait
    re.compile(r"^(fn |struct |impl |trait |enum )", re.MULTILINE),
    # Java/C#: public/private class/method
    re.compile(r"^\s*(public |private |protected )", re.MULTILINE),
    # C/C++: function definitions
    re.compile(r"^\w+\s+\w+\([^)]*\)\s*\{", re.MULTILINE),
    # Generic: comment block separators
    re.compile(r"^(//|#|--|/\*\*)={3,}", re.MULTILINE),
]


def find_split_points(lines: list[str], max_lines: int) -> list[int]:
    """Find natural split points in code near max_lines intervals.

    Args:
        lines: Source code lines.
        max_lines: Target chunk size in lines.

    Returns:
        List of line indices where chunks should end (exclusive).
    """
    if len(lines) <= max_lines:
        return [len(lines)]

    split_points: list[int] = []
    cursor = 0

    while cursor < len(lines):
        target = min(cursor + max_lines, len(lines))

        if target >= len(lines):
            split_points.append(len(lines))
            break

        # Look backward from target for a natural boundary
        search_start = max(cursor, target - max_lines // 4)
        search_window = "".join(lines[search_start:target])

        best_split = target  # default: split at target

        for pattern in BOUNDARY_PATTERNS:
            for match in pattern.finditer(search_window):
                pos = search_start + match.start()
                if cursor < pos <= target:
                    # Prefer splits closer to max_lines
                    if abs(pos - target) < abs(best_split - target):
                        best_split = pos

        split_points.append(best_split)
        cursor = best_split

    return split_points


def chunk_file(content: str, max_chunk_lines: int = 500) -> list[dict]:
    """Split file content into reviewable chunks at code boundaries.

    Args:
        content: Full file content as string.
        max_chunk_lines: Maximum lines per chunk (default 500).

    Returns:
        List of dicts with keys: chunk_id, content, start_line, end_line.
    """
    lines = content.split("\n")
    if len(lines) <= max_chunk_lines:
        return [{
            "chunk_id": "1/1",
            "content": content,
            "start_line": 1,
            "end_line": len(lines),
        }]

    split_points = find_split_points(lines, max_chunk_lines)

    chunks = []
    start = 0
    for i, end in enumerate(split_points, 1):
        chunk_lines = lines[start:end]
        chunk_content = "\n".join(chunk_lines)
        chunks.append({
            "chunk_id": f"{i}/{len(split_points)}",
            "content": chunk_content,
            "start_line": start + 1,
            "end_line": end,
        })
        start = end

    return chunks
