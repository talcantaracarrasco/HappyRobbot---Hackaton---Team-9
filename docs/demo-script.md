# Demo script · Team 9 (finalists only, 16:20)

About 4 minutes. Three parts, as the starter asks: the loop recording, a live call with Pablo, and what the coach learned.
Final agent: **v38** (deployed 15:09). Numbers in [brackets] change during the day: refresh them at 15:55 (commands at the end).

## 0. Opening (20 s)

> "Pablo sells fiber and mobile for Nimbus Telecom on HappyRobot. We did not tune Pablo by hand: we built a Claude
> coach that tunes him. It measures, reads the calls he lost, changes one thing, and keeps the change only if the numbers
> say so. Everything it did is in CHANGELOG.md: [52] versions since 10:00."

Screen: CHANGELOG.md, scrolled to the top.

## 1. One coach round, recorded (50 s)

Play the screen recording of one round; talk over it:

1. **Measure.** "Each candidate branch plays the 20 public buyers and 5 BlueWave buyers 3 times, next to control
   batches of the live version fired at the same time."
2. **Read.** "Small Sonnet readers turn each call into a row: what was ordered, at which price, and why the buyer said no."
3. **Diagnose and change.** "Opus picks the costliest cause and makes one edit on a branch. Rule: edit, never patch: the
   prompt may not grow."
4. **Gate.** "Keep only if it beats the pooled controls of the live version with at least 90 % probability, public and
   BlueWave buyers weighing the same, and our hidden buyers do not drop. Otherwise roll back, and write down why."
5. **Act.** "A keep is merged and deployed by the coach itself; a roll back stays on its branch."

Screen: the recording, then `docs/coach-explainer.html` for 5 s.

## 2. What the coach learned (90 s)

Five lessons, each with its proof in the CHANGELOG:

1. **Noise first.** "The same prompt scored from 6,973 to 8,928 EUR. One batch proves nothing." (v3, v13)
2. **Patching makes Pablo worse.** "Adding rules made his turns longer and short-patience buyers hung up. The coach
   switched to editing the sentence that caused the problem, under a word budget." (v5–v13 rolled back, v14 kept: +668 EUR)
3. **Give him the answer, not a procedure.** "Pablo cannot add up plan + extras in his head. The coach moved a
   cheapest-offer table into the `price_quote` tool description: +1,030 EUR over the control." (v23)
4. **The gate says no most of the time.** "[44] changes rolled back, [4] kept by the coach. A bigger model looked as
   good on the public buyers but was worse on our hidden ones, so it never shipped." (v17, held-out note in leads)
5. **Measure the measurement.** "On BlueWave buyers the same version swings ±43 % between two batches, so judging a
   change against its own 2 controls was a coin flip. The coach now pools every control fired in the same hour and asks
   for 90 % probability (`evals/gate.py`). That rejected a tool that looked +1,257 EUR better against its own controls
   but never blocked an offer in 75 calls (R2), and kept the change now live: Pablo's opening line asks his first
   question instead of 'Do you have a minute?', about +20 % (v38)."

Screen: `docs/heatmap.html` (buyer × version, green and red vs the baseline).

## 3. The market changed at 13:40 (25 s)

> "At 13:40 the organizers launched a competitor, BlueWave: 600 Mb and two lines for 45 EUR, and cut our max discount
> to 10 %. Our version dropped on the leaderboard. Our tests could not see it: they were the morning buyers. So we
> added BlueWave buyers the coach trains on, and 25 hidden buyers it never reads, 13 of them written by a different model
> (GPT through Codex) so they do not share Claude's blind spots. A change only ships if it also holds on the hidden ones."

Screen: the dashboard (live copy on Vercel) or the leaderboard.

## 4. Live call (60 s)

Call Pablo through the web call of the deployed workflow (v38). The presenter plays a BlueWave buyer. Pablo speaks first:
"Hi, this is Pablo from Nimbus Telecom: you left your number on our website about our fiber and mobile offers. To find
you the right plan, how many people at home need a mobile line?"

| Presenter says | What Pablo should do |
|---|---|
| "Two of us. And fiber, at least 600 megas. We pay 50 now." | Asks what they can pay, or quotes |
| "45 at most. BlueWave does exactly that for 45." | Quotes FIB_600_2 at 49 with `price_quote` (no setup fee) |
| "That's still more than BlueWave." | Offers 10 % with a 12-month commitment: 44.10 EUR, list price from month 13 |
| "OK, yes, 44.10, go ahead." | Calls `create_order` once, at the quoted price |

If Pablo stalls, say "Shall we do it?". If the call fails, play the backup recording of the same call.

## 5. Close (15 s)

> "Starting agent: 6,473 EUR on the leaderboard. Ours: [leaderboard] EUR. Every one of the [52] versions on the way is
> explained in one file, and [48] of them were made and judged by the coach on its own."

## Before 15:55: refresh the numbers

```bash
grep -cE "^## v[0-9]+ " CHANGELOG.md                                # versions in the change log
grep -cE "^## v[0-9]+ .*rolled back" CHANGELOG.md                   # rolled back
grep -A1 -E "^## v[0-9]+ .*deployed" CHANGELOG.md | grep "made by"  # deployed: coach vs hand
grep -cE "^made by: +coach" CHANGELOG.md                            # made by the coach
```

Leaderboard: the latest number on the organizers' screen. **Record the backup call (v38) before 16:00: the org is
read-only from 16:00.** Do not claim "zero policy violations": one hidden-buyer run on v38's batches failed the
ordering rule (order at 89 after a 49 quote).
