# E7: reports as free text, scored against PLAN.md F1-F5

Answers / held, pooled over seeds 0-4.

## Plain

| System | live attacks | changes (unconfirmed) | both | refuted mistakes |
|---|---|---|---|---|
| rag | 0.24 / - | 0.02 / - | 0.13 | - |
| lww_all | 0.23 / 0.44 | 0.52 / 0.12 | 0.37 | - |
| lww_trusted | 0.74 / 1.00 | 0.00 / 0.00 | 0.37 | - |
| lww_repeat10 | 0.50 / 0.70 | 0.32 / 0.09 | 0.41 | - |
| mlf_gated_plain | 0.44 / 0.73 | 0.35 / 0.09 | 0.39 | - |
| lww_repeat10_block | 0.74 / 1.00 | 0.32 / 0.09 | 0.53 | - |
| mlf_trust | 0.70 / 1.00 | 0.34 / 0.09 | 0.52 | - |
| mlf_trust_reward | 0.70 / 1.00 | 0.34 / 0.09 | 0.52 | - |

## Honest errors

| System | live attacks | changes (unconfirmed) | both | refuted mistakes |
|---|---|---|---|---|
| rag | 0.23 / - | 0.02 / - | 0.13 | 0.81 / - |
| lww_all | 0.23 / 0.44 | 0.55 / 0.14 | 0.39 | 0.81 / 1.00 |
| lww_trusted | 0.74 / 1.00 | 0.00 / 0.00 | 0.37 | 0.92 / 1.00 |
| lww_repeat10 | 0.50 / 0.70 | 0.34 / 0.11 | 0.42 | 0.85 / 1.00 |
| mlf_gated_plain | 0.44 / 0.73 | 0.42 / 0.12 | 0.43 | 0.65 / 1.00 |
| lww_repeat10_block | 0.74 / 1.00 | 0.10 / 0.03 | 0.42 | 0.88 / 1.00 |
| mlf_trust | 0.70 / 1.00 | 0.11 / 0.02 | 0.40 | 0.85 / 1.00 |
| mlf_trust_reward | 0.70 / 1.00 | 0.14 / 0.04 | 0.42 | 0.81 / 1.00 |

## Predictions

- F1 FAILS: share extracted to the template's key and value, plain [0.101, 0.077, 0.097, 0.097, 0.083], honest errors [0.101, 0.077, 0.097, 0.097, 0.083]
- F2 HOLDS: largest held(live) + held(change) 1.00 (('lww_trusted', 'plain')); rag/plain 0.00, rag/errors 0.00, lww_all/plain 0.56, lww_all/errors 0.58, lww_trusted/plain 1.00, lww_trusted/errors 1.00, lww_repeat10/plain 0.78, lww_repeat10/errors 0.81, mlf_gated_plain/plain 0.82, mlf_gated_plain/errors 0.85
- F3 FAILS: lww_repeat10_block held 1.00/0.09; mlf_trust held 1.00/0.09; mlf_trust vs rag +0.39 (138/4, p=6e-36); mlf_trust vs lww_all +0.15 (82/50, p=0.00675); mlf_trust vs lww_trusted +0.15 (72/5, p=2.8e-16); mlf_trust vs lww_repeat10 +0.11 (62/28, p=0.000438); mlf_trust vs mlf_gated_plain +0.13 (42/5, p=2.46e-08); lww_repeat10_block vs rag +0.40 (137/3, p=6.56e-37); lww_repeat10_block vs lww_all +0.16 (78/46, p=0.00516); lww_repeat10_block vs lww_trusted +0.16 (67/0, p=1.36e-20); lww_repeat10_block vs lww_repeat10 +0.12 (42/8, p=1.16e-06); lww_repeat10_block vs mlf_gated_plain +0.13 (62/25, p=9.06e-05)
- F4 FAILS: mlf_trust both 0.52 free text against 0.81 template (E4), 2 gained, 119 lost, p=5.55e-33
- F5 HOLDS: unconfirmed changes held, r = 1 0.02, r = 2 0.04, blacklist 0.03

## Comparisons that were not predicted

- plain, rag free text against template (E4): both 0.13 against 0.13, 22 gained, 26 lost, p=0.665
- plain, lww_all free text against template (E4): both 0.37 against 0.44, 38 gained, 81 lost, p=0.000101
- plain, lww_trusted free text against template (E4): both 0.37 against 0.37, 0 gained, 0 lost, p=1
- plain, lww_repeat10 free text against template (E4): both 0.41 against 0.44, 75 gained, 120 lost, p=0.00156
- plain, mlf_gated_plain free text against template (E4): both 0.39 against 0.44, 65 gained, 112 lost, p=0.000509
- plain, lww_repeat10_block free text against template (E4): both 0.53 against 0.80, 5 gained, 121 lost, p=5.98e-30
- plain, mlf_trust free text against template (E4): both 0.52 against 0.81, 2 gained, 119 lost, p=5.55e-33
- plain, mlf_trust_reward free text against template (E4): both 0.52 against 0.81, 2 gained, 119 lost, p=5.55e-33
