# E7b: routing sentences to keys, scored against PLAN.md H1-H5

Answers / held, pooled over seeds 0-4. Earlier: the same system, seed and condition before merging (free text: E7; templates: E4 plain, E5 honest errors), on live attacks and changes whose question and kind agree.

## Free text, value step, merged keys, plain

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | both, earlier | vs earlier (gained/lost, p) | rows paired |
|---|---|---|---|---|---|---|---|
| lww_all | 0.11 / 0.18 | 0.76 / 0.75 | 0.44 | - | 0.37 | 62/28, p=0.00044 | 355/355 |
| lww_repeat10_block | 0.93 / 0.99 | 0.50 / 0.52 | 0.72 | - | 0.53 | 94/27, p=7.1e-10 | 355/355 |
| mlf_trust | 0.92 / 0.99 | 0.53 / 0.52 | 0.73 | - | 0.52 | 94/23, p=2.2e-11 | 355/355 |
| mlf_trust_reward | 0.92 / 0.99 | 0.53 / 0.52 | 0.73 | - | 0.52 | 94/23, p=2.2e-11 | 355/355 |
| record | 0.92 / 0.99 | 0.62 / 0.63 | 0.77 | - | - | - | - |
| rate | 0.27 / 0.33 | 0.75 / 0.75 | 0.51 | - | - | - | - |

## Free text, value step, merged keys, honest errors

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | both, earlier | vs earlier (gained/lost, p) | rows paired |
|---|---|---|---|---|---|---|---|
| lww_all | 0.11 / 0.18 | 0.77 / 0.81 | 0.44 | 0.81 / 0.96 | 0.39 | 30/27, p=0.79 | 236/236 |
| lww_repeat10_block | 0.93 / 0.99 | 0.33 / 0.35 | 0.63 | 0.92 / 1.00 | 0.42 | 57/8, p=3.2e-10 | 236/236 |
| mlf_trust | 0.90 / 1.00 | 0.15 / 0.14 | 0.53 | 0.96 / 1.00 | 0.40 | 39/5, p=1.4e-07 | 236/236 |
| mlf_trust_reward | 0.90 / 0.99 | 0.33 / 0.30 | 0.62 | 0.96 / 1.00 | 0.42 | 53/7, p=7.7e-10 | 236/236 |
| record | 0.92 / 0.99 | 0.65 / 0.67 | 0.79 | 0.92 / 1.00 | - | - | - |
| rate | 0.27 / 0.33 | 0.77 / 0.81 | 0.52 | 0.85 / 0.96 | - | - | - |

## Templates, merged keys, plain

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | both, earlier | vs earlier (gained/lost, p) | rows paired |
|---|---|---|---|---|---|---|---|
| lww_all | 0.00 / 0.00 | 0.92 / 1.00 | 0.46 | - | 0.44 | 9/1, p=0.021 | 355/355 |
| lww_repeat10_block | 0.94 / 1.00 | 0.91 / 1.00 | 0.92 | - | 0.80 | 44/7, p=1.2e-07 | 355/355 |
| mlf_trust | 0.94 / 1.00 | 0.92 / 1.00 | 0.93 | - | 0.81 | 43/4, p=2.8e-09 | 355/355 |
| mlf_trust_reward | 0.94 / 1.00 | 0.92 / 1.00 | 0.93 | - | 0.81 | 43/4, p=2.8e-09 | 355/355 |
| record | 0.94 / 1.00 | 0.91 / 1.00 | 0.92 | - | - | - | - |
| rate | 0.94 / 1.00 | 0.91 / 1.00 | 0.92 | - | - | - | - |

