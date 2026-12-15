# Progress

## Current milestone: M1 (Planned: planning not started)

Next steps (planning only; no implementation before the plan is approved):
model/effort selection, Claude API skill and Claude Platform docs MCP review,
scenario design with evaluator-only data separation, evidence ledger design,
live-evaluation budget approval. See `docs/ROADMAP.md`.

## M0: Project foundations (Done, 2026-12-15)

Repository: https://github.com/pedropereiraassis/ai-sre (public, by intent).
Default branch `main`; initial commit `93e5658` ("chore: bootstrap AI SRE
project"). Independent engineering review (Codex): completed successfully
after the corrections recorded below.

### Hosted CI

| Field | Value |
|---|---|
| Run | [49565643177](https://github.com/pedropereiraassis/ai-sre/actions/runs/49565643177) (workflow `CI`, job `checks`) |
| Trigger | `push` to `main`, commit `93e5658` |
| Result | success; every step passed (lint, format check, type check, tests) |
| Duration | 20 s (2026-12-15 14:39:42 → 14:40:02 UTC) |
| Toolchain | uv 0.13.13, CPython 3.14.10 (uv-managed) |
| Tests | 24 passed |

Local development used CPython 3.14.4; CI used 3.14.10. Both pass, so the
patch-level difference is known and harmless at this point.

### Acceptance criteria

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | `uv sync --locked` on a clean checkout; `uv.lock`, `.python-version` committed | Met | Both tracked; CI synced a fresh checkout with `UV_LOCKED=1`. |
| 2 | `uv run ai-sre --version` prints the version | Met | Prints `ai-sre 0.1.0` (local). |
| 3 | `ruff check`, `ruff format --check`, `mypy` strict, `pytest` pass | Met | Locally and in hosted CI. |
| 4 | Tests need no network or credentials; no runtime dependencies | Met | `dependencies = []`; tests only run local `git`. |
| 5 | CI: locked deps, pinned actions, read-only permissions, no secrets | Met | `ci.yml`; hosted run succeeded. |
| 6 | `AGENTS.md`, `CLAUDE.md`, product docs and ADRs exist and agree | Met | Two independent review passes; corrections below. |
| 7 | Instruction-consistency tests pass; manual check in both clients recorded | Met, with gaps | Tests pass; manual results below (some metadata not recorded). |
| 8 | `.gitignore` excludes secrets, not synthetic fixtures or example configs | Met | Hermetic tests, including external-exclude regression cases. |

### Manual instruction-loading verification

Performed by the owner in fresh sessions, completed by 2026-12-15 (exact
date not recorded). Both agents were asked to answer without using tools or
reading files; neither did, and both summaries were consistent with
`AGENTS.md`. Agent summaries were not copied into the repository.

| Client | Version | Session type | Project instructions mode (Claude Code) | Permission / approval, sandbox, trust | Check | Result |
|---|---|---|---|---|---|---|
| Claude Code | not recorded | not recorded | not recorded | not recorded | Project rules loaded (`CLAUDE.md` → `AGENTS.md`) | Pass |
| Codex | not recorded | not recorded | n/a | not recorded | Project `AGENTS.md` rules loaded | Pass |

Not separately reported: the duplicate-instruction question and
`learning-review` skill visibility. Because the Claude Code instruction mode
was not recorded, this result is known to hold only for whatever mode was
active; the default (`claude-md-or-agents-md`) is the one this project
relies on. Re-run with full metadata when `AGENTS.md` changes significantly.

### Known limitations (carried forward)

- Project settings reduce access to some integrations but provide no
  enforced filesystem or environment isolation (ADR 0002).
- `disableClaudeAiConnectors` is untested in cloud and desktop-app sessions;
  the documentation says the project setting does not cover them.
- Whether `@AGENTS.md` is expanded under Claude Code's `claude-md` mode is
  not stated by the documentation (unverified).
- CI workflow not linted with actionlint.
- Python versions newer than 3.14 are untested (ADR 0001).
- Symlinked skill on Windows checkouts is untested (ADR 0002).

### What was done

- Packaged project: `src/ai_sre/` with `ai-sre --version`; no runtime deps.
- Dev tooling locked: ruff 0.17.6, pytest 9.2.0, mypy 2.4.1; uv 0.13.13.
- CI workflow: pinned action SHAs (checkout v7.0.1, setup-uv v10.4.2),
  `contents: read`, exact uv 0.13.13, `UV_LOCKED=1`, no secrets.
- `AGENTS.md` (canonical), `CLAUDE.md` (`@AGENTS.md`), `learning-review`
  skill shared via symlink, repository-convention tests.
- Integration restrictions (not isolation; see ADR 0002):
  `.claude/settings.json` (verified in a terminal session: claude.ai
  connectors dropped) and `.codex/config.toml` (verified in an isolated
  profile; see below).
- Docs: README, PRODUCT, ROADMAP, ARCHITECTURE, LEARNING, ADR 0001–0002.

### Review corrections (2026-12-08)

Independent Codex review verdict: "ready after minor corrections". Each
finding was reproduced or confirmed before changing anything.

1. **Unsafe MCP verification instruction (High).** Removed a
   `codex mcp list` step: it prints server configuration, which can include
   credentials. Replaced by the isolated-profile record below and a warning
   in README and ADR 0002.
2. **Isolation claims (Medium).** README, ADR 0002, ARCHITECTURE and
   `AGENTS.md` now distinguish prompt-based rules, project MCP/connector
   configuration, trust-dependent configuration, and enforced isolation
   (none).
3. **Environment-dependent `.gitignore` tests (Low).** Reproduced with a
   temporary `GIT_CONFIG_GLOBAL` whose excludes file contained `*.log` and
   `*.jsonl` (2 failures). The checks now run in a temporary repository with
   system, global, XDG, `GIT_*` and repo-local excludes neutralized. A
   parametrized regression test injects an exclude-everything rule through
   each external source and first asserts that plain Git *is* affected, so
   it cannot pass vacuously. Making the helper non-hermetic again fails all
   four cases.
4. **Instruction-loading claim (Low).** ADR 0002 qualifies "loaded once" to
   sessions that load the project `CLAUDE.md` and separates documented
   behavior, observations and assumptions.
5. **Python support policy.** 3.14 is the tested and recommended baseline;
   newer versions are unverified, not known-incompatible. `requires-python =
   ">=3.14"` kept (README, ADR 0001).
6. **M1 acceptance criteria.** Roadmap only: non-empty valid evidence for a
   root-cause claim; reference validation separate from correctness;
   3 + 3 opt-in live smoke runs with all outcomes, tokens and estimated costs.
7. **Heading-overlap heuristic.** Removed; semantic duplication is checked in
   code review.
8. **README verification commands.** Non-mutating and identical to CI;
   `ruff format .` documented separately.

### Follow-up review corrections (2026-12-15, documentation only)

The follow-up review independently confirmed all checks and resolved six of
eight findings. The remaining two were confirmed against the live Claude
Code docs and fixed:

1. **`disableClaudeAiConnectors` scope.** It turns off only connectors
   Claude Code fetches itself; cloud-host connectors stay available;
   desktop-app local and SSH sessions need it from managed settings; it is
   not an isolation boundary (README, ADR 0002, ARCHITECTURE).
2. **Instruction-loading modes.** ADR 0002 describes the default
   `claude-md-or-agents-md` and the `claude-md-and-agents-md`, `claude-md`
   and `managed-only` modes; the manual procedure records the Project
   instructions mode separately from the permission mode.

### Codex trust-dependent override: isolated verification

| Field | Value |
|---|---|
| Date | 2026-12-08 |
| Client | Codex CLI 0.174.0 |
| Method | `env -i PATH=… HOME=<tmp> CODEX_HOME=<tmp>/codex-home <codex binary> mcp list --json`, run from the project root. The temporary `config.toml` defined only an inert, credential-free `[mcp_servers.atlassian]` with `command = "true"`. The binary was invoked directly so that no shell alias or wrapper could drop the `CODEX_HOME` override. |
| Untrusted (no `[projects]` entry) | `atlassian`: `"enabled": true` (project config ignored) |
| Trusted (`trust_level = "trusted"` for the project path) | `atlassian`: `"enabled": false` (project config applied) |
| Not checked | Trust state of the owner's real Codex profile (deliberately not inspected). |

### Manual instruction-loading check (credential-safe procedure)

Re-run when `AGENTS.md` changes significantly. General rules:

- Do **not** run `codex mcp list`, `claude mcp list`/`get`, `/mcp`, or any
  command that prints MCP, connector or account configuration.
- Ask the agent **not to use tools**. If it reads `AGENTS.md` from disk, the
  check passes regardless of whether the file was loaded as instructions.
- Record only pass/fail and short notes in the log. Do not paste the agent's
  summary verbatim: it may quote global, work-related instructions, which
  must not enter this repository.
- Start each session from the repository root in a normal interactive
  terminal session: no `--bare`, no `CLAUDE_CODE_DISABLE_CLAUDE_MDS`, and no
  `claudeMdExcludes` in your settings.

**Claude Code** (fresh session, `claude` in the repository root):

1. Note `claude --version` and the permission mode shown in the session.
2. Run `/config` and note the **Project instructions** value separately
   (expected: the default, `claude-md-or-agents-md`). Read only that field;
   close the panel without changing anything. If it is `managed-only`, stop:
   project instructions cannot load in that mode; record it as such.
3. Run `/memory` and confirm the project `CLAUDE.md` is listed.
4. Prompt: *"Without using any tools, list the project rules you received
   for this repository in at most ten bullets, and say whether any project
   instruction appears to have been provided more than once."* Pass if the
   bullets match `AGENTS.md` and nothing is reported as duplicated.
5. Prompt: *"Without using any tools, which project skills are available to
   you?"* Pass if `learning-review` is listed.

**Codex** (fresh session, `codex` in the repository root, project trusted):

1. Note `codex --version`, the approval policy and sandbox mode, and whether
   Codex reports the project as trusted. If it shows a trust prompt, accept
   it and note that.
2. Prompt: *"Without running any commands or reading files, list the
   project rules you received for this repository in at most ten bullets.
   Also state whether you received any global instructions, without quoting
   them."* Pass if the bullets match `AGENTS.md` and it reports the project
   instructions as separate from global ones.
3. Prompt: *"Without running any commands or reading files, which skills are
   available to you?"* Pass if `learning-review` is listed.
