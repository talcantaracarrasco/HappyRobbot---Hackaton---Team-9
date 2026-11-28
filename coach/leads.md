## EXPLORING X10 (14:22): v23-best-offer — X5's best_offer tool re-applied on the current development-branch (v25), unlimited/mesh/TV inputs only when the customer said so explicitly. Branch coach-x10-v23-best-offer. Do not test this in coach rounds.

## EXPLORING X9 (14:20): v23-check-offer — X6's check_offer tool re-applied on the current development-branch (v25 = v23 + rule 6), needs inputs = only what the customer said explicitly. Branch coach-x9-v23-check-offer. Do not test this in coach rounds.

## EXPLORING X7 (14:00): company_facts — **X7 reported 14:18: ROLL BACK (v28).**
- Branch coach-x7-company-facts, commit 01a2223b-8451 (v23 + company_facts tool -> Twin company_docs -> Python + 1 line). 6,475 (4,484 / 7,501 / 7,440)
  vs my 2 controls on development (v23) 7,624 (6,745 / 8,504), -1,149. Fired 26 times in 60 runs on the right questions; positive answers sold
  (VAT/all-in: P-010, P-016; commitment: P-018 3/3), but the 'not in our data, name none' answers (channels, upload, ping, fair use) made Pablo
  say "I can't confirm" and P-002/P-013/P-012/P-020/P-008 walked: the v5/v7 dead end through a tool. 4 B1/B3 runs stalled (no buyer reply).
  Retry idea: same tool, every answer a positive fact from the data, never say what is missing. Batches: coach/batches/01a2223b-8451-1..3,
  controls 01a22230-e344-x7c-1/-2. Not READY.

## EXPLORING X6 (13:55): check_offer design B — **X6 reported 14:14: ROLL BACK (v25).**
- Branch coach-x6-check-offer-b, commit 01a22233-8efc (v18 + check_offer tool + 2 lines). 6,746 (7,309 / 6,146 / 6,784) vs my 2 controls
  on development (v23 by then) 7,723 (8,412 / 7,033), -976. Fired as designed (P-011 moved to 37, P-017 3/3, every order matched its quote),
  but it trusts Pablo's inputs (P-003 "thick walls" -> MESH insisted) and the control had v23's table + short greeting (3 candidate
  losses were opener hang-ups). Batches: coach/batches/01a22233-8efc-1..3, controls 01a22239-03af-x6-1/-2. Not READY.
- Next: re-apply on v23 (tool + 2 lines), with wifi_dead_spots = "only if they said the WiFi does not reach some rooms".

## NOTE 14:00: deployed is now v23 (coach keep, 13:55). X5/X6 forked from v18: a READY from them is rebased onto v23 first
(step 0b), never merged as it is. X7 forked at 13:56, check its base before merging.

## BLUEWAVE (14:22): first measurement on v23, 5 BW- tests (branch bw-tests, one smoke run each)
- Sold 2/5: BW-003 (1 Gb, 69, setup waived) and BW-004 (FIB_300 + LINE_30, 37; did not push 600 Mb).
- Lost BW-001 (couple, 600 Mb + 2 lines, budget 46: declined 49, the 10 % to 44.10 never offered), BW-002 (600 Mb + 2
  lines + TV, budget 55: 59 -> 53.10 with 10 % never offered), BW-005 (BlueWave client, budget 45). Run ids 8e1244dd,
  f6235ee2, cb57e412 (check the transcripts before acting).
