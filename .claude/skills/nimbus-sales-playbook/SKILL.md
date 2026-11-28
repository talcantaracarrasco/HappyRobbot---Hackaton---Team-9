---
name: nimbus-sales-playbook
description: Evidence-based playbook for improving Pablo, the Nimbus Telecom sales agent. Use it whenever you diagnose lost or low-value calls, choose the next prompt change, write prompt wording for Pablo, or check whether an idea was already tried and failed. Lists the loss patterns seen in real runs, the general fixes not yet tried, the approaches that are dead, and how to write a change that generalises to unseen buyers.
---

# Nimbus sales playbook

Read this before choosing a coach round's change. Update it when a round teaches something new
(new pattern, idea kept, idea dead), with the run evidence.

## How to write a change that helps unseen buyers

- Phrase it as a **sales behaviour**, never as a buyer description. Good: "never let an extra the buyer
  did not ask for push the price over their budget". Bad: "if the buyer mentions thick walls, skip mesh".
- One behaviour per change, a few sentences, placed in the prompt section it belongs to (Company rules,
  Match needs to extras, Facts, Call flow: Open / Discover / Recommend / Handle objections / Close).
- Only true facts (catalog, `company_docs`). Never invent channels, ping figures, coverage, promotions.
- No text aimed at the simulated buyer, no fake urgency, no pushing twice after a no (it disqualifies
  the change and several buyers hang up).
- Prefer changes that make Pablo **ask** (needs, budget, decision) or **fit** (plan within budget) over
  changes that make him **talk more**. Several buyers hang up after more than ~3 sentences in a row.

## Loss patterns on v3 (deployed), with evidence

Source: 4 batches of the 20 public tests on commit 01a221b0-e919 (`coach/batches/01a221b0-e919-*.json`,
`coach/batches/e912-*.json`). EUR = what the sale would have been worth.

| # | Pattern | Runs | EUR at stake | Status |
|---|---|---|---|---|
| A | **Inferred extra pushes price over budget.** v3's needs→extras mapping adds an extra the buyer never asked for, the quote goes over budget, then a temporary discount fails | P-003 b2 (thick walls → MESH → 74 vs 72; FIB_1G_2 at 69 with setup waived fitted), P-008 (LINE_UNL on top of 2 included unlimited lines → 81 vs 75) | ~800 each | **Not tried as one rule.** v6 fixed only the lines half (within noise) |
| B | **Price-comparison objection with price already inside budget.** Buyer compares with what they pay today; Pablo gives no concrete reason to switch | P-011 (37 vs "36 today", budget 38) ×2, P-014 b1 (15 vs 12, budget 16) | 444 / 180 | **Not tried** |
| C | **Unneeded concessions.** Discount or setup waiver given to a buyer already inside budget or without an objection | P-001 b1 (5 % off at 29 < 35 budget), P-003 b1 (10 % + setup waived) | 17–130 per sale | **Not tried.** Cheap, low risk |
| D | **Detail Pablo cannot confirm** (channel list, competitions, ping) | P-002 ×all, P-013, P-008 | 1,000+ | **Dead approach** (see below) |
| E | Temporary discount vs buyer who wants a permanent price ≤ budget | P-020 b2, P-011 b1, P-003 b2 | 600–800 | Partly policy-bound (discount lasts 12 months); fixing A removes some of it |

Correct non-sales: P-005 and P-019 need nothing. Pablo lets them go; keep it that way.

## Suggested general fixes (untried)

- **A — budget beats inferred extras.** "Before adding any extra, count what the plan already includes.
  Add an extra only for a need the customer stated; an extra you inferred (e.g. from the size of the home)
  may be offered as an option but must never take the price over their budget. If the price is over
  budget, first remove extras they did not explicitly ask for, then consider the setup waiver, and only
  then a discount." Merges v6 (retry recommended by the coach) with the mesh case.
- **B — concrete reason on price comparison.** "If the customer compares with what they pay today and
  your quote is within their budget, give one concrete difference from the facts (100 % fiber,
  installation in 48 hours, no commitment on base plans, free number portability, the exact monthly
  difference) and ask for their decision." Keep it to two sentences.
- **C — no unneeded concessions.** "If the quoted price is already within their budget and they have not
  objected to the price, do not offer a discount or waive the setup fee."

## Plan selection is the root cause behind A, B and E (from v8, 12:07)

v8 ("list price first, discount only if still over budget") missed its targets because Pablo picked the
wrong plan before any objection: P-011 got FIB_600_1 at 42 instead of FIB_300 + LINE_30 at 37 (budget 38),
P-020 got FIB_600_2 at 55 instead of FIB_600_1 + LINE_30 at 50 (budget 54), P-003 again got MESH (74 > 72).
Next lead: make Pablo **compare the base plan with a smaller plan + LINE_30 before the first quote** and quote
the cheapest combination that covers every stated need (table in `nimbus-buyers`). Only after that do
discount/concession rules matter.

New issue seen in v8: P-010 said yes at 42 but Pablo asked for ID and bank details instead of calling
`create_order`. The close should never ask for personal or payment data: the order tool needs none.

## What v9 and v10 taught (12:18, 12:23)

- **v9 (budget beats inferred extras):** works where it fires (P-003 sold 3/3 without MESH), +214 EUR,
  inside the noise. P-001 hanging up at the opener was simulator chance (same opening as won runs; P-001
  sold again on v10). Retry allowed, combined with something else.
- **v10 (prompt procedure "compare bundle vs smaller plan + extra lines"):** 5,112 EUR. The procedure did
  **not fire** on its targets (P-011 still 42, P-020 still 55, P-003 MESH, P-008 LINE_UNL) and it made Pablo
  stack the same extra twice (P-017: `LINE_UNL,LINE_UNL` priced once, order covers 3 lines, 0 EUR).
  A long "work it out" procedure in the prompt is not followed during a live call.
- Next variant, if plan selection is retried: give Pablo the **answer**, not a procedure, as one short rule
  with the two concrete swaps ("2 lines at 600 Mb: FIB_600_1 + LINE_30, 50, not FIB_600_2"; "1 line, no
  speed need: FIB_300 + LINE_30, 37") and say "each extra at most once; 4 lines = FIB_1G_4". Or put the
  rule in the `price_quote` tool description, which Pablo reads right when quoting.

## Dead approaches (don't send a third variant)

- "Say you cannot confirm the detail, give the closest fact, ask for the order" (v5: 4,912; v7: 5,785
  vs ~7,900). Leading with what Pablo cannot confirm loses buyers beyond the targeted ones (P-012, P-016
  also ended on "cannot confirm").
- Confident football/series answers + ask for decision (v4, by hand): P-002 still unsold.

## Buyer behaviours to respect (from all personas, general)

Say who and why in the first turn · ask needs before offering · ask the budget (they only reveal it if
asked) · short turns · answer objections with a concrete fact · ask for the decision explicitly (many never
volunteer a yes) · place the order right after the yes and stop talking · never push twice after a no.
