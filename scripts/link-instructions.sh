#!/bin/sh
# Makes each agent load global/INSTRUCTIONS.md from this clone.
# Safe to rerun. Edit the files in global/, never the linked copies.
#
#   Claude Code: adds a managed @import block to ~/.claude/CLAUDE.md and
#                links writing-guide.md into ~/.claude/.
#   Codex:       links ~/.codex/AGENTS.md to INSTRUCTIONS.md and
#                writing-guide.md into ~/.codex/. An existing regular
#                AGENTS.md is moved to AGENTS.md.bak first.
set -eu

root=$(cd "$(dirname "$0")/.." && pwd)
src="$root/global/INSTRUCTIONS.md"
guide="$root/global/writing-guide.md"
begin='<!-- vault-instructions:begin -->'
end='<!-- vault-instructions:end -->'

link() { # link <target> <path>
  if [ -e "$2" ] && [ ! -L "$2" ]; then mv "$2" "$2.bak"; echo "backed up $2 to $2.bak"; fi
  ln -sfn "$1" "$2"
  echo "linked $2"
}

# Claude Code
mkdir -p "$HOME/.claude"
cm="$HOME/.claude/CLAUDE.md"
touch "$cm"
tmp=$(mktemp)
awk -v b="$begin" -v e="$end" '$0==b{skip=1} !skip{print} $0==e{skip=0}' "$cm" > "$tmp"
printf '%s\n@%s\n%s\n' "$begin" "$src" "$end" >> "$tmp"
cat "$tmp" > "$cm"
rm -f "$tmp"
echo "updated $cm"
link "$guide" "$HOME/.claude/writing-guide.md"

# Codex
if [ -d "$HOME/.codex" ]; then
  if [ -e "$HOME/.codex/AGENTS.override.md" ]; then
    echo "warning: ~/.codex/AGENTS.override.md exists and hides AGENTS.md" >&2
  fi
  link "$src" "$HOME/.codex/AGENTS.md"
  link "$guide" "$HOME/.codex/writing-guide.md"
else
  echo "skipped Codex: ~/.codex not found"
fi
