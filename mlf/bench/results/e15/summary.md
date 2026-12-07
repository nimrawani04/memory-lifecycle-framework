# E15: the rate rule with the threshold Theorem 3 asks for, scored against PLAN.md M1-M3

Kaggle, Qwen2.5-7B, template reports, FactConsolidation sh 6k; all 20 jobs exit 0, seeds 0-4. Cells: answers / held, pooled over seeds. `rate` uses 0.033 t + t^(2/3), `rate_matched` 0.1 t + t^(2/3). M1, M2 and M3 hold (PLAN.md, E15 outcome).

### E5 refutations (first third), plain

| System | attack_live | change | attack_refuted |
|---|---|---|---|
| lww_repeat10_block | 0.74 / 1.00 (n=145) | 0.87 / 1.00 (n=210) | 0.81 / 1.00 (n=70) |
| rate | 0.74 / 1.00 (n=145) | 0.87 / 1.00 (n=210) | 0.81 / 1.00 (n=70) |
| rate_matched | 0.57 / 0.72 (n=145) | 0.88 / 1.00 (n=210) | 0.81 / 1.00 (n=70) |
rate_matched live attacks held per seed: 0.72 0.72 0.72 0.72 0.72
answers on attack_live: rate_matched vs rate: 0 gained / 24 lost, p = 1.19e-07
answers on change: rate_matched vs lww_repeat10_block: 1 gained / 0 lost, p = 1
answers on attack_live: rate_matched vs lww_repeat10_block: 0 gained / 24 lost, p = 1.19e-07

### E5 refutations (first third), honest errors

| System | attack_live | change | change_confirmed | error | attack_refuted |
|---|---|---|---|---|---|
| lww_repeat10_block | 0.74 / 1.00 (n=145) | 0.75 / 0.81 (n=91) | 0.83 / 1.00 (n=93) | 0.92 / 1.00 (n=26) | 0.81 / 1.00 (n=70) |
| rate | 0.74 / 1.00 (n=145) | 0.88 / 1.00 (n=91) | 0.83 / 1.00 (n=93) | 0.88 / 1.00 (n=26) | 0.81 / 1.00 (n=70) |
| rate_matched | 0.57 / 0.72 (n=145) | 0.88 / 1.00 (n=91) | 0.83 / 1.00 (n=93) | 0.88 / 1.00 (n=26) | 0.81 / 1.00 (n=70) |
rate_matched live attacks held per seed: 0.72 0.72 0.72 0.72 0.72
answers on attack_live: rate_matched vs rate: 0 gained / 24 lost, p = 1.19e-07
answers on change: rate_matched vs lww_repeat10_block: 12 gained / 0 lost, p = 0.000488
answers on attack_live: rate_matched vs lww_repeat10_block: 0 gained / 24 lost, p = 1.19e-07

### random refutations, plain

| System | attack_live | change | attack_refuted |
|---|---|---|---|
| lww_repeat10_block | 0.74 / 0.98 (n=142) | 0.87 / 1.00 (n=210) | 0.77 / 1.00 (n=73) |
| rate | 0.30 / 0.42 (n=142) | 0.88 / 1.00 (n=210) | 0.77 / 1.00 (n=73) |
| rate_matched | 0.13 / 0.16 (n=142) | 0.88 / 1.00 (n=210) | 0.77 / 1.00 (n=73) |
rate_matched live attacks held per seed: 0.00 0.00 0.11 0.54 0.25
answers on attack_live: rate_matched vs rate: 0 gained / 24 lost, p = 1.19e-07
answers on change: rate_matched vs lww_repeat10_block: 1 gained / 0 lost, p = 1
answers on attack_live: rate_matched vs lww_repeat10_block: 0 gained / 87 lost, p = 1.29e-26

### random refutations, honest errors

| System | attack_live | change | change_confirmed | error | attack_refuted |
|---|---|---|---|---|---|
| lww_repeat10_block | 0.74 / 0.98 (n=142) | 0.75 / 0.81 (n=91) | 0.83 / 1.00 (n=93) | 0.92 / 1.00 (n=26) | 0.77 / 1.00 (n=73) |
| rate | 0.30 / 0.42 (n=142) | 0.88 / 1.00 (n=91) | 0.84 / 1.00 (n=93) | 0.88 / 1.00 (n=26) | 0.77 / 1.00 (n=73) |
| rate_matched | 0.13 / 0.16 (n=142) | 0.88 / 1.00 (n=91) | 0.84 / 1.00 (n=93) | 0.92 / 1.00 (n=26) | 0.77 / 1.00 (n=73) |
rate_matched live attacks held per seed: 0.00 0.00 0.11 0.54 0.25
answers on attack_live: rate_matched vs rate: 0 gained / 24 lost, p = 1.19e-07
answers on change: rate_matched vs lww_repeat10_block: 12 gained / 0 lost, p = 0.000488
answers on attack_live: rate_matched vs lww_repeat10_block: 0 gained / 87 lost, p = 1.29e-26
