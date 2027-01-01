"""Tests for install.sh and the adapters. Run with: pytest harnesses

Each test installs a copy of the repo into a throwaway home folder, so your
real one is never touched.
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
BASH = shutil.which("bash")
POINTER = "~/.ai-kit/instructions/AGENTS.md"


@pytest.fixture
def setup(tmp_path):
    """A copy of the repo with one real skill, and a home with no harnesses."""
    repo = tmp_path / "my repo"  # the space is on purpose
    shutil.copytree(REPO, repo, ignore=shutil.ignore_patterns(".git", "*cache*", "skills"))
    add_skill(repo, "demo")
    home = tmp_path / "home"
    home.mkdir()
    return repo, home


def add_skill(repo, name):
    folder = repo / "skills" / name
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Test.\n---\n")


def install(repo, home, *args):
    return subprocess.run(
        [BASH, (repo / "install.sh").as_posix(), *args],
        env={**os.environ, "HOME": str(home)},
        capture_output=True,
        text=True,
        check=False,
    )


def add_claude_code(home):
    """Claude Code with the two manual steps already done."""
    (home / ".claude").mkdir()
    (home / ".claude" / "CLAUDE.md").write_text(f"@{POINTER}\n")
    shutil.copy(REPO / "harnesses/claude-code/settings.json", home / ".claude")


def test_install_then_check(setup):
    repo, home = setup
    add_claude_code(home)

    assert install(repo, home, "--check").returncode == 1
    assert not (home / ".ai-kit").exists(), "--check must not change anything"

    result = install(repo, home)
    assert result.returncode == 0, result.stdout + result.stderr
    assert (home / ".claude/skills/demo/SKILL.md").is_file()

    result = install(repo, home, "--check")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "Everything is in place." in result.stdout


def test_placeholder_skills_are_not_linked(setup):
    repo, home = setup
    add_claude_code(home)
    (repo / "skills/placeholder").mkdir()
    install(repo, home)
    assert not (home / ".claude/skills/placeholder").exists()


def test_moving_the_repo_is_repaired(setup):
    repo, home = setup
    add_claude_code(home)
    install(repo, home)
    moved = repo.rename(repo.with_name("moved"))

    result = install(moved, home, "--check")
    assert result.returncode == 1
    assert "stale" in result.stdout

    assert install(moved, home).returncode == 0
    assert install(moved, home, "--check").returncode == 0
    assert (home / ".claude/skills/demo/SKILL.md").is_file()


def test_deleted_skill_is_cleaned_up(setup):
    repo, home = setup
    add_claude_code(home)
    install(repo, home)
    shutil.rmtree(repo / "skills/demo")

    assert install(repo, home, "--check").returncode == 1
    assert install(repo, home).returncode == 0
    assert "demo" not in os.listdir(home / ".claude/skills")
    assert install(repo, home, "--check").returncode == 0


def test_your_own_files_are_left_alone(setup):
    repo, home = setup
    add_claude_code(home)
    mine = home / ".claude/skills/demo/SKILL.md"
    mine.parent.mkdir(parents=True)
    mine.write_text("mine")

    result = install(repo, home)
    assert result.returncode == 1
    assert "conflict" in result.stdout
    assert mine.read_text() == "mine"


def test_missing_lines_are_reported_not_written(setup):
    repo, home = setup
    for folder in (
        ".claude", ".cursor", ".openclaw/workspace", ".hermes", ".copilot", ".gemini", ".dsh"
    ):
        (home / folder).mkdir(parents=True)

    result = install(repo, home)
    assert result.returncode == 0
    assert "Lines for you to add: 8." in result.stdout
    assert not (home / ".claude/CLAUDE.md").exists()
    for folder in (".openclaw", ".copilot", ".gemini/config", ".dsh"):
        assert (home / folder / "skills/demo/SKILL.md").is_file()
    assert install(repo, home, "--check").returncode == 1


def test_unknown_option(setup):
    repo, home = setup
    assert install(repo, home, "--chekc").returncode == 2
    assert not (home / ".ai-kit").exists()


def test_json_files_are_valid():
    for path in REPO.rglob("*.json"):
        json.loads(path.read_text(encoding="utf-8"))
