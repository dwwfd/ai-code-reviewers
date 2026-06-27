"""Streaming output for real-time review progress."""

from __future__ import annotations


class StreamPrinter:
    """Print streaming progress for long-running reviews."""

    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.current_file = ""
        self.current_dim = ""

    def start_file(self, index: int, total: int, file_path: str, lines: int,
                   dimensions: int) -> None:
        """Called when starting to review a file."""
        self.current_file = file_path
        if self.verbose:
            short = _short(file_path, 50)
            print(f"\n[{index}/{total}] {short} ({lines} lines, "
                  f"{dimensions} dimensions)")

    def start_dimension(self, dim: str, label: str) -> None:
        """Called when starting a dimension review."""
        self.current_dim = dim
        if self.verbose:
            print(f"  {label} ...", end=" ", flush=True)

    def end_dimension(self, findings: int, tokens: int, elapsed: float) -> None:
        """Called when a dimension review completes."""
        if self.verbose:
            print(f"({findings} findings, {tokens} tokens, {elapsed:.1f}s)")

    def end_file(self, total_findings: int, total_tokens: int,
                 cost: float) -> None:
        """Called when finishing a file review."""
        if self.verbose:
            print(f"  => {total_findings} findings, {total_tokens} tokens, "
                  f"${cost:.4f}")

    def chunk(self, chunk_id: str, lines: int) -> None:
        """Called when reviewing a chunk of a large file."""
        if self.verbose:
            print(f"    [chunk {chunk_id}] ({lines} lines)")

    def error(self, message: str) -> None:
        """Called on non-fatal errors."""
        print(f"  [WARN] {message}")


def _short(text: str, max_len: int) -> str:
    if len(text) <= max_len:
        return text
    return "..." + text[-(max_len - 3):]
