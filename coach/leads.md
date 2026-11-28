## HOW TO READ THIS FILE (Hector, 14:25)
This file holds only facts about the environment (organizers' rules and market, platform quirks), dead ends the coach
itself measured, and which explorers are running. It holds no diagnosis and no fix ideas from humans: find the causes in
the runs yourself (step 3) and choose your own candidates. Workflow changes (new tools, code nodes) are allowed and
encouraged (coach/CLAUDE.md rule 4). Test sets: P- public, BW- buyers who mention BlueWave (new market, on development since 14:25,
PR 8), H- held-out (never read their personas). Earlier human leads are archived in coach/leads-archive-human.md:
do not read that file.

## EXPLORING D2 (15:27): near-equal-price-reason — when Nimbus's offer is at or within ~2 EUR of what the buyer pays today (P-011 v38 b3 '37 vs 36: saving one euro isn't enough'; b2 'same for 36, I don't see a reason to switch'), Pablo has only price to argue with and the buyer stays. Lever: one existing sentence of the prompt rewritten (length-neutral) to give the catalog's non-price reasons. Branch coach-D2-near-equal-price-reason. Do not test this in coach rounds. **D2 reported 15:40: ROLL BACK (v52).** 9,361 vs my 2 v38 controls 10,540; gate weighted -25.8 % (P(better) 0 %), BW -46.6 %. The discount fired for P-011 (3/3) but P-011 refused the 12-month commitment; BW-001 went from 80 % to 0 % for the same reason. Dead end: do not open rule 6 to discounts. Not READY.

## EXPLORING D3 (15:29): no-commitment-for-movers — a buyer who just renewed or is moving soon (P-005 v38 b2/b3: 'I recently renewed', 'renewed for 25 and moving in three months') gets no quote: Pablo ends the call without saying our plans have no commitment (no permanence) and quoting the small plan anyway. Lever: one prompt sentence (length-neutral). Branch coach-D3-no-commitment-movers. Do not test this in coach rounds. **D3 reported 15:38: ROLL BACK (v51).** gate weighted P(better) 58 % (+1.5 %); P-005 stayed 0/3 (moving into a home that already has internet: unwinnable). Dead end.

## EXPLORING D1 (15:27): keep-needed-extra — over budget, Pablo drops an extra the buyer said they need (BW-002 v38 b3: removed TV_PACK, quoted FIB_600_2 49; buyer: 'we need the TV package too... keep the complete package at 55') instead of keeping the full package and using the 10 % discount (53.10). Lever: rule 4 / discount wording (length-neutral). Branch coach-D1-keep-needed-extra. **D1 reported 15:34: ROLL BACK (v49).** P+BW 9,879 vs my v38 controls 8,495; gate.py weighted -4.3 % (P(better) 32 %), P +6.8 % (84 %), BW -15.4 % (BW-001 0/3 on the month-13 rise). Fired: TV kept 3/3 in BW-002 (1/3 sold). Not READY.

## EXPLORING S1 (15:25): stack R2 check_offer on v38 — R2's check_offer without need inputs (v44, commit 01a22278-8a07; P- P(better) 96-98 % but BW- flat) stacked on deployed v38 (opener, gain on BW-). Branch coach-S1-stack-checkoffer-v38. Do not test this in coach rounds. **S1 reported 15:36: ROLL BACK (v50).** gate.py vs v38 controls (7 batches): P +2.8 % (69 %), BW -18.1 % (21 %), weighted -7.6 % (25 %) < 90 %; 0 violations, 0 Northstar fails. Not READY; not deployed.

## LESSONS OF THE DAY (method, not answers; Hector 14:30)
Know-how the team learned today. It tells you how to work, never what to change for which buyer.
- Noise: one 20-test batch of the same version varies about +-750 EUR; a 3-batch mean about +-490. Judge only against
  same-hour controls, and per buyer, not on one batch. The organizers' leaderboard after 13:45 varies even more (2-4k).
- Fork every candidate from the CURRENT development-branch. Candidates forked from an older version lost to the control
  by the base alone (X5, X6 at 14:14-14:19).
- Edit, never patch: every added sentence lengthens Pablo's turns and short-patience buyers hang up; new rules that
  contradict old text are ignored. A pruned prompt (-24 % words) did not shorten his turns: turn length comes from
  the call flow and the initial message, not from prompt size.
- Pablo is unreliable at arithmetic and catalogue lookups done in his head; tools and lookups work better than
  procedures written in the prompt.
- A tool only sees what Pablo passes it: when he infers needs the buyer never stated, the tool computes the perfect
  answer to the wrong question. Design tool inputs around what the customer said.
- Answers that say "I cannot confirm that" lose the sale (v5, v7, X7); company_docs has no data for many details.
- Stronger models were not better sellers here: gpt-5.6-sol tied on public buyers but lost on held-out ones (it
  referred buyers to a specialist instead of closing); terra, sonnet-5-5 and gpt-4.1 were worse.
- Our P- tests are the morning market; the leaderboard and hidden buyers are the BlueWave market. A version that wins on
  P- can still lose there: check BW- and H- tests before a keep whenever they exist on development.
- How to build a tool on the platform: see the `change:` lines of CHANGELOG v25 (check_offer), v28 (company_facts) and
  v29 (best_offer): agent tool -> Twin SQL node (live catalog) -> Python sandbox node; only expose the fields Pablo needs.
  `tools_result` can be empty on such branches: read create_order from the transcript.

## NOTE 14:37: development moved to 01a2225f-cf8d (PR 9: 25 `H-` held-out tests added, agent identical to v25 / 01a22254-fc7e). A branch forked from 01a22254-fc7e only needs `rebase_branch` before its PR (preview first); no re-check batch is needed for this move, because the agent did not change. Controls on either commit are the same agent.

## EXPLORING R2 (15:03): check_offer without need inputs on v25 — X9's check_offer (v31) rebuilt on current development-branch with NO need inputs (no wants_tv / unlimited / mesh / fiber / lines / budget); checks only: repeated extra id, line extras on plans that already include the lines, unknown id, discount at most 10 %. No order-vs-quote check (C7 owns it). Branch coach-R2-check-offer-noneeds. Do not test this in coach rounds. **R2 reported 15:17: ROLL BACK (v44).** 10,610 vs my controls 9,353 (+1,257; BW 1,369 -> 1,664) but gate.py weighted P(better) 79 % (P 96 %, BW 52 %) < 90 %. check_offer never returned NOT OK in 75 runs. Not READY.

## EXPLORING R1 (15:03): best_offer retest on v25 + mobile-only fix — X10's best_offer tool (v30, explicit-need-only inputs) re-applied on current development-branch, plus: a buyer with no fibre need (e.g. P-004) gets mobile-only plans, never fibre. Branch coach-R1-best-offer-retest. Do not test this in coach rounds.
  **R1 reported 15:20: ROLL BACK (v48).** 9,243 vs my controls 9,579 (-336); gate.py pooled v25 controls: P -10 % (P(better) 5 %), BW +25 % (92 %), weighted +7.6 % (77 %) < 90 %; 1 Northstar fail. Mobile-only fix worked (P-004 3/3 MOB_1 15); losses on P-016/P-009/P-001 objections. Not READY.

## EXPLORING C10 (14:59): spare-line-framing — one-line buyers who need 1 Gb (P-008: 1 Gb + 1 unlimited line, budget 75, worth 877) hear FIB_1G_2 described as a plan with a second line they would pay for, and walk: 'I need one line only, and I'm not paying for an unnecessary second line' (2x in v25 controls), 'I don't want to pay for an unused line' (r13-k2), 'one-line 1G not possible' (1x). Pablo never says the 1 Gb plan's lines are included at no extra cost. Lever: the fiber line in 'Facts you can use' (length-neutral). Not C6 (LINE_UNL stacking) nor C7 (order mismatch). Branch coach-C10-smallest-fiber (name kept). Do not test this in coach rounds.
- **C10 reported 15:12: ROLL BACK (v40).** 9,666 (11,080 / 10,248 / 7,669) vs my 2 v25 controls 9,490, +176; P- 7,865 vs 7,953, BlueWave 1,537 -> 1,801. Wording fired 3/3 and the line objection vanished, but P-008 still 1/3: its remaining losses are ping/latency. Batches 01a22273-bf2a-1..3, controls 01a2225f-cf8d-c10c-1/-2. Not READY.

## EXPLORING C12 (14:58): no-address-ask — Pablo asks for an address/postcode to 'check coverage' (or personal data) before ordering and holds the order until coverage is confirmed, which he cannot do on the call; create_order needs no address. BW-005 lost on 'I'll hold off until coverage is confirmed' / 'I don't want to share my address yet' in 5 of 14 v25 control runs, P-008 once ('I'll check the postcode myself'). Lever: the 'Installation in 48 hours in covered areas' fact line (length-neutral, call-flow step 4 shortened). Branch coach-C12-no-address-ask. Do not test this in coach rounds.
- **C12 reported 15:13: ROLL BACK (v42).** 9,635 (8,630 / 11,064 / 9,210) vs my 2 controls 10,190 (9,973 / 10,407), -556; BlueWave 1,855 -> 1,746. Never fired: 0 address/coverage asks in 125 runs this hour (50 of them on the controls), so the cause is too rare now to be worth a change. BW-005 still refuses the month-13 rise. Batches 01a22273-3070-1..3, controls 01a2225f-cf8d-c12-1 / -c12c-2. Not READY.

## EXPLORING C11 (14:58): price-certainty — when a buyer asks whether the price is guaranteed/fixed or will go up (P-020 'Without price certainty, we'll stay' 2x in controls; P-010 'only if the price is guaranteed'; P-011 price-guarantee question), Pablo hedges ('price not guaranteed', 'future changes could apply') instead of the true positive fact: a list-price order has no promotional rate that ends and no commitment. Lever: prompt wording (length-neutral). Branch coach-C11-price-certainty. Do not test this in coach rounds. **C11 reported 15:17: ROLL BACK (v44).** 9,629 (9,719 / 8,521 / 10,649) vs my 2 v25 controls 10,118 (9,445 / 10,790), -489; BlueWave 1,591 -> 1,488. Fired (Pablo: 'list price is fixed, no introductory increase'), won target P-011 0/2 -> 2/3, but lost P-014/P-017/P-004 and twice ordered before answering 'is that final?' (Northstar failed). Batches 01a22272-ad1a-1..3, controls 01a2225f-cf8d-c11c-1/-2. Not READY.

## EXPLORING C9 (15:06): cheaper-today-concession — when the buyer says they pay less today (P-014 pays 12, budget 16, MOB_1 15 fits: 'the cheaper plan is yours'; BW-005 'BlueWave may be the better fit'; P-011 'same for 36'), Pablo concedes without asking their budget, so rule 6's 'quote fits budget' never triggers. Lever: rule 6 wording (length-neutral). Branch coach-C9-cheaper-today-concession. Do not test this in coach rounds. **C9 reported 15:15: ROLL BACK (v43), incomplete measurement.** b3 10,082 vs controls ~9,800 (+250 on common tests), b1/b2 runs lost to the 25-run window; BW not dropped; BW-005 still conceded. Not READY.

## EXPLORING C8 (15:03): cheaper-combo-before-discount — tight-budget buyers whose stated needs fit a smaller plan + extra (P-011 300 Mb + 1 line, budget 38: FIB_300+LINE_30 37 permanent) get the bigger bundle (FIB_600_1 42) and then a 12-month discount they refuse ('I don't want a temporary discount', P-011 3/14, BW-004 lost 'never offered 37'). Lever: plan-choice text in the prompt (length-neutral). Branch coach-C8-cheaper-combo. Do not test this in coach rounds. — **C8 reported 15:11: ROLL BACK (v39).** 10,030 vs my valid control 9,952 (+78; second control void, platform stalls). Fired (P-011 offered 37 3/3, BW-004 2/2 sold) but P-011 still 1/3: "same for 36" needs a concrete argument, not a lower price. Not READY.

## EXPLORING C7 (15:02): order-not-requoted — Pablo places create_order with a fee/config different from the last price_quote (e.g. drops LINE_UNL or adds a discount after quoting 81, orders 69): the sale scores 0 (P-008 3x in 14 deployed control batches, BW-003 1x; P-003/P-004/BW-004 in candidate batches). Lever: create_order tool description only (prompt unchanged). Branch coach-C7-order-not-requoted. Do not test this in coach rounds. **C7 reported 15:12: ROLL BACK (v41).** 7,732 (8,282 / 7,934 / 6,979) vs my 2 v25 controls 10,827 (9,734 / 11,920); 8,696 even crediting unaudited sales. BlueWave 2,174 -> 885. Fired (0 fee mismatches, re-quotes before every changed order) but the mismatch never occurred in the controls either; P-008 still lost on ping/81. Not READY.

## EXPLORING C4 (14:48): opener-wasted-turn — Pablo's initial message ends with 'Do you have a minute?', so every buyer spends a turn of their 4-12-turn patience before any need is asked (P-008 'I'm in the middle of a match, what is it?' hung up after the next question). Lever: the initial message only (prompt unchanged). Branch coach-C4-opener-wasted-turn. **C4 reported 15:09: DEPLOYED as v38 (PR 10, commit 01a2227c-d856).** Fork new candidates from it.

## EXPLORING C5 (14:39): one-more-answer — after a buyer's first no or 'call me back' (P-011 K-1-b: Pablo ended the call without answering '36 today'; P-001 'I'll stay with my provider' after one line; P-002 callback accepted), Pablo lets the call end without answering that reason once and asking again. Lever: rule 6's 'do not push' sentence (length-neutral). Branch coach-C5-one-more-answer. Do not test this in coach rounds.
- **C5 reported 14:53: ROLL BACK (v37).** 9,790 (10,286 / 9,290 / 9,794) vs my 2 controls 9,908; P- +372, BlueWave 2,179 -> 1,689. P-011 still refused 3/3 after the second ask; a second answer needs new content, not a new rule. Batches 01a22262-6227-1..3, controls 01a22254-fc7e-c5c-1/-2. Not READY.

## EXPLORING C6 (14:37): included-lines — **C6 reported 14:50: ROLL BACK (v35).** 9,623 vs my controls 9,638 (-16), BlueWave 1,909 -> 1,790. LINE_UNL stacking on FIB_1G_2 fell from 2/2 to 1/3 P-008 calls, P-008 0/2 -> 1/3; worth ~290 EUR at most, below the noise. Branch coach-C6-included-lines, commit 01a22261-8ec8. Not READY.

## EXPLORING C3 (14:37): detail-positive-facts — buyers who ask a detail the catalog lacks (P-002 football rights, P-013 channel list, P-010 all-in price incl. taxes/router, P-008 latency) walk when Pablo says he cannot confirm it; he never answers with the closest positive fact he does have. Fix in the prompt's facts/objection text (length-neutral). Branch coach-C3-detail-positive-facts. Do not test this in coach rounds. — **C3 reported 14:50: ROLL BACK (v32).** 9,679 (9,927 / 9,314 / 9,794) vs my controls on development v25 9,843 (8,018 / 11,669), -165; BW 2,162 -> 2,014. All-in/fee questions answered positively and sold; channel list, leagues and ping still got 'I don't have / can't promise' in 9/9 runs (P-002, P-008, P-013 0/3): those buyers want data we do not have. Not READY.

## EXPLORING C1 (14:41): bluewave-concrete-argument — when a buyer raises BlueWave's 45, Pablo answers with price only (quote 49, then 'below BlueWave' with 10 %) and gives none of the concrete facts these buyers ask for (BW-001 refused, BW-005 lost on installation, BW-002 bought on price cut alone). Lever: the BlueWave line in 'Facts you can use', not rule 4 (C2's discount wording). Branch coach-C1-discount-framing (name kept). Do not test this in coach rounds. **C1 reported 14:53: ROLL BACK (v36).** 9,089 (8,857 / 8,437 / 9,974) vs my 2 v25 controls 9,177 (8,009 / 10,346), -88; BlueWave 955 -> 1,448, P- 8,223 -> 7,641. Facts fired in 7/15 BW runs; BW-004 3/3, BW-005 1/3, but BW-001/BW-002 still walk on the price rising after month 12 (C2's cause). Not READY.

## EXPLORING C2 (14:35): discount-vs-today — discount-vs-today — **C2 reported 14:50: ROLL BACK (v35).** Rule 4 rewording that states the discounted and list price together, compared with what the buyer pays today, fired in every offer but made the month-13 rise more prominent: BW-001/002/005 and P-011 all refused on it (0/12). Dead end: do not stress the price after 12 months further. Controls 01a22254-fc7e-c2k-1/-2 (9,486 / 9,537).

## EXPLORING X10 (14:22): v23-best-offer — X5's best_offer tool re-applied on the current development-branch (v25), unlimited/mesh/TV inputs only when the customer said so explicitly. Branch coach-x10-v23-best-offer. Do not test this in coach rounds.
  **X10 reported 14:38: ROLL BACK (v30).** v25 + best_offer (explicit-only inputs) 8,687 vs my 2 controls (v25) 8,799, -112. Explicit-only fixed P-009's inferred unlimited lines (never 1 Gb again); won P-008 3/3; lost P-002/P-014 by chance and P-004 b3 to a tool bug (omitted min_fiber_mb skips Mobile Only). Batches coach/batches/01a22250-ca8e-1..3, controls 01a2223b-f621-x10c-1/-2. Not READY.

## EXPLORING X9 (14:20): v23-check-offer — X6's check_offer tool re-applied on the current development-branch (v25 = v23 + rule 6), needs inputs = only what the customer said explicitly. Branch coach-x9-v23-check-offer. Do not test this in coach rounds. — **X9 reported 14:42: ROLL BACK (v31).**
- 9,966 (8,775 / 11,280 / 9,843) vs my 2 controls on development 10,759 (11,217 / 10,302), -793; P- 7,740 vs 8,872, BW- 2,226 vs 1,887. Won P-008 2/3, BW-001, BW-005; lost P-011 0/3 and P-015 b1 because Pablo sent wants_tv=true for no-TV buyers and the tool forced TV_PACK (the inference moved from mesh to TV; parameter descriptions do not stop it). Empty plan_id loop on P-013 b2. Retry: tool without need inputs, only the inference-free checks (repeated id, redundant line extra, discount rules, order vs last quote). Not READY.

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

## MARKET UPDATE (organizers, 13:40) — read first
- FIB_600_2 is now 49 EUR (was 55); max discount 10 % (was 15). BlueWave sells 600 Mb + 2 lines at 45 EUR and buyers will mention it.
  The leaderboard uses those buyers from 13:45. Our 20 public tests still play the morning buyers.
- Deployed v18 = v14 + 10 % cap + one BlueWave fact line (hand hotfix, 13:41). Controls from before 13:45 are not comparable.
- FIB_600_2 at 49 is now cheaper than FIB_600_1 + LINE_30 (50) for 600 Mb with 2 lines: old leads that say otherwise are stale.
- Workflow changes are now allowed (organizers): new tools or code nodes as tools of the agent or behind its tools, never between
  the web call and the agent; get_catalog / price_quote / create_order keep names and parameters, one create_order; no outside
  services. Test it on a branch first and check the organizers' scoring still works through the web call.
- X3/X4 forked from v14: a READY from them is re-applied on v18 (never merged as is).

## Platform quirk (coach v10, 12:23)

- `price_quote` counts a repeated extra id once: `LINE_UNL,LINE_UNL` is priced as one line, so the order covers fewer lines
  than the buyer needs and scores 0 (P-017 lost 1,117 EUR this way). An extra id may appear only once; for more lines pick a
  bigger plan. Say this in the prompt if a change touches line counting.
- v9 and v10 both wrote plan-selection rules, and Pablo kept quoting the same bundles on the buyers they targeted
  (P-011 still 42, P-020 still 55). Before writing a third rule, read where the current prompt tells Pablo which plan to
  pick (rule 2 and "Match needs to extras") and change or remove that text, rather than adding a rule on top of it.

## Dead ends (do not retry)

- Leading with "I cannot confirm that detail" (v5 4,912 EUR, v7 5,785 EUR).
