#!/usr/bin/env python3
"""Per-test table across every batch ever scored: which buyer buys how often on each version.

Reads all coach/batches/*.json (one file = one batch of rows in evals/score.py format), groups them by version
(the commit prefix in the file name), and prints, for every test, sales/batches and mean EUR per version.
Use it to see which buyers a change won or lost, which buyers flip by chance, and where the EUR still is.

Usage:  python3 evals/pertest.py                    -> table of every version
        python3 evals/pertest.py A B                -> only versions whose key starts with A or B (e.g. 01a221b0 01a221e7)
        python3 evals/pertest.py --json             -> machine-readable
"""
from __future__ import annotations

import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from score import value  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
ALIASES = {"e912": "01a221b0-e919"}  # Alex's v3 batches, same commit as ours


def version_labels() -> dict[str, str]:
    """Map commit prefixes to the vN that mentions them in CHANGELOG.md."""
    labels, current = {}, None
    try:
        for line in open(os.path.join(ROOT, "CHANGELOG.md")):
            m = re.match(r"## (v\d+)", line)
            if m:
                current = m.group(1)
            for c in re.findall(r"01a2[0-9a-f]{4}-[0-9a-f]{4}", line):
                labels.setdefault(c, current)
    except OSError:
        pass
    labels.setdefault("01a221b0-e919", "v3")
    return labels


def load() -> dict[str, list[list[dict]]]:
    groups: dict[str, list[list[dict]]] = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "coach/batches/*.json"))):
        key = re.sub(r"-\d+\.json$", "", os.path.basename(f))
        key = ALIASES.get(key, key)
        try:
            rows = json.load(open(f))
        except (OSError, ValueError):
            continue
        if isinstance(rows, list) and rows:
            groups.setdefault(key, []).append(rows)
    return groups


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    groups = load()
    if args:
        groups = {k: v for k, v in groups.items() if any(k.startswith(a) for a in args)}
    labels = version_labels()
    table: dict[str, dict[str, tuple[int, int, float]]] = {}
    totals = {}
    for key, batches in groups.items():
        sums = []
        for rows in batches:
            s = 0.0
            for r in rows:
                name = str(r.get("test_name", "?"))[:5]
                v, _ = value(r)
                s += v if not name.upper().startswith("H-") else 0
                sold, n, eur = table.setdefault(name, {}).get(key, (0, 0, 0.0))
                table[name][key] = (sold + (v > 0), n + 1, eur + v)
            sums.append(s)
        totals[key] = sums
    keys = sorted(groups, key=lambda k: k)
    if "--json" in sys.argv:
        print(json.dumps({"versions": {k: {"label": labels.get(k, "?"), "batch_public_eur": totals[k]} for k in keys},
                          "tests": {t: {k: {"sold": c[0], "runs": c[1], "mean_eur": round(c[2] / c[1], 1)}
                                        for k, c in row.items()} for t, row in sorted(table.items())}}))
        return 0
    head = "test  " + "".join(f"{(labels.get(k) or '?') + ' ' + k[4:8]:>14}" for k in keys)
    print(head)
    for t in sorted(table):
        cells = []
        for k in keys:
            c = table[t].get(k)
            cells.append(f"{'':>14}" if not c else f"{c[0]}/{c[1]} {c[2] / c[1]:>6.0f}".rjust(14))
        print(f"{t:<6}" + "".join(cells))
    print("mean  " + "".join(f"{sum(totals[k]) / len(totals[k]):>14.0f}" for k in keys))
    print("batch " + "".join(f"{len(totals[k]):>14}" for k in keys))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
