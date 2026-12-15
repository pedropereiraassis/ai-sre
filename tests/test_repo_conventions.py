"""Repository conventions shared by Claude Code and Codex.

These tests guard the guarantees described in docs/adr/0002: AGENTS.md is the
single canonical instruction file, Claude Code loads it via an import, shared
skills are visible to both agents, and .gitignore keeps secrets out without
hiding synthetic fixtures. They intentionally do not freeze wording or
structure beyond that.
"""

import os
import re
import subprocess
from collections.abc import Mapping
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
AGENTS_MD = REPO_ROOT / "AGENTS.md"
CLAUDE_MD = REPO_ROOT / "CLAUDE.md"
SHARED_SKILLS = REPO_ROOT / ".agents" / "skills"
CLAUDE_SKILLS = REPO_ROOT / ".claude" / "skills"

# Codex truncates the combined instruction chain (global ~/.codex/AGENTS.md +
# project files) at 32 KiB by default. Leave room for personal global files.
AGENTS_MD_MAX_BYTES = 16 * 1024

# Claude Code import syntax: "@path" not preceded by a word character
# (so e-mail addresses do not match).
_IMPORT = re.compile(r"(?<![\w`])@[\w.~/-]+")
_FENCED_BLOCK = re.compile(r"^```.*?^```", re.DOTALL | re.MULTILINE)
_CODE_SPAN = re.compile(r"`[^`\n]*`")


def _imports(markdown: str) -> list[str]:
    """Return @imports outside code, mirroring how Claude Code parses them."""
    prose = _CODE_SPAN.sub("", _FENCED_BLOCK.sub("", markdown))
    return _IMPORT.findall(prose)


def _frontmatter(skill_md: Path) -> dict[str, str]:
    """Parse simple single-line ``key: value`` YAML frontmatter.

    Deliberately minimal (no YAML dependency): shared skills should keep
    frontmatter to plain one-line fields that every agent parses the same way.
    """
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    assert lines and lines[0] == "---", f"{skill_md}: must start with '---'"
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line == "---":
            return fields
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip()
    pytest.fail(f"{skill_md}: frontmatter is not closed with '---'")


# --- Shared instructions ------------------------------------------------------


def test_claude_md_imports_agents_md() -> None:
    assert "@AGENTS.md" in _imports(CLAUDE_MD.read_text(encoding="utf-8"))


def test_agents_md_has_no_imports() -> None:
    # Codex does not expand @imports; using them would make agents diverge.
    assert _imports(AGENTS_MD.read_text(encoding="utf-8")) == []


def test_agents_md_fits_instruction_budget() -> None:
    assert AGENTS_MD.stat().st_size <= AGENTS_MD_MAX_BYTES


# --- Skills -------------------------------------------------------------------


def _shared_skill_dirs() -> list[Path]:
    return sorted(p for p in SHARED_SKILLS.iterdir() if p.is_dir())


def test_shared_skills_have_portable_frontmatter() -> None:
    skills = _shared_skill_dirs()
    assert skills, "expected at least one shared skill"
    for skill_dir in skills:
        fields = _frontmatter(skill_dir / "SKILL.md")
        assert fields.get("name") == skill_dir.name
        assert fields.get("description"), f"{skill_dir.name}: missing description"


def test_every_shared_skill_is_exposed_to_claude_code() -> None:
    for skill_dir in _shared_skill_dirs():
        link = CLAUDE_SKILLS / skill_dir.name
        assert link.is_symlink(), f"{link} must be a symlink to {skill_dir}"
        assert link.resolve() == skill_dir.resolve()


def test_claude_skill_symlinks_point_to_shared_skills() -> None:
    # Real directories under .claude/skills are allowed (Claude-only skills);
    # symlinks must be relative and resolve into .agents/skills.
    if not CLAUDE_SKILLS.exists():
        return
    for entry in CLAUDE_SKILLS.iterdir():
        if entry.is_symlink():
            assert not Path(entry.readlink()).is_absolute(), f"{entry}: absolute"
            assert entry.resolve().parent == SHARED_SKILLS.resolve()
            assert (entry / "SKILL.md").is_file()


# --- .gitignore ---------------------------------------------------------------
#
# These tests check the repository's own .gitignore only. Git also applies
# rules from the system and user config (core.excludesFile), the default
# $XDG_CONFIG_HOME/git/ignore, .git/info/exclude and GIT_* environment
# variables. Any of those would make results depend on the developer's machine,
# so the checks run in a throwaway repository with all of them neutralized.


