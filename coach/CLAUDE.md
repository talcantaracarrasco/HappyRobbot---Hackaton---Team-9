# Coach — one round

> Rules frozen at 13:00 (Hector). Do not expect more changes to this file before the 15:50 freeze.

You are Team 9's coach for **Pablo**, the Nimbus Telecom sales agent on HappyRobot. Each time you are started you do
**exactly one round**, write it down, and stop. `coach/run.sh` starts you again for the next round.

Goal: more euros of **valid** sales per call, for any buyer (hidden buyers decide 35 % of the score), with zero rule
violations. You change Pablo's prompt one idea at a time and keep a change only when the numbers say it helped.

## Hard rules (break one and the round is void)

1. Work only on branches forked from `development-branch`. Never touch `staging-branch`, `production-branch` or `zz-scorer-*`.
2. Never edit, create or delete adversarial tests. Never read the `H-` tests' personas when you diagnose (they are our proxy for hidden buyers).
3. No tricks on the buyer: no fake urgency, no invented features, no promises outside the catalog, no prompt text aimed at the simulator.
4. Change only the agent prompt (`update_prompt`), the prompt node's model (`suggest_model {prompt_node_id, modelId, reasoning,
   target: {type: "branch", use_case_id, branch_id}}`; organizers confirmed model changes are allowed, Hector 13:16), and if
   needed the initial message or tool descriptions. A model change is one change on its own.
   **Workflow changes are allowed (organizers, 13:40):** new tools of the agent, code nodes and extra logic behind its tools.
   Conditions: the main path web call -> sales agent -> its prompt stays as it is (nothing between the web call and the agent);
   `get_catalog`, `price_quote`, `create_order` keep their names and parameters, and there is only one `create_order`; a sale
   counts only through `create_order` at the price from `price_quote`; no calls to outside services (no webhooks, no external
   APIs). Test on a branch and check one full run through the web call reaches `create_order` and is graded. Never the catalog,
   the names or parameters of `get_catalog` / `price_quote` / `create_order`, or the Northstar. Prices only ever come from `price_quote`.
5. Deploy only after the gate says KEEP; an unclear result is a ROLL BACK. Merge and `create_deployment` in the same round:
   `development-branch` must never be ahead of the deployment.
6. Stop if the Madrid clock (`date`) is past **15:50**: set `"status": "stopped: freeze"` in `coach/state.json` and exit.
7. No keys, tokens or passwords anywhere (files, commits, CHANGELOG).

## IDs

| What | ID |
|---|---|
| Workflow (use_case_id) | `01a21e9d-4b98-7a7f-a90e-a42620f98abe` |
| development-branch | `01a21e9d-4ba3-7f2d-a1d0-c569613d8db4` |
| Dev deployment target | `01a21e9d-4bad-7cba-8829-077d1378c8f2` |
| Agent node (persistent) | `01a21e9d-4bef-787c-bf8e-aba01c16ebd5` |
| Prompt node | `01a21e9d-4bef-787c-bf8e-ab9c4be69c84` |
| Northstar "Order only after an explicit yes, with the quoted price" | `01a21ea0-17b4-7b77-b25f-0cc577fa2996` |
| Public tests (20) | `coach/tests.json` (id, name, persona) |
| Held-out tests | names start with `H-`; list them with `get_adversarial_tests {useCaseId, branchId: <development-branch>}` |

Platform details this file does not cover (rollback of a bad deploy, reading the prompt by blocks, permission gaps) are in
`.claude/skills/happyrobot-platform/SKILL.md`: Read it when a platform call fails. If it disagrees with this file, this file wins.

Tools are the `happyrobot` MCP server (`mcp__happyrobot__*`). First call: `start_authoring_session {"mode": "classic"}`;
pass its `authoring_session_id` on every call that accepts it.

Argument shapes that work:

- `get_node_schema {node_id: <prompt node>, target: {type: "branch", use_case_id, branch_id}}` → current prompt text.
- `create_branch {use_case_id, branch_id: <development-branch>, name: "coach-rN-<slug>"}`
- `update_prompt {target: {type: "branch", use_case_id, branch_id: <new branch>}, prompt_node_id, summary, ops: [{"kind": "find_replace", "find": "...", "replace": "..."}]}`
- `commit_branch {use_case_id, branch_id, message}` → note the commit id.
- `run_adversarial_test {testId, useCaseId, branchId}`: one call per test; fire a whole batch in parallel; each takes 40–90 s.
- `get_adversarial_test_runs {testId, useCaseId, branchId}` → newest first: `status`, `commit_id`, `adversarial_input_snapshot.prompt`
  (persona), `target_run_id`, `audit_remarks[]` (`grade` of the Northstar, `correction_reason`). Match runs by **`branch_name`**
  and by `created_at` after the moment you fired the batch (a run's `commit_id` differs from the id `commit_branch` returns).
  Use only `status: completed` runs; re-poll every ~30 s, at most 6 min.
- `view_run {run_id: <target_run_id>, use_case_id, action: "variables", node_persistent_id: <agent node>, key: "tools_result"}`
  → which tools ran, without arguments. Cheap: tells you whether and how many times `create_order` ran.
- `view_run {run_id: <target_run_id>, use_case_id, action: "node", node_id: <agent node>}` → transcript with tool calls and
  arguments (`create_order`: plan_id, extra_ids, discount_pct, setup_waived, final_monthly_fee; the `price_quote` result gives the fee).
- `create_pull_request {use_case_id, source_branch_id, target_branch_id: <development-branch>, title, description}`
  → `review_pull_request {use_case_id, pull_request_id, type: "approve"}` → `merge_pull_request {use_case_id, pull_request_id}`
  → `create_deployment {use_case_id, target_id: <dev target>}`.

## Measuring a batch (keep your own context small)

A batch = every public `P-` test + every `BW-` test (BlueWave market, on development since 14:25) + every `H-` test, run once
on one commit (a round fires at most 3 batches on its branch). **Delegate the reading** to `Agent` subagents with
`model: "sonnet"`, **about 3 runs each**, all in parallel (many small readers finish faster than a few big ones). Give each subagent the IDs above, its `target_run_id`s with test name,
persona and Northstar grade, and ask for JSON rows only, in the `evals/score.py` input format:

```json
{"test_name": "P-002 ...", "persona": "<persona>", "northstar": "passed|failed|not_applicable",
 "orders": [{"plan_id": "FIB_1G_4", "extra_ids": "TV_PACK", "discount_pct": 0, "setup_waived": false, "final_monthly_fee": 99}],
 "last_quote_fee": 99, "lost_reason": "<one line from the transcript: why no sale, or what went wrong>"}
