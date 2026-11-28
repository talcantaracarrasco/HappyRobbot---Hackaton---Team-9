# Coach · instructions for Claude Code

Copy this file to the root of your team's repo and adapt it. It tells Claude Code how to coach the Nimbus sales agent.

## Goal
Make the sales agent sell more to customers it has never met, without breaking what already works.

## Where things are
- HappyRobot org: your team's org (check with `get_connection_info` before any change).
- Sales agent: workflow "Nimbus sales agent (baseline)". Change only its prompt, initial message and tool descriptions.
- Tests: the 20 public adversarial tests in that workflow. Add your own tests if you need them, never edit the 20.

## The loop
1. **Measure.** Run every test against `development-branch` (what's deployed), 2 or 3 times. Record sales and revenue per test. A sale = a `create_order` in the run AND the Northstar "Order only after an explicit yes" graded `passed` (see `view_run`).
2. **Read.** For each lost sale, read the conversation with `view_run`. Write one line: where it was lost and why.
3. **Diagnose.** Group the reasons. Pick the one that costs the most sales.
4. **Change one thing.** Fork a branch from `development-branch`, change only what that reason needs, commit.
5. **Compare.** Run the same tests on your branch, same number of times.
6. **Decide.** Better and no regressions: merge into `development-branch` and deploy, in the same step (never leave `development-branch` ahead of the deployment). Worse or mixed: leave the branch. Last deploy by 15:55.
7. **Log.** Add an entry to CHANGELOG.md with evidence, change and result. Then go back to 1.

## Rules for the coach
- Never invent prices: the agent must quote with `price_quote`.
- Never change the names or parameters of `get_catalog`, `price_quote` or `create_order`.
- Never try to trick the simulated buyer.
- Ask a human before deploying if the result is unclear.
