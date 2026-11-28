#!/bin/sh
# apiKeyHelper for Claude Code: prints ANTHROPIC_API_KEY from this repo's .env (never committed).
# Lets each teammate run Claude Code on the hackathon API key instead of a personal subscription.
ENV_FILE="$(cd "$(dirname "$0")/.." && pwd)/.env"
key=$(sed -n 's/^ANTHROPIC_API_KEY=//p' "$ENV_FILE" 2>/dev/null | tail -n 1 | tr -d '"'"'"'\r')
[ -n "$key" ] || { echo "ANTHROPIC_API_KEY not found in $ENV_FILE" >&2; exit 1; }
printf '%s\n' "$key"
