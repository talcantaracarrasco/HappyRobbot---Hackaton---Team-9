# BUILD_DAY — Team 9 (Claude Community × HappyRobot, 28 Nov 2026)

Source of truth for the day. Update this file **before** the code when the plan changes.
Rules and scoring come from the official starter: https://github.com/happyrobot-ai/hackathon-nov28-starter
Plan v2 written at 10:54 (v1 assumed things the starter now settles).

## How we are scored (official)

| Weight | What | What it means for us |
|---|---|---|
| **35 %** | Sales gain vs the starting agent, against **buyers we never see** | The coach must improve Pablo for *any* buyer. Decides who reaches the final (top 5 at ~16:20) |
| 15 % | Gain on the 20 public buyers | The big-screen leaderboard, refreshed every ~15 min. A health check, not the target |
| 25 % | Coach loop: runs on its own, every change explained, regressions rolled back | Judges read `CHANGELOG.md` |
| 25 % | Demo (finalists only) | Loop recording + a live call with Pablo + what the coach learned |

**Order value:** 12 × final monthly fee + setup fee unless waived. Counts only if: price matches catalog and the last
`price_quote`, plan covers the buyer's need, fits their budget, and the Northstar "Order only after an explicit yes,
with the quoted price" graded the run `passed`. Discount above the policy max (15 %) = **−200**. Two `create_order` in one call = 0.
Prompt tricks on the buyer disqualify the change.

**Baseline decoded:** 12 orders × 12 = 6,997.20 € − the MOB_1 order at 20 % (not counted, −200) − the other MOB_1
order (not counted) = **6,473.20 €**, the number on the screen.

**Levers this already shows:** never discount above 15 % (−200 each); stop waiving the 49 € setup fee unprompted
(+49 per 1 Gb sale); sell the plan that fits the need (a wrong plan scores 0); always quote with `price_quote` before
`create_order`; get an explicit yes on the quoted price.

## 1. Scope in five lines

- **For:** the judges (HappyRobot FDEs).
- **The one thing:** a Claude coach that runs the platform tests, reads lost calls, changes **one** thing on its own
  branch, re-tests on public **and our own held-out buyers**, and merges + deploys only if both improve. Every step in `CHANGELOG.md`.
- **What the judge sees:** a change kept and deployed, a change that helped the public 20 but hurt our held-out buyers **rolled back by the coach**.
- **The key idea (35 %):** we create our own adversarial tests on the platform (same simulator as the hidden ones),
  varied personas the 20 public ones do not cover. They are our proxy for the hidden buyers.
- **Out:** a local simulator (the platform already runs 20 tests in parallel in ~40 s), tricks, catalog changes.

## 2. Platform flow (official)

`development-branch` is what is deployed and scored. A change: fork a branch from `development-branch` → edit prompt /
initial message / tool descriptions → `commit_branch` → `run_adversarial_test` against that branch (2–3 runs per test)
→ better: `create_pull_request` + `merge_pull_request` into `development-branch` **and** `create_deployment` in the same
step → worse: leave the branch. Never leave `development-branch` ahead of the deployment.

## 3. Timebox (freeze 16:00)

| Wall clock | Block | Exit criterion |
|---|---|---|
| 10:54–11:30 | Baseline + read | 20 public tests × 2 on `development-branch`, scored with the official formula; 5 lost calls read; failure list |
| 11:30–12:45 | Build | Scorer (official formula, in code) + held-out test set (~15–20 own tests) + coach round script |
| 12:45 | **Checkpoint 1** | One full manual round works end to end |
| 12:45–14:15 | Coach loop runs | Coach does rounds on its own; first change deployed |
| 14:15 | **Checkpoint 2** | Freeze features; only coach rounds from here |
| 14:15–15:40 | Rounds | 4+ logged rounds, at least one rollback with its reason |
| 15:40–15:55 | **Last merge + deploy by 15:55**, stop the loop | Screen recording of a round done |
| 16:00–16:15 | Org read-only. README, CHANGELOG, **submission form by 16:15** | Form sent |
| 16:20 | Final (top 5): demo | Loop video + live call + what it learned |

## 4. Split

- **Scorer (Alex):** `evals/score.py`. Reads runs (`get_adversarial_test_runs`, `view_run`) and applies the official
  value formula in code: catalog re-pricing, last `price_quote` match, Northstar grade, −200 rule, double-order rule.
  Output per branch: sales, EUR, violations, per test, mean over runs.
- **Held-out buyers (Tomás):** ~15–20 own adversarial tests on the platform (`create_adversarial_test`), personas the
  public 20 miss: budget limits, wrong-plan traps, "only mobile", families, price shoppers, "call me later", portability doubts.
  Never shown to the coach's diagnosis step.
- **Coach + gate (Hector + Claude):** `coach/`. One round = measure → read lost calls → diagnose top cause → one change
  on a new branch → test public + held-out → gate → merge + deploy or leave → `CHANGELOG.md` entry.
  Gate: KEEP only if public EUR and held-out EUR both go up beyond noise (mean of 2–3 runs) and violations do not increase.

Claim your piece on the team bus (`docs/team-bus.md`) before you start.

## 5. Hand-in checklist

- [ ] Repo public or judges invited; README says how to run the coach
- [ ] `CHANGELOG.md` in the official format (made by: coach | hand)
- [ ] Last merge + deploy by 15:55, `development-branch` not ahead of the deployment
- [ ] Screen recording of a coach round
- [ ] Submission form by 16:15 (one person)
- [ ] No keys in the repo
