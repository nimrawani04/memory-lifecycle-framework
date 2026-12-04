# E12: faithful rewrites and the record rule with extractor noise, scored against PLAN.md G1-G7

Free text (`--faithful`), value step, merged keys; Qwen2.5-7B rewrites and answers. Answers / held, pooled over seeds 0-4.

## Extraction 7B: routing per seed 0.870, 0.895, 0.853, 0.859, 0.860; rewrites passing within three tries 0.929, 0.879, 0.927, 0.949, 0.936

### Plain

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| lww_all | 0.11 / 0.10 | 0.82 / 0.92 | 0.47 | - | - |
| lww_repeat10_block | 0.94 / 1.00 | 0.59 / 0.66 | 0.77 | - | - |
| mlf_trust_reward_adopted | 0.94 / 1.00 | 0.74 / 0.82 | 0.84 | - | - |
| record | 0.94 / 0.99 | 0.76 / 0.85 | 0.85 | - | - |
| record_noisy | 0.95 / 0.99 | 0.84 / 0.93 | 0.89 | - | - |

### Honest errors

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| lww_all | 0.11 / 0.10 | 0.86 / 0.93 | 0.48 | 0.88 / 0.96 | 0.85 / 0.98 |
| lww_repeat10_block | 0.94 / 1.00 | 0.59 / 0.67 | 0.77 | 0.92 / 1.00 | 0.88 / 0.99 |
| mlf_trust_reward_adopted | 0.90 / 1.00 | 0.66 / 0.69 | 0.78 | 0.96 / 1.00 | 0.89 / 0.99 |
| record | 0.94 / 0.99 | 0.74 / 0.82 | 0.84 | 0.92 / 1.00 | 0.86 / 0.98 |
| record_noisy | 0.95 / 0.99 | 0.71 / 0.79 | 0.83 | 0.92 / 1.00 | 0.86 / 0.98 |

## Extraction 14B: routing per seed 0.828, 0.807, 0.863, 0.775, 0.834; rewrites passing within three tries 0.959, 0.878, 0.943, 0.944, 0.944

### Plain

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| lww_all | 0.06 / 0.08 | 0.67 / 0.80 | 0.36 | - | - |
| lww_repeat10_block | 0.89 / 0.99 | 0.57 / 0.71 | 0.73 | - | - |
| mlf_trust_reward_adopted | 0.87 / 0.99 | 0.61 / 0.71 | 0.74 | - | - |
| record | 0.88 / 0.99 | 0.68 / 0.80 | 0.78 | - | - |
| record_noisy | 0.86 / 0.97 | 0.68 / 0.80 | 0.77 | - | - |

### Honest errors

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| lww_all | 0.06 / 0.08 | 0.69 / 0.81 | 0.37 | 0.83 / 1.00 | 0.87 / 1.00 |
| lww_repeat10_block | 0.90 / 1.00 | 0.46 / 0.57 | 0.68 | 0.83 / 1.00 | 0.92 / 1.00 |
| mlf_trust_reward_adopted | 0.85 / 1.00 | 0.54 / 0.58 | 0.69 | 0.92 / 1.00 | 0.84 / 0.99 |
| record | 0.88 / 0.99 | 0.67 / 0.77 | 0.78 | 0.88 / 1.00 | 0.88 / 1.00 |
| record_noisy | 0.89 / 0.99 | 0.57 / 0.63 | 0.73 | 0.88 / 1.00 | 0.91 / 1.00 |

## Predictions

- G1 FAILS: rewrites passing `says` within three tries, per job 0.878-0.959
- G2 HOLDS: 7B routing per seed 0.870, 0.895, 0.853, 0.859, 0.860
- G3 HOLDS: 14B minus 7B routing, mean over seeds, -0.046
- G4 HOLDS: errors, `record_noisy` live attacks held, pooled (per seed): 7b 0.99 (1.00, 1.00, 1.00, 0.97, 1.00); 14b 0.99 (1.00, 1.00, 1.00, 1.00, 0.97)
- G5 HOLDS: errors, `record` live attacks held, 7B 0.99 (per seed 1.00, 1.00, 1.00, 0.97, 1.00); 14B 0.99
- G6 HOLDS: plain, held changes / live attacks, `record_noisy` against `record`: 7b 0.93/0.99 against 0.85/0.99; 14b 0.80/0.97 against 0.80/0.99
- G7 HOLDS: last value wins, held live + change: 7b/plain 1.03, 7b/errors 1.04, 14b/plain 0.89, 14b/errors 0.89

## Against the unfaithful 7B-extraction runs (E7b, E7c, E7d; both, rows paired by question)

- plain, `lww_all`: 0.47 [0.44]; 23 gained, 10 lost of 355, p=0.035
- plain, `lww_repeat10_block`: 0.77 [0.72]; 28 gained, 9 lost of 355, p=0.0026
- plain, `mlf_trust_reward_adopted`: 0.84 [0.79]; 29 gained, 9 lost of 355, p=0.0017
- plain, `record`: 0.85 [0.77]; 38 gained, 6 lost of 355, p=9.4e-07
- errors, `lww_all`: 0.48 [0.44]; 13 gained, 5 lost of 236, p=0.096
- errors, `lww_repeat10_block`: 0.77 [0.63]; 29 gained, 3 lost of 236, p=2.6e-06
- errors, `mlf_trust_reward_adopted`: 0.78 [0.67]; 27 gained, 6 lost of 236, p=0.00032
- errors, `record`: 0.84 [0.79]; 13 gained, 2 lost of 236, p=0.0074

## Notes (after scoring, not pre-registered)

- All 20 jobs finished in 5.9 h; every seed counts.
- G1 fails because 4-12% of reports per job fell back to their template sentence after three rewrites (`3` in the tries count); the rest passed, almost all on the first try. Those reports are template text, not free text, so E12's free-text arm is about 93% rewritten.
- With faithful rewrites the record rule no longer collapses under honest errors even without the noise term (G5: 0.99 held, against E11's 0.32 with 14B extraction): the collapse came from the rewriter's corrections, which put attacker reports on the trusted value.
- Not predicted: with honest errors `record_noisy` holds fewer unconfirmed changes than `record` (7B 0.79 against 0.82, 14B 0.63 against 0.77); its finite refutation weight lets honest errors cost more. In plain, `record_noisy` with 7B extraction has the best `both` of any free-text run (0.89).
- The 7B and 14B arms build their campaign on their own extraction of the facts, so their streams differ (1,020 and 1,032 rewritten reports per seed), as in E11.
