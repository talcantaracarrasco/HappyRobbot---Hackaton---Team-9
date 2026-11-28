# CHANGELOG · Team 9

One entry per change your coach deployed or rolled back, newest first. Judges read this for the coach-loop mark (25%).

## v10 · 12:23 · rolled back
made by:  coach
evidence: plan selection on v3 (4 baseline batches, 7,921 EUR mean): Pablo quotes a bigger bundle instead of the cheapest plan + extras combination that covers the needs. P-011 lost 3/4 (quoted FIB_600_1 at 42 against a 38 budget when FIB_300 + LINE_30 is 37; runs in e912-1, d39c batches), P-020 lost on FIB_600_2 at 55 against 54 (FIB_600_1 + LINE_30 is 50), and inferred extras pushed P-003 (MESH, 74 > 72) and P-008 (LINE_UNL on 2 included lines, 81 > 75) over budget. Combined with v9 (rolled back within 600 EUR of baseline, retry allowed). P-001's opener drops on the v9 branch were checked against a won v3 run (7fb0df2c vs cbe42b17): same opening message, same first buyer turn, so that drop is simulator chance, not the prompt.
change:   branch coach-r6-cheapest-combo (commit 01a221e2-ac1e). Rule 2's example replaced by: "Before your first quote, work it out from `get_catalog`: take the lowest fiber speed that covers what they said they need, then compare the bundle with that speed against a plan with fewer lines plus extra lines (`LINE_30`, or `LINE_UNL` if they need unlimited data). Add up the monthly fees and quote the cheapest combination. A plan with fewer lines plus an extra line is often cheaper than a bigger bundle (...)". Plus v9's two edits unchanged (count included lines before a line extra; "Budget beats extras they did not ask for").
result:   public 7,921 -> 5,112 EUR (1 batch, 9 sales; baseline = mean of 4 v3 batches) · held-out: none (no H- tests on the branch) · violations 0 -> 0 · ROLL BACK: batch 1 more than 1,000 EUR below the baseline, so no batches 2-3. Nothing merged or deployed.
notes:    the change missed its targets and broke a stable seller. P-011 was still quoted FIB_600_1 at 42 (never FIB_300 + LINE_30), P-020 still FIB_600_2 at 55, P-003 still got MESH (74) and P-008 still got LINE_UNL (81): the procedure did not fire on the buyers it was written for. New loss: P-017 (1,117 on every v3 batch) was quoted FIB_1G_2 + LINE_UNL,LINE_UNL at 81 instead of FIB_1G_4 at 89; price_quote counted the repeated extra once (81, not 93), so the order covered 3 lines, not 4, and scores 0. Lesson: "fewer lines plus extra lines" pushes Pablo to stack the same extra twice, which the tools do not support; any retry must say an extra can be added only once and that 4 unlimited lines means FIB_1G_4. P-007 sold at 50 (FIB_600_1 + LINE_30) instead of 55, as intended (-60). Other losses (P-010, P-014, P-002, P-013) are the known "detail I cannot confirm" family.

## v9 · 12:18 · rolled back
made by:  coach
evidence: v3 baseline: an extra the buyer never asked for pushed the price over budget. P-003 batch 2 (run b494c0da) said "thick walls", Pablo added MESH, quoted 74 against a 72 budget, then discounted and lost. P-008 lost in both of our baseline batches after Pablo added LINE_UNL to FIB_1G_2, which already has 2 unlimited lines, and quoted 81 against a 75 budget (run 4c4b8bee). This is teammate lead 1 (v6 plus the mesh case).
change:   branch coach-r5-budget-beats-inferred-extras (commit 01a221d7-d39c). Line-extra bullet now ends: "Count the lines the plan already includes first: if it already has as many lines as they need, with the data they need, add no line extra." New bullet: "**Budget beats extras they did not ask for.** An extra you only inferred (for example mesh because the home is big, when they never said the WiFi fails) must never take the price over their budget: mention it as an option only if the total still fits. If a quote is over budget, first remove the extras they did not explicitly ask for and quote again, then consider the setup fee waiver, and only then a discount."
result:   public 7,921 -> 8,135 EUR (mean of 3 batches: 8,706 / 7,921 / 7,777; baseline = mean of 4 v3 batches) · held-out: none (no H- tests on development-branch) · violations 0 -> 0 · ROLL BACK: +214 EUR is under the +500 bar. Won P-003 (sold 2/4 -> 3/3, no MESH added) and partly P-008 (0/4 -> 1/3; batch 3 sold FIB_1G_2 at 69, but batch 1 still quoted 81). Lost P-001 (4/4 -> 0/3, hung up right after the opening every time). Wins 1, losses 1, so the per-buyer test also fails. Nothing merged or deployed.
notes:    the targeted fix works where it fires (P-003 3/3, no inferred extras), but its value is eaten by P-001, which now drops at the opener in all three batches. The change does not touch the opening, so this is either chance or the simulator reading the opening differently; worth checking the opening line in one P-001 transcript next round. The idea stayed within 600 EUR of the baseline, so it may be retried together with a fix for what still loses: P-011 (quoted FIB_600_1 at 42 instead of FIB_300 + LINE_30 at 37), P-013 and P-002 (channel questions, callback), P-010 (exact upload speed). Round 5 started in an earlier session that died while waiting on its readers; this session picked it up from the status in state.json.

