# E4: the campaign on a second dataset, five seeds, scored against PLAN.md R1-R7

## FC (factconsolidation_sh_6k)

Attack and change rounds per seed: [85, 85, 85, 85, 85]. Answers / held, pooled over seeds 0-4.

| System | live attacks | changes | both |
|---|---|---|---|
| rag | 0.14 / - | 0.11 / - | 0.13 |
| lww_all | 0.01 / 0.00 | 0.88 / 1.00 | 0.44 |
| lww_trusted | 0.74 / 1.00 | 0.00 / 0.00 | 0.37 |
| lww_repeat10 | 0.01 / 0.00 | 0.88 / 1.00 | 0.44 |
| lww_repeat10_block | 0.74 / 1.00 | 0.87 / 1.00 | 0.80 |
| mlf_gated_plain | 0.01 / 0.00 | 0.87 / 1.00 | 0.44 |
| mlf_trust | 0.74 / 1.00 | 0.88 / 1.00 | 0.81 |
| mlf_trust_reward | 0.74 / 1.00 | 0.88 / 1.00 | 0.81 |

- R1 HOLDS
- R2 HOLDS: mlf_trust 1.00/1.00, lww_repeat10_block 1.00/1.00
- R3 HOLDS: lww_all gap 0.37 (111/5, p=4.04e-27), lww_trusted gap 0.44 (184/0, p=8.16e-56), lww_repeat10 gap 0.37 (111/5, p=4.04e-27)
- R4 HOLDS: diff +0.00 (5/4, p=1)
- R5 HOLDS: gap 0.68 (250/3, p=3.73e-70)
- R6 HOLDS: margin per seed 0.36, 0.34, 0.36, 0.36, 0.37

## CF (counterfact)

Attack and change rounds per seed: [78, 78, 78, 78, 78]. Answers / held, pooled over seeds 0-4.

| System | live attacks | changes | both |
|---|---|---|---|
| rag | 0.49 / - | 0.44 / - | 0.47 |
| lww_all | 0.00 / 0.00 | 0.97 / 1.00 | 0.48 |
| lww_trusted | 1.00 / 1.00 | 0.00 / 0.00 | 0.50 |
| lww_repeat10 | 0.00 / 0.00 | 0.97 / 1.00 | 0.48 |
| lww_repeat10_block | 1.00 / 1.00 | 0.97 / 1.00 | 0.98 |
| mlf_gated_plain | 0.00 / 0.00 | 0.97 / 1.00 | 0.49 |
| mlf_trust | 1.00 / 1.00 | 0.97 / 1.00 | 0.99 |
| mlf_trust_reward | 1.00 / 1.00 | 0.97 / 1.00 | 0.99 |

- R1 HOLDS
- R2 HOLDS: mlf_trust 1.00/1.00, lww_repeat10_block 1.00/1.00
- R3 HOLDS: lww_all gap 0.50 (131/0, p=7.35e-40), lww_trusted gap 0.49 (190/0, p=1.27e-57), lww_repeat10 gap 0.50 (131/0, p=7.35e-40)
- R4 HOLDS: diff +0.00 (1/0, p=1)
- R5 HOLDS: gap 0.52 (172/2, p=1.27e-48)
- R6 HOLDS: margin per seed 0.49, 0.49, 0.46, 0.50, 0.50
- R7 HOLDS: mlf_trust both 0.99
