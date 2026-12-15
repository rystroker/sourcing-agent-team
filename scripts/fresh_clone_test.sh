#!/bin/bash
# Fresh-clone test (Ryan, 2026-12-15, contact-info plan): the 6:02 am run and every cloud session start from a clone,
# with no git-ignored file from an earlier session. Both must pass there:
#   1. check_run --test      2. a dry build of the run date (refresh_today --dry-run)      3. lib/pii.py --test
# Usage: scripts/fresh_clone_test.sh [DATE] [REF]   (REF defaults to the current HEAD, so a branch is tested as is)
set -u
d=${1:-$(TZ=America/New_York date +%F)}
ref=${2:-HEAD}
src=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d "${TMPDIR:-/tmp}/fresh-clone.XXXXXX")
trap 'rm -rf "$tmp"' EXIT
git clone -q --no-local "$src" "$tmp/repo" && git -C "$tmp/repo" checkout -q "$(git -C "$src" rev-parse "$ref")" || { echo "FAIL clone"; exit 1; }
cd "$tmp/repo" || exit 1
export SOURCING_PRIVATE_DIR="$tmp/private"   # an empty private dir: nothing carried over from this machine
fail=0
step() { local name=$1; shift; if "$@" >"$tmp/$name.log" 2>&1; then echo "PASS $name"; else echo "FAIL $name (last lines:)"; tail -5 "$tmp/$name.log" | sed 's/^/    /'; fail=1; fi; }
step pii_selftest python3 -I lib/pii.py --test
step check_run_test python3 -I scripts/check_run.py --test
step dry_build python3 -I scripts/refresh_today.py --date "$d" --dry-run --no-sync-check
[ $fail = 0 ] && echo "fresh clone: PASS" || echo "fresh clone: FAIL"
exit $fail
