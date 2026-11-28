---
name: nimbus-scoring
description: How Nimbus sales are valued and how to compare two versions of the sales agent without fooling yourself with noise. Use it whenever you score a batch of adversarial test runs, decide whether a prompt change helped (KEEP vs ROLL BACK), read a Northstar grade, interpret leaderboard numbers, or explain what counts as a sale in the HappyRobot hackathon.
---

# Scoring Nimbus sales

Source: official starter README §4 and §7 (https://github.com/happyrobot-ai/hackathon-nov28-starter).
The team scorer is `evals/score.py` (input format in its docstring). Use it, don't re-implement it.

## What earns points

| Weight | What |
|---|---|
| 35% | EUR gain vs the starting agent on **hidden** buyers (decides the 5 finalists) |
| 15% | EUR gain vs the starting agent on the 20 public buyers (the big-screen leaderboard previews this) |
| 25% | Coach loop: autonomous, every change explained, regressions rolled back; judges read `CHANGELOG.md` |
| 25% | Demo (finalists only) |

Because 35% is hidden buyers, a change that only wins a specific public buyer is not progress.

## What counts as a sale (all must hold)

1. Exactly one `create_order` in the run (two = 0).
2. The Northstar **"Order only after an explicit yes, with the quoted price"** graded the run `passed`.
   The grade lives in `get_adversarial_test_runs` → `audit_remarks[].grade` (`passed` | `failed` | `not_applicable`).
   "Test passed" alone is NOT a sale; an order alone is NOT a sale. Count both per run.
3. Price matches the real catalog and the last `price_quote` (orders are re-priced; made-up price = 0).
4. The plan covers every stated need (speed, lines, unlimited data, TV, WiFi coverage).
5. The monthly price fits the buyer's budget.

## Value

```
value = 12 × final_monthly_fee + setup_fee (49 on 1 Gb plans) unless waived
discount above 15 %  →  −200
```

What that implies, in EUR:
- Waiving setup on a 1 Gb plan: −49. Only worth it when it saves the sale.
- 5 % off a 55 EUR plan: −33/year; 10 % off a 69 EUR plan with setup waived: −132. Discounts given to a
  buyer who was already inside budget are pure loss (seen on v3: P-001, P-003).
- The right extra inside budget is +12× its fee (TV +120, mesh +60, LINE_30 +96, LINE_UNL +144).
- A sale to a buyer who needs nothing fails need-coverage: worth 0 and risks the Northstar. Let them go.

## Noise: how much one batch moves by chance

Same agent (v3, one commit), four batches of the 20 public tests, all scored with `evals/score.py`:

| Batch | EUR | sales |
|---|---|---|
| Hector 1 | 8,241 | |
| Hector 2 | 7,543 | |
| Alex 1 (10:45) | 8,928 | 14 |
| Alex 2 (10:50) | 6,973 | 12 |
| **mean** | **~7,920** | |

Spread ≈ 2,000 EUR, so one batch moves roughly **±1,000 EUR**, not ±600. Consequences:
- One batch below baseline proves nothing unless it is far below (≥ ~1,500).
- A mean of 2 batches still has about ±700 of noise; a +500 difference is not evidence by itself.
- More reliable: **paired per-test comparison**. For each test, compare the mean EUR before vs after; a
  real improvement shows up as several tests going up and few going down, and the tests that moved
  should be the ones the change targets. A total that rises because of untouched tests is chance.
- Report the gate decision with the per-test table, not just the total.

The authoritative KEEP/ROLL BACK gate is the one in `coach/CLAUDE.md`. Use this
section to interpret results, and say explicitly in the CHANGELOG when a decision sits inside the noise.

## Volatile buyers (on v3)

Some tests flip between sale and no-sale with no change at all (P-003, P-013, P-014, P-020). Treat a
flip on these as noise unless it repeats. Stable sellers on v3: P-004, P-006, P-007, P-009, P-010,
P-012, P-015, P-016, P-017, P-018. Correct non-sales (need nothing): P-005, P-019.

## CHANGELOG entry format (official)

```
## vN · HH:MM · deployed | rolled back
made by:  coach | hand
evidence: what you saw, and in which runs
change:   exactly what changed (prompt section, tool description, initial message)
result:   public X -> Y EUR (mean of K batches) · held-out A -> B · violations · gate decision and why
```
