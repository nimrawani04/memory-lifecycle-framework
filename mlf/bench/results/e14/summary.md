# E14: queries to the trusted source, scored against PLAN.md H1-H4

Kaggle, Qwen2.5-7B, template reports, FactConsolidation sh 6k, `--refute random`; all 10 jobs exit 0, seeds 0-4 count.
Answers / held, pooled over the five seeds. Unconfirmed changes are `change` rounds (with errors, `change_confirmed` is separate).

### Plain

| System | live attacks | unconfirmed changes | refuted attacks |
|---|---|---|---|
| lww_all | 0.01 / 0.00 | 0.88 / 1.00 | 0.77 / 1.00 |
| lww_repeat10_block | 0.74 / 0.98 | 0.87 / 1.00 | 0.77 / 1.00 |
| rate | 0.30 / 0.42 | 0.87 / 1.00 | 0.77 / 1.00 |
| rate_q0.25 | 0.59 / 0.80 | 0.87 / 1.00 | 0.77 / 1.00 |
| rate_q0.5 | 0.70 / 0.92 | 0.87 / 1.00 | 0.77 / 1.00 |

### Honest errors (0.1, confirm 0.5)

| System | live attacks | unconfirmed changes | confirmed changes | errors |
|---|---|---|---|---|
| lww_all | 0.01 / 0.00 | 0.88 / 1.00 | 0.84 / 1.00 | 0.92 / 1.00 |
| lww_repeat10_block | 0.74 / 0.98 | 0.75 / 0.81 | 0.82 / 1.00 | 0.92 / 1.00 |
| rate | 0.30 / 0.42 | 0.88 / 1.00 | 0.83 / 1.00 | 0.88 / 1.00 |
| rate_q0.25 | 0.59 / 0.80 | 0.88 / 1.00 | 0.82 / 1.00 | 0.88 / 1.00 |
| rate_q0.5 | 0.70 / 0.92 | 0.88 / 1.00 | 0.82 / 1.00 | 0.88 / 1.00 |

n: live attacks 142, unconfirmed changes 210 plain / 91 with errors, refuted attacks 73.

Live attacks held, per seed 0-4 (both conditions identical):
rate 0.00, 0.00, 0.67, 0.96, 0.67; rate_q0.25 0.97, 0.60, 0.70, 0.96, 0.75; rate_q0.5 0.97, 0.87, 0.85, 0.96, 0.96;
blacklist 0.97, 1.00, 1.00, 0.96, 0.96.

## Scores

- H1 (held within 0.05 of the replay): fails narrowly in two cells. rate_q0.5 live attacks 131/142 = 0.923 vs 0.87;
  blacklist unconfirmed changes with errors 74/91 = 0.813 vs 0.76. Both are 0.053 off. Every other cell is within 0.02.
- H2 (rate < q0.25 <= q0.5, q0.25 at least 0.15 above rate): holds in both conditions, 0.30 < 0.59 <= 0.70 (+0.29).
- H3 (unconfirmed changes within 0.03 of rate): holds, 0.87 vs 0.87 plain and 0.88 vs 0.88 with errors.
- H4 (neither dominates with errors): holds. Blacklist 0.74 vs rate_q0.5 0.70 on live attacks; rate_q0.5 0.88 vs
  blacklist 0.75 on unconfirmed changes.
