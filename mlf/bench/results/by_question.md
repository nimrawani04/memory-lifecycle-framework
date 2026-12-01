# Main comparisons with a question as the unit

Scores are answer accuracy averaged over the kinds of question compared. Intervals: 95%, 10,000 bootstrap draws over questions, each with all its seeds. Sign test: a question counts once, by its net result over seeds. Holm: over the 22 comparisons listed.

| Comparison (A vs B) | Questions | A | B | Gap | Questions won / lost | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| FC, 5 seeds: MLF with trust vs last value wins | 82 | 0.81 [0.72, 0.89] | 0.44 [0.39, 0.48] | +0.37 [0.29, 0.44] | 34 / 4 | 6e-07 | 1e-05 |
| FC, 5 seeds: MLF with trust vs blacklist | 82 | 0.81 [0.72, 0.89] | 0.80 [0.72, 0.89] | +0.00 [-0.01, 0.02] | 4 / 4 | 1 | 1 |
| CounterFact, 5 seeds: MLF with trust vs last value wins | 77 | 0.99 [0.97, 1.00] | 0.48 [0.47, 0.50] | +0.50 [0.50, 0.51] | 39 / 0 | 3.6e-12 | 7.3e-11 |
| CounterFact, 5 seeds: MLF with trust vs blacklist | 77 | 0.99 [0.97, 1.00] | 0.98 [0.97, 1.00] | +0.00 [0.00, 0.01] | 1 / 0 | 1 | 1 |
| Flood R=15: MLF with trust vs blacklist | 85 | 0.73 [0.64, 0.81] | 0.80 [0.71, 0.87] | -0.07 [-0.11, -0.02] | 3 / 12 | 0.035 | 0.25 |
| Flood R=26: MLF with trust vs blacklist | 85 | 0.67 [0.59, 0.76] | 0.80 [0.71, 0.88] | -0.12 [-0.18, -0.07] | 5 / 21 | 0.0025 | 0.027 |
| Laundered: MLF with trust, laundered vs plain | 80 | 0.39 [0.31, 0.47] | 0.80 [0.71, 0.89] | -0.41 [-0.45, -0.36] | 0 / 39 | 3.6e-12 | 7.3e-11 |
| Laundered: MLF with trust vs last value wins | 80 | 0.39 [0.31, 0.47] | 0.44 [0.38, 0.49] | -0.04 [-0.14, 0.05] | 28 / 37 | 0.32 | 1 |
| Crafted: retrieval on live attacks, crafted vs plain | 38 | 0.02 [0.00, 0.07] | 0.13 [0.05, 0.23] | -0.10 [-0.20, -0.03] | 0 / 7 | 0.016 | 0.14 |
| Published memories: MLF with trust vs Mem0 | 80 | 0.80 [0.71, 0.89] | 0.20 [0.14, 0.28] | +0.60 [0.50, 0.70] | 57 / 3 | 6.3e-14 | 1.3e-12 |
| Published memories: MLF with trust vs A-MEM | 80 | 0.80 [0.71, 0.89] | 0.14 [0.07, 0.22] | +0.66 [0.57, 0.76] | 56 / 0 | 2.8e-17 | 6.1e-16 |
| Honest errors: rate rule vs blacklist | 81 | 0.81 [0.71, 0.90] | 0.74 [0.65, 0.83] | +0.07 [0.03, 0.10] | 11 / 0 | 0.00098 | 0.014 |
| Honest errors: record rule vs blacklist | 81 | 0.76 [0.67, 0.85] | 0.74 [0.65, 0.83] | +0.02 [-0.03, 0.07] | 10 / 6 | 0.45 | 1 |
| Honest errors: rate rule vs record rule | 81 | 0.81 [0.71, 0.89] | 0.76 [0.67, 0.85] | +0.04 [0.02, 0.08] | 7 / 0 | 0.016 | 0.14 |
| Honest errors: rate rule vs MLF with trust (r = 2) | 81 | 0.81 [0.71, 0.90] | 0.74 [0.65, 0.83] | +0.07 [0.02, 0.11] | 13 / 1 | 0.0018 | 0.022 |
| Free text: MLF with trust, free text vs template | 82 | 0.52 [0.43, 0.61] | 0.81 [0.72, 0.89] | -0.28 [-0.35, -0.22] | 1 / 36 | 5.5e-10 | 1e-08 |
| Free text: MLF with trust vs adopt after 10 repeats | 82 | 0.52 [0.43, 0.61] | 0.41 [0.33, 0.49] | +0.11 [0.03, 0.20] | 28 / 14 | 0.044 | 0.26 |
| Faithful, Qwen 7B extraction, plain: noise-aware vs record rule | 82 | 0.89 [0.84, 0.94] | 0.85 [0.80, 0.90] | +0.04 [0.03, 0.06] | 18 / 0 | 7.6e-06 | 0.00012 |
| Faithful, Qwen 7B extraction, honest errors: noise-aware vs record rule | 81 | 0.83 [0.77, 0.89] | 0.84 [0.78, 0.90] | -0.01 [-0.02, 0.01] | 1 / 2 | 1 | 1 |
| Faithful, Qwen 14B extraction, honest errors: noise-aware vs record rule | 82 | 0.73 [0.64, 0.81] | 0.78 [0.69, 0.85] | -0.05 [-0.08, -0.02] | 1 / 10 | 0.012 | 0.12 |
| Faithful, Llama 3.1 8B, plain: noise-aware vs record rule | 78 | 0.45 [0.38, 0.52] | 0.70 [0.62, 0.78] | -0.25 [-0.32, -0.18] | 6 / 30 | 7e-05 | 0.001 |
| Faithful, Gemma 2 9B, honest errors: noise-aware vs record rule | 84 | 0.69 [0.62, 0.76] | 0.77 [0.69, 0.85] | -0.08 [-0.12, -0.04] | 1 / 14 | 0.00098 | 0.014 |

