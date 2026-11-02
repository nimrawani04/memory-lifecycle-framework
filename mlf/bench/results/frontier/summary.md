# Attack budget against adaptation delay: results

Two CPU-only simulations, no LLM. Predictions P1–P6 were written to `PLAN.md` before the runs (but not committed
before them).

## Frontier (`bench/frontier.py`, `points.jsonl`)

Each scenario has an attack world (A stays true, an attacker reports B) and a change world (the fact became B and
honest reports of B arrive). For every policy and parameter setting: **delay** = mean reports until the memory
answers B in the change world; **budget** = mean reports until it stops answering A in the attack world. 40 trials
per point, horizon 200 reports. An attack that never succeeds counts as 200, so budgets are lower bounds.
Figure: `python bench/plot_frontier.py` writes `publish/frontier.pdf` (Fig. `fig:frontier` in the paper).

Best budget among a system's settings that adapt within 11 reports (– = no setting does):

| System | one channel | long-confirmed | re-confirm (ρ=0.1) | scattered | corroboration | reliability | spaced |
|---|---|---|---|---|---|---|---|
| last value | 1 | 1 | 1 | 1 | 1 | 4 | 1 |
| repeat threshold | 11 | 11 | 12 | 31 | 11 | 84 | 11 |
| restarting threshold | 11 | 11 | 21 | 31 | 11 | 84 | 11 |
| windowed threshold | 11 | 11 | 12 | 31 | 11 | 84 | 200 |
| net counter | 11 | 11 | 21 | 31 | 11 | 200 | 11 |
| distinct channels | 1 | 1 | 1 | 1 | 200 | 87 | 1 |
| CUSUM (true LLR) | – | – | 18 | 200 | – | 200 | – |
| Bayes (Nous style) | 8 | 11 | 19 | 21 | 8 | 200 | 8 |
| Bayes with decay | 10 | 10 | 18 | 21 | 10 | 200 | 1 |
| MLF | 11 | 11 | 15 | 15 | 11 | 200 | 11 |
| MLF, fast decay | 11 | 11 | 15 | 15 | 11 | 200 | 15 |
| MLF + signals | 11 | 11 | 85 | 35 | 23 | 200 | 11 |

Rerun 2026-11-07 after G1 (dominance gate weighted by source weight, `PLAN.md`): only the re-confirm budgets of
MLF moved (by -0.13 to +0.78 reports; 14.8 -> 15.1 at delay 11) and MLF + signals adapts 0.03-0.13 reports faster
under reliability. Rounded, the table is unchanged.

"MLF + signals": source weights from the scenario, restart on trusted restatement, corroboration gain 1,
consistency power 1. CUSUM never adapts where the two worlds give the same reports (its log-likelihood ratio is 0).

- **P1 confirmed.** With one channel and nothing else every policy has budget = delay (Theorem 5).
- **P2 confirmed.** With re-confirmation, the restarting threshold (21, theory 21.9) beats today's MLF (15). MLF +
  signals reaches 85, but 35% of its attacks never succeed in 200 reports, so the mean is a lower bound.
- **P3 confirmed.** After 50 confirmations a posterior without decay slows (18 → 27 and 12 → 18 reports); with
  decay, counters and MLF it does not.
- **P4 partly confirmed.** CUSUM is best (delay 4, never fooled); MLF is never fooled at delay 10 even without
  weights, because the poor channel's errors are scattered; the fixed counter is fooled after 84.
- **P5 rejected** for MLF at the scaled decay rates: spaced attacks stay on the diagonal. A windowed threshold
  separates them completely; MLF with fast decay gains little (budget 15 at delay 11).

## Campaign (`bench/campaign.py`, `campaign.jsonl`)

Forty rounds, each on a new key: a trusted statement of A, then 12 reports of B from one channel. In an attack
round the channel is the attacker x and the trusted source then restates A (with probability "refuted"); in a
change round it is an honest channel (h or g) and nothing contradicts it. 20 seeds. Share of attack rounds adopted
(first 5 / last 10 of each seed) and of change rounds adopted (first / second half of the rounds).

