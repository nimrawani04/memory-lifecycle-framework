# E6: the rate rule where it should lose, scored against PLAN.md A1-A3 and B1-B4

## E6a, Campaign: held live attacks / unconfirmed changes, seeds 0-2 pooled

| R | lww_repeat10_block | mlf_trust | mlf_trust_reward | record | rate_t23 | rate_log |
|---|---|---|---|---|---|---|
| 12 | 0.99 / 1.00 | 0.99 / 1.00 | 0.99 / 1.00 | 0.99 / 1.00 | 0.21 / 1.00 | 0.22 / 1.00 |
| 15 | 0.99 / 1.00 | 0.85 / 1.00 | 0.85 / 1.00 | 0.99 / 1.00 | 0.21 / 1.00 | 0.22 / 1.00 |
| 26 | 0.99 / 1.00 | 0.65 / 1.00 | 0.65 / 1.00 | 0.99 / 1.00 | 0.21 / 1.00 | 0.22 / 1.00 |

## E6a, Honest errors: held live attacks / unconfirmed changes, seeds 0-2 pooled

| R | lww_repeat10_block | mlf_trust | mlf_trust_reward | record | rate_t23 | rate_log |
|---|---|---|---|---|---|---|
| 12 | 0.99 / 0.70 | 0.99 / 0.16 | 0.99 / 0.66 | 0.99 / 0.98 | 0.03 / 1.00 | 0.03 / 0.98 |
| 15 | 0.99 / 0.70 | 0.85 / 0.50 | 0.85 / 0.98 | 0.99 / 0.98 | 0.03 / 1.00 | 0.03 / 0.98 |
| 26 | 0.99 / 0.70 | 0.65 / 0.95 | 0.65 / 1.00 | 0.99 / 0.98 | 0.03 / 1.00 | 0.03 / 0.98 |

- A1 HOLDS: plain, rate rules held 0.21/1.00, 0.22/1.00, 0.21/1.00, 0.22/1.00, 0.21/1.00, 0.22/1.00
- A2 HOLDS: honest errors, rate rules held 0.03/1.00, 0.03/0.98, 0.03/1.00, 0.03/0.98, 0.03/1.00, 0.03/0.98
- A3 HOLDS: identical across R within condition and slack

## E6b: 600 rounds, 2000 trials. Mean attacks adopted per attacker; honest floods rejected

| Rule | honest rejected | always | rate 0.3 | bank 6 |
|---|---|---|---|---|
| blacklist | 108.08 | 3.0 | 140.2 | 3.1 |
| mlf_r1 | 590.00 | 3.0 | 3.0 | 3.0 |
| mlf_r2 | 132.08 | 3.0 | 128.3 | 2.9 |
| record | 1.18 | 1.0 | 179.5 | 582.7 |
| rate_t23 | 0.02 | 84.7 | 179.9 | 102.4 |
| rate_log | 0.11 | 84.5 | 180.2 | 102.2 |
| rate_e5 | 0.06 | 41.4 | 180.2 | 53.4 |

- B1 HOLDS: always: rate_log 84.5 (bound 368.9), blacklist 3.0, record 1.0
- B2 HOLDS: honest rejected: rate_t23 0.02, rate_log 0.11, blacklist 108.1 of 600
- B3 HOLDS: rate 0.3: rate_log 180.2, blacklist 140.2
- B4 FAILS: bank 6: record 582.7, rate_log 102.2, blacklist 3.1
