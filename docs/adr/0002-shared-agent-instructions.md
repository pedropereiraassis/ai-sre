# 0002. Shared agent instructions and project isolation

- Status: Accepted
- Date: 2026-12-08

## Context

Claude Code (2.1.339) and Codex CLI (0.174.0) both develop this repository and
must follow the same rules. The owner's machine also carries global,
work-related agent configuration (issue-tracker integrations and workflow
instructions) that must not leak into this personal project. Global
configuration must not be modified.

Relevant tool behavior (from documentation consulted 2026-12-08 unless
marked otherwise):

- Codex reads `AGENTS.md` from the global Codex home, then from the project root
  down to the working directory, concatenated with later files taking
  precedence; combined size is truncated at 32 KiB by default. `@imports` are
  not documented.
- Claude Code: which instruction files load depends on its **Project
  instructions** mode (set with `/config`, or via `pluginConfigs` for
  `cc-plugin-agents-md@builtin` in user, `--settings` or managed settings;
  ignored in project and local settings). *Documented* behavior for this
  repository, which has a `CLAUDE.md` containing `@AGENTS.md`:
  - `claude-md-or-agents-md` (**default**): reads `CLAUDE.md` files, and
    `AGENTS.md` natively only when no `CLAUDE.md` exists. Here `AGENTS.md`
    arrives through the import.
  - `claude-md-and-agents-md`: reads both; an `AGENTS.md` already loaded
    through an import is skipped, so it is not read twice.
  - `claude-md`: reads `CLAUDE.md` files only. The docs recommend an
    `@AGENTS.md` import for this mode, which implies the import still
    applies, but they do not state it explicitly (*unverified*).
  - `managed-only`: project, local and user `CLAUDE.md` files and every
    `AGENTS.md` are excluded, so this project's instructions do not load.

  Independently of the mode, `--bare` skips `CLAUDE.md` discovery,
  `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1` disables all memory files, and
  `claudeMdExcludes` can skip specific files. *Assumption (not yet
  observed):* in the default mode the content appears once, not twice. The
  manual check in `docs/PROGRESS.md` records the Project instructions mode
  and the permission mode separately.
- Skills: Claude Code reads `.claude/skills/<name>/SKILL.md`; Codex reads
  `.agents/skills/<name>/SKILL.md`. Both follow symlinked skill folders and
  build on the Agent Skills format (`name`, `description` frontmatter).

## Decision

1. `AGENTS.md` is the single canonical instruction file. It contains no
   `@imports` (Codex would not expand them) and stays under 16 KiB, leaving
   room in Codex's 32 KiB budget for global files.
2. `CLAUDE.md` imports it with `@AGENTS.md`. Claude-specific additions are
   allowed below the import when justified, but must not restate or
   contradict shared sections. This is checked in code review, not by tests:
   a heading-overlap heuristic was tried and removed because it produces
   both false positives and false negatives.
3. Shared skills live in `.agents/skills/` and are exposed to Claude Code via
   relative symlinks in `.claude/skills/`. Frontmatter uses only one-line
   `name` and `description` fields.
4. `tests/test_repo_conventions.py` enforces the mechanical parts of 1–3
   (the import, no imports in `AGENTS.md`, size budget, skill frontmatter and
   symlinks) plus the `.gitignore` guarantees, in CI. The `.gitignore` checks
   run in a throwaway repository with system, global, XDG and repo-local Git
   excludes neutralized, so developer configuration cannot change results.
5. Separation from work environments, using project-level files only. These
   measures **reduce** exposure to specific work integrations; they are not a
   security boundary. They fall into four distinct categories:
   - *Prompt-based behavioral restrictions:* `AGENTS.md` tells agents that
     work-specific instructions do not apply and that work systems and
     credentials must not be accessed. The model is asked to comply; nothing
     enforces it.
   - *Project-level MCP and connector configuration:* `.claude/settings.json`
     sets `disableClaudeAiConnectors: true`. Per the documentation this turns
     off only the claude.ai connectors that Claude Code fetches itself
     (terminal, IDE and Agent SDK sessions). Connectors delivered by a cloud
     host (cloud sessions) stay available; in the desktop app's local and SSH
     sessions the setting applies only from managed settings, so this
     project file has no effect there. Servers passed with `--mcp-config`
     are unaffected. `.codex/config.toml` disables the globally configured
     `atlassian` MCP server. Other user-scope MCP servers, plugins and tools
     remain available. Neither file is a security or environment isolation
     boundary.
   - *Trust-dependent configuration:* `.codex/config.toml` takes effect only
     when the project is trusted in Codex. In an untrusted project it is
     ignored and the global server stays enabled.
   - *Enforced filesystem and environment isolation:* **none.** Both agents
     run as the owner's OS user, with the owner's home directory, global
     configuration, environment variables, credential files and network
     access within reach of their tools (subject only to each client's own
     permission and sandbox settings).

   Stronger separation would require a separately provisioned, credential-free
   personal development environment (for example a dedicated OS user, VM or
   container with its own agent configuration). That is out of scope for M0.

