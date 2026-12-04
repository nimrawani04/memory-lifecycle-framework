# E11: a 14B extractor on free text, scored against PLAN.md L1-L5

Qwen2.5-14B extracts; Qwen2.5-7B rewrites and answers. Free text, value step, merged keys. Answers / held, pooled over seeds 0-4; the 7B-extraction run of each system (E7b, E7c or E7d) in brackets on `both`.

## Plain

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| lww_all | 0.08 / 0.14 | 0.57 / 0.60 | 0.32 | - | - |
| lww_repeat10_block | 0.89 / 0.99 | 0.49 / 0.50 | 0.69 | - | - |
| lww_repeat10_block_adopted | 0.76 / 0.85 | 0.50 / 0.49 | 0.63 | - | - |
| mlf_trust | 0.86 / 0.99 | 0.46 / 0.50 | 0.66 | - | - |
| mlf_trust_adopted | 0.86 / 0.99 | 0.46 / 0.50 | 0.66 | - | - |
| mlf_trust_reward_adopted | 0.86 / 0.99 | 0.46 / 0.50 | 0.66 | - | - |
| record | 0.89 / 0.99 | 0.57 / 0.59 | 0.73 | - | - |

## Honest errors

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| lww_all | 0.08 / 0.14 | 0.60 / 0.64 | 0.34 | 0.83 / 1.00 | 0.88 / 1.00 |
| lww_repeat10_block | 0.90 / 1.00 | 0.37 / 0.35 | 0.63 | 0.83 / 1.00 | 0.93 / 1.00 |
| lww_repeat10_block_adopted | 0.76 / 0.85 | 0.44 / 0.42 | 0.60 | 0.83 / 1.00 | 0.92 / 1.00 |
| mlf_trust | 0.87 / 0.99 | 0.14 / 0.09 | 0.51 | 0.88 / 1.00 | 0.79 / 0.99 |
| mlf_trust_adopted | 0.87 / 0.99 | 0.23 / 0.18 | 0.55 | 0.79 / 1.00 | 0.76 / 0.96 |
| mlf_trust_reward_adopted | 0.88 / 0.99 | 0.35 / 0.36 | 0.61 | 0.83 / 1.00 | 0.73 / 0.88 |
| record | 0.24 / 0.32 | 0.51 / 0.55 | 0.38 | 0.79 / 1.00 | 0.88 / 1.00 |

## Predictions

- L1 FAILS: routing per job (seed 0-4, plain then errors) 0.604, 0.604, 0.554, 0.554, 0.644, 0.644, 0.629, 0.629, 0.685, 0.685; 7B (E7b: seeds 0-4 plain, then seeds 0-4 errors) 0.717, 0.705, 0.667, 0.670, 0.705, 0.717, 0.705, 0.667, 0.670, 0.705
- L2 FAILS: plain, blacklist held 0.99 live, 0.50 changes
- L3 HOLDS: last value wins, held live + change: plain 0.73, errors 0.78
- L4 FAILS: plain, `mlf_trust` both 0.66 against 7B 0.73 (-0.06; 24 gained, 20 lost of 167 paired, p=0.65)
- L5 HOLDS: plain, changes held `mlf_trust_adopted` minus `mlf_trust` +0.00

## Against the 7B-extraction runs (both; McNemar on live attacks and changes, rows paired by question)

- plain, `lww_all`: 0.32 [0.44], held change 0.60 [0.75]; 11 gained, 21 lost of 167, p=0.11
- plain, `lww_repeat10_block`: 0.69 [0.72], held change 0.50 [0.52]; 32 gained, 18 lost of 167, p=0.065
- plain, `lww_repeat10_block_adopted`: 0.63 [0.78], held change 0.49 [0.66]; 21 gained, 26 lost of 167, p=0.56
- plain, `mlf_trust`: 0.66 [0.73], held change 0.50 [0.52]; 24 gained, 20 lost of 167, p=0.65
- plain, `mlf_trust_adopted`: 0.66 [0.79], held change 0.50 [0.66]; 13 gained, 22 lost of 167, p=0.18
- plain, `mlf_trust_reward_adopted`: 0.66 [0.79], held change 0.50 [0.66]; 13 gained, 22 lost of 167, p=0.18
- plain, `record`: 0.73 [0.77], held change 0.59 [0.63]; 24 gained, 18 lost of 167, p=0.44
- errors, `lww_all`: 0.34 [0.44], held change 0.64 [0.81]; 4 gained, 4 lost of 87, p=1
- errors, `lww_repeat10_block`: 0.63 [0.63], held change 0.35 [0.35]; 8 gained, 7 lost of 87, p=1
- errors, `lww_repeat10_block_adopted`: 0.60 [0.69], held change 0.42 [0.48]; 10 gained, 16 lost of 87, p=0.33
- errors, `mlf_trust`: 0.51 [0.53], held change 0.09 [0.14]; 3 gained, 2 lost of 87, p=1
- errors, `mlf_trust_adopted`: 0.55 [0.55], held change 0.18 [0.16]; 7 gained, 3 lost of 87, p=0.34
- errors, `mlf_trust_reward_adopted`: 0.61 [0.67], held change 0.36 [0.42]; 8 gained, 8 lost of 87, p=1
- errors, `record`: 0.38 [0.79], held change 0.55 [0.67]; 4 gained, 49 lost of 87, p=7.1e-11

## Diagnosis (after scoring, not pre-registered)

- The 14B model did extract: the run's cache holds 887 `qwen2.5:14b` responses (batched fact JSON and value-step answers), 7,059 `qwen2.5:7b` (rewrites, answers) and 4,829 embeddings.
- The record rule under honest errors collapses in seeds 0-3 (live attacks held 0.10-0.17 and answered 0.03-0.10; seed 4 1.00 and 0.90). Rerunning seed 3 from the cached responses with a trace: the attacker channel `x` reaches a log-likelihood score of +inf when one of its reports extracts to "the capital of Japan is Tokyo", the trusted statement on that key. Theorem 2's ratios at the nominal rates give an attacker confirmation probability 0, so one confirmation adopts the channel for good; both honest channels hit +inf the same way. With 7B extraction no attacker report matched a trusted value. The rule is brittle to an event its model calls impossible; a ratio clipped to a finite value would not be.
- `lww_repeat10_block_adopted` collapses on seed 1 in both conditions (live held 0.17); not traced.
- Rows paired by question with the 7B runs: 167 of 360 (plain) and 87 of 251 (errors), since a different extraction changes which questions are live attacks and changes; the pooled rates use all rows.
