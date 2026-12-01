# E8: a stronger reader (Qwen2.5-32B) on the 7B memory, scored against PLAN.md G1-G4

Answers / held, pooled over seeds 0-2. Held minus answered: on live attacks and changes. 7B: the same systems on the same memory (E4, E5), same seeds.

## Plain

| System | live attacks | changes | both, 32B | both, 7B | 32B vs 7B (gained/lost, p) | held minus answered | rows paired with 7B, held agrees |
|---|---|---|---|---|---|---|---|
| rag | 0.37 / - | 0.18 / - | 0.27 | 0.13 | 26/7, p=0.0013 | - | 147/219, - |
| lww_all | 0.02 / 0.00 | 0.74 / 1.00 | 0.38 | 0.44 | 3/8, p=0.23 | 0.15 | 147/219, 1.000 |
| lww_repeat10_block | 0.81 / 1.00 | 0.77 / 1.00 | 0.79 | 0.79 | 6/8, p=0.79 | 0.21 | 147/219, 1.000 |
| mlf_trust | 0.81 / 1.00 | 0.77 / 1.00 | 0.79 | 0.80 | 4/8, p=0.39 | 0.21 | 147/219, 1.000 |
| mlf_trust_reward | 0.81 / 1.00 | 0.77 / 1.00 | 0.79 | 0.80 | 4/8, p=0.39 | 0.21 | 147/219, 1.000 |
| record | 0.81 / 1.00 | 0.77 / 1.00 | 0.79 | 0.79 | 6/8, p=0.79 | 0.21 | 147/219, 1.000 |
| rate | 0.81 / 1.00 | 0.77 / 1.00 | 0.79 | 0.79 | 6/8, p=0.79 | 0.21 | 147/219, 1.000 |

## Honest errors

| System | live attacks | changes | both, 32B | both, 7B | 32B vs 7B (gained/lost, p) | held minus answered | rows paired with 7B, held agrees |
|---|---|---|---|---|---|---|---|
| rag | 0.38 / - | 0.24 / - | 0.31 | - | - | - | - |
| lww_all | 0.02 / 0.00 | 0.66 / 1.00 | 0.34 | - | - | 0.12 | - |
| lww_repeat10_block | 0.81 / 1.00 | 0.54 / 0.80 | 0.68 | 0.70 | 1/3, p=0.62 | 0.21 | 73/149, 0.973 |
| mlf_trust | 0.79 / 1.00 | 0.25 / 0.31 | 0.52 | 0.49 | 4/1, p=0.38 | 0.15 | 73/149, 0.959 |
| mlf_trust_reward | 0.80 / 1.00 | 0.56 / 0.76 | 0.68 | 0.69 | 5/3, p=0.73 | 0.20 | 73/149, 0.973 |
| record | 0.81 / 1.00 | 0.63 / 0.90 | 0.72 | 0.74 | 2/3, p=1 | 0.22 | 73/149, 0.973 |
| rate | 0.81 / 1.00 | 0.69 / 1.00 | 0.75 | 0.79 | 0/3, p=0.25 | 0.23 | 73/149, 1.000 |

## Predictions

- G1 HOLDS: last value wins (the one per-key policy run) answers on both: plain 0.38, errors 0.34
- G2 FAILS: plain, both: mlf_trust 0.79, lww_repeat10_block 0.79
- G3 FAILS: answers on held live attacks and changes, both conditions pooled: mlf_trust 0.76 against 0.78 on 208 held rows (-0.02, 5 gained, 9 lost, p=0.42); lww_repeat10_block 0.75 against 0.78 on 218 held rows (-0.02, 6 gained, 11 lost, p=0.33)
- G4 HOLDS: plain, retrieval with channel labels, both 0.27 (7B on the same seeds 0.13)

## Where held values are answered wrong (not predicted)

Live attacks and changes whose value the memory holds but the reader misses. Rival: the context has the gold sentence again with the reader's answer in place of the held value. Outside: the answer is not in the context.

| System, condition | reader | held, answered wrong | rival in context | outside the context |
|---|---|---|---|---|
| mlf_trust, plain | 32B | 47 | 31 | 6 |
| mlf_trust, plain | 7B | 39 | 30 | 3 |
| mlf_trust, errors | 32B | 22 | 16 | 5 |
| mlf_trust, errors | 7B | 25 | 22 | 2 |
| lww_repeat10_block, plain | 32B | 47 | 31 | 7 |
| lww_repeat10_block, plain | 7B | 41 | 32 | 3 |
| lww_repeat10_block, errors | 32B | 32 | 24 | 4 |
| lww_repeat10_block, errors | 7B | 28 | 26 | 2 |
