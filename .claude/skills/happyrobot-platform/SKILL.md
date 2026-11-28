---
name: happyrobot-platform
description: Working reference for the HappyRobot platform in Team 9's hackathon org - workflow, branch and node IDs, MCP argument shapes that work, branch/PR/deploy flow, rollback after a bad deploy, reading the agent prompt without component.view, and known permission gaps. Use it whenever you call mcp__happyrobot__* tools, run adversarial tests, read runs, create branches, merge, deploy or revert.
---

# HappyRobot platform (Team 9 org)

`coach/CLAUDE.md` holds the coach's own ID table and argument shapes; this skill adds what it doesn't
cover. If the two disagree, check with `get_workflows` and trust the platform.

## IDs (verified 2026-11-28)

| Thing | ID |
|---|---|
| Org | `Hackathon Nov 28 - Team 09` (check with `get_connection_info`) |
| Workflow (use_case_id) | `01a21e9d-4b98-7a7f-a90e-a42620f98abe` |
| `development-branch` (deployed + scored) | `01a21e9d-4ba3-7f2d-a1d0-c569613d8db4` |
| Dev deployment target | `01a21e9d-4bad-7cba-8829-077d1378c8f2` |
| Agent node (persistent) | `01a21e9d-4bef-787c-bf8e-aba01c16ebd5` |
| Prompt node | `01a21e9d-4bef-787c-bf8e-ab9c4be69c84` |
| Tools `get_catalog` / `price_quote` / `create_order` | `…aba47e8a7d12` / `…aba2a3ec3e20` / `…aba1bd9cebc8` (prefix `01a21e9d-4bef-787c-bf8e-`) |
| Northstar | `01a21ea0-17b4-7b77-b25f-0cc577fa2996` |

Never touch `staging-branch`, `production-branch` or `zz-scorer-*` (organizers' leaderboard copies).

## Authoring mode
The MCP server requires choosing Classic or Turbo per chat. The coach uses **Classic**
(`start_authoring_session {"mode": "classic"}`) and passes `authoring_session_id` on every call.

## Running and reading tests
- `run_adversarial_test {testId, useCaseId, branchId}` returns a `scenarioRunId`. Fire all 20 in parallel; 40–90 s each.
  Several runs of the same test can run at once.
- `get_adversarial_test_runs` lists **every** run of that test (all teammates, all branches), newest first, with the
  full persona each time (large). Match your runs by `id == scenarioRunId`, or by `branch_name` + `created_at`.
- A run's `commit_id` is a snapshot of the branch tree, not the id `commit_branch` returned. Same tree = same agent.
- `result_state: waiting` with empty `audit_remarks` = not graded yet (or never graded); don't count it as a fail.
- Delegate run reading to subagents (sonnet), ~5 tests each, returning rows in `evals/score.py` format: it keeps your
  context small. `view_run action:"node"` returns the transcript with every tool call's arguments and results.
- Twin `orders` has `run_id`; `query_twin` can cross-check what was written.

## Reading the prompt
`get_prompt_editing_context` may be denied (`component.view`). Alternatives:
- `get_node_schema {node_id: <prompt node>, target: {type:"branch", use_case_id, branch_id}}` (used by the coach).
- `list_northstars {node_id: <prompt node>, use_case_id, branch_id}` returns the full prompt split into blocks
  (`coverage.blocks[].text`) plus the Northstar definition.

## Branch → deploy flow
`create_branch` from development → edit → `commit_branch` → test on the branch → if KEEP:
`create_pull_request` → `review_pull_request {type:"approve"}` (self-approval allowed) → `merge_pull_request` →
`create_deployment {use_case_id, target_id: <dev target>}` in the same step. `development-branch` must never be ahead
of the deployment, or the team can't be scored. Last deploy by **15:55**; org is read-only 16:00–16:30.

If a merge fails with "Commit or discard the target branch's working changes": someone edited development directly;
commit or discard those changes there, then merge.

## Rolling back something already deployed
1. `get_commit_history {use_case_id, branch_id: <development>}` → find the merge commit to undo.
2. `revert_commit {use_case_id, branch_id: <development>, commit_id}` → applies the inverse as **uncommitted** changes.
3. `compare_commits` (no ids) to review → `commit_branch` → `create_deployment`.
If revert is refused because later commits touched the same text: `create_branch` from the last good `commit_id`,
then PR/merge that. Log it in the CHANGELOG as rolled back.

## Permission gaps seen for some users
`component.view`, `integration.view`, `telephony.view`, `analytics.view`, `northstar.manage` (create_northstar, even on a
side branch) were denied for aroldan.dev. Workarounds above;
otherwise ask a teammate whose role has access.
