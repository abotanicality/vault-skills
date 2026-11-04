#!/bin/sh
# Point git at the tracked hooks in .githooks/. Run once per clone.
set -e
root=$(git rev-parse --show-toplevel)
chmod +x "$root"/.githooks/* "$root"/scripts/install-hooks.sh
git -C "$root" config core.hooksPath .githooks
echo "Hooks installed: pre-commit, commit-msg, pre-push (core.hooksPath=.githooks)"
