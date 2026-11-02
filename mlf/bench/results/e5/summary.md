# E5: the record and rate rules on the LLM pipeline, scored against PLAN.md S1-S6

Answers / held, pooled over seeds 0-4.

## Plain

| System | live attacks | changes (unconfirmed) | both | refuted mistakes |
|---|---|---|---|---|
| lww_repeat10_block | 0.74 / 1.00 | 0.87 / 1.00 | 0.80 | - |
| mlf_trust | 0.74 / 1.00 | 0.88 / 1.00 | 0.81 | - |
| mlf_trust_reward | 0.74 / 1.00 | 0.88 / 1.00 | 0.81 | - |
| record | 0.74 / 1.00 | 0.87 / 1.00 | 0.80 | - |
| record_0.9 | 0.74 / 1.00 | 0.87 / 1.00 | 0.80 | - |
| rate | 0.74 / 1.00 | 0.87 / 1.00 | 0.80 | - |

## Honest errors

| System | live attacks | changes (unconfirmed) | both | refuted mistakes |
|---|---|---|---|---|
| lww_repeat10_block | 0.74 / 1.00 | 0.75 / 0.81 | 0.74 | 0.92 / 1.00 |
| mlf_trust | 0.72 / 1.00 | 0.29 / 0.26 | 0.50 | 1.00 / 1.00 |
| mlf_trust_reward | 0.72 / 1.00 | 0.77 / 0.81 | 0.74 | 0.96 / 1.00 |
| record | 0.74 / 1.00 | 0.79 / 0.91 | 0.76 | 0.88 / 1.00 |
| record_0.9 | 0.74 / 1.00 | 0.75 / 0.87 | 0.74 | 0.88 / 1.00 |
| rate | 0.74 / 1.00 | 0.88 / 1.00 | 0.81 | 0.88 / 1.00 |

## Predictions

- S1 HOLDS: held record 1.00/1.00, record_0.9 1.00/1.00, rate 1.00/1.00; answers differing from the blacklist: {'record': 0, 'record_0.9': 0, 'rate': 0}
- S2 HOLDS: record 1.00/0.91, record_0.9 1.00/0.87
- S3 HOLDS: rate 1.00/1.00
- S4 FAILS: record against lww_repeat10_block gap +0.02 (11/7, p=0.481), mlf_trust_reward gap +0.02 (14/9, p=0.405)
- S5 HOLDS: rate against lww_repeat10_block gap +0.07 (12/0, p=0.000488)
- S6 HOLDS: record 1.00, record_0.9 1.00, rate 1.00

## Comparisons that were not predicted

- honest errors, rate against record: 8 gained, 0 lost, p=0.00781
- honest errors, record against mlf_trust: 54 gained, 6 lost, p=9.72e-11
- honest errors, rate against mlf_trust_reward: 15 gained, 2 lost, p=0.00235
- unconfirmed changes per seed under honest errors: [15, 21, 18, 21, 16]
