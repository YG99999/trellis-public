#!/usr/bin/env bash
# Creates a new repo from the trellis template, or adds the template to an existing repo.
#
#   ./new-repo.sh <dir> [project name]
#   ./new-repo.sh help
#
# New directory: copies the template, runs git init, sets up hooks, records the agent budget,
# and makes the first commit. Existing repo: copies only the files it lacks (it never overwrites),
# then sets up hooks. Review the result and commit it yourself.
# Then open the folder in T3 Code and describe what you want built.
set -euo pipefail

case "${1:-}" in ''|help|-h|--help) sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;; esac

here="$(cd "$(dirname "$0")" && pwd)"
template="$here/template"
dest="$1"
name="${2:-$(basename "$dest")}"

existing=false
if [ -e "$dest" ]; then
  dest="$(cd "$dest" && pwd)"
  top="$(git -C "$dest" rev-parse --show-toplevel 2>/dev/null || true)"
  if [ "$top" = "$dest" ]; then
    existing=true
  elif [ -n "$(ls -A "$dest")" ]; then
    echo "new-repo: $dest is not empty and is not the root of a git repo. Use an empty or new directory," >&2
    echo "or run this on the root of an existing repo to add the missing template files." >&2
    exit 1
  fi
fi
mkdir -p "$dest"
dest="$(cd "$dest" && pwd)"

had_budget=false
[ -f "$dest/.agent-budget" ] && had_budget=true
copied_agents=false
if $existing; then
  # Never overwrite. Symlinks are copied as symlinks.
  (cd "$template" && find . -mindepth 1 -type d | while read -r d; do mkdir -p "$dest/$d"; done)
  [ -e "$dest/AGENTS.md" ] || copied_agents=true
  (cd "$template" && find . -mindepth 1 \( -type f -o -type l \) | while read -r f; do
    [ -e "$dest/$f" ] || [ -L "$dest/$f" ] || cp -P "$f" "$dest/$f"
  done)
else
  cp -a "$template/." "$dest/"
  copied_agents=true
fi

# Preserve Trellis's and upstream authors' notices alongside the project's own license.
notice="$dest/TRELLIS-NOTICE.md"
if [ ! -e "$notice" ] && [ ! -L "$notice" ]; then
  {
    printf '# Trellis template license\n\n'
    cat "$here/LICENSE"
    printf '\n'
    cat "$here/NOTICE.md"
  } > "$notice"
fi

if $copied_agents; then
  sed -i "s/{{PROJECT_NAME}}/$(printf '%s' "$name" | sed 's/[&/\]/\\&/g')/" "$dest/AGENTS.md"
fi

cd "$dest"
if ! $existing; then
  git init -q -b main
fi
scripts/setup >/dev/null || echo "new-repo: setup reported a problem, see .t3/setup-failed"
$had_budget || python3 scripts/guard --update-budget >/dev/null

if ! $existing; then
  git add -A
  git -c user.useConfigOnly=true commit -q -m "chore: start from the trellis template" \
    || echo "new-repo: could not commit (set git user.name and user.email), files are staged"
fi

echo "new-repo: $dest is ready."
$existing && echo "new-repo: added the missing template files. Review them with git status, then commit."
echo "Next: open it in T3 Code and describe what you want built. The first agent runs stack-setup."
echo "Optional: create a private GitHub repo and push: gh repo create <name> --private --source . --push"