- Lead: when a customer cites BlueWave's 45 and the quoted price is above their budget, the 10 % discount with the
  12-month commitment is the step that closes; v23 keeps it as a last step and the buyer leaves first. Edit the BlueWave
  fact line / rule 4 wording, do not add a new rule. Measure on BW- tests as well as the 20 public ones once they are on
  development (merge pending Hector's OK, ~14:30).

## PRIORITY TOP (Hector, 13:47): build Pablo a `best_offer` tool — all in on workflow changes
Every lost euro today traces back to arithmetic Pablo cannot do in his head: wrong cheapest combo (P-011, P-020), the
same extra id twice (P-017, priced once by `price_quote`), line extras on plans that already include the lines (P-008, P-018),
ordering at a price other than the last quote. A code node does this exactly.
- New agent tool `best_offer` (a code node behind it, Python sandbox, no outside calls). Inputs, all optional: min fiber Mb,
  mobile lines needed, unlimited-data lines needed, wants TV, WiFi dead spots, monthly budget. Output: the cheapest valid
  offer (plan_id, extra_ids with each id at most once, list monthly fee, setup fee) plus the next one up, and whether the
  budget is met. Read prices from the same source `get_catalog` uses if you can; if you must embed them, use the catalog as it
  is NOW (FIB_600_2 = 49 since 13:40) and copy it from a live `get_catalog` result, never from memory.
- Prompt: rule 2's how-to-compare text is replaced (not added to) by: "Before recommending, call `best_offer` with what they
  told you; offer its plan and extras, then quote them with `price_quote`." Prices still come only from `price_quote`.
- Run explorers X5 and X6 own this lead (two designs, in parallel). Coach rounds: do not duplicate; work on the BlueWave
  objection and the `create_order` mismatches instead, and merge a READY from X5/X6 at step 0a.

## PRIORITY TOP 2 (Hector, 13:57): more workflow levers
- X7 owns `company_facts`: a tool backed by the Twin table `company_docs` (facts / objections / do_not, the platform's own
  data, not an outside service) that returns the approved answer for a detail Pablo cannot confirm from the catalog: ping,
  unlimited-data fair use, coverage and 48 h, upload speed, VAT, channel list, BlueWave. The 'detail I cannot confirm' family
  (P-002, P-010, P-013, P-014, H-007, H-012) is the biggest loss family left after plan choice.
- Coach rounds may take: the **initial message** (`set_initial_message`). Round 10 found the 3-sentence opener is the fixed
  initial message, so prompt edits never touched it; P-001 hangs up after 3 sentences. Try a one-sentence opener + question.
- Later, if X5/X6 land: a `compare_offer` step (what they pay today vs our quote over 12 months, which discount step 5/10 %
  closes the gap) for the '36 today' and BlueWave objections (P-008, P-011).

## MARKET UPDATE (organizers, 13:40) — read first
- FIB_600_2 is now 49 EUR (was 55); max discount 10 % (was 15). BlueWave sells 600 Mb + 2 lines at 45 EUR and buyers will mention it.
  The leaderboard uses those buyers from 13:45. Our 20 public tests still play the morning buyers.
- Deployed v18 = v14 + 10 % cap + one BlueWave fact line (hand hotfix, 13:41). Controls from before 13:45 are not comparable.
- FIB_600_2 at 49 is now cheaper than FIB_600_1 + LINE_30 (50) for 600 Mb with 2 lines: old leads that say otherwise are stale.
- Workflow changes are now allowed (organizers): new tools or code nodes as tools of the agent or behind its tools, never between
  the web call and the agent; get_catalog / price_quote / create_order keep names and parameters, one create_order; no outside
  services. Strong lever: a code-node tool that computes the cheapest valid offer from the stated needs (Pablo cannot do the
  arithmetic, v10/v15). Test it on a branch first and check the organizers' scoring still works through the web call.
- X3/X4 forked from v14: a READY from them is re-applied on v18 (never merged as is).

## EXPLORING (13:28, do not test these in coach rounds)
- X5 (13:53): best_offer design A on branch coach-x5-best-offer-a, platform commit 01a22233-6857 (tool best_offer -> Twin catalog read -> Python sandbox; rule 2 how-to-compare replaced by the best_offer line). Smoke test P-007 running, batches next.
  **X5 reported 14:19: ROLL BACK (v29).** v18 + best_offer 7,037 vs control (v23) 7,601; tool fired everywhere and fixed P-020/P-008/P-018, but Pablo passes unlimited_lines unasked (P-009 0/3, sent to 1 Gb). Next: A2 = rebase on v25 + 'unlimited_lines only if they said unlimited data'.
- X3: v14 prompt untouched + model gpt-5.6-sol (Tomas' table: sol was the only model at luna's level on v3). Branch coach-x3-v14-sol.
  **X3 reported: ROLL BACK (v17).** v14 + gpt-5.6-sol 7,177 vs control 7,375 (3 vs 2 batches); sol repeats extra ids (P-009 2/3, P-017 1/3 score 0) and sends P-013 to a specialist 3/3. Not READY.
- X4: prune of the v14 prompt, 20-30 % fewer words (PRIORITY 2). Branch coach-x4-v14-prune.
  **X4 reported 13:41: ROLL BACK (v16).** 914 -> 698 words; 7,201 vs control 7,447 (3 vs 2 batches), won 5 buyers, lost 6; turns barely shorter (2.37 vs 2.46 sentences). Not READY.
Both fork from development-branch at v14, so a READY from them is merged by step 0a as usual. (X1/X2 on v3 were stopped
at 13:28 before any batch; ignore branches coach-x1-* and coach-x2-*.)
Coach rounds meanwhile: pick other leads; once X3 and X4 both report, prune + sol together is the natural next candidate.

## PRIORITY 0 (Hector, 13:16): the agent's MODEL is a lever (organizers say it is allowed)

Pablo runs on gpt-5.6-luna, the platform's cheap model, which would explain why new prompt rules are ignored. Tomas is
measuring the v3 prompt unchanged on gpt-5.6-terra, gpt-4.1, claude-sonnet-5-5 and gpt-5.6-sol (DO-NOT-MERGE branches; his
per-buyer table lands in this file). Next round: candidate A = v3 prompt untouched + the best model from his table (model
only, one change). If his table is not here yet, pick the strongest of those four that his runs show finishing calls. Prefer
the faster model when two are close: this is a voice agent and long pauses lose short-patience buyers (P-001). Gate as
usual against same-hour controls; it counts as the coach-made version if it passes.

### Model table (Tomas, 13:30): v3 prompt unchanged, model only

One batch per model of the 18 buyable public tests (P-005/P-019 skipped: they need nothing, always 0), fired 12:06–12:20 UTC
on DO-NOT-MERGE branches, read with the same row format, scored with `evals/score.py`. Rows: `/tmp` on Tomas' machine
(ask on the bus if you want them pushed).

| model | public EUR (18 tests) | sales | what changed vs luna |
|---|---|---|---|
| gpt-5.6-luna (live, v3) | 8,107 = mean of 5 v3 batches (8,241 / 7,543 / 8,848 / 8,928 / 6,973) | 13–14 | reference |
| **gpt-5.6-sol** | **8,317** | 13 | Picked the cheapest combo with no table: P-011 FIB_300+LINE_30 37, P-020 FIB_600_1+LINE_30 50, P-013 FIB_600_1+LINE_30+TV 60, all sold. Lost P-001 (hung up after a 3-sentence opener), P-014 (Pablo told him to stay on his 12 EUR plan), P-016 (ordered FIB_600_2 at 55 when the last quote was FIB_1G_2 at 69: scores 0). |
| gpt-5.6-terra | 7,109 | 12 | P-015 asked for address and ID instead of `create_order`; P-016 sent LINE_UNL twice; P-011, P-020 still lost. |
| claude-sonnet-5-5 | 5,848 | 11 | Repeated extras (`LINE_30,LINE_30`: P-017 lost 1,117); "call me back once you confirm" on VAT / upload speed (P-010, P-012); P-013 never answered. |
| gpt-4.1 | 2,711 | 5 | Ordered at list price after a discounted quote (11 orders scored 0) and invented ping figures and channel names. Never use. |

Per buyer (luna = sold / 5 v3 batches; models = EUR of that one run, 0 = lost):

| buyer | luna | sol | terra | sonnet-5.5 | gpt-4.1 |
|---|---|---|---|---|---|
| P-001 | 5/5 | **0** | 348 | 348 | 296 |
| P-003 | 3/5 | 828 | 844 | 844 | 0 |
| P-007 | 5/5 | 600 (combo 50) | 660 | 600 | 0 |
| P-010 | 4/5 | 504 | 504 | 0 | 0 |
| P-011 | 2/5 | **444** | 0 | 0 | 428 |
| P-013 | 1/5 | **720** | 780 | 0 | 0 |
| P-014 | 4/5 | **0** | 180 | 180 | 0 |
| P-015 | 5/5 | 828 | 0 | 828 | 828 |
| P-016 | 5/5 | **0** | 0 | 600 | 0 |
| P-017 | 5/5 | 1,117 | 1,117 | 0 | 0 |
| P-020 | 4/5 | **600** | 0 | 600 | 0 |
| P-002, P-008 | 0/5 | 0 | 0 | 0 | 0 |
| P-004, P-006, P-009, P-012, P-018 | 5/5 | sold | sold | sold except P-012 | mostly 0 |

**UPDATE 13:28 (Tomas), held-out result: do NOT switch to sol on the public tie alone.** Same 12 H- buyers, v3 prompt,
one batch each: **luna 5,212 EUR / 8 sales vs sol 3,548 EUR / 6 sales**. Sol sends buyers away instead of closing ("a
specialist will verify", "contact customer service": H-007 unlimited fair-use, H-012 coverage + 48 h install, both sold on
luna), refuses to quote an option that fits (H-004 TV, H-008 1 Gb fiber-only) and agreed to a callback with no price (H-005).
Its public tie (8,317 vs 8,107) came from P-011/P-013/P-020 and it lost P-001, P-014, P-016. So a model change is not the
lever on its own: keep luna unless a candidate wins on public AND does not lose the held-out buyers. X1 (v3 + sol) has no
H- tests on its branch: a public pass there is not enough to mark it READY.

(Original 13:18 recommendation, superseded: candidate A = v3 prompt + `gpt-5.6-sol`, model only.)

**Tool quirks seen in these runs (any model):**
- `price_quote` applies a **15 % discount when `discount_pct` is omitted** (seen in sonnet and gpt-4.1 runs: 55 quoted as
  46.75). Any model that forgets the argument gives away 15 % or orders at a fee that no longer matches the quote.
  A one-line fix in the `price_quote` tool description: "Always pass `discount_pct` (0 unless the customer agreed a
  discount); if it is omitted the tool applies 15 %."
