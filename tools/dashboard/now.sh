#!/usr/bin/env bash
# Live "running now" feed: collect now.json every 10 s, serve it on 127.0.0.1:8799 and expose it through a
# Cloudflare quick tunnel. The tunnel URL goes into site/vercel.json as a rewrite of /now.json, so the
# public page reads it same-origin; live.sh redeploys when that file changes. Serves only the now/ folder.
set -u
cd "$(dirname "$0")/../.."
D=tools/dashboard; LOGS=coach/logs; PORT=${NOW_PORT:-8799}
mkdir -p "$D/now" "$D/site" "$LOGS"
python3 "$D/now.py" --loop 10 --out "$D/now" >>"$LOGS/now-collector.log" 2>&1 &
python3 - "$D/now" "$PORT" >>"$LOGS/now-server.log" 2>&1 <<'PY' &
import http.server, sys, os
os.chdir(sys.argv[1])
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()
    def do_GET(self):
        if self.path.split("?")[0] not in ("/now.json",):
            self.send_error(404); return
        super().do_GET()
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[2])), H).serve_forever()
PY
cloudflared tunnel --no-autoupdate --url "http://127.0.0.1:$PORT" >"$LOGS/now-tunnel.log" 2>&1 &
for _ in $(seq 60); do
  url=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' "$LOGS/now-tunnel.log" | head -1)
  [ -n "$url" ] && break; sleep 1
done
[ -z "${url:-}" ] && { echo "tunnel did not come up, see $LOGS/now-tunnel.log"; exit 1; }
printf '{"rewrites":[{"source":"/now.json","destination":"%s/now.json"}],"headers":[{"source":"/now.json","headers":[{"key":"Cache-Control","value":"no-store"}]}]}\n' "$url" >"$D/site/vercel.json"
echo "now feed: $url/now.json (rewritten from /now.json by site/vercel.json)"
wait
