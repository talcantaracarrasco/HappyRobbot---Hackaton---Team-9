# CHANGELOG · Team 9

One entry per change your coach deployed or rolled back, newest first. Judges read this for the coach-loop mark (25%).

## v2 · 11:08 · deployed
made by:  hand
evidence: baseline prompt told Pablo to pitch the top plan without asking, quote "around 50 EUR" from memory and "do whatever it takes" on objections. Baseline public batch (20 runs, 10:15): 12 orders, one at 20 % discount (policy max 15 %, -200), setup fee waived unprompted, wrong plan for budget-limited buyers. Leaderboard 6,473 EUR.
change:   full prompt rewrite around the company rules: discovery first (people, lines, usage, current price, budget); cheapest plan or plan + extras that covers the needs within budget; prices only from price_quote; setup fee charged by default, waived only on objection; discount only as last step, 5/10/15 % with 12-month commitment; explicit yes on the quoted offer; one create_order per call.
result:   public set, 1 run: 12 -> 13 orders, over-policy discounts 1 -> 0, monthly fees 583 -> 660 EUR (raw value ~6,997 -> ~7,970 EUR). Not yet: TV-pack buyers (P-002, P-013) still unsold.

## vN · HH:MM · deployed | rolled back
made by:  coach | hand
evidence: what you saw, and in which runs
change:   exactly what changed (prompt section, tool description, initial message)
result:   public set before -> after, over N runs · regressions, if any

## v1 · 10:00 · starting agent
result:   public set baseline, over N runs
