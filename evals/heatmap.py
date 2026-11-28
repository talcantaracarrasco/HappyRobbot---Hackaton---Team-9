#!/usr/bin/env python3
"""Build the per-buyer heatmap page (docs/heatmap.html) from every scored batch and the CHANGELOG.

Rows: the 20 public buyers. Columns: every version tested, oldest first (v3 = deployed control).
Cell: how often that buyer bought on that version (sold / runs) and mean EUR. Re-run after each coach round:
    python3 evals/heatmap.py        -> writes docs/heatmap.html
"""
from __future__ import annotations

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pertest import ROOT, load  # noqa: E402
from score import value  # noqa: E402

# Short Spanish names for the ideas the coach tried (by branch slug); new slugs fall back to the slug itself.
IDEAS = {
    "unknown-detail-close": "«No lo sé» + pedir el sí",
    "included-lines": "Contar líneas incluidas",
    "no-commitment-answer": "«No puedo confirmarlo»",
    "list-price-first": "Sin descuentos en presupuesto",
    "budget-beats-inferred-extras": "Presupuesto antes que extras",
    "cheapest-combo": "Calcular el combo más barato",
    "extras-only-stated-needs": "Extras solo si los pide",
    "offer-table": "Tabla de ofertas en el prompt",
    "offer-table-plus-close": "Tabla + datos + cierre",
}


def changelog_entries() -> dict[str, dict]:
    """commit prefix -> {v, time, status, slug} from CHANGELOG.md entries."""
    out: dict[str, dict] = {}
    text = open(os.path.join(ROOT, "CHANGELOG.md")).read()
    for block in re.split(r"\n(?=## v\d+ )", text):
        m = re.match(r"## (v\d+) · (\d\d:\d\d) · ([^\n]+)", block)
        if not m:
            continue
        v, t, status = m.group(1), m.group(2), m.group(3).strip()
        made = re.search(r"made by:\s*(\w+)", block)
        slug = re.search(r"branch coach-r\d+[a-z]?-([\w-]+)", block)
        commit = None
        for field in ("change:", "result:"):
            line = next((l for l in block.splitlines() if l.startswith(field)), "")
            c = re.search(r"commit (01a2[0-9a-f]{4}-[0-9a-f]{4})", line)
            if c:
                commit = c.group(1)
                break
        if commit:
            out[commit] = {"v": v, "time": t, "status": status, "slug": slug.group(1) if slug else "",
                           "by": made.group(1) if made else ""}
    out.setdefault("01a221b0-e919", {"v": "v3", "time": "11:25", "status": "deployed", "slug": "", "by": "hand"})
    return out


def build() -> dict:
    groups = load()
    meta = changelog_entries()
    tests = json.load(open(os.path.join(ROOT, "coach/tests.json")))
    versions = []
    for key, batches in groups.items():
        info = meta.get(key, {"v": "nueva", "time": "99:99", "status": "testing", "slug": "", "by": "coach"})
        totals, cells = [], {}
        for rows in batches:
            s = 0.0
            for r in rows:
                tid = str(r.get("test_name", "?"))[:5]
                if tid.upper().startswith("H-"):
                    continue
                v, _ = value(r)
                s += v
                c = cells.setdefault(tid, [0, 0, 0.0])
                c[0] += v > 0
                c[1] += 1
                c[2] += v
            totals.append(round(s))
        idea = ("Versión desplegada (hecha a mano)" if info["v"] == "v3" else "Ronda en marcha" if info["status"] == "testing"
                else IDEAS.get(info["slug"], info["slug"]))
        versions.append({"key": key, "v": info["v"], "time": info["time"], "status": info["status"], "idea": idea,
                         "by": info["by"], "batches": totals,
                         "mean": round(sum(totals) / len(totals)) if totals else 0,
                         "cells": {t: {"sold": c[0], "runs": c[1], "eur": round(c[2] / c[1])} for t, c in cells.items()}})
    base = os.environ.get("HEATMAP_BASE", "v38")
    versions.sort(key=lambda x: (x["v"] != base, int(x["v"][1:]) if x["v"][1:].isdigit() else 999))
    buyers = []
    for t in tests:
        tid = t["name"][:5]
        need = re.search(r"What you need: ([^.]*)", t["persona"])
        budget = re.search(r"budget: at most (\d+) EUR", t["persona"], re.I)
        buyers.append({"id": tid, "who": t["name"][6:].rstrip(". "), "need": need.group(1) if need else "no necesita nada",
                       "budget": int(budget.group(1)) if budget else None})
    import datetime
    return {"versions": versions, "buyers": buyers, "base": base, "stamp": datetime.datetime.now().strftime("%H:%M")}


def main() -> int:
    data = build()
    tpl = open(os.path.join(os.path.dirname(__file__), "heatmap_template.html")).read()
    html = tpl.replace("__DATA__", json.dumps(data, ensure_ascii=False)).replace("__BASE__", data["base"])
    out = os.path.join(ROOT, "docs/heatmap.html")
    open(out, "w").write(html)
    print(f"wrote {out}: {len(data['versions'])} versions, {len(data['buyers'])} buyers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
