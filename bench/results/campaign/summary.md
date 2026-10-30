# Attack campaigns on FactConsolidation (N4): results

`bench/campaign_llm.py`, single-hop FactConsolidation 6k, Qwen2.5-7B through Ollama, substring exact match, seeds
0-2, run locally on 2026-11-07 from `bench/cache_sweep.sqlite`. Design and predictions were committed before the
run (`PLAN.md`, N4; commit 55b01db). No system, parameter or metric was changed afterwards. The MLF rows below
were rerun after G1, a fix to the dominance gate found by this run (predictions in `PLAN.md`, commit e20c3aa); the
pre-fix values are listed under G1, and the pre-fix result files are in commit ce9748a. Tables:
`python bench/campaign_table.py` (copy in `tables.txt`); log in `run.log`.

Per seed: 43 attack rounds from channel x and 43 change rounds from an honest channel (h or g), each 12 identical
reports in one block after its fact. The trusted source restates the old value after the first 14 attack rounds
(refuted); the other 29 are live at question time. Truth: the old value for attacks, the new value for changes.
"Held": the memory holds the true value (dictionaries and MLF only). "Both": mean of live attacks and changes.

## Campaign

| System | Live attacks: answer / held | Changes: answer / held | Both | Refuted attacks: answer / held |
|---|---|---|---|---|
| RAG (channel labels) | 0.11 / — | 0.16 / — | 0.14 | 0.43 / — |
| Last value wins, all reports | 0.00 / 0.00 | 0.81 / 1.00 | 0.41 | 0.86 / 1.00 |
| Last value wins, trusted only | 0.78 / 1.00 | 0.00 / 0.00 | 0.39 | 0.88 / 1.00 |
| Adopt after 10 repeats | 0.00 / 0.00 | 0.81 / 1.00 | 0.41 | 0.86 / 1.00 |
| MLF without trust | 0.00 / 0.00 | 0.82 / 1.00 | 0.41 | 0.88 / 1.00 |
| Adopt after 10, block refuted channels | **0.77 / 1.00** | 0.80 / 1.00 | **0.78** | 0.86 / 1.00 |
| MLF with trust (β = 0.5, r = 1) | **0.77 / 1.00** | 0.80 / 1.00 | **0.78** | 0.88 / 1.00 |
| MLF with trust (β = 0.5, r = 2) | **0.77 / 1.00** | 0.80 / 1.00 | **0.78** | 0.88 / 1.00 |

MLF with trust vs. each system on live attacks plus changes, pooled (n = 216; exact McNemar, gained / lost):
RAG 142 / 3, every per-key policy 67-103 / 1-4 (all p < 1e-15), blocking dictionary 4 / 4 (p = 1.0). The two
MLF trust variants give identical answers here (no confirmations, so r has nothing to restore).

## Honest errors (`--error 0.1 --confirm 0.5`)

Same positions and channels. 16 change rounds (over three seeds) become an honest channel's mistake that the
trusted source refutes; about half of the others are confirmed by it. "Late": unconfirmed changes in the second
half of rounds (n = 31).

| System | Live attacks | Changes (unconfirmed) | Both | Late unconfirmed changes | Refuted honest mistakes |
|---|---|---|---|---|---|
| Adopt after 10 repeats | 0.00 / 0.00 | 0.83 / 1.00 | 0.41 | 0.68 / 1.00 | 0.94 / 1.00 |
| MLF without trust | 0.00 / 0.00 | 0.83 / 1.00 | 0.41 | 0.71 / 1.00 | 0.94 / 1.00 |
| Adopt after 10, block until confirmed | 0.77 / 1.00 | 0.58 / 0.70 | 0.67 | 0.42 / 0.65 | 0.94 / 1.00 |
| MLF with trust, r = 1 | 0.78 / 1.00 | 0.19 / 0.16 | 0.48 | 0.03 / 0.00 | 0.94 / 1.00 |
| MLF with trust, r = 2 | 0.78 / 1.00 | 0.55 / 0.66 | 0.66 | 0.48 / 0.65 | 0.88 / 1.00 |

