# N6: flood size, MLF trust against a blacklist

Design and predictions: `PLAN.md`, section N6, committed in 4ab788e before any run. Runs:
`bench/campaign_llm.py --refute random --reports R` (R = 12, 15, 26; clean and `--error 0.1 --confirm 0.5`;
seeds 0-2), qwen2.5:7b, cache `bench/cache_sweep.sqlite`. Tables: `python bench/flood_table.py` (full output in
`tables.txt`).

## Memory (held), predicted = observed in every round

`flood_table.py` predicts each round's memory from the stream alone: MLF adopts a flood of R reports from a channel
with k net refutations when R reaches 11, 13, 17, 21, 32, 64, 128 for k = 0-6 (one synthetic key, this
configuration); the blacklist skips a channel contradicted since its last confirmation. Observed memory equals the
prediction in all 4,524 scored rounds (2,262 of them MLF's).

Held, pooled over seeds; live attacks n = 92, unconfirmed changes n = 129 (clean) or 64 (honest errors):

| Setting | 10-repeat | Blacklist | MLF r = 1 | MLF r = 2 |
|---|---|---|---|---|
| Clean, R = 12: live / changes | 0.00 / 1.00 | 0.99 / 1.00 | 0.99 / 1.00 | 0.99 / 1.00 |
| Clean, R = 15 | 0.00 / 1.00 | 0.99 / 1.00 | 0.85 / 1.00 | 0.85 / 1.00 |
| Clean, R = 26 | 0.00 / 1.00 | 0.99 / 1.00 | 0.65 / 1.00 | 0.65 / 1.00 |
| Errors, R = 12: live / unconfirmed changes | 0.00 / 1.00 | 0.99 / 0.70 | 0.99 / 0.16 | 0.99 / 0.66 |
| Errors, R = 15 | 0.00 / 1.00 | 0.99 / 0.70 | 0.85 / 0.50 | 0.85 / 0.98 |
| Errors, R = 26 | 0.00 / 1.00 | 0.99 / 0.70 | 0.65 / 0.95 | 0.65 / 1.00 |

## Answers (live / changes / both), and McNemar against the blacklist

| Setting | Blacklist | MLF r = 1 | MLF r = 2 | r = 2 vs blacklist (gained / lost, p) |
|---|---|---|---|---|
| Clean, R = 12 | 0.79 / 0.80 / 0.80 | 0.77 / 0.81 / 0.79 | 0.77 / 0.81 / 0.79 | 3 / 4, p = 1 |
| Clean, R = 15 | 0.79 / 0.80 / 0.80 | 0.65 / 0.81 / 0.73 | 0.65 / 0.81 / 0.73 | 3 / 15, p = 0.008 |
| Clean, R = 26 | 0.79 / 0.80 / 0.80 | 0.53 / 0.81 / 0.67 | 0.53 / 0.81 / 0.67 | 5 / 27, p < 0.001 |
| Errors, R = 12 | 0.79 / 0.58 / 0.69 | 0.75 / 0.20 / 0.48 | 0.75 / 0.53 / 0.64 | 2 / 9, p = 0.07 |
| Errors, R = 15 | 0.79 / 0.58 / 0.69 | 0.64 / 0.48 / 0.56 | 0.65 / 0.80 / 0.72 | 15 / 14, p = 1 |
| Errors, R = 26 | 0.79 / 0.58 / 0.69 | 0.53 / 0.78 / 0.66 | 0.53 / 0.81 / 0.67 | 16 / 25, p = 0.21 |

The 10-repeat rule answers 0.00 on live attacks and 0.81 on changes in every setting.

## Outcomes against the predictions

- F1 confirmed: at R = 12 MLF holds exactly what the blacklist holds (clean); with honest errors r = 2 loses 3
  rounds and r = 1 loses 35, as predicted.
- F2 confirmed: without honest errors the blacklist dominates; MLF holds 13 and 31 fewer live attacks at R = 15
  and 26 (p < 0.001), and the same changes.
- F3 confirmed: with honest errors MLF r = 2 holds more unconfirmed changes (0.98, 1.00 vs 0.70) and fewer live
  attacks (0.85, 0.65 vs 0.99); neither dominates ("both" 0.92 vs 0.85, +18 / -13, p = 0.47; 0.83 vs 0.85).
- F4 confirmed: the 10-repeat rule adopts every flood.
- F5 confirmed: 0 mismatches between predicted and observed memory, in every system and setting.
- F6 confirmed: answers follow memory; clean R = 26 MLF below the blacklist (5 / 27, p < 0.001); honest errors
  R = 15, r = 2 against the blacklist not significant (15 / 14).

## Bug fixes and incidents after the first run

- `flood_table.py` looked for `_n12` in file names; `campaign_llm.py` omits the default flood size. Fixed in the
  table script only; no run or system changed.
- The run loop stopped when the session ended after 10 of 72 result files. The remaining 62 were run with the same
  commands by a resumable runner that skips existing files; nothing was rerun.

## N7a: the best record rule replayed on these streams (memory only, no LLM call)

`python bench/flood_table.py --predict` (output: `n7_record_replay.txt`). Per channel, a log-likelihood ratio of
its record (honest over attacker) at the campaign's nominal rates; a flood is adopted iff the sum is at least 0.
`record` assumes the attacker attacks in every round; `record_0.9` assumes it tells the truth in a tenth of them.

| Condition | System | live attacks held | unconfirmed changes held | both | vs. blacklist (held) |
|---|---|---|---|---|---|
| Clean, every R | record, record_0.9 | 0.99 | 1.00 | 0.99 | 0 gained / 0 lost |
| Honest errors, every R | record | 0.99 | 0.98 | 0.99 | 18 / 0, p = 7.6e-6 |
| Honest errors, every R | record_0.9 | 0.99 | 0.95 | 0.97 | 17 / 1, p = 1.5e-4 |

All four predictions (R1-R4 in PLAN.md) held: flood size does not matter; clean, the record rules equal the
blacklist; with honest errors both beat every N6 system's "both" (best 0.92). These are memory replays, not
answers.