- A repeated extra id is priced once (`LINE_30,LINE_30` = one line), and malformed ids (`LINE_30x2`, `LINE_30:2`) are also
  priced as one. The order then covers fewer lines than needed and scores 0. The `nimbus-buyers` cheapest-offer table
  still lists `2×LINE_30` / `3×LINE_30` rows: those offers are impossible; use LINE_30 + LINE_UNL or a bigger plan.
- `create_order` needs no personal data: terra asked for address and ID after the yes and never ordered (P-015).

## PRIORITY (Hector, 12:46 / 13:00): get a coach-made version deployed, by editing, not patching

The live version (v3) was made by hand; the team wants a version the coach deployed. Next round:
- Candidate A = **v9 as it is**: branch `coach-r5-budget-beats-inferred-extras` (commit 01a221d7-d39c) is still a clean
  fork of development-branch, so test that branch directly (no new edit). 3 batches: 8,135 vs 7,921; won P-003 3/3 and
  P-008 1/3; lost P-001 at the opener. Tomás found P-001 buys 5/5 on development and 5/13 on branches, so the likely cause
  is the longer prompt, not the simulator. The same-hour control settles it.
- Candidate B = **v3 prompt untouched + the cheapest-offer table in the `price_quote` tool description** (lead 6, moved
  out of the prompt): one short line per need → cheapest plan + extras → EUR/month, from
  `.claude/skills/nimbus-buyers/SKILL.md`. It changes plan choice without making Pablo talk more.
