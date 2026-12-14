#!/bin/bash
# Screenshots of the wizard with headless Chrome, one per tab, light and dark.
# Run from the worktree root: bash lukas/version-2/wizard/shot.sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PAGE="file://$HERE/index.html"
OUT="$HERE/shots"
mkdir -p "$OUT"
LOG="$OUT/console.log"
: > "$LOG"
# Chrome on macOS ignores TMPDIR and uses the system temp folder, which the sandbox denies. This variable is Chrome's own override.
export MAC_CHROMIUM_TMPDIR="${TMPDIR:-/tmp/claude}"
TABS="${1:-today holes tobe closed details}"   # a tab, or a deep link such as holes/H8
THEMES="${2:-light dark}"
SIZE="${3:-1500,2600}"
EXTRA_FLAG="${4:-}"   # for example --force-prefers-reduced-motion
for tab in $TABS; do
  for theme in $THEMES; do
    name="${tab//\//-}-$theme"
    "$CHROME" --headless=new --disable-gpu --hide-scrollbars --no-first-run --no-default-browser-check --disable-crash-reporter \
      --user-data-dir="$MAC_CHROMIUM_TMPDIR/wizard-profile" --enable-logging=stderr --v=0 \
      --window-size="$SIZE" --virtual-time-budget=6000 $EXTRA_FLAG \
      --screenshot="$OUT/$name.png" "$PAGE?theme=$theme#$tab" 2>>"$LOG" >/dev/null || echo "shot failed: $tab $theme"
  done
done
echo "console errors:"
grep -iE 'console|uncaught|error' "$LOG" | grep -v 'ERROR:.*(gpu|dbus|bluetooth|sandbox|viz|chrome_crashpad|skia|fontconfig)' | head -20 || true
ls -la "$OUT"/*.png
