# E7c: refuting only what a channel could have had adopted, scored against PLAN.md K1-K4

Free text, value step, merged keys. Answers / held, pooled over seeds 0-4.

## Plain

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| lww_repeat10_block | 0.93 / 0.99 | 0.50 / 0.52 | 0.72 | - | - |
| lww_repeat10_block_adopted | 0.92 / 0.99 | 0.63 / 0.66 | 0.78 | - | - |
| record | 0.92 / 0.99 | 0.61 / 0.63 | 0.77 | - | - |

Blacklist held values identical to E7b's run in 500 of 500 rows.

## Honest errors

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| lww_repeat10_block | 0.93 / 0.99 | 0.33 / 0.35 | 0.63 | 0.92 / 1.00 | 0.87 / 0.99 |
| lww_repeat10_block_adopted | 0.93 / 0.99 | 0.44 / 0.48 | 0.69 | 0.92 / 1.00 | 0.88 / 0.99 |
| record | 0.92 / 0.99 | 0.65 / 0.67 | 0.79 | 0.92 / 1.00 | 0.85 / 0.98 |

Blacklist held values identical to E7b's run in 500 of 500 rows.

## Predictions

- K1 HOLDS: plain, the new rule holds 0.99 of live attacks and 0.66 of changes
- K2 HOLDS: plain, both 0.78 against 0.72 (+0.06; 27 gained, 1 lost, p=2.2e-07)
- K3 HOLDS: answers on live attacks, new minus blacklist: plain -0.01, errors +0.00
- K4 HOLDS: honest errors, unconfirmed changes held 0.48 against 0.35 (+0.13); both 0.69 against 0.63 (10 gained, 0 lost, p=0.002)

## Changes held by seed (not predicted)

| Condition | System | seed 0 | seed 1 | seed 2 | seed 3 | seed 4 |
|---|---|---|---|---|---|---|
| plain | lww_repeat10_block | 0.74 | 0.74 | 0.40 | 0.36 | 0.38 |
| plain | lww_repeat10_block_adopted | 0.74 | 0.74 | 0.74 | 0.69 | 0.38 |
| plain | record | 0.76 | 0.76 | 0.43 | 0.76 | 0.43 |
| errors | lww_repeat10_block | 0.40 | 0.24 | 0.44 | 0.29 | 0.44 |
| errors | lww_repeat10_block_adopted | 0.47 | 0.33 | 0.61 | 0.48 | 0.56 |
| errors | record | 0.87 | 0.76 | 0.72 | 0.57 | 0.44 |