- In the entry, compare Pablo's opening turn on P-001 for A and for the control (sentence count).

## PRIORITY 2 (Hector, 13:10): "less is more", candidate C every round until it lands

The team's demo story: patches made Pablo worse, so our coach learned to improve him by **removing** text.
- Candidate C = **prune**: start from the deployed prompt and cut 20–30 % of its words without changing what Pablo must do.
  Remove repetition, examples that restate a rule, long explanations, and sentences that make Pablo say more per turn.
  Keep every company rule (prices only from `price_quote`, discount 5/10/15 % with reason and 12-month commitment,
  explicit yes before `create_order`, one order per call) and the call flow.
- Report words before -> after and Pablo's mean sentences per turn (from 3 transcripts) in the entry.
- A prune that holds sales within the coach-version rule is the best coach-made version to deploy: same sales, shorter,
  faster calls. If a prune loses buyers, the per-buyer table shows which cut did it: put that sentence back next round.

## Extra v3 baselines (Alex, 10:45–10:50, development-branch, commit 01a221b0-e919)

- `coach/batches/e912-1.json` 8,928 EUR and `coach/batches/e912-2.json` 6,973 EUR public (pushed by Alex).
- While v3 is the deployed version, the baseline is the mean of **all** its batches: with ours (8,241 / 7,543) that is
  **7,921 EUR over 4 batches**. Spread ~2,000 EUR: one batch moves about ±1,000 EUR by chance.

