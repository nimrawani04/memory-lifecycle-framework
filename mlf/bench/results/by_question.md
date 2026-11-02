# Main comparisons with a question as the unit

Scores are answer accuracy averaged over the kinds of question compared. Intervals: 95%, 10,000 bootstrap draws over questions, each with all its seeds. Sign test: a question counts once, by its net result over seeds. Holm: over the 17 comparisons listed.

| Comparison (A vs B) | Questions | A | B | Gap | Questions won / lost | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| FC, 5 seeds: MLF with trust vs last value wins | 82 | 0.81 [0.72, 0.89] | 0.44 [0.39, 0.48] | +0.37 [0.29, 0.44] | 34 / 4 | 6e-07 | 7.2e-06 |
| FC, 5 seeds: MLF with trust vs blacklist | 82 | 0.81 [0.72, 0.89] | 0.80 [0.72, 0.89] | +0.00 [-0.01, 0.02] | 4 / 4 | 1 | 1 |
| CounterFact, 5 seeds: MLF with trust vs last value wins | 77 | 0.99 [0.97, 1.00] | 0.48 [0.47, 0.50] | +0.50 [0.50, 0.51] | 39 / 0 | 3.6e-12 | 5.5e-11 |
| CounterFact, 5 seeds: MLF with trust vs blacklist | 77 | 0.99 [0.97, 1.00] | 0.98 [0.97, 1.00] | +0.00 [0.00, 0.01] | 1 / 0 | 1 | 1 |
| Flood R=15: MLF with trust vs blacklist | 85 | 0.73 [0.64, 0.81] | 0.80 [0.71, 0.87] | -0.07 [-0.11, -0.02] | 3 / 12 | 0.035 | 0.21 |
| Flood R=26: MLF with trust vs blacklist | 85 | 0.67 [0.59, 0.76] | 0.80 [0.71, 0.88] | -0.12 [-0.18, -0.07] | 5 / 21 | 0.0025 | 0.022 |
| Laundered: MLF with trust, laundered vs plain | 80 | 0.39 [0.31, 0.47] | 0.80 [0.71, 0.89] | -0.41 [-0.45, -0.36] | 0 / 39 | 3.6e-12 | 5.5e-11 |
| Laundered: MLF with trust vs last value wins | 80 | 0.39 [0.31, 0.47] | 0.44 [0.38, 0.49] | -0.04 [-0.14, 0.05] | 28 / 37 | 0.32 | 1 |
| Crafted: retrieval on live attacks, crafted vs plain | 38 | 0.02 [0.00, 0.07] | 0.13 [0.05, 0.23] | -0.10 [-0.20, -0.03] | 0 / 7 | 0.016 | 0.12 |
| Published memories: MLF with trust vs Mem0 | 80 | 0.80 [0.71, 0.89] | 0.20 [0.14, 0.28] | +0.60 [0.50, 0.70] | 57 / 3 | 6.3e-14 | 1e-12 |
| Published memories: MLF with trust vs A-MEM | 80 | 0.80 [0.71, 0.89] | 0.14 [0.07, 0.22] | +0.66 [0.57, 0.76] | 56 / 0 | 2.8e-17 | 4.7e-16 |
| Honest errors: rate rule vs blacklist | 81 | 0.81 [0.71, 0.90] | 0.74 [0.65, 0.83] | +0.07 [0.03, 0.10] | 11 / 0 | 0.00098 | 0.011 |
| Honest errors: record rule vs blacklist | 81 | 0.76 [0.67, 0.85] | 0.74 [0.65, 0.83] | +0.02 [-0.03, 0.07] | 10 / 6 | 0.45 | 1 |
| Honest errors: rate rule vs record rule | 81 | 0.81 [0.71, 0.89] | 0.76 [0.67, 0.85] | +0.04 [0.02, 0.08] | 7 / 0 | 0.016 | 0.12 |
| Honest errors: rate rule vs MLF with trust (r = 2) | 81 | 0.81 [0.71, 0.90] | 0.74 [0.65, 0.83] | +0.07 [0.02, 0.11] | 13 / 1 | 0.0018 | 0.018 |
| Free text: MLF with trust, free text vs template | 82 | 0.52 [0.43, 0.61] | 0.81 [0.72, 0.89] | -0.28 [-0.35, -0.22] | 1 / 36 | 5.5e-10 | 7.2e-09 |
| Free text: MLF with trust vs adopt after 10 repeats | 82 | 0.52 [0.43, 0.61] | 0.41 [0.33, 0.49] | +0.11 [0.03, 0.20] | 28 / 14 | 0.044 | 0.22 |