def _hermetic_git_env(scratch: Path) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(
        GIT_CONFIG_NOSYSTEM="1",  # no /etc/gitconfig (or GIT_CONFIG_SYSTEM)
        GIT_CONFIG_GLOBAL=os.devnull,  # no ~/.gitconfig or XDG git config
        HOME=str(scratch),
        XDG_CONFIG_HOME=str(scratch / "xdg"),
    )
    return env


@pytest.fixture(scope="module")
def gitignore_repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A fresh repository containing only a copy of the project .gitignore."""
    scratch = tmp_path_factory.mktemp("git-hermetic")
    repo = scratch / "repo"
    repo.mkdir()
    subprocess.run(
        ["git", "init", "--quiet", str(repo)],
        env=_hermetic_git_env(scratch),
        check=True,
        capture_output=True,
    )
    # Override whatever a git template may have put in the local exclude file.
    (repo / ".git" / "info").mkdir(exist_ok=True)
    (repo / ".git" / "info" / "exclude").write_text("", encoding="utf-8")
    (scratch / "empty-excludes").write_text("", encoding="utf-8")
    (repo / ".gitignore").write_bytes((REPO_ROOT / ".gitignore").read_bytes())
    return repo


def _git_check_ignore(repo: Path, path: str, env: Mapping[str, str]) -> bool:
    # --no-index evaluates the rules even for tracked or nonexistent paths.
    result = subprocess.run(
        ["git", "check-ignore", "--quiet", "--no-index", path],
        cwd=repo,
        env=env,
        check=False,
    )
    if result.returncode not in (0, 1):
        pytest.fail(f"git check-ignore failed for {path!r}")
    return result.returncode == 0


def _is_ignored(repo: Path, path: str) -> bool:
    scratch = repo.parent
    env = _hermetic_git_env(scratch)
    # Explicit empty excludes file: do not rely on the default lookup path.
    env.update(
        GIT_CONFIG_COUNT="1",
        GIT_CONFIG_KEY_0="core.excludesFile",
        GIT_CONFIG_VALUE_0=str(scratch / "empty-excludes"),
    )
    return _git_check_ignore(repo, path, env)


@pytest.mark.parametrize("path", [".env", ".env.local", "CLAUDE.local.md"])
def test_secrets_and_personal_files_are_ignored(
    gitignore_repo: Path, path: str
) -> None:
    assert _is_ignored(gitignore_repo, path)


@pytest.mark.parametrize(
    "path",
    [
        ".env.example",
        "scenarios/example/logs/app.log",
        "scenarios/example/telemetry/traces.jsonl",
        "config.example.toml",
        ".claude/settings.json",
        ".codex/config.toml",
        ".agents/skills/learning-review/SKILL.md",
    ],
)
def test_fixtures_and_shared_config_are_not_ignored(
    gitignore_repo: Path, path: str
) -> None:
    assert not _is_ignored(gitignore_repo, path)


@pytest.mark.parametrize(
    "source", ["global-config", "system-config", "xdg-default", "env-config"]
)
def test_external_git_excludes_do_not_affect_results(
    gitignore_repo: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    source: str,
) -> None:
    # Regression: a developer's global excludes containing "*.log" used to
    # make the fixture assertions fail. Simulate each external source with an
    # exclude-everything rule, then confirm the hermetic check ignores it.
    hostile = tmp_path / "hostile-excludes"
    hostile.write_text("*\n", encoding="utf-8")
    hostile_config = tmp_path / "hostile-gitconfig"
    hostile_config.write_text(
        f"[core]\n\texcludesFile = {hostile.as_posix()}\n", encoding="utf-8"
    )
    # Start from a known-clean baseline, then add exactly one hostile source.
    for key in [k for k in os.environ if k.startswith("GIT_")]:
        monkeypatch.delenv(key)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    if source == "global-config":
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(hostile_config))
    elif source == "system-config":
        monkeypatch.delenv("GIT_CONFIG_NOSYSTEM")
        monkeypatch.setenv("GIT_CONFIG_SYSTEM", str(hostile_config))
    elif source == "xdg-default":
        (tmp_path / "xdg" / "git").mkdir(parents=True)
        (tmp_path / "xdg" / "git" / "ignore").write_text("*\n", encoding="utf-8")
        monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))
    else:
        monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
        monkeypatch.setenv("GIT_CONFIG_KEY_0", "core.excludesFile")
        monkeypatch.setenv("GIT_CONFIG_VALUE_0", str(hostile))

    fixture = "scenarios/example/logs/app.log"
    # Precondition, so the test cannot pass vacuously: the hostile source
    # really does change what a plain git invocation reports.
    assert _git_check_ignore(gitignore_repo, fixture, os.environ)
    assert not _is_ignored(gitignore_repo, fixture)
