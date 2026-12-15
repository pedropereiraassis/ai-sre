"""Command-line entry point for ai-sre."""

import argparse
from collections.abc import Sequence

from ai_sre import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ai-sre",
        description="Read-only AI SRE agent for evidence-based incident investigation.",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code.

    ``argv`` defaults to ``sys.argv[1:]`` (argparse behavior), which keeps the
    function directly callable from tests. The console script declared in
    pyproject.toml passes the return value to ``sys.exit``.
    """
    parser = build_parser()
    parser.parse_args(argv)
    # No subcommands exist yet (investigation arrives in M1).
    parser.print_help()
    return 0