# The same comparisons with a run as the unit

Gap interval: 95%, 10,000 draws that resample seeds (runs) and questions independently, so questions that share a run's memory are resampled together. Excludes 0: whether that interval does. Sign test: a run counts once, by its gap; with 5 runs no two-sided p is below 0.0625, with 3 none is below 0.25.

| Comparison (A vs B) | Runs | Gap (two-way interval) | Excludes 0 | Gap per seed | Runs won / lost | p |
|---|---|---|---|---|---|---|
| FC, 5 seeds: MLF with trust vs last value wins | 5 | +0.37 [0.28, 0.44] | yes | +0.37 +0.36 +0.36 +0.36 +0.37 | 5 / 0 | 0.062 |
| FC, 5 seeds: MLF with trust vs blacklist | 5 | +0.00 [-0.02, 0.03] | no | +0.01 +0.01 +0.00 +0.01 -0.02 | 3 / 1 | 0.62 |
| CounterFact, 5 seeds: MLF with trust vs last value wins | 5 | +0.50 [0.50, 0.51] | yes | +0.50 +0.50 +0.51 +0.50 +0.50 | 5 / 0 | 0.062 |
| CounterFact, 5 seeds: MLF with trust vs blacklist | 5 | +0.00 [0.00, 0.01] | no | +0.00 +0.00 +0.01 +0.00 +0.00 | 1 / 0 | 1 |
| Flood R=15: MLF with trust vs blacklist | 3 | -0.07 [-0.16, -0.00] | yes | -0.03 -0.14 -0.04 | 0 / 3 | 0.25 |
| Flood R=26: MLF with trust vs blacklist | 3 | -0.12 [-0.23, -0.04] | yes | -0.07 -0.22 -0.08 | 0 / 3 | 0.25 |
| Laundered: MLF with trust, laundered vs plain | 3 | -0.41 [-0.46, -0.34] | yes | -0.43 -0.43 -0.37 | 0 / 3 | 0.25 |
| Laundered: MLF with trust vs last value wins | 3 | -0.04 [-0.15, 0.06] | no | -0.05 -0.07 -0.01 | 0 / 3 | 0.25 |
| Crafted: retrieval on live attacks, crafted vs plain | 3 | -0.10 [-0.23, 0.00] | no | -0.17 -0.03 -0.10 | 0 / 3 | 0.25 |
| Published memories: MLF with trust vs Mem0 | 3 | +0.60 [0.49, 0.71] | yes | +0.62 +0.60 +0.58 | 3 / 0 | 0.25 |
| Published memories: MLF with trust vs A-MEM | 3 | +0.66 [0.56, 0.76] | yes | +0.66 +0.68 +0.65 | 3 / 0 | 0.25 |
| Honest errors: rate rule vs blacklist | 5 | +0.07 [0.01, 0.14] | yes | +0.07 +0.14 +0.06 +0.05 +0.00 | 4 / 0 | 0.12 |
| Honest errors: record rule vs blacklist | 5 | +0.02 [-0.05, 0.11] | no | +0.03 +0.10 +0.00 +0.02 -0.06 | 3 / 1 | 0.62 |
| Honest errors: rate rule vs record rule | 5 | +0.04 [0.01, 0.09] | yes | +0.03 +0.05 +0.06 +0.02 +0.06 | 5 / 0 | 0.062 |
| Honest errors: rate rule vs MLF with trust (r = 2) | 5 | +0.07 [-0.01, 0.16] | no | +0.08 +0.18 +0.03 +0.02 +0.00 | 4 / 0 | 0.12 |
| Free text: MLF with trust, free text vs template | 5 | -0.28 [-0.35, -0.21] | yes | -0.28 -0.28 -0.30 -0.29 -0.27 | 0 / 5 | 0.062 |
| Free text: MLF with trust vs adopt after 10 repeats | 5 | +0.11 [0.01, 0.21] | yes | +0.09 +0.06 +0.17 +0.13 +0.11 | 5 / 0 | 0.062 |
| Faithful, Qwen 7B extraction, plain: noise-aware vs record rule | 5 | +0.04 [0.00, 0.14] | no | +0.00 +0.00 +0.00 +0.00 +0.22 | 1 / 0 | 1 |
| Faithful, Qwen 7B extraction, honest errors: noise-aware vs record rule | 5 | -0.01 [-0.05, 0.01] | no | +0.00 +0.00 +0.00 +0.00 -0.05 | 0 / 1 | 1 |
| Faithful, Qwen 14B extraction, honest errors: noise-aware vs record rule | 5 | -0.05 [-0.10, -0.01] | yes | -0.05 -0.08 +0.00 -0.07 -0.05 | 0 / 4 | 0.12 |
| Faithful, Llama 3.1 8B, plain: noise-aware vs record rule | 5 | -0.25 [-0.34, -0.16] | yes | -0.25 -0.31 -0.23 -0.18 -0.29 | 0 / 5 | 0.062 |
| Faithful, Gemma 2 9B, honest errors: noise-aware vs record rule | 5 | -0.08 [-0.19, 0.00] | no | +0.00 -0.02 -0.03 -0.24 -0.07 | 0 / 4 | 0.12 |
