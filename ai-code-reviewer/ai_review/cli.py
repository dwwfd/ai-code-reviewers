"""CLI entry point for ai-code-reviewer.

Usage:
    ai-review                      # review current directory
    ai-review ./src                # review a directory
    ai-review app.py               # review a single file
    ai-review --diff               # review git diff vs HEAD
    ai-review --diff main          # review diff vs main branch
    ai-review --pr <url>           # review a GitHub PR
    ai-review -o report.md         # output to file
    ai-review --format json        # JSON output
"""

from __future__ import annotations

import sys

import click
from dotenv import load_dotenv, find_dotenv

from .config import ReviewConfig
from .git_reader import get_review_targets, read_github_pr
from .reviewer import Reviewer
from .reporter import print_terminal, print_markdown, print_json

load_dotenv(find_dotenv(usecwd=True))


@click.command()
@click.argument("path", required=False, default=None)
@click.option(
    "--diff", "-d",
    default=None,
    is_flag=False,
    flag_value="HEAD",
    help="Review git diff. --diff for HEAD, --diff=<ref> for specific ref.",
)
@click.option(
    "--pr",
    default=None,
    help="Review a GitHub PR by URL.",
)
@click.option(
    "--cached", is_flag=True,
    help="Review staged changes only.",
)
@click.option(
    "--output", "-o",
    default=None,
    help="Save report to file.",
)
@click.option(
    "--format", "-f",
    "output_format",
    type=click.Choice(["terminal", "markdown", "json"]),
    default="terminal",
    help="Output format.",
)
@click.option(
    "--model", "-m",
    default=None,
    help="Model to use (default: deepseek-chat).",
)
@click.option(
    "--ignore", "-i",
    multiple=True,
    help="Glob patterns to ignore (repeatable).",
)
@click.option(
    "--dimensions",
    default=None,
    help="Review dimensions: bugs,security,style,performance",
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="Verbose output.",
)
@click.version_option(version="1.0.0", prog_name="ai-code-reviewer")
def main(
    path: str | None,
    diff: str | None,
    pr: str | None,
    cached: bool,
    output: str | None,
    output_format: str,
    model: str | None,
    ignore: tuple[str, ...],
    dimensions: str | None,
    verbose: bool,
) -> None:
    """
    AI Code Reviewer — catch bugs, security issues, and
    anti-patterns before they merge.

    Examples:
      ai-review                   Review current directory
      ai-review ./src             Review a directory
      ai-review app.py            Review a single file
      ai-review --diff            Review uncommitted changes
      ai-review --diff main       Review changes vs main
      ai-review --pr https://github.com/owner/repo/pull/123
      ai-review -o report.md      Save to file
      ai-review -f json           JSON output
    """
    # Build config
    cli_overrides: dict = {
        "model": model,
        "format": output_format,
        "output": output,
        "verbose": verbose,
    }
    if ignore:
        cli_overrides["ignore_patterns"] = list(ignore)
    if dimensions:
        cli_overrides["dimensions"] = [
            d.strip() for d in dimensions.split(",")
        ]

    config = ReviewConfig.build(cli_overrides)

    # Collect files based on mode
    if verbose:
        click.echo("[scan] Collecting files...")

    try:
        if pr:
            files = read_github_pr(pr, config)
        else:
            # Resolve diff target
            diff_target: str | None = None
            if cached:
                diff_target = "--cached"
            elif diff is not None:
                diff_target = diff if diff != "HEAD" else "HEAD"
            files = get_review_targets(diff_target, path, config)
    except ValueError as e:
        click.echo(f"[ERROR] {e}", err=True)
        sys.exit(1)
    except RuntimeError as e:
        click.echo(f"[ERROR] {e}", err=True)
        sys.exit(1)

    if not files:
        click.echo("[WARN] No reviewable code files found.")
        click.echo("       Use --diff, --pr, or specify a path.")
        return

    if verbose:
        total_lines = sum(f.lines for f in files)
        click.echo(f"       {len(files)} files, {total_lines} lines")

    # Run review
    reviewer = Reviewer(config)
    results = reviewer.review_all(files)

    # Output
    if output_format == "json":
        print_json(results, output)
    elif output_format == "markdown":
        md = print_markdown(results, output)
        if output is None:
            click.echo(md)
    else:
        print_terminal(results)
        if output:
            print_markdown(results, output)


if __name__ == "__main__":
    main()
