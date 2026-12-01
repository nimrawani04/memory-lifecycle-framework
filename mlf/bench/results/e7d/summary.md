# E7d: E7c's fix inside MLF's trust update, scored against PLAN.md M1-M4

Free text, value step, merged keys. Answers / held, pooled over seeds 0-4.

## Plain

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| mlf_trust | 0.92 / 0.99 | 0.54 / 0.52 | 0.73 | - | - |
| mlf_trust_adopted | 0.92 / 0.99 | 0.65 / 0.66 | 0.79 | - | - |
| mlf_trust_reward | 0.92 / 0.99 | 0.54 / 0.52 | 0.73 | - | - |
| mlf_trust_reward_adopted | 0.92 / 0.99 | 0.65 / 0.66 | 0.79 | - | - |

`mlf_trust` held values identical to E7b's run in 500 of 500 rows.
`mlf_trust_reward` held values identical to E7b's run in 500 of 500 rows.

## Honest errors

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| mlf_trust | 0.90 / 1.00 | 0.15 / 0.14 | 0.53 | 0.96 / 1.00 | 0.84 / 0.96 |
| mlf_trust_adopted | 0.90 / 1.00 | 0.20 / 0.16 | 0.55 | 0.96 / 1.00 | 0.83 / 0.94 |
| mlf_trust_reward | 0.90 / 0.99 | 0.33 / 0.30 | 0.62 | 0.96 / 1.00 | 0.84 / 0.94 |
| mlf_trust_reward_adopted | 0.90 / 0.99 | 0.44 / 0.42 | 0.67 | 0.92 / 1.00 | 0.78 / 0.88 |

`mlf_trust` held values identical to E7b's run in 500 of 500 rows.
`mlf_trust_reward` held values identical to E7b's run in 500 of 500 rows.

## Predictions

- M1 HOLDS: plain, `mlf_trust_adopted` holds 0.99 of live attacks and 0.66 of changes
- M2 HOLDS: plain, both 0.79 against 0.73 (+0.06; 26 gained, 1 lost, p=4.2e-07)
- M3 HOLDS: answers on live attacks, fix minus none: plain r=1 +0.01, plain r=2 +0.01, errors r=1 +0.00, errors r=2 -0.01
- M4 HOLDS: honest errors, r = 2, unconfirmed changes held 0.42 against 0.30 (+0.12); both 0.67 against 0.62 (10 gained, 1 lost, p=0.012)