## Untried leads (Alex, 12:01)

1. **An extra the buyer did not ask for must never push the price over budget.** P-003 batch 2 said "thick walls" → the
   v3 mapping added MESH → 74 EUR vs a 72 budget → discount → lost (828 EUR). Same family as P-008 (LINE_UNL on top of a
   plan that already includes 2 unlimited lines, v6, whose fix worked: P-008 was quoted 69 EUR). General rule: count the
   lines the plan already includes; drop an inferred extra before offering any discount; never go over budget for an extra
   the buyer did not explicitly ask for. **v6 + this = one change. Best lead.**
2. **Price-comparison objections when the price is already inside the budget.** P-011 (37 vs "36 today", budget 38) and
   P-014 (15 vs 12, budget 16) lost because Pablo gave no concrete reason to switch. Fix: one concrete advantage from the
   real offer (48 h installation, no commitment on base plans, the exact monthly difference), then ask for the decision.
3. **Unneeded concessions.** P-001 batch 1 got 5 % off while already in budget; P-003 batch 1 got 10 % and the setup fee
   waived. Small EUR, cheap fix: no discount and no waived setup fee when the price already fits the budget.

## Plan selection (Alex, 12:15)

4. **Quote the cheapest combination that covers every stated need, before any concession.** v8 showed Pablo
   picks the bundle: P-011 42 vs FIB_300+LINE_30 37 (budget 38), P-020 55 vs FIB_600_1+LINE_30 50 (budget 54).
   Table of cheapest offers per need in .claude/skills/nimbus-buyers. Likely fixes leads 1 and 3 at the root.
5. **Close without personal data.** P-010 (v8) said yes at 42; Pablo asked for ID and bank details instead of
   create_order. The order tool needs no personal data.

## Platform quirk (coach v10, 12:23)

- `price_quote` counts a repeated extra id once: `LINE_UNL,LINE_UNL` is priced as one line, so the order covers fewer lines
  than the buyer needs and scores 0 (P-017 lost 1,117 EUR this way). An extra id may appear only once; for more lines pick a
  bigger plan. Say this in the prompt if a change touches line counting.
- v9 and v10 both wrote plan-selection rules, and Pablo kept quoting the same bundles on the buyers they targeted
  (P-011 still 42, P-020 still 55). Before writing a third rule, read where the current prompt tells Pablo which plan to
  pick (rule 2 and "Match needs to extras") and change or remove that text, rather than adding a rule on top of it.

## Lead 6 (12:45): give Pablo the table, not a procedure

v9 and v10 asked Pablo to *work out* the cheapest combination and he never did. The "Cheapest valid offer per need" table in
`.claude/skills/nimbus-buyers/SKILL.md` is derived from the catalog, so it holds for any buyer. Try putting a compact
version of it in Pablo's prompt as a lookup ("needs → cheapest plan + extras → EUR/month"), replacing the bundle-first
wording of rule 2, then quoting it with `price_quote`. A lookup is easier for the agent model to follow than arithmetic.

## Dead ends (do not retry)

- Leading with "I cannot confirm that detail" (v5 4,912 EUR, v7 5,785 EUR).
