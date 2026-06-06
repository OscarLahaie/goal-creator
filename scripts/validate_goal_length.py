#!/usr/bin/env python3
"""Validate that a Codex goal is shorter than the configured character limit."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


DEFAULT_LIMIT = 4000


def read_goal(args: argparse.Namespace, parser: argparse.ArgumentParser) -> str:
    if args.file:
        return Path(args.file).read_text(encoding="utf-8")
    if args.text:
        return " ".join(args.text)
    if not sys.stdin.isatty():
        return sys.stdin.read()
    parser.error("provide goal text, --file, or stdin")
    raise AssertionError("unreachable")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate that a Codex goal is fewer than the character limit."
    )
    parser.add_argument(
        "text",
        nargs="*",
        help="Goal text. Multiple arguments are joined with spaces.",
    )
    parser.add_argument(
        "--file",
        help="Read goal text from a UTF-8 file.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=DEFAULT_LIMIT,
        help=f"Exclusive character limit. Default: {DEFAULT_LIMIT}.",
    )
    args = parser.parse_args()

    goal = read_goal(args, parser)
    count = len(goal)

    if args.limit <= 0:
        print("error: --limit must be positive", file=sys.stderr)
        return 2

    if count < args.limit:
        remaining = args.limit - count - 1
        print(f"OK: {count} characters; {remaining} remaining before {args.limit}.")
        return 0

    over = count - args.limit + 1
    print(
        f"INVALID: {count} characters; goal must be fewer than {args.limit} "
        f"characters ({over} over).",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