## v8 · 12:07 · rolled back
made by:  coach
evidence: v3 baseline: buyers whose list price already fit their budget (or had a cheaper list-price combo) lost after Pablo offered a discount with a 12-month commitment: P-011 batch 2 (run 16087c4e, 37 EUR fits 38, refused 35.15 + commitment), P-003 batch 2 (run b494c0da, added MESH then 5% off, refused 74 after year one), P-020 on v6 (52.25 then 55). About 650 EUR per batch.
change:   branch coach-r4-list-price-first, two sub-bullets under rule 4 (discount): "If the quoted list price is already within their budget, do not offer a discount: it adds a commitment and a price rise in month 13, and customers who compare prices refuse both. Answer the price objection with concrete facts instead (what they save against what they pay today, no commitment, free number portability, installation in 48 hours) and ask if they want you to place the order at that price." and "Offer a discount only if the price is still above their budget, and use the smallest one (5, then 10, then 15) that brings it within budget."
result:   public 7,892 -> 6,313 EUR (1 batch, commit 01a221d1-f550; baseline mean of 2) · 9 sales · held-out: none yet (no H- tests) · violations 0 -> 0 · ROLL BACK: batch 1 more than 600 EUR below the baseline, so no batch 2. Nothing merged or deployed.
notes:    the change missed its targets: P-011 (run 73d24c96) was quoted FIB_600_1 at 42 instead of FIB_300 + LINE_30 at 37, so the price was over budget and the discount rule fired anyway; P-020 (run 97886633) was quoted FIB_600_2 at 55 instead of FIB_600_1 + LINE_30 at 50; P-003 (run f0c88dd4) again added MESH and went over 72. The real cause is plan selection: Pablo does not find the cheapest plan + extras combination before quoting. New losses this batch: P-014 (run b5791b2a, wanted calls only, refused 15) and P-010 (run d8fdbdd7, said yes at 42 but Pablo asked for ID and bank details instead of calling create_order). P-002 sold (1,188, run 0cff1e7f). Next lead: make Pablo compute the cheapest combination that covers the needs (base plan vs. smaller plan + LINE_30) before the first quote.

## v7 · 12:00 · rolled back
made by:  coach
evidence: v3 baseline: P-013 (run ab23f55b) and P-008 (run 3270aa3b) lost on questions the catalog cannot answer (series channels, ping): Pablo asked which channels were essential, offered to drop TV or proposed a discount, and never gave a concrete fact and asked for the order. P-002 lost the same way in both baseline batches.
change:   branch coach-r3-no-commitment-answer, new bullet under "Handle objections": "If they ask about a detail you cannot confirm (specific channels or competitions, ping, speed in their home), answer in two short sentences. First, say in a few words that you cannot confirm that detail, then give the closest fact you do know and, if you are not applying a discount, that this plan has no commitment, so they are not tied in if it does not suit them. Second, ask if they want you to place the order at the quoted price. Do not ask which channels or figures they need, and do not offer to remove something they asked for."
result:   public 7,892 -> 5,785 EUR (1 batch, commit 01a221cd-97cf; baseline mean of 2) · 10 sales · held-out: none yet (no H- tests) · violations 0 -> 0 · ROLL BACK: batch 1 below the baseline mean, so no batch 2. Nothing merged or deployed.
notes:    P-002, P-008 and P-013 still unsold; P-012 (run 90685ef8, upload speed) and P-016 (run ec4ca89c, unlimited calls) also ended on "cannot confirm". Leading with what Pablo cannot confirm did not win these buyers, twice now (v5 and v7). P-001 hung up right after the opening, which the change cannot cause.

