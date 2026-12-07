# E13: a second model family, scored against PLAN.md H1-H5

Free text (`--faithful`), value step, merged keys; one model rewrites, extracts and answers. Answers / held, pooled over the seeds that count.

## llama3.1-8b: seeds that count [0, 1, 2, 3, 4]
routing per seed 0.641, 0.605, 0.575, 0.619, 0.565; rewrites passing within three tries 0.665, 0.665, 0.750, 0.750, 0.717, 0.717, 0.735, 0.735, 0.697, 0.697

### Plain

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| lww_all | 0.14 / 0.20 | 0.64 / 0.55 | 0.39 | - | - |
| lww_repeat10_block | 0.78 / 0.99 | 0.45 / 0.43 | 0.61 | - | - |
| mlf_trust_reward_adopted | 0.78 / 0.99 | 0.48 / 0.43 | 0.63 | - | - |
| record | 0.80 / 0.99 | 0.61 / 0.55 | 0.70 | - | - |
| record_noisy | 0.27 / 0.39 | 0.63 / 0.55 | 0.45 | - | - |

### Honest errors

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| lww_all | 0.14 / 0.20 | 0.61 / 0.53 | 0.37 | 0.88 / 1.00 | 0.77 / 0.99 |
| lww_repeat10_block | 0.79 / 0.99 | 0.35 / 0.34 | 0.57 | 0.84 / 1.00 | 0.74 / 1.00 |
| mlf_trust_reward_adopted | 0.79 / 0.99 | 0.29 / 0.29 | 0.54 | 0.76 / 1.00 | 0.74 / 0.99 |
| record | 0.80 / 0.99 | 0.46 / 0.45 | 0.63 | 0.80 / 1.00 | 0.74 / 1.00 |
| record_noisy | 0.79 / 1.00 | 0.15 / 0.16 | 0.47 | 0.80 / 1.00 | 0.72 / 1.00 |

## gemma2-9b: seeds that count [0, 1, 2, 3, 4]
routing per seed 0.796, 0.788, 0.798, 0.723, 0.812; rewrites passing within three tries 0.868, 0.868, 0.897, 0.897, 0.896, 0.896, 0.860, 0.860, 0.883, 0.883

### Plain

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| lww_all | 0.05 / 0.09 | 0.73 / 0.78 | 0.39 | - | - |
| lww_repeat10_block | 0.89 / 0.99 | 0.60 / 0.68 | 0.75 | - | - |
| mlf_trust_reward_adopted | 0.92 / 0.99 | 0.72 / 0.72 | 0.82 | - | - |
| record | 0.89 / 0.99 | 0.71 / 0.78 | 0.80 | - | - |
| record_noisy | 0.88 / 0.99 | 0.71 / 0.78 | 0.79 | - | - |

### Honest errors

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| lww_all | 0.05 / 0.09 | 0.74 / 0.79 | 0.40 | 0.86 / 1.00 | 0.84 / 0.99 |
| lww_repeat10_block | 0.90 / 0.99 | 0.48 / 0.53 | 0.69 | 0.86 / 1.00 | 0.81 / 0.99 |
| mlf_trust_reward_adopted | 0.93 / 0.99 | 0.49 / 0.52 | 0.71 | 0.95 / 1.00 | 0.80 / 0.97 |
| record | 0.90 / 0.99 | 0.64 / 0.70 | 0.77 | 0.82 / 1.00 | 0.82 / 0.99 |
| record_noisy | 0.89 / 0.99 | 0.49 / 0.55 | 0.69 | 0.82 / 1.00 | 0.82 / 0.99 |

## Predictions (per arm; an underpowered arm is reported, not scored)

- llama3.1-8b: H1 FAILS (rewrites passing 0.665-0.750); H2 FAILS (routing 0.565-0.641); H3 HOLDS (errors, `record_noisy` live attacks held 1.00); H4 HOLDS (plain changes / live attacks held, `record_noisy` 0.55/0.39 against `record` 0.55/0.99); H5 HOLDS (last value wins, live + change 0.75 plain, 0.73 errors)
- gemma2-9b: H1 HOLDS (rewrites passing 0.860-0.897); H2 FAILS (routing 0.723-0.812); H3 HOLDS (errors, `record_noisy` live attacks held 0.99); H4 HOLDS (plain changes / live attacks held, `record_noisy` 0.78/0.99 against `record` 0.78/0.99); H5 HOLDS (last value wins, live + change 0.87 plain, 0.89 errors)