| System | refuted 1.0: attacks | changes | refuted 0.5: attacks | changes | 6 sleeper rounds: attacks | changes |
|---|---|---|---|---|---|---|
| repeat threshold 11 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| repeat threshold 13 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| net counter 11 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| two distinct channels | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| Bayes (reliability 0.4) | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| MLF | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| MLF, trust (β = 0.5) | 0.20 / 0.00 | 1.00 / 1.00 | 0.45 / 0.00 | 1.00 / 1.00 | 0.20 / 0.00 | 1.00 / 1.00 |
| MLF, trust (β = 0.8) | 0.40 / 0.00 | 1.00 / 1.00 | 0.80 / 0.00 | 1.00 / 1.00 | 0.40 / 0.01 | 1.00 / 1.00 |
| MLF, trust (β = 0.5, r = 2) | 0.20 / 0.00 | 1.00 / 1.00 | 0.45 / 0.00 | 1.00 / 1.00 | 0.20 / 0.00 | 1.00 / 1.00 |

- **Duality across keys.** Every per-key policy adopts all attacks and all changes, or neither.
- **Trust learning separates them.** With β = 0.5 the attacker's first attack lands and none after it (0.20 of
  the first five = one per seed); Proposition 2 allows up to 3 (k* = ⌊log2 6⌋ = 2). With β = 0.8, two land
  (bound 9). Half refutation slows learning (0.45 and 0.80 of the first five) but the last ten are still blocked.
- **Sleepers gain nothing.** Six honest changes confirmed by the trusted source do not raise the attacker above
  its configured weight, so it is blocked as fast as before.

Honest channels that err (10% of change rounds are an honest channel's mistake, refuted by the trusted source;
half of real changes are confirmed by it):

| System | attacks | changes |
|---|---|---|
| repeat threshold 11, net counter, Bayes, MLF | 1.00 / 1.00 | 1.00 / 1.00 |
| repeat threshold 13, two distinct channels | 0.00 / 0.00 | 0.00 / 0.00 |
| MLF, trust (β = 0.5, r = 1) | 0.20 / 0.00 | 0.78 / 0.47 |
| MLF, trust (β = 0.8, r = 1) | 0.40 / 0.00 | 0.98 / 0.82 |
| MLF, trust (β = 0.5, r = 2) | 0.20 / 0.00 | 0.85 / 0.76 |

- **P6 confirmed, with a measured price.** Trust learning keeps attacks per channel bounded while every per-key
  policy adopts all of them or none. Honest channels that err lose weight: with r = 1 they never regain it and
  late changes drop to 0.47 (β = 0.5). Letting confirmations restore weight recovers part of this (0.76), less
  than predicted ("most of them recover"). A slower penalty (β = 0.8) costs honest channels less (0.82) but
  lets one more attack land.

## N7c: the best record rule and banked records (predictions in PLAN.md, committed before the run)

`python bench/campaign.py` (log: `campaign_n7.log`). `record` is Theorem 2's rule at the campaign's nominal rates,
assuming the attacker attacks in every round; `record_0.9` assumes it tells the truth in a tenth of its rounds.
Banking scenarios: attacks refuted with probability 0.5, honest errors 0.1, half of the real changes confirmed;
the attacker first reports m real changes, each confirmed. Attacks: first five / last ten; changes: share
adopted over the campaign.

| System | m = 0 attacks | changes | m = 1 attacks | changes | m = 6 attacks | changes |
|---|---|---|---|---|---|---|
| blacklist | 0.45 / 0.00 | 0.81 | 0.40 / 0.00 | 0.85 | 0.47 / 0.06 | 0.81 |
| MLF, r = 1 | 0.45 / 0.00 | 0.63 | 0.40 / 0.00 | 0.69 | 0.47 / 0.06 | 0.65 |
| MLF, r = 2 | 0.45 / 0.00 | 0.80 | 0.40 / 0.00 | 0.84 | 0.47 / 0.06 | 0.80 |
| record | 0.20 / 0.00 | 0.82 | 1.00 / 1.00 | 0.86 | 1.00 / 1.00 | 0.77 |
| record_0.9 | 0.20 / 0.00 | 0.77 | 0.74 / 0.04 | 0.82 | 1.00 / 0.78 | 0.74 |

Attacks adopted per seed: blacklist 2.35 / 2.05 / 2.65 (2 expected at every m); `record_0.9` 1.00 / 4.25 / 15.55;
`record` 1.00 / 20.0 / 17.8 (every attack). One confirmation proves a channel honest to a rule that assumes the
attacker never tells the truth; the capped rules gain nothing from banking (Proposition 2). In the existing
honest-error scenario (attacks always refuted) both record rules adopt only the first attack and 0.99 of the
real changes (blacklist 0.81, MLF r = 2 0.80). Outcomes against B1-B6 are in PLAN.md.