## Alternatives considered

- **Rely on Claude Code's native `AGENTS.md` loading (no `CLAUDE.md`)**:
  works today, but some sessions cannot load it natively, a personal
  `CLAUDE.local.md` would silently disable it, and `InstructionsLoaded` hooks
  do not fire for natively loaded files. The explicit import avoids all three.
- **Symlink `CLAUDE.md` to `AGENTS.md`**: leaves no room for Claude-specific
  additions.
- **Duplicate skills per tool**: guaranteed drift.
- **Permission deny rules per connector**: would commit names of work tools
  into a possibly public repository; the single generic setting avoids that.

## Consequences

- Verified (terminal session only): after adding `.claude/settings.json`,
  the running Claude Code CLI session dropped all claude.ai connectors and
  claude.ai-synced plugin servers; user-scope servers (Context7) remained.
  Cloud and desktop-app sessions were not tested and, per the documentation,
  are not covered by this project setting.
- Verified: `.codex/config.toml` disables `atlassian` **only when the project
  is trusted** in Codex. Codex CLI 0.174.0, 2026-12-08: an isolated profile
  (`env -i` with a temporary `HOME` and `CODEX_HOME`, whose `config.toml`
  defines only an inert, credential-free `atlassian` server with
  `command = "true"`) was queried with `codex mcp list --json` from the
  project root. Untrusted: `"enabled": true`. Trusted (a
  `[projects."<path>"] trust_level = "trusted"` entry added): `"enabled":
  false`. This verifies the mechanism, not the trust state of the owner's
  real profile, which was not inspected. The owner trusts the project via
  Codex's own prompt.
- Do not verify this by running `codex mcp list` against a real profile: it
  prints each server's configuration, which can include credentials (an API
  key was exposed this way once). Also, a shell wrapper around `codex` may
  forward only some environment variables (the owner's does), silently
  dropping a `CODEX_HOME` override so the real profile is read. Use the
  isolated method above and invoke the real binary directly.
- Not solvable at project level: Codex always loads the global
  `~/.codex/AGENTS.md`. The scope rule in `AGENTS.md` covers it, and project
  instructions appear after global ones in Codex's prompt.
- Symlink portability: works on Linux/macOS. On Windows, Git needs
  `core.symlinks=true` and symlink permission (Developer Mode); otherwise the
  link checks out as a text file and the conventions test fails, which is the
  intended signal. Archive downloads (e.g. ZIP) may not preserve symlinks.
- Manual verification is still needed when `AGENTS.md` changes significantly;
  the credential-safe procedure and its log are in `docs/PROGRESS.md`.

## References (consulted 2026-12-08)

- Claude Code memory and `AGENTS.md`: https://code.claude.com/docs/en/memory
- Claude Code `--bare`, `CLAUDE_CODE_DISABLE_CLAUDE_MDS`, `claudeMdExcludes`
  (via Context7 `/websites/code_claude`, consulted 2026-12-08):
  https://code.claude.com/docs/en/cli-reference,
  https://code.claude.com/docs/en/env-vars,
  https://code.claude.com/docs/en/settings-reference
- Claude Code instruction-file modes (consulted 2026-12-15):
  https://code.claude.com/docs/en/memory#choose-which-instruction-files-load
- Claude Code connector scope of `disableClaudeAiConnectors` (consulted
  2026-12-15): https://code.claude.com/docs/en/mcp#disable-claudeai-connectors
- Claude Code skills: https://code.claude.com/docs/en/skills
- Claude Code MCP connectors, permissions, settings:
  https://code.claude.com/docs/en/mcp, https://code.claude.com/docs/en/permissions,
  https://code.claude.com/docs/en/settings
- Codex `AGENTS.md`: https://learn.chatgpt.com/docs/agent-configuration/agents-md
- Codex skills: https://learn.chatgpt.com/docs/build-skills
- Codex config (project config, trust, `mcp_servers.<id>.enabled`):
  https://learn.chatgpt.com/codex/config-file/config-reference,
  https://learn.chatgpt.com/codex/config-file/config-advanced
