# BUILD_DAY — Team 9 (Claude Community × HappyRobot, 28 Nov 2026)

Source of truth for the day. Update this file **before** the code when the plan changes.
Hand-in closes **16:30 Madrid**. Plan written at 10:46.

## 1. Scope in five lines

- **For:** the judges (HappyRobot FDEs), who score uplift vs hidden buyers (60 %), loop safety (25 %), demo (15 %).
- **The one thing:** a Claude **coach** that improves the Nimbus sales agent on its own: reads lost calls,
  proposes one change, tests it on **our evals**, keeps it only if it wins on held-out buyers, else rolls back. Every step logged.
- **What the judge sees:** the coach running live: v1 → v2 (kept) → v3 (rolled back, with the reason) and the score going up.
- **Faked / simplified:** our buyers are simulated by Claude (the arena); final keep/rollback is confirmed with real
  HappyRobot calls on `development-branch` whenever the platform lets us trigger them.
- **Out:** hand-editing the agent, building a caller, touching `staging-branch` / `production-branch` / `zz-scorer-*`.

## 2. Demo script v0 (3 minutes)

1. "Baseline Pablo closes 60 % of 20 calls and breaks the discount policy (sold at 20 %, max is 15 %)." Show the numbers.
2. Start `coach run`. It reads the lost calls and names the top failure in one sentence.
3. It proposes one prompt change and runs it on the arena: training buyers, then **held-out** buyers.
4. Gate decides KEEP: held-out score up, zero policy violations. Commit on `development-branch`.
5. Next round: a change that wins on training buyers but loses on held-out → **ROLLED BACK** by the coach, reason logged.
6. Show `CHANGELOG.md` and the score curve per version. Close with the real-platform confirmation run.

## 3. Timebox (5 h 44 min)

| Wall clock | Block | Exit criterion |
|---|---|---|
| 10:46–11:15 | Scope, interfaces, metric | This file agreed; the scoring metric (the 6,473 € figure) understood |
| 11:15–12:45 | Build 1 | Arena runs baseline prompt; its close rate is near the real 60 % (calibration) |
| 12:45 | **Checkpoint 1** | Kill or fake whatever is not on track |
| 12:45–14:15 | Build 2 | Coach does one full round end to end (diagnose → change → eval → gate → log) |
| 14:15 | **Checkpoint 2** | Feature freeze after this |
| 14:15–15:15 | Integrate + real runs | 3+ real coach rounds logged; best version on `development-branch` |
| 15:15–16:00 | Demo polish | README (how to run the loop), CHANGELOG, fallback video |
| 16:00–16:30 | Rehearsal + hand-in | Two timed run-throughs; submit by 16:20 |

## 4. Split and interfaces

The evals are the product. Interfaces are fixed first so the three of us build in parallel.

**A. Arena (simulated buyers):** `arena/`
- Replicates the agent offline: system prompt (pulled from HappyRobot), the 3 tools (`get_catalog`, `price_quote`,
  `create_order`) on a local copy of the Twin tables (`catalog`, `extras`, `discount_policy`, `company_docs`).
- Buyer personas derived from the 20 real transcripts (urgent switcher, price shopper, "call me later",
  happy with provider, family of four...). Split into **train** and **held-out** sets; held-out never shown to the coach.
- `run(prompt: str, personas: list[Persona], n: int, seed: int) -> list[CallResult]`
- Buyer model: Claude Haiku (cheap, thousands of calls). Agent model: as close to HappyRobot's as we can tell.

**B. Scorer (code decides the numbers):** `evals/score.py`
- `CallResult{persona_id, sold, plan_id, extra_ids, discount_pct, setup_waived, monthly_fee, violations, transcript}`
- `score(results) -> {close_rate, revenue_month, revenue_year, violations, n}` with violations computed in code:
  discount > 15 % or not in 5/10/15, discount without 12-month commitment, quote not from `price_quote`, wrong-need bundle.
- Same scorer reads real HappyRobot runs (via `view_run` transcripts) so arena and platform are comparable.

**C. Coach + gate:** `coach/`
- Round: read lost calls → diagnose top failure → **one** prompt change → arena on train → arena on held-out →
  gate → commit or revert on HappyRobot `development-branch` → append to `CHANGELOG.md`.
- Gate: KEEP only if held-out score beats the current version by more than noise (same seeds, n ≥ 40) **and**
  violations do not increase. Otherwise ROLLBACK with the reason.

**Who:** Hector + this session → C (coach + gate). Tomás → A (arena). Alex → B (scorer) + README/demo.
Claim your piece on the team bus (`docs/team-bus.md`) before you start.

## 5. Deploy / hand-in checklist

- [ ] Public repo, README explains how to run the coach loop
- [ ] `CHANGELOG.md`: each edit, what it saw in lost calls, kept or rolled back
- [ ] Final agent version on `development-branch`
- [ ] Project name + one-line pitch
- [ ] Fallback demo video recorded
- [ ] No keys in the repo (`.env` gitignored)

## Open questions (answer before 11:15)

1. What does the 6,473 € score measure? Our Twin gives 583.10 €/month (6,997.20 €/year) for 12 orders.
2. Can we trigger real calls against simulated buyers from code, and how many per hour?
3. Which model does the HappyRobot agent use (for arena calibration)?

## Baseline facts (Twin, 09:15 UTC batch)

20 calls → 12 orders (60 %), 583.10 €/month. One order at 20 % discount (policy max 15 %). Setup fee waived unprompted.
