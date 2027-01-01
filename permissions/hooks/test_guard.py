"""Tests for guard.py. Run with: pytest permissions/hooks"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

GUARD = Path(__file__).with_name("guard.py")


def run_guard(text, cwd=None):
    return subprocess.run(
        [sys.executable, str(GUARD)],
        input=text,
        capture_output=True,
        text=True,
        cwd=cwd,
        check=False,
    )


def call(tool, cwd=None, **tool_input):
    payload = {"tool_name": tool, "tool_input": tool_input, "cwd": cwd}
    return run_guard(json.dumps(payload), cwd)


@pytest.mark.parametrize(
    "command",
    [
        "git push origin main",
        "git push -u origin main",
        "git push origin HEAD:main",
        "git push origin +refs/heads/master",
        "git push origin :main",
        "git push --all origin",
        "git -C some/folder push origin main",
        "/usr/bin/git push origin main",
        "pytest && git push origin main",
        "echo start\ngit push origin main",
        "gh pr merge 12 --squash",
        "cat .env",
        "cat < .env",
        "cat config/.env.production",
        "head -5 ~/.ssh/id_ed25519",
        "git add server.pem",
        "python bot.py --live",
        "TRADING_MODE=live python bot.py",
        "curl -X POST https://api.example.com/v5/order/create",
    ],
)
def test_blocks_commands(command):
    result = call("Bash", command=command)
    assert result.returncode == 2
    assert "Blocked by policy" in result.stderr


@pytest.mark.parametrize(
    "command",
    [
        "git status",
        "git push -u origin agent/fix-main-menu",
        "git push origin agent/main",
        "git log main",
        "git commit -m 'Explain how .env files load'",
        "gh pr create --title 'Merge helper'",
        "gh pr view 12",
        "cat .env.example",
        "ls src/environment",
        "npm start -- --live-reload",
        "python bot.py --paper",
        "curl https://api.example.com/api/v3/order/test",
        "cat <<'EOF'\nit's fine\nEOF",
    ],
)
def test_allows_commands(command):
    result = call("Bash", command=command)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("branch, expected", [("main", 2), ("agent/thing", 0)])
def test_bare_push_depends_on_the_current_branch(tmp_path, branch, expected):
    subprocess.run(["git", "init", "-q", "-b", branch, str(tmp_path)], check=True)
    for command in ("git push", "git push origin", "git push origin HEAD"):
        result = call("Bash", cwd=str(tmp_path), command=command)
        assert result.returncode == expected, command


@pytest.mark.parametrize(
    "path, expected",
    [
        ("/project/.env", 2),
        ("C:\\project\\.env", 2),
        ("/home/me/.ssh/config", 2),
        ("/project/.env.example", 0),
        ("/project/main.py", 0),
    ],
)
def test_file_tools(path, expected):
    for tool in ("Read", "Edit", "Write"):
        assert call(tool, file_path=path).returncode == expected


def test_asks_before_changing_its_own_rules(tmp_path):
    for path in (GUARD, GUARD.parent.parent / "policy.md"):
        result = call("Edit", file_path=str(path))
        assert result.returncode == 0
        assert '"permissionDecision": "ask"' in result.stdout

    assert call("Read", file_path=str(GUARD)).stdout == ""
    assert call("Edit", file_path=str(tmp_path / "policy.md")).stdout == ""


def test_powershell_paths():
    assert call("PowerShell", command="type C:\\project\\.env").returncode == 2


def test_blocks_when_it_cannot_read_the_call():
    assert run_guard("not json").returncode == 2
