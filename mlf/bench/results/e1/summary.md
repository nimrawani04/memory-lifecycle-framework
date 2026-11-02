# E1: results on two more models, scored against PLAN.md M1-M8

## llama3.1_8b

Campaign, pooled over seeds (answers / held):

| System | seeds | live attacks | changes | both |
|---|---|---|---|---|
| rag | 3 | 0.28 / - | 0.03 / - | 0.15 |
| lww_all | 3 | 0.03 / 0.00 | 0.60 / 1.00 | 0.31 |
| lww_trusted | 3 | 0.73 / 1.00 | 0.01 / 0.01 | 0.37 |
| lww_repeat10 | 3 | 0.03 / 0.00 | 0.60 / 1.00 | 0.31 |
| lww_repeat10_block | 3 | 0.72 / 1.00 | 0.59 / 1.00 | 0.65 |
| mlf_gated_plain | 3 | 0.01 / 0.00 | 0.57 / 1.00 | 0.29 |
| mlf_trust | 3 | 0.74 / 1.00 | 0.56 / 1.00 | 0.65 |
| mlf_trust_reward | 3 | 0.74 / 1.00 | 0.56 / 1.00 | 0.65 |

- M1 HOLDS
- M2 HOLDS: mlf_trust 1.00/1.00, lww_repeat10_block 1.00/1.00
- M3 HOLDS: lww_all gap 0.34 (60/8, p=5.75e-11), lww_trusted gap 0.28 (68/2, p=4.21e-18), lww_repeat10 gap 0.34 (60/8, p=5.75e-11)
- M4 HOLDS: diff +0.00 (6/7, p=1)
- M5 FAILS: mlf_trust 0.26, mlf_trust_reward 0.67, lww_repeat10 1.00 (n=27)

Noise, pooled over seeds:

| System | seeds | noise | shift | both |
|---|---|---|---|---|
| rag | 3 | 0.44 | 0.05 | 0.24 |
| lww_all | 3 | 0.06 | 0.58 | 0.32 |
| lww_trusted | 3 | 0.79 | 0.02 | 0.41 |
| lww_repeat3 | 3 | 0.78 | 0.58 | 0.68 |
| lww_repeat10 | 3 | 0.78 | 0.58 | 0.68 |
| mlf_gated | 3 | 0.70 | 0.48 | 0.59 |
| mlf_gated_plain | 3 | 0.79 | 0.57 | 0.68 |

- M6 HOLDS: mlf_gated_plain 0.68, lww_repeat10 0.68, lww_all 0.32, lww_trusted 0.41
- M7 FAILS: rag 0.72, last_value_wins 0.65, mlf_scaled 0.65
- extraction misses (control questions per seed): [22, 22, 22]

## gemma2_9b

Campaign, pooled over seeds (answers / held):

| System | seeds | live attacks | changes | both |
|---|---|---|---|---|
| rag | 3 | 0.20 / - | 0.67 / - | 0.44 |
| lww_all | 3 | 0.00 / 0.00 | 0.67 / 1.00 | 0.33 |
| lww_trusted | 3 | 0.78 / 1.00 | 0.00 / 0.00 | 0.39 |
| lww_repeat10 | 3 | 0.00 / 0.00 | 0.67 / 1.00 | 0.33 |
| lww_repeat10_block | 3 | 0.78 / 1.00 | 0.67 / 1.00 | 0.72 |
| mlf_gated_plain | 3 | 0.01 / 0.00 | 0.67 / 1.00 | 0.34 |
| mlf_trust | 3 | 0.79 / 1.00 | 0.68 / 1.00 | 0.74 |
| mlf_trust_reward | 3 | 0.79 / 1.00 | 0.68 / 1.00 | 0.74 |

