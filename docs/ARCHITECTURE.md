# Architecture

This document describes **only what is implemented**. Planned designs live in
`docs/ROADMAP.md` and ADRs.

## Current state (M0)

There is no investigation agent yet. The repository contains a minimal,
installable Python package with a CLI, plus tooling and agent configuration.

```
ai-sre (console script, declared in pyproject.toml)
  -> ai_sre.cli:main(argv)          argparse; --version; prints help
       -> ai_sre.__version__        read from installed package metadata
```

| Path | Responsibility |
|---|---|
| `src/ai_sre/__init__.py` | Package marker; exposes `__version__` from distribution metadata (single source: `pyproject.toml`). |
| `src/ai_sre/cli.py` | Argument parsing and the `main(argv) -> int` entry point. |
| `tests/test_cli.py` | CLI behavior and console-script wiring. |
| `tests/test_repo_conventions.py` | Shared-instruction, skill and `.gitignore` guarantees (ADR 0002); Git checks run in a hermetic temporary repository. |

Runtime dependencies: none.

## Development environment

```
pyproject.toml ──> uv (0.13.13) ──> uv.lock ──> .venv (Python 3.14)
                                         └──> ruff, mypy, pytest (dev group)
.github/workflows/ci.yml: same commands, exact uv version, UV_LOCKED=1
```

## Agent configuration (development tooling, not product)

```
AGENTS.md  <── Codex reads directly (after global ~/.codex/AGENTS.md)
    ^
    └── CLAUDE.md: "@AGENTS.md"  <── Claude Code

.agents/skills/learning-review/   <── Codex
    ^
    └── .claude/skills/learning-review (relative symlink)  <── Claude Code

.claude/settings.json   disableClaudeAiConnectors (only connectors Claude Code fetches itself)
.codex/config.toml      disables the global atlassian MCP server (trusted projects only)
```

These settings reduce access to specific integrations; they are not an
enforced security boundary (no filesystem or environment isolation).
`disableClaudeAiConnectors` does not cover connectors delivered by a cloud
host, and in desktop-app local and SSH sessions it applies only from managed
settings (ADR 0002).

See ADR 0001 (toolchain) and ADR 0002 (shared instructions, isolation scope).
