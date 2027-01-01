"""Tests for the check in credit.yml. Run with: pytest permissions"""

import os
import shutil
import subprocess
import textwrap
from pathlib import Path

import pytest

WORKFLOW = Path(__file__).resolve().parent.parent / ".github/workflows/credit.yml"
SCRIPT = textwrap.dedent(WORKFLOW.read_text(encoding="utf-8").split("run: |\n")[1])
BASH = shutil.which("bash")
ME = "Sam Lee <sam@example.com>"


@pytest.fixture(scope="module")
def repo(tmp_path_factory):
    folder = tmp_path_factory.mktemp("repo")
    subprocess.run(["git", "init", "-q", folder], check=True)
    return folder


def commit(repo, message, author=ME):
    """Make a commit with no parent, and return its ID."""
    name, email = author.rstrip(">").split(" <")
    who = {f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", name), ("EMAIL", email))}
    tree = git(repo, "mktree")
    return git(repo, "commit-tree", tree, text=message, env={**os.environ, **who})


def git(repo, *args, text="", env=None):
    return subprocess.run(
        ["git", *args], cwd=repo, input=text, env=env, capture_output=True, encoding="utf-8", check=True
    ).stdout.strip()


def check(repo, head, base="0" * 40, pr_text=""):
    return subprocess.run(
        [BASH, "-eo", "pipefail", "-c", SCRIPT],
        cwd=repo,
        env={**os.environ, "BASE": base, "HEAD": head, "PR_TEXT": pr_text},
        capture_output=True,
        encoding="utf-8",
        check=False,
    )


@pytest.mark.parametrize(
    "line",
    [
        "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>",
        "co-authored-by: Claude <someone@example.com>",
        "Co-authored-by: Copilot <198982749+Copilot@users.noreply.github.com>",
        "Co-authored-by: Cursor <cursoragent@cursor.com>",
        "Co-authored-by: Hermes Agent <agent@example.com>",
        "Co-authored-by: DeepSeek Harness <dsh@example.com>",
        "Signed-off-by: gemini-cli <bot@example.com>",
        "🤖 Generated with [Claude Code](https://claude.com/claude-code)",
    ],
)
def test_ai_credit_fails(repo, line):
    clean = commit(repo, "Fix login")
    in_commit = check(repo, commit(repo, f"Fix login\n\n{line}\n"))
    assert in_commit.returncode == 1, in_commit.stdout + in_commit.stderr
    assert line in in_commit.stdout
    assert check(repo, clean, pr_text=f"Fixes login.\r\n\r\n{line}\r\n").returncode == 1


@pytest.mark.parametrize(
    "message",
    [
        "Fix login\n\nCo-authored-by: Claude Monet <claude@example.com>",
        "Fix login\n\nCo-authored-by: Hermes Diaz <hermes@example.com>",
        "Add the Claude Code adapter\n\nCopilot and Gemini read a different folder.",
        "Block Co-Authored-By lines that name Claude Code",
        "Move the database cursor\n\nSigned-off-by: Sam Lee <sam@example.com>",
    ],
)
def test_people_and_plain_mentions_pass(repo, message):
    result = check(repo, commit(repo, message), pr_text=message)
    assert result.returncode == 0, result.stdout + result.stderr


def test_ai_author_fails(repo):
    bot = commit(repo, "Fix login", "copilot-swe-agent[bot] <copilot@example.com>")
    assert check(repo, bot).returncode == 1


def test_only_new_commits_are_checked(repo):
    old = commit(repo, "Old\n\nCo-Authored-By: Claude <noreply@anthropic.com>")
    tree = git(repo, "mktree")
    new = git(repo, "-c", "user.name=Sam", "-c", "user.email=s@example.com", "commit-tree", tree, "-p", old, text="New")
    assert check(repo, new, base=old).returncode == 0
    assert check(repo, new).returncode == 1
