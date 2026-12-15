# Learning log

Concepts, references and experiments, organized by milestone. Entries explain
why the concept matters for this project.

## M0: Python project foundations

### Tooling map (Node.js → Python, as used here)

| Node.js / TypeScript | This project | Note |
|---|---|---|
| `package.json` | `pyproject.toml` | Metadata, dependencies and tool config in one file. |
| `pnpm-lock.yaml` | `uv.lock` | Cross-platform lock; commit it. |
| `devDependencies` | `[dependency-groups] dev` | PEP 735 groups; not published with the package. |
| `engines.node` / `.nvmrc` | `requires-python` / `.python-version` | uv downloads the interpreter if missing. |
| `npm ci` | `uv sync --locked` | Fails if the lock is stale instead of rewriting it. |
| `npx` / `pnpm exec` | `uv run` | Runs inside the project venv, syncing first. |
| `node_modules/` | `.venv/` | One interpreter + packages per project. |
| `bin` field | `[project.scripts]` | Generates the `ai-sre` executable at install time. |
| `tsc --strict` | `mypy` strict | Like TS, types are erased: nothing is checked at runtime. |
| ESLint + Prettier | Ruff (lint + format) | One Rust binary; also formats code blocks in Markdown. |
| Jest/Vitest | pytest | Plain `assert`; fixtures are injected by parameter name. |

### Concepts worth knowing

- **`src/` layout + build backend.** The package is *installed* (editable) into
  `.venv`, so tests import what users would get, not whatever happens to be
  in the working directory. `uv_build` is the build backend; it is why
  `importlib.metadata.version("ai-sre")` works.
- **Single-source version.** `pyproject.toml` holds the version; code reads it
  from installed metadata (`src/ai_sre/__init__.py`), similar to reading
  `version` from `package.json`, but via the installed distribution.
- **`main(argv=None) -> int`.** Passing `argv` explicitly keeps the CLI testable
  without patching `sys.argv`; the console script passes the return value to
  `sys.exit`. argparse signals `--version`/errors by raising `SystemExit`,
  which is why tests use `pytest.raises(SystemExit)`.
- **Typing syntax.** `Sequence[str] | None` (PEP 604 unions);
  `collections.abc` types for parameters (accept the broadest type you need).
- **pytest fixtures.** `capsys` captures stdout/stderr; it is requested simply
  by naming a parameter. `pytest.CaptureFixture[str]` is its type for mypy.
- **Strictness everywhere.** pytest `strict = true` turns unknown markers,
  config typos and unexpected passes of `xfail` into errors; mypy strict
  forbids untyped functions and implicit `Any`.
- **Lockfile discipline in CI.** `UV_LOCKED=1` makes every uv command fail if
  `uv.lock` does not match `pyproject.toml`, mirroring `npm ci`.

### Experiments

1. Remove the return annotation from `main` in `src/ai_sre/cli.py` and run
   `uv run mypy`. Then do the same with `uv run python -c "import ai_sre.cli"`:
   it runs fine. Types are a static contract only, exactly as in TS.
2. Add `"httpx"` to `dependencies` by hand in `pyproject.toml` (without
   `uv add`) and run `UV_LOCKED=1 uv sync`. Observe the failure, then revert.
   This is what protects CI from an unlocked dependency change.
3. Run the following to see that the package is imported from `src/` through
   an editable install into `.venv`:

   ```sh
   uv run python -c "import ai_sre, sys; print(ai_sre.__file__, sys.prefix)"
   ```

### From the M0 review (2026-12-08)

- **Behavioral instructions vs. enforced boundaries.** `AGENTS.md` rules are
  requests to a model; MCP/connector settings remove specific tools; neither
  stops a process running as your OS user from reading your files or
  environment. Only the OS (user, VM, container) enforces that. The same split
  applies to the M1 agent: path confinement is enforced in code, not by
  prompt (ADR 0002, ROADMAP M1 criterion 3).
- **Hermetic tests.** A test that shells out inherits the developer's
  environment (here: Git's system/global/XDG excludes and `GIT_*` variables).
  `tests/test_repo_conventions.py` builds a throwaway repository and a
  controlled environment, much like resetting `process.env` and using a temp
  dir in a Vitest `beforeAll`.
- **Vacuous validation.** A check that passes on empty input proves nothing.
  The regression test first asserts that the hostile Git setup really changes
  plain Git's answer; M1 requires a root-cause report to cite at least one
  valid evidence reference, because an empty evidence list would otherwise
  pass a "all references are valid" check trivially.

Experiment: in `tests/test_repo_conventions.py`, change `_is_ignored` to pass
`os.environ` instead of `env` to `_git_check_ignore`, then run
`uv run pytest -k external`. All four regression cases fail. Revert afterwards.

### References (consulted 2026-12-08)

- uv projects and lockfiles: https://docs.astral.sh/uv/concepts/projects/
- pytest good practices and configuration: https://docs.pytest.org/
- mypy configuration: https://mypy.readthedocs.io/en/stable/config_file.html
- Ruff linter rule selection: https://docs.astral.sh/ruff/linter/
- Toolchain decision and versions: `docs/adr/0001-python-toolchain.md`

## M1: First investigation agent

Not started. Planned topics: Messages API, tool use, stop reasons, manual
agent loop, structured outputs, evidence integrity. See `docs/ROADMAP.md`.
