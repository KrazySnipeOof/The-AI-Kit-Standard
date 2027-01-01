#!/usr/bin/env bash
# Links this repo into every agent harness found on this machine.
#
#   ./install.sh           create or repair the links
#   ./install.sh --check   report problems and change nothing (exit 1 if any)
#
# It only creates links, and only replaces or removes links it made itself.
# It never edits or deletes your own files. When one of them needs a line
# added, it prints the line and leaves the edit to you.
#
# Works on Linux, macOS, and Windows (run it from Git Bash).

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"

# Every harness points at this one fixed path. If you move the repo, only this
# link has to change.
HOME_LINK="$HOME/.ai-kit-strata"

CHECK=false
case "${1:-}" in
  "") ;;
  --check) CHECK=true ;;
  -h | --help)
    echo "Usage: ./install.sh [--check]"
    exit 0
    ;;
  *)
    echo "Unknown option: $1" >&2
    echo "Usage: ./install.sh [--check]" >&2
    exit 2
    ;;
esac

broken=0    # links that are missing or stale (only left over in --check)
conflicts=0 # something else is already in the way
todo=0      # lines you need to add yourself

say() { printf '  %-9s %s\n' "$1" "$2"; }

same_dir() {
  [ -d "$1" ] && [ -d "$2" ] &&
    [ "$(cd "$1" && pwd -P)" = "$(cd "$2" && pwd -P)" ]
}

make_link() { # make_link TARGET LINK
  mkdir -p "$(dirname "$2")"
  case "$(uname -s)" in
    MINGW* | MSYS* | CYGWIN*)
      # A junction is a folder link that needs no admin rights on Windows.
      # $env: is PowerShell syntax, so the single quotes are deliberate.
      # shellcheck disable=SC2016
      STRATA_TARGET="$(cygpath -w "$1")" STRATA_LINK="$(cygpath -w "$2")" \
        powershell.exe -NoProfile -Command \
        'New-Item -ItemType Junction -Path $env:STRATA_LINK -Target $env:STRATA_TARGET -ErrorAction Stop | Out-Null'
      ;;
    *) ln -s "$1" "$2" ;;
  esac
}

is_ours() { # did this script make the link at $1?
  [ "$1" = "$HOME_LINK" ] && return 0
  case "$(readlink "$1")" in
    "$HOME_LINK"/*) return 0 ;;
    *) return 1 ;;
  esac
}

ensure_link() { # ensure_link TARGET LINK
  local target="$1" link="$2" problem

  if [ -L "$link" ]; then
    if same_dir "$link" "$target"; then
      say ok "$link"
      return
    fi
    if ! is_ours "$link"; then
      say conflict "$link already links to $(readlink "$link")"
      conflicts=$((conflicts + 1))
      return
    fi
    problem=stale
  elif [ -e "$link" ]; then
    say conflict "$link is already a real file or folder"
    conflicts=$((conflicts + 1))
    return
  else
    problem=missing
  fi

  if $CHECK; then
    say "$problem" "$link"
    broken=$((broken + 1))
    return
  fi
  if [ "$problem" = stale ]; then rm -- "$link"; fi
  make_link "$target" "$link"
  say linked "$link"
}

# Links we made for skills that have since been deleted or renamed.
clean_old_links() { # clean_old_links SKILLS_DIR
  local link
  for link in "$1"/*; do
    [ -L "$link" ] || continue
    is_ours "$link" || continue
    [ -f "$REPO/skills/$(basename "$link")/SKILL.md" ] && continue
    if $CHECK; then
      say stale "$link (that skill is gone)"
      broken=$((broken + 1))
    else
      rm -- "$link"
      say removed "$link (that skill is gone)"
    fi
  done
}

need_line() { # need_line FILE TEXT LINE_TO_ADD
  if [ -f "$1" ] && grep -qF -- "$2" "$1"; then
    say ok "$1"
  else
    say todo "$1 needs: $3"
    todo=$((todo + 1))
  fi
}

echo "Repo"
ensure_link "$REPO" "$HOME_LINK"

for conf in "$REPO"/harnesses/*/adapter.conf; do
  name="$(basename "$(dirname "$conf")")"
  detect="" skills=""
  while IFS='=' read -r key value; do
    case "$key" in
      detect) detect="$value" ;;
      skills) skills="$value" ;;
    esac
  done <"$conf"

  echo
  if [ ! -d "$HOME/$detect" ]; then
    echo "$name: not on this machine, skipped"
    continue
  fi
  echo "$name"

  if [ -n "$skills" ]; then
    clean_old_links "$HOME/$skills"
    for skill in "$REPO"/skills/*/; do
      # Folders without a SKILL.md are placeholders, so they aren't linked.
      [ -f "$skill/SKILL.md" ] || continue
      skill_name="$(basename "$skill")"
      ensure_link "$HOME_LINK/skills/$skill_name" "$HOME/$skills/$skill_name"
    done
  fi

  while IFS='=' read -r key value; do
    case "$key" in
      needs)
        IFS='|' read -r file text line <<<"$value"
        need_line "$HOME/$file" "$text" "$line"
        ;;
      note) say note "$value" ;;
    esac
  done <"$conf"
done

echo
if [ $((broken + conflicts + todo)) -eq 0 ]; then
  echo "Everything is in place."
  exit 0
fi
echo "Links to fix: $broken. Conflicts: $conflicts. Lines for you to add: $todo."
if $CHECK; then
  if [ "$broken" -gt 0 ]; then echo "Run ./install.sh to fix the links."; fi
  exit 1
fi
[ "$conflicts" -eq 0 ]
