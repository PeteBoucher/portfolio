#!/bin/bash
# Refresh git-derived stats in projects.json, then commit and push if anything changed.
# Run weekly (Mondays 09:00) by ~/Library/LaunchAgents/com.peteboucher.portfolio-refresh.plist.
set -euo pipefail
cd "$(dirname "$0")/.."

git pull --ff-only --quiet
/usr/bin/python3 scripts/update.py

if git diff --quiet projects.json; then
  echo "$(date '+%F %T') no changes"
  exit 0
fi

git commit --quiet -m "Refresh project stats $(date +%F)" projects.json
git push --quiet
echo "$(date '+%F %T') pushed"