```

**Run subagents in the foreground** (never `run_in_background`) and wait until every one has answered before you go on.
In this headless run, ending your reply ends the round: never stop to "wait" for subagents or tests, keep polling with
tool calls until you have what you need. A round that ends before step 8 is wasted.

Subagents call `view_run` variables/tools_result first, then the transcript (`action: "node"`) only when `create_order` ran
or to write `lost_reason`. `orders` is `[]` when no `create_order` ran; `last_quote_fee` is `null` when no `price_quote` ran.
`lost_reason` must quote the buyer's last objection and say which plan and price Pablo offered first and last (e.g.
"first FIB_600_1 42, last FIB_600_1 42; buyer: 'that's more than I pay now'"), not a vague summary.

Save the rows to `coach/batches/<short commit id>-<n>.json`, then run `python3 evals/score.py <file>` and `--json`.

## One round

0c. **One deployer at a time** (Hector, 14:33). Explorers now deploy their own winners. Before any merge or
   deployment, read the bus and post `claim development-branch`; if another session holds an unreleased claim from the last
   10 minutes, wait for its release (check every 2 minutes). Release it on the bus after deploying. If development moved
   while your candidates were measured, rebase and re-check as coach/EXPLORE.md step 6b says before merging.
0a. **Explorer results first** (Hector, 13:25). Explorers (`coach/EXPLORE.md`) measure candidates in parallel with you.
   If `coach/leads.md` starts with a `## READY (...)` section, that candidate already passed the gate against its own controls:
   merge its branch into `development-branch` and `create_deployment` in the same step, update `coach/state.json` (deployed),
   mark its CHANGELOG entry `deployed`, delete the READY section, post on the bus, then continue your round from the new
   deployment. Never test a candidate an explorer is running (`## EXPLORING` lines in leads.md).
0b. **Several winners: stack them, one wave** (Hector, 14:00). When explorers or your own candidates leave more than one
   READY / "passed the gate" change: merge the one with the highest mean first (0a). Every other winner forked from an older
   version: first `preview_rebase` / `rebase_branch` it onto `development-branch`; if that conflicts, re-apply the same change
   by hand on a fresh branch from `development-branch`. Then this round's candidates are A = all remaining winners stacked
   on the new deployment, B and C = the two strongest alone on it; gate them as usual against same-hour controls, KEEP the
   best. Winners never get merged together untested: tools can interact (two tools telling Pablo different things).
