# ai-sre

A self-hosted, read-only AI SRE agent for evidence-based incident
investigation, built as a personal AI engineering learning project.

> **Status: M0 (foundations) complete; M1 (first investigation agent) is
> next, in planning.** No investigation capability exists yet.
> See [docs/PROGRESS.md](docs/PROGRESS.md).

## Requirements

- [uv](https://docs.astral.sh/uv/) 0.13.13 or newer within 0.13.x
  (enforced by `[tool.uv] required-version`).
- Python 3.14, the tested and recommended development baseline, pinned in
  `.python-version` (uv downloads it automatically if missing). Package
  metadata says `requires-python = ">=3.14"`: newer versions are not known to
  be incompatible, but they are unverified until deliberately adopted and
  tested (ADR 0001).

## Development

```sh
uv sync --locked            # create .venv with exact locked dependencies
uv run ai-sre --version     # run the CLI

# verification (non-mutating; same checks as CI)
uv run pytest               # tests (offline, no credentials)
uv run ruff check .         # lint
uv run ruff format --check .  # formatting check
uv run mypy                 # type check (strict)
```

To apply formatting changes, run `uv run ruff format .`.

CI (`.github/workflows/ci.yml`) runs the same checks with `UV_LOCKED=1`.

## Repository layout

```
src/ai_sre/        package (CLI entry point in cli.py)
tests/             pytest suite, including repository-convention tests
docs/              product, roadmap, architecture, learning, progress, ADRs
AGENTS.md          canonical instructions for coding agents
CLAUDE.md          imports AGENTS.md for Claude Code
.agents/skills/    shared agent skills (symlinked into .claude/skills/)
```

## Documentation

- [Product](docs/PRODUCT.md): vision, goals, non-goals
- [Roadmap](docs/ROADMAP.md): milestones and acceptance criteria
- [Architecture](docs/ARCHITECTURE.md): what is implemented
- [Learning log](docs/LEARNING.md): concepts, references, experiments
- [Progress](docs/PROGRESS.md): current status and next steps
- [ADRs](docs/adr/README.md): decisions and trade-offs

## Working with coding agents

Claude Code and Codex share `AGENTS.md`. Project-level settings **reduce**
access to specific work integrations; they do not isolate this project from
professional resources or credentials (details in ADR 0002):

- *Behavioral (prompt) rules:* `AGENTS.md` tells agents not to access work
  systems. The model is asked to comply; nothing enforces it.
- *Project MCP/connector configuration:* `.claude/settings.json` turns off
  the claude.ai connectors Claude Code fetches itself (terminal and IDE
  sessions). It does not affect connectors a cloud host delivers, and in
  desktop-app local and SSH sessions the setting only applies from managed
  settings. `.codex/config.toml` disables one global MCP server. Other
  user-level servers and tools remain available.
- *Trust-dependent:* `.codex/config.toml` applies only once the project is
  trusted in Codex (accept its first-run prompt); otherwise it is ignored.
- *Enforced filesystem/environment isolation:* none. Agents run as your OS
  user and can reach your home directory, global configuration, environment
  and credential files, subject only to each client's own permission and
  sandbox settings.

Stronger separation requires a separately provisioned, credential-free
personal development environment (for example a dedicated OS user, VM or
container). Never verify MCP configuration with `codex mcp list` against
your real profile: it can print credentials (see ADR 0002).
