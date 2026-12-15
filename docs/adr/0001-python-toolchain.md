# 0001. Python toolchain

- Status: Accepted
- Date: 2026-12-08

## Context

M0 needs a reproducible Python environment, linting, formatting, type checking,
tests and CI. The project is an application (not a library), will add native
extension dependencies in later milestones, and must stay simple.

## Decision

| Concern | Choice | Version (locked) |
|---|---|---|
| Python | 3.14 (`requires-python = ">=3.14"`, `.python-version = 3.14`) | 3.14.x |
| Environment / dependencies | uv, `uv.lock` committed, `uv_build` backend, `src/` layout | uv 0.13.13 |
| Lint + format | Ruff, explicit rules `E, F, I, UP, B, SIM` | ruff 0.17.6 |
| Tests | pytest, native `[tool.pytest]` table, `strict = true` | pytest 9.2.0 |
| Type checking | mypy `strict = true` + `warn_unreachable` on `src` and `tests` | mypy 2.4.1 |
| CLI | standard-library `argparse` | n/a |
| Runtime dependencies | none in M0 | n/a |

uv version control: `[tool.uv] required-version = ">=0.13.13,<0.14"` stops
older uv versions locally; CI installs exactly 0.13.13. The local uv was
deliberately upgraded from 0.11.27 to 0.13.13 on 2026-12-08 (user-level
binaries only) so that local, CI and current documentation agree.

## Alternatives considered

- **Python 3.15** (released 2026-10-09): too new; the Anthropic SDK and
  pydantic-core did not yet declare 3.15 support (PyPI, 2026-12-08), and later
  milestones add native-extension dependencies that tend to lag.
- **Python 3.13**: already security-fix-only.
- **ty** (1.0.0 released 2026-12-01): promising and consistent with the Astral
  toolchain, but one week past 1.0, with minor releases that may add
  diagnostics, and Pydantic support could not be verified. Revisit in M2.
- **pyright**: capable, but its PyPI package wraps a Node download; the editor
  (Pylance) already provides pyright-style feedback.
- **Typer/Click**: unjustified for a single flag; revisit when the CLI grows.

## Consequences

- Support policy: Python 3.14 is the tested and recommended development
  baseline (`.python-version`, CI). `requires-python = ">=3.14"` is a lower
  bound, not a claim that newer versions are tested. Newer versions are not
  known to be incompatible, but they remain unverified until deliberately
  adopted and tested. No upper bound is set: there is no concrete
  incompatibility, and an upper bound would block installs on newer
  interpreters for no demonstrated reason. Add one only for a concrete,
  recorded incompatibility.
- One Python version in CI; upgrading to 3.15 is a deliberate, recorded change.
- uv 0.13.0 made Python 3.15 its default when no version is pinned; the
  `.python-version` file keeps the project on 3.14.
- Local and CI may differ at the Python patch level (local system 3.14.4, CI
  uses the uv-managed 3.14.x). CI prints the versions it uses.
- Ruff 0.17 also formats Python code blocks inside Markdown files.
- mypy and the editor's checker may occasionally disagree; mypy is the gate.

## References (consulted 2026-12-08)

- Python release status: https://devguide.python.org/versions/
- uv docs (projects, build backend, `required-version`) via Context7
  `/astral-sh/uv`; changelogs for 0.12.0 and 0.13.0 in the uv repository.
- Ruff rule selection guidance: https://docs.astral.sh/ruff/linter/ (via Context7)
- pytest 9 native TOML configuration and `strict`: https://docs.pytest.org/ (via Context7)
- mypy strict configuration: https://mypy.readthedocs.io/en/stable/config_file.html
- ty versioning policy: https://docs.astral.sh/ty/reference/versioning/
- setup-uv inputs: https://github.com/astral-sh/setup-uv (v10.4.2)
- PyPI metadata for anthropic 2.18.0, pydantic-core 2.50.5, mypy 2.4.1,
  ruff 0.17.6, pytest 9.2.0, ty 1.3.0.