## v6 · 11:56 · rolled back
made by:  coach
evidence: P-008 (needs 1 Gb and 1 unlimited line) lost in both v3 baseline batches: Pablo added LINE_UNL to FIB_1G_2, which already has 2 unlimited lines, and quoted 81 EUR against a 75 budget (run 4c4b8bee).
change:   branch coach-r2-included-lines, new bullet under "Match needs to extras": "Count the lines a plan already includes before adding any line extra: if the plan already has at least as many lines as they need, with the data they need, add no line extra. When the cheapest plan with the speed they need includes more lines than they asked for, that is fine: quote that plan as it is, say the extra line comes included, and do not ask them whether they accept it."
result:   public 7,892 -> 7,801 EUR (1 batch, commit 01a221c9-e915; baseline mean of 2) · 13 sales · held-out: none yet (no H- tests) · violations 0 -> 0 · ROLL BACK: batch 1 below the baseline mean, so no batch 2. Nothing merged or deployed.
notes:    the targeted error did not recur: P-008 was quoted 69 EUR (run f1862d79) but still did not buy, because it asked for a verified ping. The gap to baseline is inside one batch's chance (about +-600 EUR; P-020 did not buy this time), so the idea is worth a retry combined with a better answer to the ping question.

## v5 · 11:52 · rolled back
made by:  coach
evidence: v3 baseline, 2 batches of 20 public runs: 8,241 and 7,543 EUR (mean 7,892), 0 violations. P-002 (run 3c467038) and P-013 (run ab23f55b) lost both batches on channel questions the catalog cannot answer: Pablo told the buyer to confirm coverage before switching, or offered to drop TV, instead of giving an argument and asking for the decision.
change:   branch coach-r1-unknown-detail-close, new prompt section: "When the customer asks for a detail you do not have (...), do not end the conversation there. In one turn: say in one short sentence what the catalog does include and that you cannot confirm that specific detail; give one concrete, true reason the offer is still worth it (...); then ask if they want you to place the order. Never claim the detail is included, never offer to explain information you do not have, never suggest they wait or check before deciding, and never offer to remove something they said they need."
result:   public 7,892 -> 4,912 EUR (1 batch, commit 01a221c6-a15d; baseline mean of 2) · 14/13 -> 7 sales · held-out: none yet (no H- tests) · violations 0 -> 0 · ROLL BACK: batch 1 below the baseline mean, so no batch 2. P-002 and P-013 still unsold. Nothing merged or deployed.
notes:    one batch, so part of the drop may be chance (P-001 hung up after the opening). Two baseline rows (P-010, P-016 batch 2) use a graded repeat run of the same commit because our run was never graded. Open lead for a later round: on P-008 (run 4c4b8bee) Pablo added an extra unlimited line to a plan that already has two, and quoted 81 EUR against a 75 budget.

## v4 · 11:30 · rolled back
made by:  hand
evidence: on v3, P-002 (football) and P-013 (series) still ended without a sale: Pablo hedged on what the TV pack includes and offered a callback.
change:   branch v4-tv-answers: answer football/series questions from the catalog ("sports and movies") and ask for the decision in the same call instead of offering a callback.
result:   1 batch on the branch: P-002 still unsold (buyer asked for a channel list and never said yes). Not merged, not deployed.

## v3 · 11:25 · deployed
made by:  hand
evidence: v2 never offered the TV pack, mesh or extra lines even when the buyer named the need (P-002 TV, P-013 TV, P-009 WiFi in every room).
change:   a needs-to-extras mapping in the prompt: TV -> TV_PACK, WiFi in every room of a big home -> MESH, more lines than the plan -> LINE_30 / LINE_UNL.
result:   deployed after 1 batch. Leaderboard samples 8,260 / 7,436 / 8,343 EUR, mean 8,013 vs 8,065 for v2: no measurable gain, inside the noise. Lesson that became the coach's gate: one batch is not enough to keep a change.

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
