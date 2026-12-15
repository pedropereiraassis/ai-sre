# Progress

## Current milestone: M0 (In progress: closing; manual checks and hosted CI pending)

Independent engineering review (Codex): **completed successfully**, subject
to two final documentation corrections, applied 2026-12-15 (see below). No
further review cycle is planned unless a significant issue is found. M0
closes once the pending manual checks and the hosted CI run below are
performed and recorded.

Branch: `m0-bootstrap` (unborn; no commits yet). `main` is also unborn.

### Done (verified locally, 2026-12-08)

- uv upgraded locally 0.11.27 → 0.13.13 (user-level binaries only).
- Packaged project: `src/ai_sre/` with `ai-sre --version`; no runtime deps.
- Dev tooling locked: ruff 0.17.6, pytest 9.2.0, mypy 2.4.1 (Python 3.14.4).
- Checks pass: `ruff check`, `ruff format --check`, `mypy` (strict),
  `pytest`, also with `UV_LOCKED=1` as in CI.
- CI workflow: pinned action SHAs (checkout v7.0.1, setup-uv v10.4.2),
  `contents: read`, exact uv 0.13.13, no secrets. YAML parsed successfully.
- `AGENTS.md` (canonical), `CLAUDE.md` (`@AGENTS.md`), `learning-review`
  skill shared via symlink, conventions tests.
- Integration restrictions (not isolation; see ADR 0002):
  `.claude/settings.json` (verified live in a terminal session only:
  claude.ai connectors dropped) and
  `.codex/config.toml` (verified in an isolated profile; see below).
- Docs: README, PRODUCT, ROADMAP, ARCHITECTURE, LEARNING, ADR 0001–0002.

### Codex review corrections (2026-12-08)

Independent Codex review verdict: "ready after minor corrections". Each
finding was reproduced or confirmed before changing anything.

1. **Unsafe MCP verification instruction (High).** Removed the
   `codex mcp list` step (it prints server configuration, which exposed an API
   key). Replaced by the isolated-profile record below and a warning in
   README and ADR 0002. Key rotation is handled separately by the owner.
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
4. **Instruction-loading claim (Low).** ADR 0002 now qualifies "loaded
   once" to sessions that load the project `CLAUDE.md`, names the documented
   exceptions (`--bare`, `CLAUDE_CODE_DISABLE_CLAUDE_MDS`,
   `claudeMdExcludes`), and separates documented behavior, observations and
   assumptions. The manual log now records the client mode.
5. **Python support policy.** 3.14 is the tested and recommended baseline;
   newer versions are unverified, not known-incompatible. `requires-python =
   ">=3.14"` kept (README, ADR 0001).
6. **M1 acceptance criteria.** Roadmap only: non-empty valid evidence for a
   root-cause claim; reference validation separate from correctness;
   3 + 3 opt-in live smoke runs with all outcomes, tokens and estimated costs.
7. **Heading-overlap heuristic.** Removed; semantic duplication is checked in
   code review.
8. **README verification commands.** Now non-mutating and identical to CI;
   `ruff format .` documented separately.

### Follow-up review corrections (2026-12-15, documentation only)

The follow-up review independently confirmed all checks (24 tests, including
the hermetic Git regression tests) and resolved six of eight findings. The
remaining two were confirmed against the live Claude Code docs and fixed:

1. **`disableClaudeAiConnectors` scope.** README, ADR 0002 and ARCHITECTURE
   (including its diagram) now say it turns off only connectors Claude Code
   fetches itself; cloud-host connectors stay available; desktop-app local
   and SSH sessions need it from managed settings; it is not an isolation
   boundary.
2. **Instruction-loading modes.** ADR 0002 now describes the default
   `claude-md-or-agents-md` and the `claude-md-and-agents-md`, `claude-md`
   and `managed-only` modes. The docs do not explicitly say whether the
   `@AGENTS.md` import is expanded under `claude-md` (recorded as
   unverified). The manual procedure records the Project instructions mode
   separately from the permission mode. `AGENTS.md`/`CLAUDE.md` unchanged.

### Codex trust-dependent override: isolated verification

| Field | Value |
|---|---|
| Date | 2026-12-08 |
| Client | Codex CLI 0.174.0 |
| Method | `env -i PATH=… HOME=<tmp> CODEX_HOME=<tmp>/codex-home <codex binary> mcp list --json`, run from the project root. The temporary `config.toml` defined only an inert, credential-free `[mcp_servers.atlassian]` with `command = "true"`. The binary was invoked directly because the local `codex` shell wrapper does not forward `CODEX_HOME`. |
| Untrusted (no `[projects]` entry) | `atlassian`: `"enabled": true` (project config ignored) |
| Trusted (`trust_level = "trusted"` for the project path) | `atlassian`: `"enabled": false` (project config applied) |
| Not checked | Trust state of the owner's real Codex profile (deliberately not inspected). |

### Remaining for M0

- [ ] Owner review of the corrections.
- [ ] Trust the project in Codex via its own first-run prompt (no MCP listing
      needed; the mechanism is verified above).
- [ ] Manual instruction-loading check in fresh sessions of both clients
      (procedure below; record results in the log).
- [ ] First commit(s) and creating `main` (only on explicit approval).
- [ ] First remote CI run (requires a remote; only on explicit approval).

### Manual instruction-loading check (credential-safe procedure)

General rules for this check:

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
   bullets match `AGENTS.md` (e.g. M0-only scope, read-only agent, offline
   tests, no commits without approval) and nothing is reported as
   duplicated.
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

### Manual verification log

Runtime instruction loading has **not** been verified yet.

| Date | Client + version | Session type | Project instructions mode (Claude Code) | Permission / approval, sandbox, trust | Check | Result |
|---|---|---|---|---|---|---|
| (pending) | Claude Code | | | | Loads `CLAUDE.md` → `AGENTS.md`, no duplication | |
| (pending) | Claude Code | | | | `learning-review` visible | |
| (pending) | Codex | | n/a | | Loads project `AGENTS.md` after global file | |
| (pending) | Codex | | n/a | | `learning-review` visible | |

### Unverified

- **Pending:** runtime instruction loading in both clients (manual check).
- **Pending:** hosted CI execution (requires a remote; only on approval).
- Whether `@AGENTS.md` is expanded under Claude Code's `claude-md` mode
  (not stated by the docs; the default mode is what this project relies on).
- `disableClaudeAiConnectors` in cloud and desktop-app sessions (untested;
  documented as not covered by the project setting).
- Trust state of the owner's real Codex profile.
- CI workflow not linted with actionlint.
- Python patch level in CI (uv-managed 3.14.x) may differ from local 3.14.4;
  Python versions newer than 3.14 are untested.
- Symlinked skill on Windows checkouts (see ADR 0002).

## Next: M1 planning

Model/effort selection, Claude API skill and Claude Platform docs MCP
review, scenario design with evaluator-only data separation, evidence ledger
design, live-evaluation budget approval. See `docs/ROADMAP.md`.
