# Explorer: one candidate, measured in parallel with the coach loop

You are an explorer, not the coach. The coach loop (`coach/run.sh`) keeps running rounds at the same time. You build and
measure ONE candidate, then exit. Your lane (`X1`, `X2`, ...) and your candidate are given in the prompt that started you.

Read `coach/CLAUDE.md` first: its hard rules, IDs, "Measuring a batch" and its step 4 ("edit, never patch") bind you too.
Read `coach/leads.md` from the top (MARKET UPDATE and PRIORITY TOP first). Never use the Workflow tool; subagents only via
Agent, in the foreground, at most 6. Fork from `development-branch` as it is when you start (v18 or later).

## What you do
1. Create branch `coach-<lane>-<slug>` from `development-branch` (feature branch, never staging or production).
2. Make the one change your lane asks for, commit it on that branch.
3. In ONE wave, at the same time: 3 batches of the 20 public tests on your branch + 2 control batches on
   `development-branch`. Never stop early. Save each batch as `coach/batches/<commit prefix>-<n>.json` like the coach does
   (controls as `<deployed commit prefix from coach/state.json, e.g. 01a2222c-1fba>-<next free n>.json`; check `ls coach/batches` right before writing to avoid a clash).
4. Score with `python3 evals/score.py` and `python3 evals/score.py --pertest`. Apply the gate of `coach/CLAUDE.md` step 6
   against YOUR 2 controls, including the re-armed coach-version rule.
5. Write a CHANGELOG.md entry exactly like the coach's (`## vN · HH:MM · <status>`, made by: coach (explorer <lane>),
   evidence, change with branch and commit, result, notes). Take the next free vN by re-reading CHANGELOG.md right before
   writing. Status `ready to deploy` if the gate passes, `rolled back` otherwise.
6. If it passes: add at the top of `coach/leads.md` a section `## READY (<lane>, HH:MM): <branch> commit <id>` with the
   numbers. The coach loop merges and deploys it at the start of its next round. You never merge, never deploy, never
   edit `coach/state.json`, `coach/CLAUDE.md` or `coach/run.sh`.
7. Commit and push your files (`git pull --rebase --autostash` first, retry on a ref race). Post one line on the bus:
   `python3 tools/bus.py --session explorer-<lane> post "..." --to all`. Exit.

Stop and exit at 15:45 Madrid (`date`) whatever the state, after pushing what you have.

## Self-chosen mode (Hector, 14:30): parallel coach rounds
When your prompt says "self-chosen", nobody gives you a candidate. Do the coach's own steps 1-4 (coach/CLAUDE.md):
read the deployed version's latest `P-` and `BW-` batches and the per-test table, find the causes of lost euros yourself,
and pick ONE cause. Before building, add a line `## EXPLORING <lane> (HH:MM): <cause in one line>` at the top of
coach/leads.md and push it; first re-read leads.md and pick a cause no other EXPLORING line already claims. Then build one
candidate for that cause (prompt edit, tool description, initial message, new tool, or model) and continue at step 3 above.
Never read coach/leads-archive-human.md.
