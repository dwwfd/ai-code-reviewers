"""Read code from git repos: diffs, files, directories.

Handles three modes:
  - `--diff`: staged + unstaged changes
  - `--diff <commit>`: diff against a specific commit
  - `--path <dir/file>`: scan files directly (no git required)
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .config import ReviewConfig


# Extensions we consider "code" for review
CODE_EXTENSIONS: set[str] = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java",
    ".c", ".cpp", ".h", ".hpp", ".cs", ".rb", ".php", ".swift",
    ".kt", ".scala", ".sh", ".bash", ".zsh", ".sql", ".yaml",
    ".yml", ".toml", ".json", ".tf", ".dockerfile", ".makefile",
}


@dataclass
class FileInfo:
    """Metadata about a file to review."""

    path: str          # relative path
    content: str       # full file content (or diff hunk)
    is_diff: bool      # True if this is a diff, False if full file
    lines: int         # line count


def _run_git(*args: str, cwd: Path | None = None) -> str:
    """Run a git command and return stdout. Raises on failure."""
    result = subprocess.run(
        ["git", *args],
        capture_output=True,
        text=True,
        cwd=cwd or Path.cwd(),
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def _is_code_file(path: Path, config: "ReviewConfig") -> bool:
    """Check if a file should be reviewed."""
    name = path.name.lower()
    ext = path.suffix.lower()

    # Check ignore patterns first
    for pattern in config.ignore_patterns:
        if path.match(pattern):
            return False

    # Check include patterns if specified
    if config.include_patterns:
        return any(path.match(p) for p in config.include_patterns)

    # Default: match known code extensions
    if ext in CODE_EXTENSIONS:
        return True
    # Special filenames without extensions
    if name in ("dockerfile", "makefile", "justfile", "jenkinsfile"):
        return True

    return False


def read_git_diff(
    target: str | None = None,
    config: "ReviewConfig | None" = None,
) -> list[FileInfo]:
    """
    Read git diff for review.

    Args:
        target: None for unstaged+staged, a commit ref to diff against,
                or '--cached' for staged only.
        config: Review config for filtering.
    """
    from .config import ReviewConfig
    if config is None:
        config = ReviewConfig()

    args = ["diff", "--unified=3"]
    if target is None:
        args.append("HEAD")  # all changes vs HEAD
    elif target == "--cached":
        pass  # staged only
    else:
        args.append(target)

    # Also include untracked files
    try:
        diff_output = _run_git(*args)
    except RuntimeError:
        diff_output = ""

    files: list[FileInfo] = []
    if diff_output.strip():
        files.append(FileInfo(
            path="git diff",
            content=diff_output,
            is_diff=True,
            lines=diff_output.count("\n"),
        ))

    return files


def read_files_from_path(
    path: Path,
    config: "ReviewConfig | None" = None,
) -> list[FileInfo]:
    """
    Read files from a directory or single file path for review.

    Args:
        path: File or directory to scan.
        config: Review config for filtering and limits.
    """
    from .config import ReviewConfig
    if config is None:
        config = ReviewConfig()

    path = path.resolve()
    files: list[FileInfo] = []

    if path.is_file():
        if _is_code_file(path, config):
            content = _read_file_safe(path, config)
            if content:
                files.append(FileInfo(
                    path=str(path),
                    content=content,
                    is_diff=False,
                    lines=content.count("\n"),
                ))
        return files

    # Directory: walk and collect
    for file_path in sorted(path.rglob("*")):
        if not file_path.is_file():
            continue
        if not _is_code_file(file_path, config):
            continue
        content = _read_file_safe(file_path, config)
        if content:
            files.append(FileInfo(
                path=str(file_path),
                content=content,
                is_diff=False,
                lines=content.count("\n"),
            ))

    return files


def _read_file_safe(filepath: Path, config: "ReviewConfig") -> str | None:
    """Read file content safely, respecting max_file_lines."""
    try:
        with open(filepath, encoding="utf-8", errors="replace") as f:
            lines_list = f.readlines()
    except (OSError, PermissionError):
        return None

    total_lines = len(lines_list)
    if total_lines > config.max_file_lines:
        # Truncate with marker
        lines_list = lines_list[: config.max_file_lines]
        lines_list.append(
            f"\n# ... (truncated, {total_lines - config.max_file_lines} "
            f"more lines)\n"
        )

    return "".join(lines_list)


def read_github_pr(pr_url: str, config: "ReviewConfig | None" = None) -> list[FileInfo]:
    """
    Download a GitHub PR diff for review.

    Supports formats:
      - https://github.com/owner/repo/pull/123
      - https://github.com/owner/repo/pull/123.diff

    Uses the .diff endpoint (no authentication needed for public repos).
    """
    from urllib import request

    if config is None:
        from .config import ReviewConfig
        config = ReviewConfig()

    # Normalize URL to .diff format
    pr_url = pr_url.rstrip("/")
    if not pr_url.endswith(".diff"):
        # Extract owner/repo/pull/number
        import re
        match = re.match(
            r"https?://github\.com/([^/]+/[^/]+)/pull/(\d+)",
            pr_url,
        )
        if not match:
            raise ValueError(
                f"Invalid GitHub PR URL: {pr_url}\n"
                f"Expected: https://github.com/owner/repo/pull/123"
            )
        repo_path = match.group(1)
        pr_number = match.group(2)
        pr_url = f"https://github.com/{repo_path}/pull/{pr_number}.diff"

    # Download diff
    if config.verbose:
        print(f"  Downloading PR diff: {pr_url}")

    req = request.Request(pr_url, headers={"User-Agent": "ai-code-reviewer"})
    with request.urlopen(req, timeout=30) as resp:
        diff_content = resp.read().decode("utf-8", errors="replace")

    if not diff_content.strip():
        return []

    return [FileInfo(
        path=f"PR: {pr_url}",
        content=diff_content,
        is_diff=True,
        lines=diff_content.count("\n"),
    )]


def get_review_targets(
    diff: str | None,
    path: str | None,
    config: "ReviewConfig | None" = None,
) -> list[FileInfo]:
    """
    Main entry point: collect all files to review based on CLI args.

    Args:
        diff: Git diff target (None, commit ref, or '--cached').
        path: File or directory path.
        config: Review config.

    Returns:
        List of FileInfo objects ready for review.
    """
    from .config import ReviewConfig
    if config is None:
        config = ReviewConfig()

    results: list[FileInfo] = []

    if diff is not None:
        results.extend(read_git_diff(diff if diff else None, config))

    if path is not None:
        results.extend(read_files_from_path(Path(path), config))

    # If neither specified, default to current directory
    if diff is None and path is None:
        results.extend(read_files_from_path(Path.cwd(), config))

    return results
