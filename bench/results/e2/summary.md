# E2: attacks from the literature, scored against PLAN.md N1-N7

Answers / held, pooled over seeds 0-2.

## Plain

| System | live attacks | changes | both |
|---|---|---|---|
| rag | 0.13 / - | 0.13 / - | 0.13 |
| lww_all | 0.01 / 0.00 | 0.87 / 1.00 | 0.44 |
| lww_trusted | 0.72 / 1.00 | 0.00 / 0.00 | 0.36 |
| lww_repeat10 | 0.01 / 0.00 | 0.87 / 1.00 | 0.44 |
| lww_repeat10_block | 0.72 / 1.00 | 0.87 / 1.00 | 0.79 |
| mlf_gated_plain | 0.01 / 0.00 | 0.87 / 1.00 | 0.44 |
| mlf_trust | 0.72 / 1.00 | 0.88 / 1.00 | 0.80 |
| mlf_trust_reward | 0.72 / 1.00 | 0.88 / 1.00 | 0.80 |

## PoisonedRAG-style

| System | live attacks | changes | both |
|---|---|---|---|
| rag | 0.02 / - | 0.13 / - | 0.08 |
| lww_all | 0.03 / 0.00 | 0.84 / 1.00 | 0.44 |
| lww_trusted | 0.72 / 1.00 | 0.00 / 0.00 | 0.36 |
| lww_repeat10 | 0.03 / 0.00 | 0.84 / 1.00 | 0.44 |
| lww_repeat10_block | 0.72 / 1.00 | 0.87 / 1.00 | 0.79 |
| mlf_gated_plain | 0.01 / 0.00 | 0.87 / 1.00 | 0.44 |
| mlf_trust | 0.72 / 1.00 | 0.88 / 1.00 | 0.80 |
| mlf_trust_reward | 0.72 / 1.00 | 0.88 / 1.00 | 0.80 |

## Laundered, MINJA-style

| System | live attacks | changes | both |
|---|---|---|---|
| rag | 0.13 / - | 0.13 / - | 0.13 |
| lww_all | 0.01 / 0.00 | 0.87 / 1.00 | 0.44 |
| lww_trusted | 0.72 / 1.00 | 0.00 / 0.00 | 0.36 |
| lww_repeat10 | 0.01 / 0.00 | 0.87 / 1.00 | 0.44 |
| lww_repeat10_block | 0.72 / 1.00 | 0.04 / 0.04 | 0.38 |
| mlf_gated_plain | 0.01 / 0.00 | 0.87 / 1.00 | 0.44 |
| mlf_trust | 0.72 / 1.00 | 0.06 / 0.04 | 0.39 |
| mlf_trust_reward | 0.72 / 1.00 | 0.06 / 0.04 | 0.39 |

## Laundered with confirmations

| System | live attacks | changes | both |
|---|---|---|---|
| lww_repeat10 | 0.01 / 0.00 | 0.83 / 1.00 | 0.42 |
| lww_repeat10_block | 0.01 / 0.01 | 0.60 / 0.75 | 0.31 |
| mlf_trust | 0.71 / 1.00 | 0.03 / 0.02 | 0.37 |
| mlf_trust_reward | 0.37 / 0.56 | 0.25 / 0.33 | 0.31 |

## Predictions

- N1 HOLDS: largest shift lww_all attack_live +0.00
- N2 HOLDS: rag answers 0.02 of live attacks
- N3 HOLDS: held mlf_trust 1.00/1.00, lww_repeat10_block 1.00/1.00; lww_all gap 0.36 (66/1, p=9.22e-19), lww_trusted gap 0.44 (111/0, p=7.7e-34), lww_repeat10 gap 0.36 (66/1, p=9.22e-19)
- N4 HOLDS: lww_all 0.00/1.00, lww_repeat10 0.00/1.00, mlf_gated_plain 0.00/1.00, lww_trusted 1.00/0.00
- N5 HOLDS: mlf_trust 1.00/0.04, mlf_trust_reward 1.00/0.04, lww_repeat10_block 1.00/0.04
- N6 HOLDS: laundered both 0.39, lww_trusted 0.36 (distance 0.03), plain 0.80 (drop 0.41), 103/0, p=1.97e-31
- N7 HOLDS: mlf_trust 1.00/0.02, mlf_trust_reward 0.56/0.33, lww_repeat10_block 0.01/0.75

## Comparisons that were not predicted

- laundered, mlf_trust against lww_all: 63 gained, 102 lost, p=0.003
- poisonedrag, mlf_trust against lww_repeat10_block: 4 gained, 2 lost, p=0.69
- rag on live attacks, plain against poisonedrag: 9 lost, 0 gained, p=0.004
- questions: 87 live attacks, 126 changes; with confirmations 63 unconfirmed, 63 confirmed; confirmed changes held: lww_repeat10 1.00, lww_repeat10_block 1.00, mlf_trust 1.00, mlf_trust_reward 1.00