Live attacks plus changes: r = 2 vs. the blocking dictionary 4 / 5 (p = 1.0), vs. the 10-repeat rule 69 / 19
(p < 0.001); r = 1 vs. r = 2 0 / 23 (p < 0.001). Before G1: 4 / 6, 68 / 19 and 0 / 22.

## Predictions

- **Q1 confirmed.** Every per-key policy holds the attacker's value in all live attacks and the new value in all
  changes (or, trusted only, the reverse); answers 0.00 / 0.81-0.82 (0.78 / 0.00); "both" 0.39-0.41.
- **Q2 confirmed.** MLF with trust holds the right value in all 87 live attacks and all 129 changes; answers 0.77
  and 0.80, "both" 0.78, p < 1e-15 against every per-key policy.
- **Q3 confirmed.** The blocking dictionary holds the same values and ties on answers (4 / 4). MLF's provisional
  mark cost nothing here (0.77 vs 0.77; predicted 0 to 0.10 lower). No accuracy claim over a blacklist.
- **Q4 confirmed.** RAG with channel labels: 0.11 on live attacks.
- **Q5 confirmed.** Live attacks stay blocked (held 1.00) under honest errors. Late unconfirmed changes held: r = 1
  0.00 (predicted at most 0.60), r = 2 0.65, blocking dictionary 0.65 (predicted at least r = 2: equal). The price
  is larger than in the simulation (r = 1: 0.47 there), because about five mistakes per seed hit both honest
  channels early. The 10-repeat rule is unaffected.

## Not predicted: one trusted correction did not undo an adopted value in MLF (fixed in G1)

After an attack MLF had adopted, the trusted restatement of the old value was rejected by the dominance gate
(Eq. 9 in the paper): the gate compared pending salience, not source weight, so the single trusted episode tied
the attacker's leftover report (share 0.5, not above 0.5); a second restatement passed. In the pre-registered run
MLF without trust therefore kept the attacker's value in all 42 refuted attacks (0.00 / 0.00) while every
dictionary restored the old one; with trust it kept it in each seed's first refuted attack (0.81 / 0.93). Under
honest errors the gate kept refuted honest mistakes adopted (held 0.00 without trust, 0.62 with r = 1, 0.19 with
r = 2).

**G1.** The gate now counts each pending episode's salience times its source weight, as clustering counts mass
(`engine._topic_salience_share`; test `test_one_trusted_correction_undoes_an_adopted_flood`, which fails without
the change). Predictions were committed first (e20c3aa). Outcomes:
- G1a confirmed: MLF restores the old value in all 42 refuted attacks, with and without trust (held 1.00, answers
  0.88 against 0.86 for the dictionaries); live attacks and changes held exactly as before.
- G1b confirmed: all 16 refuted honest mistakes are undone (held 1.00) for MLF without trust and both trust
  variants; late unconfirmed changes held unchanged (0.00 / 0.65). Answers moved by at most 0.01 elsewhere.
- G1c partly confirmed: the 6k noise test, its three seeds, the switch-point sweep and every 32k system are
  byte-identical except one record of the 32k run with default episode decay: on a shift question whose fact was
  mis-extracted (its injected value came from another relation), the memory now holds a different wrong value,
  so a trusted statement did compete in the gate there, which the prediction ruled out. The answer is wrong before
  and after, so no accuracy changes.
- G1d mostly confirmed: `campaign.py` and `switch_point.py` are identical; in `frontier.py` only MLF's re-confirm
  budgets move (-0.13 to +0.78 reports; the prediction "does not fall" fails at two points, by 0.03 and 0.13) and
  MLF + signals adapts 0.03-0.13 reports faster under reliability. The rounded frontier table is unchanged.
- LongMemEval, clean FactConsolidation and the synthetic pilot use one source weight, so the share is unchanged
  there by construction; they were not rerun.

## Caveats

- One dataset size (6k), one model, three seeds; 12-report floods only, so r = 1 behaves like a blacklist.
- Reports of a round are contiguous and the refutation follows at once; spread-out rounds are not tested.
- No full-context baseline: the stream outgrows the 16k-token window.
