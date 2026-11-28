#!/usr/bin/env bash
# Run the coach: one headless Claude Code round at a time, until 15:50 Madrid or MAX_ROUNDS.
# Uses your Claude Code login (subscription) unless ANTHROPIC_API_KEY is set in the environment.
# Usage: coach/run.sh            (from anywhere; logs go to coach/logs/)
#        MAX_ROUNDS=1 coach/run.sh   (a single round, e.g. for the demo recording)
set -euo pipefail
cd "$(dirname "$0")/.."

MAX_ROUNDS="${MAX_ROUNDS:-12}"
STOP_AT="${STOP_AT:-1550}"          # HHMM, Europe/Madrid
MODEL="${COACH_MODEL:-sonnet}"
mkdir -p coach/logs

PROMPT='Read coach/CLAUDE.md and do exactly one coach round as it describes, then exit.'
TOOLS='mcp__happyrobot__*,Agent,Read,Write,Edit,Bash(python3 evals/score.py*),Bash(python3 tools/bus.py*),Bash(git *),Bash(date*),Bash(mkdir*),Bash(ls*),Bash(cat*)'

for ((i = 1; i <= MAX_ROUNDS; i++)); do
  now=$(TZ=Europe/Madrid date +%H%M)
  if ((10#$now >= 10#$STOP_AT)); then
    echo "[coach] $now >= $STOP_AT: freeze, stopping"; break
  fi
  log="coach/logs/round-$(TZ=Europe/Madrid date +%H%M)-$i.log"
  echo "[coach] round $i starting $(TZ=Europe/Madrid date +%H:%M), log $log"
  git pull --rebase --quiet || true
  if ! claude -p "$PROMPT" --model "$MODEL" --allowedTools "$TOOLS" --output-format text >"$log" 2>&1; then
    echo "[coach] round $i exited with an error (see $log)"
  fi
  tail -n 3 "$log"
done
echo "[coach] done"
