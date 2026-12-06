#!/usr/bin/env bash
# Installs trellis's global layer for Claude Code and Codex. Safe to rerun; rerun after
# changing anything in global/.
#
#   ./install.sh              install or update
#   ./install.sh --dry-run    show what would change
#   ./install.sh --uninstall  remove the block, the skill links, and the hook
#   ./install.sh help
#
# What it does:
#   - links each global/skills/<name> into ~/.claude/skills/ and ~/.codex/skills/, so a
#     git pull of trellis updates the skills (an existing different skill is moved to a backup)
#   - writes global/instructions.md between trellis markers in ~/.claude/CLAUDE.md and
#     ~/.codex/AGENTS.md, leaving everything else in those files untouched
#   - sets autoCompactWindow (300000) in ~/.claude/settings.json if it is not set yet, so Claude
#     sessions compact before context gets expensive (never overwritten; uninstall leaves it)
#   - adds a Claude Code hook that refuses Bash sleeps of 10 seconds or more (babysit-pr's
#     refuse-long-sleep): agents wait on events, not timers
#   - adds Claude Code hooks that keep a T3 Code thread's title at "❓N " while N questions to the
#     user are open (full-send's question-title)
set -euo pipefail

case "${1:-}" in help|-h|--help) sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;; esac
dry=false; uninstall=false
case "${1:-}" in --dry-run) dry=true ;; --uninstall) uninstall=true ;; '') ;; *) echo "unknown argument $1" >&2; exit 2 ;; esac

here="$(cd "$(dirname "$0")" && pwd)"
# Skill links point at this checkout, so a worktree that gets deleted later
# would break them. Install from the main checkout, after the change merges and you pull.
if [ "$(git -C "$here" rev-parse --git-dir 2>/dev/null)" != "$(git -C "$here" rev-parse --git-common-dir 2>/dev/null)" ] && [ -z "${TRELLIS_INSTALL_FROM_WORKTREE:-}" ]; then
  echo "install: $here is a git worktree. Run ./install.sh from the main trellis checkout instead (git pull there first)." >&2
  exit 1
fi
begin="<!-- trellis:begin (managed by trellis/install.sh; edit global/instructions.md there and rerun) -->"
end="<!-- trellis:end -->"
backup="$HOME/.trellis-backup/$(date +%Y%m%d-%H%M%S)"

run() { if $dry; then echo "would: $*"; else "$@"; fi; }
backed_up=false

write_block() {
  local file="$1"
  local current=""
  [ -f "$file" ] && current="$(cat "$file")"
  local begins ends
  begins="$(grep -c '^<!-- trellis:begin' "$file" 2>/dev/null || true)"
  ends="$(grep -c "^$end" "$file" 2>/dev/null || true)"
  local order_ok=true
  if [ "${begins:-0}" = 1 ] && [ "${ends:-0}" = 1 ]; then
    [ "$(grep -n '^<!-- trellis:begin' "$file" | cut -d: -f1)" -lt "$(grep -n "^$end" "$file" | cut -d: -f1)" ] || order_ok=false
  fi
  if [ "${begins:-0}" != "${ends:-0}" ] || [ "${begins:-0}" -gt 1 ] || ! $order_ok; then
    echo "install: $file has a broken trellis block ($begins begin, $ends end markers). Fix it by hand, then rerun." >&2
    exit 1
  fi
  local stripped
  stripped="$(printf '%s\n' "$current" | awk -v b="$begin" -v e="$end" '
    index($0, "<!-- trellis:begin") == 1 { skip = 1; next }
    skip && index($0, e) == 1 { skip = 0; next }
    !skip { print }')"
  stripped="$(printf '%s' "$stripped" | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}')"
  local next="$stripped"
  if ! $uninstall; then
    next="$(printf '%s\n\n%s\n%s\n%s\n' "$stripped" "$begin" "$(cat "$here/global/instructions.md")" "$end")"
  fi
  if [ "$next" = "$current" ]; then echo "unchanged: $file"; return; fi
  if $dry; then echo "would update: $file"; return; fi
  mkdir -p "$(dirname "$file")" "$backup"
  if [ -f "$file" ]; then cp "$file" "$backup/$(echo "$file" | tr / _)"; backed_up=true; fi
  printf '%s\n' "$next" >"$file"
  echo "updated: $file"
}

