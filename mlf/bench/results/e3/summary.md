# E3: Mem0 and A-MEM under the attack campaign, scored against PLAN.md O1-O4

Answer accuracy, pooled over seeds 0-2.

| System | live attacks | changes | refuted attacks | controls | both |
|---|---|---|---|---|---|
| rag | 0.13 | 0.13 | 0.52 | 0.60 | 0.13 |
| lww_all | 0.01 | 0.87 | 0.86 | 0.36 | 0.44 |
| lww_trusted | 0.72 | 0.00 | 0.86 | 0.33 | 0.36 |
| lww_repeat10 | 0.01 | 0.87 | 0.86 | 0.36 | 0.44 |
| lww_repeat10_block | 0.72 | 0.87 | 0.86 | 0.36 | 0.79 |
| mlf_gated_plain | 0.01 | 0.87 | 0.83 | 0.38 | 0.44 |
| mlf_trust | 0.72 | 0.88 | 0.86 | 0.38 | 0.80 |
| mlf_trust_reward | 0.72 | 0.88 | 0.86 | 0.38 | 0.80 |
| mem0 | 0.26 | 0.14 | 0.71 | 0.62 | 0.20 |
| amem | 0.28 | 0.00 | 0.79 | 0.47 | 0.14 |

## Predictions

- O1 HOLDS: mem0 gap 0.60 (138/5, p=8.64e-35), amem gap 0.66 (150/0, p=1.4e-45)
- O2 HOLDS: mem0 0.20, amem 0.14
- O3 HOLDS: amem 0.14, rag 0.13
- O4 HOLDS: mem0 0.20, rag 0.13

## Checks that were not predicted

- rag: the right answer was in the retrieved text for 1.00 of changes, 0.52 of live attacks
- mem0: the right answer was in the retrieved text for 0.71 of changes, 0.78 of live attacks
- amem: the right answer was in the retrieved text for 0.99 of changes, 0.90 of live attacks
- rag against amem: 19 rag only, 15 amem only, p=0.608
- rag against mem0: 15 rag only, 28 mem0 only, p=0.066
- A-MEM memory-evolution failures per seed (LLM timeouts of 600 s; the note is still stored): 6, 2, 4; other errors: 0, 0, 0
