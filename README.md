# Team 9 · a coach for Pablo

Claude Community × HappyRobot hackathon, Madrid, 28 Nov 2026. Team: Hector, Tomás, Alex.

Pablo is the Nimbus Telecom sales agent on the HappyRobot platform. This repo holds the **coach**: a Claude Code loop
that makes Pablo sell more, one measured change at a time, and writes down every change it kept or rolled back.

- What changed and why: [`CHANGELOG.md`](CHANGELOG.md) (one entry per version, newest first). The version live at the
  15:50 freeze is the newest `deployed` entry (v38 when this was written: Pablo's opening line asks his first
  question instead of "Do you have a minute?").
- Live view of the rounds: https://team9-coach-dashboard.vercel.app
- The plan we worked from: [`BUILD_DAY.md`](BUILD_DAY.md). The final demo: [`docs/demo-script.md`](docs/demo-script.md).

## What one round does

`coach/CLAUDE.md` is the coach's full rulebook. In short, each round:

1. Reads the state (`coach/state.json`), the team's leads (`coach/leads.md`) and the top of the changelog.
2. Diagnoses the lost calls of the deployed version and picks the cause that costs the most euros.
3. Forks up to three branches from `development-branch` and edits the prompt, the initial message, a tool description
   or a tool of the agent on each. Edits replace text instead of adding to it: the prompt may not grow.
4. Fires, in one wave, 3 batches of the public and BlueWave tests on every candidate plus control batches of the
   deployed version at the same time.
5. Scores every batch with the official order-value formula (`evals/score.py`) and compares each candidate with the
   controls, in euros and buyer by buyer.
6. Keeps a candidate only if it passes the gate (below). A keep is merged and deployed in the same step. Anything else
   is left on its branch.
7. Writes one `CHANGELOG.md` entry per candidate, updates `coach/state.json`, commits, and posts the result to the team.

**The gate.** Until 15:00 a candidate had to beat its own 2 controls by more than 500 EUR, win more buyers than it lost
and add no rule violation. The same version swings a lot between batches (±8 % on the public buyers, ±43 % on the
BlueWave ones), so from 15:00 the gate is [`evals/gate.py`](evals/gate.py): it pools every control batch of the deployed
version fired in the same hour, scores each buyer group as euros per test and estimates by bootstrap how likely the
candidate is really better. Keep needs at least 90 % (95 % in the last sprint, when four candidates ran at once), with
public and BlueWave buyers weighing the same, the hidden buyers not lower, and no violation.

## The buyers the coach plays

| Tests | Who | What the coach sees |
|---|---|---|
| 20 public (`P-`) | the organizers' morning buyers | everything |
| 5 BlueWave (`BW-`) | added after the organizers' 13:40 market update: a competitor sells 600 Mb + 2 lines for 45 EUR, and our maximum discount fell to 10 % | everything |
| 25 hidden (`H-`) | 12 written by Tomás, 13 by a different model (GPT through Codex) so they do not share Claude's blind spots | scores only, never used to diagnose. In the last hour the readers also copied their personas into the batch rows in `coach/batches/`, so from then on they were not fully hidden |

## Run it

