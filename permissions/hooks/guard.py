#!/usr/bin/env python3
"""Blocks the actions listed under "Block" in permissions/policy.md.

Claude Code runs this before each tool call and sends the call as JSON on
stdin. Exit code 0 lets it through. Exit code 2 cancels it and shows the agent
whatever was printed to stderr. Edits to this repo's own rules are neither: the
guard asks the person first.

This catches the obvious cases. It can't see what a script does once it runs.
"""

import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

PROTECTED_BRANCHES = {"main", "master"}

# The folder that holds the policy and this file.
PERMISSIONS = Path(__file__).resolve().parent.parent

# File names that hold secrets. Examples and templates are fine to read.
SECRET_NAME = re.compile(
    r"^(\.env(\.(?!example$|sample$|template$).+)?"
    r"|.+\.(pem|p12|pfx)"
    r"|id_(rsa|ed25519|ecdsa)"
    r"|credentials\.json|secrets\.json)$",
    re.IGNORECASE,
)
SECRET_FOLDER = re.compile(r"(^|/)(\.ssh|\.aws|\.openclaw/credentials)(/|$)")

# Signs that a command would trade with real money.
LIVE_TRADE = re.compile(
    r"(?<!\S)--live(?=[\s=]|$)"
    r"|\b(TRADING_MODE|TRADE_MODE)=[\"']?live\b"
    r"|/v5/order/create\b"
    r"|/api/v3/order(?!/test)\b",
    re.IGNORECASE,
)

SEPARATOR = re.compile(r"^[;|&<>()]+$")

# Options that come before the git subcommand and take a value.
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
# Options of "git push" that take a value.
PUSH_OPTIONS_WITH_VALUE = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}


def split_commands(command):
    """Split a command line into separate commands, each a list of words."""
    commands = []
    for line in command.splitlines():
        lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        lexer.commenters = ""
        try:
            words = list(lexer)
        except ValueError:  # unmatched quote, such as the start of a heredoc
            words = line.split()

        current = []
        for word in words:
            if SEPARATOR.match(word):
                commands.append(current)
                current = []
            else:
                current.append(word)
        commands.append(current)
    return [words for words in commands if words]


def is_secret(path):
    path = path.replace("\\", "/")
    name = path.rstrip("/").rsplit("/", 1)[-1]
    return bool(SECRET_NAME.match(name) or SECRET_FOLDER.search(path))


def current_branch(folder):
    try:
        result = subprocess.run(
            ["git", "symbolic-ref", "--short", "HEAD"],
            cwd=folder or None,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return result.stdout.strip()


def pushes_to_protected(words, folder):
    """True if this command is a git push that would change main or master."""
    names = [word.rsplit("/", 1)[-1] for word in words]
    if "git" not in names:
        return False
    rest = words[names.index("git") + 1 :]

    # Step over options such as "-C some/folder" to reach the subcommand.
    while rest and rest[0].startswith("-"):
        if rest[0] in GIT_OPTIONS_WITH_VALUE and len(rest) > 1:
            if rest[0] == "-C":
                folder = rest[1]
            rest = rest[1:]
        rest = rest[1:]
    if not rest or rest[0] != "push":
        return False

    positional = []
    skip_next = False
    for word in rest[1:]:
        if skip_next:
            skip_next = False
        elif word in ("--all", "--mirror", "--branches"):
            return True
        elif word in PUSH_OPTIONS_WITH_VALUE:
            skip_next = True
        elif not word.startswith("-"):
            positional.append(word)

    # The first positional word is the remote. The rest say what to push.
    targets = positional[1:] or ["HEAD"]
    for target in targets:
        branch = target.lstrip("+").rsplit(":", 1)[-1]
        branch = branch.removeprefix("refs/heads/")
        if branch in ("HEAD", "@"):
            branch = current_branch(folder)
        if branch in PROTECTED_BRANCHES:
            return True
    return False


def merges_pull_request(words):
    names = [word.rsplit("/", 1)[-1] for word in words]
    if "gh" not in names:
        return False
    rest = [w for w in words[names.index("gh") + 1 :] if not w.startswith("-")]
    return rest[:2] == ["pr", "merge"]


def edits_own_rules(call):
    """True if the call would change a file in permissions/."""
    path = (call.get("tool_input") or {}).get("file_path")
    if call.get("tool_name") not in ("Edit", "Write") or not isinstance(path, str):
        return False
    path = Path(call.get("cwd") or ".", Path(path).expanduser()).resolve()
    return path.is_relative_to(PERMISSIONS)


def reason_to_block(call):
    """Return why the call should be blocked, or None to let it through."""
    tool_input = call.get("tool_input") or {}
    folder = call.get("cwd")

    for key in ("file_path", "notebook_path", "path"):
        path = tool_input.get(key)
        if isinstance(path, str) and is_secret(path):
            return f"{path} holds secrets. Ask the person to handle it."

    command = tool_input.get("command")
    if not isinstance(command, str):
        return None
    if call.get("tool_name") == "PowerShell":
        command = command.replace("\\", "/")

    if LIVE_TRADE.search(command):
        return "This looks like a live trade. Agents only trade on paper or in tests."

    for words in split_commands(command):
        if pushes_to_protected(words, folder):
            return "Don't push to main. Push an agent/ branch and open a pull request."
        if merges_pull_request(words):
            return "Agents open pull requests. A person merges them."
        for word in words:
            if is_secret(word):
                return f"{word} holds secrets. Ask the person to handle it."
    return None


def main():
    try:
        call = json.load(sys.stdin)
        reason = reason_to_block(call)
        ask = edits_own_rules(call)
    # If the guard can't decide, it must not let the call through.
    except Exception as error:  # noqa: BLE001
        reason = f"The guard couldn't check this call ({error!r})."
    if reason:
        print(f"Blocked by policy: {reason}", file=sys.stderr)
        return 2
    if ask:
        decision = {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": "This changes what agents are allowed to do.",
        }
        print(json.dumps({"hookSpecificOutput": decision}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
