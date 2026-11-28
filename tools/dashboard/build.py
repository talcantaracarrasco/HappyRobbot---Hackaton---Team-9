#!/usr/bin/env python3
"""Build the team dashboard (tools/dashboard/dashboard.html). Read-only: it never runs the coach or touches the platform.

Sources:
  CHANGELOG.md            versions, times, deployed / rolled back, made by
  coach/state.json        deployed version, round, ideas tried, known losses
  coach/batches/*.json    scored with evals/score.py (official formula), per test
  tools/dashboard/snapshot.json   platform + Twin numbers fetched through the MCP (orders per 15 min, test counts)

Usage: python3 tools/dashboard/build.py
"""
from __future__ import annotations

import datetime as dt
import glob
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True  # importing evals/score.py must not leave __pycache__ in the repo
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
BASELINE_EUR = 6473.2  # starting agent on the organizers' leaderboard (BUILD_DAY.md)

spec = importlib.util.spec_from_file_location("score", os.path.join(ROOT, "evals", "score.py"))
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)


def read(path: str) -> str:
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def parse_changelog() -> list[dict]:
    versions = []
    for block in re.split(r"(?m)^(?=## v)", read("CHANGELOG.md")):
        m = re.match(r"## (v\d+) · (\d\d:\d\d) · (.+)", block)
        if not m:
            continue  # template block "vN · HH:MM" or file header
        fields = dict(re.findall(r"(?m)^(made by|evidence|change|result|notes):\s*(.+)$", block))
        status = m.group(3).strip()
        versions.append({
            "version": m.group(1),
            "time": m.group(2),
            "status": "deployed" if status.startswith("deployed") else "rolled back" if "rolled" in status else status,
            "made_by": fields.get("made by", "").strip(),
            "result": fields.get("result", "").strip(),
            "change": fields.get("change", "").strip(),
            "evidence": fields.get("evidence", "").strip(),
            "notes": fields.get("notes", "").strip(),
            "commits": re.findall(r"commit ([0-9a-f]{8}-[0-9a-f]{4})", block),
        })
    return sorted(versions, key=lambda v: int(v["version"][1:]))


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def main() -> None:
    state = json.loads(read("coach/state.json"))
    versions = parse_changelog()
    tried = {t["version"]: t for t in state.get("tried", []) if isinstance(t, dict) and "version" in t}  # the coach sometimes logs a plain-text note
    deployed = state.get("deployed", {})
    deployed_ids = [deployed.get("commit_id", ""), deployed.get("runs_commit_id", "")]

    def version_of(prefix: str) -> str:
        for v in versions:
            if any(c.startswith(prefix) or prefix.startswith(c) for c in v["commits"]):
                return v["version"]
        if any(prefix in c for c in deployed_ids if c):
            return deployed.get("version", "?")
        return "?"

    batches = []
    for path in sorted(glob.glob(os.path.join(ROOT, "coach", "batches", "*.json"))):
        name = os.path.basename(path)[:-5]
        prefix = name.rsplit("-", 1)[0]
        runs = json.load(open(path, encoding="utf-8"))
        rows = []
        for r in runs:
            val, why = score.value(r)
            o = (r.get("orders") or [{}])[0] if r.get("orders") else None
            rows.append({
                "test": str(r.get("test_name", "?"))[:5],
                "name": r.get("test_name", "?"),
                "eur": round(val, 2),
                "why": why,
                "lost": r.get("lost_reason", ""),
                "northstar": r.get("northstar"),
                "order": f'{o.get("plan_id")}{"+" + (",".join(map(str, o["extra_ids"])) if isinstance(o["extra_ids"], list) else str(o["extra_ids"])) if o.get("extra_ids") else ""} · {o.get("final_monthly_fee")} €/mes'
                         f'{" · -" + str(o.get("discount_pct")) + "%" if o.get("discount_pct") else ""}'
                         f'{" · alta perdonada" if o.get("setup_waived") else ""}' if o else "",
            })
        pub = [x for x in rows if not x["test"].upper().startswith("H-")]
        held = [x for x in rows if x["test"].upper().startswith("H-")]
        batches.append({
            "file": name,
            "version": version_of(prefix),
            "mtime": dt.datetime.fromtimestamp(os.path.getmtime(path)).strftime("%H:%M"),
            "public_eur": round(sum(x["eur"] for x in pub), 2),
            "public_sales": sum(x["eur"] > 0 for x in pub),
            "heldout_eur": round(sum(x["eur"] for x in held), 2),
            "heldout_n": len(held),
            "violations": sum(x["eur"] < 0 for x in rows),
            "rows": rows,
        })

    for v in versions:
        vb = [b for b in batches if b["version"] == v["version"]]
        v["batches"] = len(vb)
        v["mean_eur"] = round(sum(b["public_eur"] for b in vb) / len(vb), 1) if vb else None
        v["idea"] = tried.get(v["version"], {}).get("idea", "")

    snap_path = os.path.join(HERE, "snapshot.json")
    snapshot = json.load(open(snap_path, encoding="utf-8")) if os.path.exists(snap_path) else {}

    last_round = git("log", "-1", "--format=%ad|%s", "--date=format:%H:%M", "--grep=^coach: round")
    data = {
        "built_at": dt.datetime.now().strftime("%H:%M"),
        "baseline_eur": BASELINE_EUR,
        "deployed": {
            "version": deployed.get("version"),
            "leaderboard_estimate": deployed.get("mean_public_eur_estimate"),
            "mean_public_eur": deployed.get("mean_public_eur"),
            "batch_public_eur": deployed.get("batch_public_eur", []),
            "note": deployed.get("note", ""),
        },
        "coach": {
            "round": state.get("round"),
            "status": state.get("status"),
            "last_round": dict(zip(["time", "subject"], last_round.split("|", 1))) if last_round else None,
        },
        "known_losses": state.get("known_losses", []),
        "versions": versions,
        "batches": batches,
        "snapshot": snapshot,
        "commits": [dict(zip(["hash", "time", "author", "subject"], line.split("|", 3)))
                    for line in git("log", "-10", "--format=%h|%ad|%an|%s", "--date=format:%H:%M").splitlines()],
    }

    # rev changes only when the data changes; the deployed page polls version.txt and reloads on a new rev.
    template_text = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    data["rev"] = hashlib.sha1((json.dumps({k: v for k, v in data.items() if k != "built_at"}, sort_keys=True)
                                + template_text).encode()).hexdigest()[:12]  # a redesign also reloads open tabs
    out_dir = os.environ.get("DASHBOARD_OUT", HERE)  # live.sh builds into the git-ignored site/ folder
    os.makedirs(out_dir, exist_ok=True)

    template = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    # Opened as a local file there is no publish skeleton, so declare the encoding ourselves (accents, €).
    out = '<!doctype html>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n' \
          + template.replace("/*__DATA__*/null", payload)
    name = "index.html" if out_dir != HERE else "dashboard.html"
    with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
        f.write(out)
    with open(os.path.join(out_dir, "version.txt"), "w", encoding="utf-8") as f:
        f.write(data["rev"])
    print(f"dashboard.html written: {len(versions)} versions, {len(batches)} batches")


if __name__ == "__main__":
    main()