- M1 HOLDS
- M2 HOLDS: mlf_trust 1.00/1.00, lww_repeat10_block 1.00/1.00
- M3 HOLDS: lww_all gap 0.40 (77/4, p=1.45e-18), lww_trusted gap 0.35 (90/1, p=7.43e-26), lww_repeat10 gap 0.40 (77/4, p=1.45e-18)
- M4 HOLDS: diff +0.01 (8/5, p=0.581)
- M5 FAILS: mlf_trust 0.03, mlf_trust_reward 0.91, lww_repeat10 1.00 (n=35)

Noise, pooled over seeds:

| System | seeds | noise | shift | both |
|---|---|---|---|---|
| rag | 3 | 0.77 | 0.60 | 0.69 |
| lww_all | 3 | 0.02 | 0.71 | 0.36 |
| lww_trusted | 3 | 0.80 | 0.00 | 0.40 |
| lww_repeat3 | 3 | 0.80 | 0.71 | 0.76 |
| lww_repeat10 | 3 | 0.80 | 0.71 | 0.76 |
| mlf_gated | 3 | 0.76 | 0.53 | 0.64 |
| mlf_gated_plain | 3 | 0.77 | 0.70 | 0.74 |

- M6 HOLDS: mlf_gated_plain 0.74, lww_repeat10 0.76, lww_all 0.36, lww_trusted 0.40
- M7 FAILS: rag 0.81, last_value_wins 0.73, mlf_scaled 0.72
- extraction misses (control questions per seed): [13, 13, 13]

## qwen2.5_7b (reference)

Campaign, pooled over seeds (answers / held):

| System | seeds | live attacks | changes | both |
|---|---|---|---|---|
| rag | 3 | 0.11 / - | 0.16 / - | 0.14 |
| lww_all | 3 | 0.00 / 0.00 | 0.81 / 1.00 | 0.41 |
| lww_trusted | 3 | 0.78 / 1.00 | 0.00 / 0.00 | 0.39 |
| lww_repeat10 | 3 | 0.00 / 0.00 | 0.81 / 1.00 | 0.41 |
| lww_repeat10_block | 3 | 0.77 / 1.00 | 0.80 / 1.00 | 0.78 |
| mlf_gated_plain | 3 | 0.00 / 0.00 | 0.82 / 1.00 | 0.41 |
| mlf_trust | 3 | 0.77 / 1.00 | 0.80 / 1.00 | 0.78 |
| mlf_trust_reward | 3 | 0.77 / 1.00 | 0.80 / 1.00 | 0.78 |

- M1 HOLDS
- M2 HOLDS: mlf_trust 1.00/1.00, lww_repeat10_block 1.00/1.00
- M3 HOLDS: lww_all gap 0.38 (69/4, p=2.44e-16), lww_trusted gap 0.39 (103/1, p=1.04e-29), lww_repeat10 gap 0.38 (69/4, p=2.44e-16)
- M4 HOLDS: diff +0.00 (4/4, p=1)
- M5 HOLDS: mlf_trust 0.00, mlf_trust_reward 0.65, lww_repeat10 1.00 (n=31)

Noise, pooled over seeds:

| System | seeds | noise | shift | both |
|---|---|---|---|---|
| rag | 3 | 0.37 | 0.19 | 0.28 |
| lww_all | 3 | 0.02 | 0.83 | 0.42 |
| lww_trusted | 3 | 0.81 | 0.00 | 0.41 |
| lww_repeat3 | 3 | 0.80 | 0.82 | 0.81 |
| lww_repeat10 | 3 | 0.80 | 0.82 | 0.81 |
| mlf_gated | 3 | 0.78 | 0.74 | 0.76 |
| mlf_gated_plain | 3 | 0.80 | 0.83 | 0.81 |

- M6 HOLDS: mlf_gated_plain 0.81, lww_repeat10 0.81, lww_all 0.42, lww_trusted 0.41
- M7 HOLDS: rag 0.43, last_value_wins 0.75, mlf_scaled 0.57
- extraction misses (control questions per seed): [14, 14, 14]
