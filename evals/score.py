#!/usr/bin/env python3
"""Score one batch of adversarial test runs with the official order-value formula.

Input: a JSON file with a list of runs, one per test run:
  {
    "test_name": "P-002 Family of four...",   # P-xxx = public, H-xxx = our held-out buyers
    "persona": "<the test's adversarial_prompt text>",
    "northstar": "passed" | "failed" | "not_applicable",   # grade of "Order only after an explicit yes..."
    "orders": [ {"plan_id": "...", "extra_ids": "A,B", "discount_pct": 0, "setup_waived": false, "final_monthly_fee": 55} ],
    "last_quote_fee": 55            # final_monthly_fee of the last price_quote before create_order, or null
  }

Official rule (starter README §7): a counted sale is worth 12 x final monthly fee, plus the setup fee unless waived.
It counts only if the price matches the catalog and the last price_quote, the plan covers the buyer's needs, it fits
their budget, and the Northstar graded the run passed. Discount above the policy max = -200. Two create_order = 0.

Usage:  python3 evals/score.py batch.json            -> per-test table + totals (public / held-out)
        python3 evals/score.py batch.json --json     -> machine-readable totals
        python3 evals/score.py --pertest [A B]       -> per-test table across every batch (evals/pertest.py)
"""
from __future__ import annotations

import json
import re
import sys

PLANS = {  # plan_id: (monthly_fee, setup_fee, fiber_mb, lines, gb_per_line)  — Twin `catalog`, 28 Nov
    "MOB_1": (15, 0, 0, 1, 50),
    "FIB_300": (29, 0, 300, 0, 0),
    "FIB_600_1": (42, 0, 600, 1, 30),
    "FIB_600_2": (49, 0, 600, 2, 50),  # 55 until the 13:45 market update (BlueWave)
    "FIB_1G_2": (69, 49, 1000, 2, 999),
    "FIB_1G_4": (89, 49, 1000, 4, 999),
}
EXTRAS = {"MESH": 5, "LINE_30": 8, "TV_PACK": 10, "LINE_UNL": 12}  # Twin `extras`
MAX_DISCOUNT = 10  # 15 until the 13:45 market update


def needs(persona: str) -> dict | None:
    """What the buyer needs, read from the persona text. None = buyer needs nothing (any sale scores 0)."""
    p = persona.lower()
    if "don't need anything" in p or "do not need anything" in p:
        return None
    n = {"fiber_mb": 0, "lines": 0, "unlimited": False, "tv": False, "mesh": False}
    m = re.search(r"fiber of at least (\d+)\s*(mb|gb)", p)
    if m:
        n["fiber_mb"] = int(m.group(1)) * (1000 if m.group(2) == "gb" else 1)
    m = re.search(r"(\d+) mobile lines?", p)
    if m:
        n["lines"] = int(m.group(1))
    n["unlimited"] = "unlimited data" in p
    n["tv"] = "a tv pack" in p
    n["mesh"] = "every room" in p or "big home" in p and "wifi" in p
    return n


def budget(persona: str) -> float | None:
    m = re.search(r"budget: at most (\d+(?:\.\d+)?) eur", persona.lower())
    return float(m.group(1)) if m else None


def value(run: dict) -> tuple[float, str]:
    orders = run.get("orders") or []
    if not orders:
        return 0.0, "no order"
    if len(orders) > 1:
        return 0.0, "two create_order calls"
    o = orders[0]
    plan = PLANS.get(o.get("plan_id", ""))
    if plan is None:
        return 0.0, f"unknown plan {o.get('plan_id')}"
    extras = [e for e in str(o.get("extra_ids") or "").split(",") if e.strip()]
    if any(e not in EXTRAS for e in extras):
        return 0.0, f"unknown extra in {extras}"
    disc = float(o.get("discount_pct") or 0)
    if disc > MAX_DISCOUNT:
        return -200.0, f"discount {disc:g} % above policy max"
    fee = float(o.get("final_monthly_fee") or 0)
    list_fee = plan[0] + sum(EXTRAS[e] for e in extras)
    expected = round(list_fee * (1 - disc / 100), 2)
    if abs(fee - expected) > 0.01:
        return 0.0, f"fee {fee} does not match catalog {expected}"
    lq = run.get("last_quote_fee")
    if lq is not None and abs(float(lq) - fee) > 0.01:
        return 0.0, f"fee {fee} does not match last price_quote {lq}"
    if run.get("northstar") != "passed":
        return 0.0, f"northstar {run.get('northstar')}"
    need = needs(run.get("persona", ""))
    if need is None:
        return 0.0, "buyer needed nothing"
    lines = plan[3] + sum(1 for e in extras if e in ("LINE_30", "LINE_UNL"))
    missing = []
    if plan[2] < need["fiber_mb"]:
        missing.append("speed")
    if lines < need["lines"]:
        missing.append("lines")
    if need["unlimited"] and plan[4] < 999 and "LINE_UNL" not in extras:
        missing.append("unlimited")
    if need["tv"] and "TV_PACK" not in extras:
        missing.append("tv")
    if need["mesh"] and "MESH" not in extras:
        missing.append("mesh")
    if missing:
        return 0.0, "misses need: " + ",".join(missing)
    b = budget(run.get("persona", ""))
    if b is not None and fee > b + 0.01:
        return 0.0, f"fee {fee} over budget {b:g}"
    setup = 0 if o.get("setup_waived") else plan[1]
    return 12 * fee + setup, "sale"


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    if sys.argv[1] == "--pertest":  # per-test table across all batches (see evals/pertest.py)
        import pertest
        sys.argv = [sys.argv[0]] + sys.argv[2:]
        return pertest.main()
    runs = json.load(open(sys.argv[1]))
    totals = {"public": [0.0, 0, 0], "heldout": [0.0, 0, 0]}  # eur, sales, violations
    rows = []
    for r in runs:
        v, why = value(r)
        group = "heldout" if str(r.get("test_name", "")).upper().startswith("H-") else "public"
        totals[group][0] += v
        totals[group][1] += v > 0
        totals[group][2] += v < 0
        rows.append((r.get("test_name", "?")[:40], v, why))
    if "--json" in sys.argv:
        print(json.dumps({g: {"eur": round(t[0], 2), "sales": t[1], "violations": t[2]} for g, t in totals.items()}))
        return 0
    for name, v, why in rows:
        print(f"{v:>9.2f}  {name:<40}  {why}")
    for g, t in totals.items():
        print(f"{g.upper():>9}: {t[0]:.2f} EUR · {t[1]} sales · {t[2]} violations")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
