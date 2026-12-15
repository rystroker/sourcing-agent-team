#!/bin/bash
# Commit and push every local change to GitHub (origin main) so the cloud daily run sees it.
# Runs from the project's Stop hook at the end of each Claude Code turn on this Mac, and can be
# run by hand. Never runs in the cloud: the cloud routine commits and pushes its own run.
export GIT_TERMINAL_PROMPT=0
cd "$(dirname "$0")/.." || exit 0
[ "$(uname)" = "Darwin" ] || exit 0
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || exit 0

# One sync at a time across sessions; a stale lock older than 10 minutes is cleared.
lock=.git/claude-sync.lock
if [ -d "$lock" ] && [ -n "$(find "$lock" -maxdepth 0 -mmin +10 2>/dev/null)" ]; then rmdir "$lock" 2>/dev/null; fi
mkdir "$lock" 2>/dev/null || exit 0
trap 'rmdir "$lock" 2>/dev/null' EXIT

msg() { printf '{"systemMessage":"%s"}\n' "$1"; }

if [ -n "$(git status --porcelain)" ]; then
  git add -A
  # Ryan, 2026-12-15 (contact-info plan): a staged phone or email is replaced by a token (value stays in HubSpot), never a failed sync
  q=$(python3 -I lib/pii.py --clean-staged 2>/dev/null)
  [ -n "$q" ] && msg "$q"
  git diff --cached --quiet && exit 0
  git commit -q -m "Auto-sync from local sessions $(date '+%Y-%m-%d %H:%M')" \
    -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || { msg "Git sync: commit failed; nothing pushed."; exit 0; }
fi

git fetch -q origin main || { msg "Git sync: could not reach GitHub; changes are committed locally only."; exit 0; }
if [ -z "$(git log origin/main..HEAD --oneline)" ] && [ -z "$(git log HEAD..origin/main --oneline)" ]; then exit 0; fi

if ! git pull -q --rebase origin main; then
  git rebase --abort 2>/dev/null
  msg "Git sync: GitHub has conflicting changes; local work is committed but not pushed. Ask Claude to resolve it."
  exit 0
fi
git push -q origin HEAD:main || msg "Git sync: push to GitHub failed; changes are committed locally only."
exit 0
