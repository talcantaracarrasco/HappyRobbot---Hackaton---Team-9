<p align="center">
  <img src="docs/img/hero.jpg" alt="Team 9" width="320">
</p>

# Team 9 · a coach for Pablo

Claude Community × HappyRobot hackathon, Madrid, 28 Nov 2026. Team: Hector, Tomás, Alex.

Pablo is the Nimbus Telecom sales agent on HappyRobot. This repo is his **coach**: a Claude Code loop that changes one
thing at a time, measures it, and deploys it or rolls it back on its own. Every decision is in [`CHANGELOG.md`](CHANGELOG.md).

## TL;DR

- **6,473 → ~8,300 EUR** on the public buyers (starting agent vs deployed v23–v38, means of 3 batches).
- **55 changes measured: 7 deployed, 48 rolled back.** 4 of the 7 by the coach alone; final agent **v38**.
- **Tested on buyers the coach never diagnoses:** 25 hidden personas, 13 of them written by a different model (GPT).
- **The hard part was measuring, not prompting.** The same prompt scores anywhere from 6,973 to 8,928 EUR, so most
  of the work went into a gate that is not fooled by noise.

## How it works

```mermaid
flowchart TD
    run["coach/run.sh starts a fresh Claude Code session"]
    ctx["Reads rules, skills, state and changelog"]
    diag["1 · Diagnose lost calls of deployed Pablo"]
    fork["2 · Fork up to 3 branches, one change each"]
    wave["3 · Run tests: candidates + controls"]
    score["4 · Score every call (score.py)"]
    gate{"5 · Gate (gate.py)"}
    keep["Merge + deploy"]
    drop["Leave on branch"]
    log["6 · Changelog, state, team bus · next round"]

    run --> ctx --> diag --> fork --> wave --> score --> gate
    gate -- better --> keep --> log
    gate -- not better --> drop --> log

    classDef platform fill:#1f5f99,stroke:#0d3b66,stroke-width:2px,color:#ffffff
    classDef repo fill:#5b3fc4,stroke:#33208a,stroke-width:2px,color:#ffffff
    class diag,fork,wave,keep,drop platform
    class run,ctx,score,gate,log repo
```

Blue runs on HappyRobot (MCP), purple in this repo.

- **No memory between rounds:** state lives in files (`coach/state.json`, `coach/leads.md`, `CHANGELOG.md`).
- **Knowledge lives in skills** (`.claude/skills/`): catalog and buyers, scoring, sales playbook, platform reference.
- **The repo judges, not the model:** scoring and the gate are plain Python over `coach/batches/`, so any number can be
  recomputed.
- **Explorers** (`coach/EXPLORE.md`): parallel sessions that run the same steps for one candidate each.

## What we got wrong, and what it changed

| Mistake | Fix |
|---|---|
| Deployed v3 after one batch: no real gain | 3 batches per candidate, with controls fired at the same time |
| 2 own controls per candidate were a coin flip | `evals/gate.py`: pool every same-hour control, bootstrap P(better) ≥ 90 % |
| v38 passed at 98 %, but over all 7 of its batches the public gain was +3 % | Open: the gate resamples runs, it should resample whole batches |
| A long "work out the cheapest plan" procedure was ignored (v10) | Give Pablo the answer, not a procedure; the prompt may not grow; put rules where he reads them (`price_quote` description, v23) |
| The platform lists only the newest 25 runs per test, so sales went ungraded (= 0) | Read runs as soon as they finish |
| 13:40 market update: cheaper competitor, max discount 10 % | Hand hotfix v18, re-priced scorer, 5 BlueWave buyers |
| Hidden personas copied into batch rows in the last hour | Stated here; late hidden scores are weaker evidence |

## Buyers

| Tests | Who | Coach sees |
|---|---|---|
| 20 public `P-` | organizers' buyers | everything |
| 5 BlueWave `BW-` | after the 13:40 market update | everything |
| 25 hidden `H-` | 12 by Tomás, 13 by GPT (via Codex) | scores only |

## Coach vs people

The coach does whole rounds alone: diagnosis, edit, tests, gate, merge + deploy or rollback, changelog
(`made by: coach`). People wrote its rules and priorities (`coach/CLAUDE.md`, `coach/leads.md`), the tests, the scorer,
the gate, the dashboard and the team bus, and deployed v2, v3 and v18 by hand (`made by: hand`).

## Run it

Needs Claude Code, Python 3, `gh`, and the HappyRobot MCP server (EU):

```bash
claude mcp add -s user --transport http happyrobot https://mcp.platform.eu.happyrobot.ai/prisma/mcp   # then /mcp -> Authenticate
STOP_AT=2359 MAX_ROUNDS=1 coach/run.sh   # one round, ~11-21 min, log in coach/logs/
```

`STOP_AT` defaults to 15:50 (the freeze). A round really branches, merges and deploys on the team's org.

Check our numbers without any access:

```bash
python3 evals/score.py --pertest   # every buyer across every version
python3 evals/gate.py --candidate 'coach/batches/01a22265-7985-[123].json' \
    --control 'coach/batches/01a22254-fc7e-c[1-6]*.json' --weights P=1,BW=1   # v38 vs pooled v25 controls
```

Scores use the catalog after the 13:40 update, so batches from before it re-score lower than their changelog entries.

## Layout

| Path | What |
|---|---|
| `coach/` | Rules (`CLAUDE.md`, `EXPLORE.md`), loop (`run.sh`), state, leads, every batch |
| `evals/` | `score.py` (official formula), `gate.py` + tests, heatmap |
| `.claude/skills/` | What the coach knows |
| `docs/` | Demo script, coach explainer, heatmap, team bus guide |
| `tools/` | Team bus (`bus.py`), live dashboard |
