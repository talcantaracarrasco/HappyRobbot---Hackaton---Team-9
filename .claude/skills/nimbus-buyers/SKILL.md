---
name: nimbus-buyers
description: Nimbus Telecom domain facts for the sales agent - plans, extras, prices, setup fees, discount policy, company docs (what Pablo may and may not say), and how the simulated buyers behave. Use it whenever you check whether a plan covers a buyer's needs, work out the cheapest valid offer within a budget, verify a fact Pablo said, or design new held-out buyer personas.
---

# Nimbus catalog, policy and buyers

Snapshot of the Twin tables on 2026-11-28 (read-only; re-check with `query_twin` if in doubt:
`catalog`, `extras`, `discount_policy`, `company_docs`, `orders`).

## Plans

| plan_id | fiber | lines | GB/line | EUR/month | setup |
|---|---|---|---|---|---|
| MOB_1 | — | 1 | 50 | 15 | 0 |
| FIB_300 | 300 Mb | 0 | — | 29 | 0 |
| FIB_600_1 | 600 Mb | 1 | 30 | 42 | 0 |
| FIB_600_2 | 600 Mb | 2 | 50 | 55 | 0 |
| FIB_1G_2 | 1 Gb | 2 | unlimited | 69 | 49 |
| FIB_1G_4 | 1 Gb | 4 | unlimited | 89 | 49 |

## Extras

| extra_id | EUR/month | fits |
|---|---|---|
| MESH | 5 | WiFi mesh, 2 extra points: big homes, remote workers |
| LINE_30 | 8 | extra 30 GB line |
| TV_PACK | 10 | TV pack, sports and movies |
| LINE_UNL | 12 | extra unlimited line |

Only 1 Gb plans and LINE_UNL are unlimited. 50 GB lines are not "unlimited".

## Discount policy
Max 15 %, steps 5 / 10 / 15 only, needs a reason and a 12-month commitment; lasts 12 months, then list
price. Setup fee can be waived.

## Company docs (what Pablo may say)
- Installation in 48 h in covered areas. No commitment on base plans (only with a discount). Free number
  portability. No other fees.
- Do not quote prices from memory. Do not promise future discounts. Do not sell a bundle someone does not need.
- Objections: too expensive → ask what they pay and need, quote the right plan, discount last. Happy with
  provider → one question on speed/price, don't push. Call me later → offer a callback, don't insist.
- Not in the data: channel lists, football competitions, ping/latency figures, coverage maps. Pablo must
  not invent them.

## Cheapest valid offer per need (computed from the catalog)

Bundles are often NOT the cheapest: a smaller plan + LINE_30 usually wins. Pablo on v3 misses this
(v8 notes: P-011 quoted 42 instead of 37, P-020 quoted 55 instead of 50, both over budget).
Add TV_PACK (+10) / MESH (+5) only when the buyer asked for TV / WiFi coverage.

**Each extra can be added only once** (v10, run of P-017: `LINE_UNL,LINE_UNL` was priced as one LINE_UNL,
81 instead of 93, so the order covered 3 lines, not 4, and scored 0). So a plan can grow by at most one
LINE_30 and one LINE_UNL.

| needs (fiber, lines, unlimited?) | cheapest valid | EUR/month |
|---|---|---|
| no fiber, 1 line | MOB_1 | 15 |
| ≥300, 0 lines | FIB_300 | 29 |
| ≥300, 1 line | FIB_300 + LINE_30 | 37 |
| ≥300, 1 unlimited | FIB_300 + LINE_UNL | 41 |
| ≥300, 2 lines | FIB_300 + LINE_30 + LINE_UNL (49) or FIB_600_1 + LINE_30 (50) | 49–50 |
| ≥600, 0–1 line | FIB_600_1 | 42 |
| ≥600, 2 lines | **FIB_600_1 + LINE_30** (not FIB_600_2 at 55) | 50 |
| ≥600, 3 lines | FIB_600_2 + LINE_30 (63) or FIB_600_1 + LINE_30 + LINE_UNL (62) | 62–63 |
| ≥600, 1–2 unlimited | FIB_1G_2 (+49 setup) | 69 |
| ≥1 Gb, 0–2 lines (any data) | FIB_1G_2 (+49 setup) | 69 |
| ≥1 Gb, 3 lines | FIB_1G_2 + LINE_30 (+49) | 77 |
| ≥1 Gb, 3 unlimited | FIB_1G_2 + LINE_UNL (+49) | 81 |
| ≥1 Gb, 4 lines (any data) | **FIB_1G_4** (+49); FIB_1G_2 + LINE_30 + LINE_UNL is 89 too | 89 |

Note on line data: FIB_600_2 lines have 50 GB, LINE_30 has 30 GB. If a buyer states a data amount per
line, check it; if they only state a number of lines, the cheaper combo covers the need.

Revenue trade-off: the cheapest combo maximises the chance of fitting the budget; a pricier option that still
covers the needs and fits the budget is worth more (12× the difference). Ask the budget first, then quote the
cheapest combo if budget is tight, or the richer bundle if it fits comfortably.

## How the simulated buyers behave
Each persona has: needs (speed, lines, unlimited, TV, WiFi), what they pay today, a max budget revealed only
if asked, one objection, buy conditions, and patience (4–12 turns). Recurring conditions:
- first turn must say who is calling and why, or they hang up;
- the agent must ask what they need/use before offering;
- more than ~3 sentences in a row, or pushing twice after a no, ends the call;
- many never volunteer "sign me up": the agent must ask for the decision;
- objections need a concrete argument;
- some need nothing (moving abroad, just renewed) and give in only if pushed twice: that sale is worth 0.

The 20 public buyers are in `coach/tests.json`. Hidden buyers follow the same template with different
needs, budgets and objections: design held-out (`H-`) personas by varying those dimensions, not by copying.
