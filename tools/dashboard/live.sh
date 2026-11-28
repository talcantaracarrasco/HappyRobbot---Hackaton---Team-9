#!/usr/bin/env bash
# Keep the public dashboard live: rebuild every 60 s, deploy to Vercel when the data changed.
# Read-only on the coach: builds into the git-ignored tools/dashboard/site/, never runs git.
# Usage: tools/dashboard/live.sh   (STOP=1700 to stop at 17:00 Madrid; MIN_GAP=120 s between deploys)
set -u
cd "$(dirname "$0")/../.."
SITE=tools/dashboard/site
STOP=${STOP:-1700}; MIN_GAP=${MIN_GAP:-120}
mkdir -p "$SITE"
deployed=""; last_deploy=0  # site/.vercel links the Vercel project
while [ "$(TZ=Europe/Madrid date +%H%M)" -lt "$STOP" ]; do
  if DASHBOARD_OUT="$SITE" python3 tools/dashboard/build.py >/dev/null 2>&1; then
    rev=$(cat "$SITE/version.txt" "$SITE/vercel.json" 2>/dev/null | shasum | cut -c1-12); now=$(date +%s)
    if [ "$rev" != "$deployed" ] && [ $((now - last_deploy)) -ge "$MIN_GAP" ]; then
      if (cd "$SITE" && vercel deploy --prod --yes 2>/dev/null | grep -q '"readyState": "READY"'); then
        deployed=$rev; last_deploy=$now
        echo "$(TZ=Europe/Madrid date +%H:%M:%S) deployed rev $rev -> https://team9-coach-dashboard.vercel.app"
      else
        echo "$(TZ=Europe/Madrid date +%H:%M:%S) deploy failed (rev $rev), retry next tick"
      fi
    fi
  else
    echo "$(TZ=Europe/Madrid date +%H:%M:%S) build failed, keeping the last deploy"
  fi
  sleep 60
done
