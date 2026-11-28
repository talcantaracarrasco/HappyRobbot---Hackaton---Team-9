#!/usr/bin/env python3
"""What is running right now on the coach Mac -> now.json (served live by tools/dashboard/now.sh).

Read-only. Sources: running `claude -p` processes (coach rounds, explorer lanes), their Claude Code
transcripts (~/.claude/projects/<repo>/*.jsonl, incl. subagents), coach/state.json and coach/leads.md.
Only tool names, short whitelisted inputs and the first lines of the agent's own text are published;
anything that looks like a key is redacted.

Usage: python3 tools/dashboard/now.py [--loop SECONDS] [--out DIR]
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import re
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TRANSCRIPTS = os.path.expanduser("~/.claude/projects/" + ROOT.replace("/", "-").replace("Projects", "projects"))
ACTIVE_S = 300          # a transcript written in the last 5 min counts as running
EVENTS_PER_LANE = 8
SECRET = re.compile(r"(sk-ant-[\w-]+|sk-[\w-]{20,}|(?i:(?:api[_-]?key|token|secret|password)\s*[:=]\s*)\S+)")
INPUT_KEYS = ("test_name", "name", "branch_name", "title", "description", "file_path", "command", "suite_id",
              "test_ids", "model", "message", "query", "action", "pattern")


def clean(s, n: int) -> str:
    s = SECRET.sub("[redacted]", " ".join(str(s).split()))
    return s if len(s) <= n else s[: n - 1] + "…"


def madrid(ts: str) -> str:
    try:
        t = dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))
        return t.astimezone(dt.timezone(dt.timedelta(hours=1))).strftime("%H:%M:%S")  # Madrid = UTC+1 in November
    except Exception:
        return ""


def summarize_tool(name: str, inp: dict) -> str:
    short = name.replace("mcp__happyrobot__", "happyrobot · ").replace("mcp__happyrobot-mcp-prisma__", "happyrobot · ")
    if name == "Bash" and inp.get("description"):
        return "shell · " + clean(inp["description"], 120)
    parts = []
    for k in INPUT_KEYS:
        if k in inp and inp[k] not in (None, "", []):
            v = inp[k]
            if k == "file_path":
                v = os.path.relpath(v, ROOT) if str(v).startswith(ROOT) else os.path.basename(str(v))
            parts.append(f"{k}={clean(v if not isinstance(v, list) else ','.join(map(str, v)), 90)}")
        if len(parts) == 2:
            break
    return short + (" (" + ", ".join(parts) + ")" if parts else "")


def lane_of(prompt: str) -> tuple[str, str, str]:
    m = re.search(r"explorer lane (X\d+)", prompt)
    if m:
        cand = re.search(r"Your candidate(?: is)?[:]?\s*(.+)", prompt)
        return f"explorer-{m.group(1)}", f"Explorador {m.group(1)}", clean(cand.group(1) if cand else "", 220)
    if "coach round" in prompt:
        return "coach", "Coach (ronda del bucle)", "diagnostica llamadas perdidas, prueba candidatos contra control, decide keep / rollback"
    return "other", "Otra sesión", clean(prompt, 160)


def read_jsonl(path: str) -> list[dict]:
    out = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def lane_from_transcript(path: str) -> dict | None:
    rows = read_jsonl(path)
    prompt = next((r.get("content", "") for r in rows if r.get("type") == "queue-operation" and r.get("content")), "")
    if not prompt:
        return None
    key, label, goal = lane_of(prompt)
    started = next((madrid(r["timestamp"]) for r in rows if r.get("timestamp")), "")
    events, pending, calls, n_tools = [], {}, 0, 0
    for r in rows:
        msg = r.get("message") or {}
        if not r.get("timestamp"):
            continue  # untimestamped copies of the same tool call (hook rewrites) would show twice
        ts = madrid(r["timestamp"])
        for c in msg.get("content") or [] if isinstance(msg.get("content"), list) else []:
            if c.get("type") == "tool_use":
                n_tools += 1
                s = summarize_tool(c.get("name", ""), c.get("input") or {})
                if re.search(r"trigger_run|run_test_suite|run_prompt_test|run_adversarial_test", c.get("name", "")):
                    calls += 1
                pending[c.get("id")] = s
                events.append({"t": ts, "kind": "tool", "text": s})
            elif c.get("type") == "tool_result":
                pending.pop(c.get("tool_use_id"), None)
            elif c.get("type") == "text" and msg.get("role") == "assistant" and c.get("text", "").strip():
                events.append({"t": ts, "kind": "say", "text": clean(c["text"], 280)})
    subs = glob.glob(os.path.join(path[:-6], "subagents", "*.jsonl"))
    now = time.time()
    live_subs = [s for s in subs if now - os.path.getmtime(s) < ACTIVE_S]
    return {
        "key": key, "label": label, "goal": goal, "started": started,
        "updated": dt.datetime.fromtimestamp(os.path.getmtime(path)).strftime("%H:%M:%S"),
        "idle_s": int(now - max([os.path.getmtime(path)] + [os.path.getmtime(s) for s in subs])),
        "tools_used": n_tools, "test_launches": calls,
        "waiting_on": list(pending.values())[-1] if pending else None,
        "subagents": {"total": len(subs), "running": len(live_subs)},
        "events": events[-EVENTS_PER_LANE:],
    }


def processes() -> dict:
    ps = subprocess.run(["ps", "-axo", "pid=,etime=,command="], capture_output=True, text=True).stdout
    out = {"coach_loop": False, "claude_p": 0, "dashboard": False}
    for line in ps.splitlines():
        if "coach/run.sh" in line and "grep" not in line:
            out["coach_loop"] = True
        if re.search(r"(^|/)claude -p ", line.split(None, 2)[-1] if line.strip() else ""):
            out["claude_p"] += 1
        if "tools/dashboard/live.sh" in line:
            out["dashboard"] = True
    return out


def leads_status() -> list[str]:
    try:
        text = open(os.path.join(ROOT, "coach", "leads.md"), encoding="utf-8").read()
    except OSError:
        return []
    return [clean(l.lstrip("#* -"), 200) for l in text.splitlines()
            if re.match(r"^\s*(##\s*)?(EXPLORING|READY)\b", l) or re.search(r"\*\*X\d+ reported", l)][:6]


def collect() -> dict:
    now = time.time()
    lanes = []
    for p in sorted(glob.glob(os.path.join(TRANSCRIPTS, "*.jsonl")), key=os.path.getmtime, reverse=True):
        if now - os.path.getmtime(p) > ACTIVE_S:
            break
        lane = lane_from_transcript(p)
        if lane and lane["key"] != "other" and not any(l["key"] == lane["key"] for l in lanes):
            lanes.append(lane)
    try:
        state = json.load(open(os.path.join(ROOT, "coach", "state.json"), encoding="utf-8"))
    except (OSError, ValueError):
        state = {}
    return {
        "updated_at": dt.datetime.now().strftime("%H:%M:%S"),
        "machine": processes(),
        "deployed": (state.get("deployed") or {}).get("version"),
        "round": state.get("round"),
        "lanes": lanes,
        "leads": leads_status(),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--loop", type=int, default=0)
    ap.add_argument("--out", default=os.path.join(HERE, "now"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    while True:
        try:
            data = collect()
            tmp = os.path.join(a.out, "now.json.tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
            os.replace(tmp, os.path.join(a.out, "now.json"))
        except Exception as e:  # keep the last good now.json
            print("now.py:", e)
        if not a.loop:
            break
        time.sleep(a.loop)


if __name__ == "__main__":
    main()