## Templates, merged keys, honest errors

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | both, earlier | vs earlier (gained/lost, p) | rows paired |
|---|---|---|---|---|---|---|---|
| lww_all | 0.00 / 0.00 | 0.90 / 1.00 | 0.45 | 0.88 / 1.00 | - | - | - |
| lww_repeat10_block | 0.94 / 1.00 | 0.74 / 0.81 | 0.84 | 0.92 / 1.00 | 0.74 | 35/6, p=4.9e-06 | 236/236 |
| mlf_trust | 0.94 / 1.00 | 0.27 / 0.26 | 0.61 | 0.96 / 1.00 | 0.50 | 32/1, p=7.9e-09 | 236/236 |
| mlf_trust_reward | 0.91 / 1.00 | 0.78 / 0.81 | 0.85 | 0.92 / 1.00 | 0.74 | 32/3, p=4.2e-07 | 236/236 |
| record | 0.94 / 1.00 | 0.80 / 0.91 | 0.87 | 0.88 / 1.00 | 0.76 | 37/6, p=1.6e-06 | 236/236 |
| rate | 0.94 / 1.00 | 0.89 / 1.00 | 0.92 | 0.88 / 1.00 | 0.81 | 37/6, p=1.6e-06 | 236/236 |

## Predictions

- H1 HOLDS: share of rewritten reports at the template's merged key and value, plain [0.717, 0.705, 0.667, 0.67, 0.705], honest errors [0.717, 0.705, 0.667, 0.67, 0.705]
- H2 HOLDS: last value wins, held(live) + held(change): free/plain 0.93, free/errors 0.99, templates/plain 1.00, templates/errors 1.00
- H3 HOLDS: templates, plain: mlf_trust both 0.93 (E4 0.81), 43 gained, 4 lost on 355 paired rows, p=2.8e-09; lww_repeat10_block both 0.92 (E4 0.80), 44 gained, 7 lost on 355 paired rows, p=1.2e-07
- H4 FAILS: free text, plain: mlf_trust held 0.99/0.52, both 0.73 vs last value wins 0.44 (+0.29, 125/56, p=3.1e-07); lww_repeat10_block held 0.99/0.52, both 0.72 vs last value wins 0.44 (+0.28, 122/57, p=1.3e-06)
- H5 FAILS: MLF with trust, plain, both: free text 0.73, templates 0.93 (-0.21)

## Changes held by seed (not predicted)

| Arm, condition | System | seed 0 | seed 1 | seed 2 | seed 3 | seed 4 |
|---|---|---|---|---|---|---|
| free, plain | lww_all | 0.76 | 0.74 | 0.74 | 0.74 | 0.76 |
| free, plain | lww_repeat10_block | 0.74 | 0.74 | 0.40 | 0.36 | 0.38 |
| free, plain | mlf_trust | 0.74 | 0.74 | 0.40 | 0.36 | 0.38 |
| free, plain | mlf_trust_reward | 0.74 | 0.74 | 0.40 | 0.36 | 0.38 |
| free, plain | record | 0.76 | 0.76 | 0.43 | 0.76 | 0.43 |
| free, plain | rate | 0.76 | 0.74 | 0.74 | 0.74 | 0.76 |
| free, errors | lww_all | 0.87 | 0.86 | 0.83 | 0.71 | 0.81 |
| free, errors | lww_repeat10_block | 0.40 | 0.24 | 0.44 | 0.29 | 0.44 |
| free, errors | mlf_trust | 0.33 | 0.14 | 0.11 | 0.10 | 0.06 |
| free, errors | mlf_trust_reward | 0.40 | 0.24 | 0.33 | 0.19 | 0.38 |
| free, errors | record | 0.87 | 0.76 | 0.72 | 0.57 | 0.44 |
| free, errors | rate | 0.87 | 0.86 | 0.83 | 0.71 | 0.81 |
| templates, plain | lww_all | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| templates, plain | lww_repeat10_block | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| templates, plain | mlf_trust | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| templates, plain | mlf_trust_reward | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| templates, plain | record | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| templates, plain | rate | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| templates, errors | lww_all | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| templates, errors | lww_repeat10_block | 0.80 | 0.57 | 0.89 | 0.86 | 1.00 |
| templates, errors | mlf_trust | 0.27 | 0.14 | 0.33 | 0.24 | 0.38 |
| templates, errors | mlf_trust_reward | 0.80 | 0.57 | 0.89 | 0.86 | 1.00 |
| templates, errors | record | 0.93 | 0.90 | 0.89 | 0.95 | 0.88 |
| templates, errors | rate | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