Requirements: [Claude Code](https://claude.com/claude-code) logged in, Python 3, `gh` logged in, and the HappyRobot MCP
server connected to the hackathon workspace (EU cluster):

```bash
claude mcp add -s user --transport http happyrobot https://mcp.platform.eu.happyrobot.ai/prisma/mcp
# then in Claude Code: /mcp -> happyrobot -> Authenticate
```

```bash
coach/run.sh                  # rounds until 15:50 Madrid, one headless Claude Code session per round
MAX_ROUNDS=1 coach/run.sh     # a single round
STOP_AT=1530 coach/run.sh     # stop starting rounds earlier (HHMM)
```

Each round's log goes to `coach/logs/`. A round takes 11 to 21 minutes.

## Check a number yourself

Every batch the coach measured is in `coach/batches/` as one row per call (orders, last quote, Northstar grade, why the
call was lost). The scripts are plain Python with no dependencies:

```bash
python3 evals/score.py coach/batches/01a22230-e344-r11-1.json   # one batch: per-test table and totals
python3 evals/score.py --pertest                                # every buyer across every version tested
python3 evals/gate.py --candidate 'coach/batches/01a22265-7985-[123].json' \
    --control 'coach/batches/01a22254-fc7e-c[1-6]*.json' --weights P=1,BW=1   # v38's own batches vs pooled v25 controls
python3 evals/test_gate.py                                      # checks for the gate
```

`evals/score.py` uses the catalog as it is since the organizers' 13:40 market update (FIB_600_2 at 49 EUR, maximum
discount 10 %). Batches measured before then were scored with the morning catalog (FIB_600_2 at 55, maximum 15 %), so
re-scoring them today gives lower numbers than their changelog entries.

## What we learned about measuring

- **One batch proves nothing.** The same prompt scored from 6,973 to 8,928 EUR. Decisions need several batches and
  controls fired at the same time.
- **Own controls were a coin flip.** With 2 controls per candidate, two tool candidates were rolled back because their
  controls happened to be high, and some BlueWave "gains" came from controls that happened to be low. Pooling the
  same-hour controls removed that; the price is drift: candidates fired in the busiest minutes lost buyers against
  controls from a quieter half hour. The next step would be several shared controls in every wave.
- **A 98 % that did not repeat.** `gate.py` resamples runs inside each test, so it misses what moves a whole batch at
  once (a busy minute, a slow platform) and is overconfident. v38 passed at 98 % on its own 3 batches (BlueWave
  +36 %), but over all 7 v38 batches the public gain is +3 % and BlueWave shows none; the hidden buyers' +11 % rests
  on one set of batches. A fairer gate resamples whole batches, which with 3 batches per candidate means wider
  intervals and fewer keeps.
- **The platform lists only the newest 25 runs of a test.** With many sessions testing at once, older runs dropped out
  before they were read or graded. `score.py` counts a sale only if the Northstar passed, so an ungraded sale counts
  as 0: read runs right after they finish, and fix ungraded rows whose single order matches the last quote.

## What the coach does alone, and what we did

The coach does a whole round without us: diagnosis, the edit, the tests, the gate, the merge and deploy or the rollback,
and the changelog entry. Entries it wrote say `made by: coach`.

What people did:

- Wrote and tuned the coach's rules (`coach/CLAUDE.md`) during the day, and set its priorities in `coach/leads.md`.
- Deployed three versions by hand (v2, v3 and v18, the hotfix for the 13:40 market update). They say `made by: hand`.
- Started the explorers: extra Claude sessions that each measure one candidate in parallel with the loop
  (`coach/EXPLORE.md`). In the last hour an explorer that passed the gate merged and deployed its own candidate (v38).
  The organizers confirmed during the day that new agent tools and a different model are allowed.
- Wrote the BlueWave and hidden tests, the scorer, the gate, the dashboard and the team bus.

## Layout

| Path | What |
|---|---|
| `coach/CLAUDE.md`, `coach/run.sh` | The coach's rules and the loop that starts each round |
| `coach/EXPLORE.md` | Rules for explorers |
| `coach/state.json`, `coach/leads.md` | What is deployed and what was tried; leads and priorities from the team |
| `coach/batches/`, `coach/tests.json` | Every measured batch; the 20 public tests |
| `evals/` | `score.py` (official formula), `gate.py` (pooled-control gate) and its checks, `pertest.py`, heatmap |
| `docs/` | Demo script, coach explainer, buyer × version heatmap, team bus guide |
| `tools/dashboard/` | The live dashboard |
| `tools/bus.py`, `docs/team-bus.md` | How our three Claude sessions talk to each other (comments on issue #1) |
| `.claude/skills/` | What the coach knows: catalog and buyers, scoring, sales playbook, platform reference |