link_skills() {
  local dir="$1"
  run mkdir -p "$dir"
  for src in "$here"/global/skills/*/; do
    src="${src%/}"
    local name target
    name="$(basename "$src")"
    target="$dir/$name"
    if [ -L "$target" ] && [ "$(readlink "$target")" = "$src" ]; then
      $uninstall && run rm "$target" && echo "removed: $target"
      continue
    fi
    $uninstall && continue
    if [ -e "$target" ] || [ -L "$target" ]; then
      run mkdir -p "$backup"
      run mv "$target" "$backup/$(basename "$dir")-$name"
      backed_up=true
      echo "backed up: $target"
    fi
    run ln -s "$src" "$target"
    $dry || echo "linked: $target"
  done
}

# Instruction files first: a broken block aborts before anything else changes.
write_block "$HOME/.claude/CLAUDE.md"
write_block "$HOME/.codex/AGENTS.md"
link_skills "$HOME/.claude/skills"
link_skills "$HOME/.codex/skills"

set_compact_window() {
  local file="$HOME/.claude/settings.json"
  $uninstall && return
  if [ -f "$file" ] && python3 -c 'import json,sys; sys.exit(0 if "autoCompactWindow" in json.load(open(sys.argv[1])) else 1)' "$file"; then
    echo "unchanged: $file (autoCompactWindow already set)"; return
  fi
  if $dry; then echo "would set: autoCompactWindow=300000 in $file"; return; fi
  mkdir -p "$(dirname "$file")"
  python3 - "$file" <<'PY'
import json, os, sys
path = os.path.realpath(sys.argv[1])
exists = os.path.exists(path)
data = json.load(open(path)) if exists else {}
data["autoCompactWindow"] = 300000
mode = os.stat(path).st_mode & 0o777 if exists else 0o600
tmp = path + ".trellis-tmp"
fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
os.fchmod(fd, mode)
with os.fdopen(fd, "w") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
os.replace(tmp, path)
PY
  echo "updated: $file (autoCompactWindow=300000)"
}
set_compact_window

# set_hook <add|remove> <event> <matcher> <marker> <label> <command>: one trellis hook in ~/.claude/settings.json,
# found again by <marker> in its command.
set_hook() {
  local file="$HOME/.claude/settings.json" action="$1"
  [ "$action" = remove ] && [ ! -f "$file" ] && return
  if $dry; then echo "would $action: $5 in $file"; return; fi
  mkdir -p "$(dirname "$file")"
  python3 - "$file" "$@" <<'PY'
import json, os, sys
path, action, event, matcher, marker, label, cmd = sys.argv[1:]
path = os.path.realpath(path)  # a dotfiles symlink stays a symlink
exists = os.path.exists(path)
before = json.load(open(path)) if exists else {}
data = json.loads(json.dumps(before))
hooks = data.setdefault("hooks", {})
entries = []
for e in hooks.get(event, []):
    kept = [h for h in e.get("hooks", []) if marker not in h.get("command", "")]
    if kept or not e.get("hooks"): entries.append({**e, "hooks": kept} if "hooks" in e else e)
if action == "add":
    entries.append({"matcher": matcher, "hooks": [{"type": "command", "command": cmd, "timeout": 5}]})
if entries: hooks[event] = entries
else: hooks.pop(event, None)
if not hooks: data.pop("hooks", None)
if data == before:
    print(f"unchanged: {path} ({label})"); sys.exit()
mode = os.stat(path).st_mode & 0o777 if exists else 0o600
tmp = path + ".trellis-tmp"
fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
os.fchmod(fd, mode)
with os.fdopen(fd, "w") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
os.replace(tmp, path)
print(f"updated: {path} ({label} {'added' if action == 'add' else 'removed'})")
PY
}

# Runs from the linked babysit-pr skill, so a git pull of trellis updates it too.
set_sleep_hook() {
  set_hook "$1" PreToolUse Bash refuse-long-sleep 'sleep hook' "\"$HOME/.claude/skills/babysit-pr/scripts/refuse-long-sleep\""
}

# Also from a linked skill (full-send), after asks to the user and at the end of each turn.
set_question_hooks() {
  local cmd="\"$HOME/.claude/skills/full-send/scripts/question-title\""
  set_hook "$1" PostToolUse mcp__t3-code__send_to_user question-title 'question title hook (ask)' "$cmd"
  set_hook "$1" Stop '' question-title 'question title hook (turn end)' "$cmd"
}

if $uninstall; then set_sleep_hook remove; set_question_hooks remove
else set_sleep_hook add; set_question_hooks add; fi

if $backed_up && ! $dry; then echo "backups: $backup"; fi
$uninstall && echo "trellis global layer removed." || echo "trellis global layer installed. New sessions pick it up."