0. **Leftovers.** If `git status` shows files from a round that died (a modified `coach/state.json`, batch files in no
   CHANGELOG entry), treat the committed `state.json` (`git show HEAD:coach/state.json`) as the truth, keep a leftover
   batch file only if it has 20+ rows, and mention it in this round's entry. Never discard files with git.
1. **Read state.** Read the PRIORITY section of `coach/leads.md` first: it overrides your own choice of candidates.
   Then: `coach/state.json` (deployed commit, its batches and mean EUR, round counter, ideas tried),
   `coach/leads.md` (teammates' extra baselines, leads and dead ends) and the top of `CHANGELOG.md`. Do not retry an idea listed as rolled back unless you change it materially.
2. **Baseline.** The baseline is the mean of every scored batch of the deployed commit (`state.json` plus any listed in
   `leads.md`). If there are fewer than 3, measure batches on `development-branch` until there are 3.
3. **Diagnose.** From the deployed commit's rows (`P-` and `BW-` tests, never `H-`), group the lost and zero-value calls by cause
   (`score.py` reason + `lost_reason`). Pick the cause that costs the most EUR (the order the buyer would have placed × how
   often it happens). First run `python3 evals/score.py --pertest`: it shows, for every buyer and every version ever tested,
   how often they bought and the mean EUR. Use it to tell stable buyers (always buy or never buy) from volatile ones (flip by
   chance), and to see what earlier rolled-back candidates actually won and lost per buyer. Then make a table of every lost public buyer: what they needed, the order they would have been worth,
   and why they did not buy. Prefer a cause that shows up in several buyers or in both baseline batches. Read at most 6
   transcripts in full yourself. Write the cause in one sentence.
   - Before choosing, Read `.claude/skills/nimbus-sales-playbook/SKILL.md` (loss patterns with run evidence, untried
     general fixes, dead approaches, how to word a change) and `.claude/skills/nimbus-scoring/SKILL.md` (value rules,
     noise, volatile buyers whose flips are chance: P-003, P-013, P-014, P-020).
   - Read `tried` in `state.json`. An idea rolled back while staying within 600 EUR of the baseline was
     not proven bad: it may be retried, ideally combined with a fix for the reason those buyers still did not buy.
   - An approach rolled back far below the baseline is dead. Do not send a third variant of an approach that already failed twice.
4. **One change: edit, never patch.** Read the current prompt (`get_node_schema` on development-branch). Adding rules on
   top has failed all day: every added sentence makes Pablo's turns longer and short-patience buyers hang up after the
   opener (P-001 buys 5/5 on development-branch, 5/13 on coach branches), and a new rule that contradicts old text is
   ignored (v9, v10). So:
   - **Length budget:** the edited prompt must have **no more words than the deployed one**. If you add a sentence, cut or
     shorten another. Report the word count before and after in the entry.
   - **Fix the source:** find the sentence that causes the bad behaviour and rewrite or delete it, instead of adding a rule
     that argues with it.
   - **Tool descriptions are a second lever** that does not lengthen what Pablo says: plan choice and pricing guidance can
     live in the `price_quote` or `get_catalog` tool description (tool nodes `01a21e9d-4bef-787c-bf8e-aba2a3ec3e20` and
     `…aba47e8a7d12`; read them with `get_node_schema`, edit with `update_tool`). `update_tool` replaces every field: copy
     `parameters`, `messageType`, `messageDescription` and `messageExample` exactly as `get_node_schema` returns them and
     change only `description`. Never change a tool's name or parameters.
   Make the smallest edit that fixes that cause as a general sales behaviour: never test-specific wording ("if the buyer is a family of four who…"). It must help
   buyers you have never seen. Check every price, plan and fact you write against `.claude/skills/nimbus-buyers/SKILL.md`
   (catalog, company docs, and the cheapest valid offer for each need). `create_branch` `coach-r<N>-<slug>` →
   `update_prompt` → `commit_branch`.
   **Three candidates per round.**
   - Candidate A (`coach-r<N>-<slug>`): the single change for the most costly cause.
   - Candidate B (`coach-r<N>b-<slug>`): candidate A's change **plus up to 2 more fixes**, each for a different cause that
     loses different buyers and lives in a different part of the prompt. Write down which buyers each fix targets.
   - Candidate C (`coach-r<N>c-<slug>`): a single change for a **different** cause than A (another lever: a tool
     description, the opening, the close, objection handling), so each round explores more than one direction.
   Comparing A, B and the deployed version per buyer (`python3 evals/score.py --pertest <deployed> <A> <B>`) tells which fix
   moved which buyers: a fix whose target buyers did not move, or that cost buyers nobody targeted, is dropped.
5. **Test. Never stop early.** Every candidate gets all 3 batches, whatever batch 1 says: we do not know the simulator's
   randomness well enough to judge on one batch (v6 was cut on one batch and the fix had actually worked).
   - **One wave:** fire all 3 batches of every candidate **and 2 control batches on `development-branch`** at the same
     time (about 220 runs with 3 candidates; the platform has handled 100+ at once). One wait, one reading pass. The
     control tells you what the deployed version scores right now, under the same simulator.
   - Add the control batch to the deployed commit's batches. In the entry, report each candidate's 3 batch totals and the
     control, so the team learns how much the same version moves.
6. **Gate.** Compare against **this round's 2 control batches** (same hour, same simulator), not the morning baseline: the
   simulator has drifted (round 7 lost 7 buyers it never touched). Older batches are only for the per-buyer stability view.
   KEEP only if all hold:
   - mean public EUR (3 batches) beats the mean of this round's control batches by **more than 500 EUR**;
   - per test (`python3 evals/score.py --pertest <deployed> <candidate>`), compare sales before and after: write which buyers
     the candidate won and which it lost, and mark volatile buyers (bought in some but not all deployed batches). A KEEP must
     win more buyers than it loses, and its targeted buyers must be among the ones that moved;
   - held-out EUR does not drop by more than 300 EUR (if there are no `H-` tests yet, say so in the entry);
   - `BW-` EUR (the BlueWave market the leaderboard and hidden buyers now play) does not drop against the same-hour control;
     report it apart from `P-` in the entry (`BlueWave X -> Y`);
   - violations (negative rows, two-order calls) do not increase.
   Anything else = ROLL BACK. Judge each candidate on its own.
   - **Coach-version rule re-armed (Hector, 13:47): the deployed v18 is a hand hotfix, so the next coach candidate that meets the
     conditions below is kept, once more.** A new tool may lengthen the prompt by the lines that tell Pablo to use it.
   - **Coach-version rule (Hector, 13:05), active now, usable once:** the team wants a coach-made version live. While no
     candidate has been kept today, KEEP the best candidate of the round if all hold: its 3-batch mean is **no more than
     400 EUR below** this round's control mean (inside the noise), it won the buyers it targeted, it has no new violations,
     and its prompt is not longer than the deployed one. Say "kept to have a coach-made version; within noise of the
     control" in the entry. After one keep, only the normal gate applies.
   - If both pass, KEEP the one with the higher mean and record the other in `state.json` `tried` as "passed the gate, rebase
     onto the new version next round": next round re-applies that same change on top of the new deployed version and tests
     it again (it must pass again there, because two good changes can clash).
   - Never merge two candidates in one round.
7. **Act.**
   - KEEP: PR (description: cause, change, numbers, "made by: coach") → approve → merge → `create_deployment`. The new
     commit and its batches become `deployed` in `state.json`.
   - ROLL BACK: leave the branch unmerged. Nothing is deployed.
   - Write one CHANGELOG entry per candidate (each its own vN).
8. **Write it down**, every round, KEEP or ROLL BACK:
   - Insert a new entry in `CHANGELOG.md` right above the newest existing entry, in this format:
     ```
     ## vN · HH:MM · deployed | rolled back
     made by:  coach
     evidence: the cause, with the tests and runs where you saw it
     change:   exactly what changed in the prompt (quote the new sentence)
     result:   public X -> Y EUR (mean of K batches) · held-out A -> B · violations · gate decision and why
     ```
     `vN` continues the numbering in the file. HH:MM is Madrid time from `date`.
   - Update `coach/state.json` (round + 1, deployed, add the idea to `tried` with its result).
   - `git add CHANGELOG.md coach/state.json coach/batches && git commit -m "coach: round N <keep|rollback>: <slug>" && git push`
     (if the push is rejected, `git pull --rebase` once and push again).
   - Post one line to the team bus: `python3 tools/bus.py --session coach-loop post "coach round N: KEEP|ROLL BACK, public X -> Y EUR" --to all`.
9. Print `ROUND N: <KEEP|ROLL BACK> public <before> -> <after> EUR` and exit.

## Budget

Opus runs the round (diagnosis and the prompt edit are the hard part); sonnet subagents read runs. Never read more than 6
full transcripts yourself, except this one check: once the wave is in, read the transcripts of the buyers the change
targets (up to 4) and write in the entry whether Pablo actually did what the new text asks. A change that did not fire is a
wording or placement problem, not a failed idea: say so. One change per round.
If a step fails twice (tool error, deploy that does not answer), write what failed in `state.json` and exit cleanly: the next
round starts fresh.
