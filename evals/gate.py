#!/usr/bin/env python3
"""Compare a candidate with POOLED same-hour control batches, per buyer group, with a bootstrap.

Why: a batch of the same agent moves a lot by chance (v25, 14 control batches 14:26-14:50: P- +/- 8 %,
BW- +/- 43 %). An explorer's own 2 controls can be unlucky in either direction, and summed EUR gives the
20 morning buyers 80 % of the weight. This script pools every control batch you pass, scores each group
(P- public, BW- BlueWave, H- held-out) as EUR per test, and says how likely the candidate is really better.

Usage:
  python3 evals/gate.py --candidate 'coach/batches/01a22257-c142-*.json' \
      --control 'coach/batches/01a22254-fc7e-*.json' [--control ...] [--weights P=1,BW=1,H=1] [--boot 2000]

Output per group: tests compared, control and candidate EUR per test, change %, P(candidate better) and a
90 % interval from a bootstrap over runs within each test; then the weighted change and the buyers whose
sale rate moved by half or more. H- rows show test ids only, never personas.
"""
from __future__ import annotations

import argparse
import glob
import json
import random
import sys
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import value  # noqa: E402  (same valuation as every batch report)

GROUPS = ("P", "BW", "H")


def group_of(test_id: str) -> str:
    """P-xxx public, BW-xxx BlueWave, H-xxx held-out."""
    t = test_id.upper()
    return "BW" if t.startswith("BW-") else "H" if t.startswith("H-") else "P"


def load_runs(patterns: list[str]) -> tuple[dict[str, list[float]], int]:
    """{test id: [EUR of each run]} over every batch file matching the patterns, and the batch count."""
    files = sorted({f for p in patterns for f in glob.glob(p)})
    runs: dict[str, list[float]] = {}
    for f in files:
        for row in json.load(open(f)):
            test_id = str(row.get("test_name", "")).split(" ")[0]
            runs.setdefault(test_id, []).append(value(row)[0])
    return runs, len(files)


def group_mean(runs: dict[str, list[float]], tests: list[str]) -> float:
    """Mean over tests of each test's mean EUR: every buyer weighs the same, however often it ran."""
    return mean(mean(runs[t]) for t in tests)


def compare(control: dict[str, list[float]], candidate: dict[str, list[float]],
            weights: dict[str, float], boot: int = 2000, seed: int = 7) -> dict:
    """Per-group and weighted change of the candidate over the pooled control, with a bootstrap."""
    rng = random.Random(seed)
    shared = sorted(set(control) & set(candidate))
    by_group = {g: [t for t in shared if group_of(t) == g] for g in GROUPS}
    by_group = {g: ts for g, ts in by_group.items() if ts}
    if not by_group:
        raise SystemExit("no test appears in both the control and the candidate batches")

    def change(c: dict[str, list[float]], k: dict[str, list[float]], tests: list[str]) -> float:
        base = group_mean(c, tests)
        return (group_mean(k, tests) - base) / base if base else 0.0

    def weighted(changes: dict[str, float]) -> float:
        total = sum(weights.get(g, 0) for g in changes)
        return sum(weights.get(g, 0) * ch for g, ch in changes.items()) / total if total else 0.0

    point = {g: change(control, candidate, ts) for g, ts in by_group.items()}
    samples: dict[str, list[float]] = {g: [] for g in by_group}
    samples["weighted"] = []
    for _ in range(boot):
        c = {t: rng.choices(control[t], k=len(control[t])) for t in shared}
        k = {t: rng.choices(candidate[t], k=len(candidate[t])) for t in shared}
        chs = {g: change(c, k, ts) for g, ts in by_group.items()}
        for g, ch in chs.items():
            samples[g].append(ch)
        samples["weighted"].append(weighted(chs))

    def summary(xs: list[float], pt: float) -> dict:
        xs = sorted(xs)
        return {"change": pt, "p_better": sum(x > 0 for x in xs) / len(xs),
                "lo": xs[int(0.05 * len(xs))], "hi": xs[int(0.95 * len(xs)) - 1]}

    out = {g: {**summary(samples[g], point[g]), "tests": len(ts),
               "control_per_test": group_mean(control, ts), "candidate_per_test": group_mean(candidate, ts)}
           for g, ts in by_group.items()}
    out["weighted"] = summary(samples["weighted"], weighted(point))
    rate = lambda xs: sum(x > 0 for x in xs) / len(xs)  # noqa: E731
    moved = [(t, rate(control[t]), rate(candidate[t])) for t in shared]
    out["movers"] = sorted([m for m in moved if abs(m[2] - m[1]) >= 0.5], key=lambda m: m[2] - m[1])
    return out


def parse_weights(text: str) -> dict[str, float]:
    return {k.strip().upper(): float(v) for k, v in (p.split("=") for p in text.split(",") if p.strip())}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--candidate", action="append", required=True, help="glob of the candidate's batch files")
    ap.add_argument("--control", action="append", required=True, help="glob of same-hour control batch files")
    ap.add_argument("--weights", default="P=1,BW=1,H=1", help="group weights for the weighted change")
    ap.add_argument("--boot", type=int, default=2000)
    args = ap.parse_args()

    control, n_c = load_runs(args.control)
    candidate, n_k = load_runs(args.candidate)
    weights = parse_weights(args.weights)
    res = compare(control, candidate, weights, boot=args.boot)

    print(f"control: {n_c} batches pooled · candidate: {n_k} batches · weights {weights}")
    print(f"{'group':8s} {'tests':>5s} {'control/test':>12s} {'cand/test':>10s} {'change':>8s} {'P(better)':>9s}  90 % interval")
    for g in GROUPS:
        if g in res:
            r = res[g]
            print(f"{g:8s} {r['tests']:5d} {r['control_per_test']:12.1f} {r['candidate_per_test']:10.1f} "
                  f"{r['change']:+8.1%} {r['p_better']:9.0%}  {r['lo']:+.1%} .. {r['hi']:+.1%}")
    w = res["weighted"]
    print(f"{'weighted':8s} {'':5s} {'':12s} {'':10s} {w['change']:+8.1%} {w['p_better']:9.0%}  {w['lo']:+.1%} .. {w['hi']:+.1%}")
    if res["movers"]:
        print("buyers whose sale rate moved by half or more (control -> candidate):")
        for t, a, b in res["movers"]:
            print(f"  {t:7s} {a:4.0%} -> {b:4.0%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
