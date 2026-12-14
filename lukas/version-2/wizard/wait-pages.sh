#!/bin/bash
# Wait until the latest GitHub Pages build of the fork finishes, then say if the live page holds the given text.
# Usage: bash lukas/version-2/wizard/wait-pages.sh "text that must be on the live page"
NEEDLE="${1:-<title>}"
while true; do
  s=$(gh api repos/lukaskellerstein/ProtoBot/pages/builds/latest --jq '.status + " " + .commit[0:7]' 2>/dev/null)
  st="${s%% *}"
  if [ "$st" = built ] || [ "$st" = errored ]; then break; fi
  sleep 20
done
echo "build: $s"
echo "live has the text: $(curl -s https://lukaskellerstein.github.io/ProtoBot/ | grep -c "$NEEDLE")"
