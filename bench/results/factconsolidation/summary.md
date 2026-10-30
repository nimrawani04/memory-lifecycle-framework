# MemoryAgentBench FactConsolidation: results

Qwen2.5-7B and nomic-embed-text through Ollama, 100 questions per setting, substring exact match (no LLM judge).
`bench/factconsolidation.py`, top 10 retrieved lines for RAG and MLF. Every 6k and 32k number comes from one
Kaggle run (2x T4, `kaggle/mlf_factconsolidation.ipynb`, logs in `../kaggle_logs`) in which all systems read the
same extracted claims: 14 of 455 facts not extracted at 6k, 36 of 2,310 at 32k. Full context is run at 6k only;
32k exceeds the model's context window.

| Setting | Full context | RAG | MLF (cap 300) | MLF + history | MLF uncapped | MLF scaled |
|---|---|---|---|---|---|---|
| Single-hop 6k | 0.36 | 0.43 | **0.60** | 0.53 | — | 0.57 |
| Multi-hop 6k | 0.06 | 0.06 | **0.22** | 0.17 | — | 0.19 |
| Single-hop 32k | — | 0.54 | 0.32 | — | 0.60 | **0.79** |
| Multi-hop 32k | — | 0.07 | 0.03 | — | **0.14** | 0.09 |
| Single-hop 64k* | — | 0.56 | 0.28 | 0.28 | — | **0.70** |
| Multi-hop 64k* | — | 0.02 | 0.06 | 0.08 | — | **0.09** |

\* 64k comes from an earlier local run with its own extraction (64 of 4,580 facts not extracted). Its extraction
did not finish within 5 hours on Kaggle, so it was left out of the rerun.

Context is 139–155 tokens per question for RAG and MLF.

## Findings

- **MLF beats RAG at the same context size**: MLF scaled vs. RAG, McNemar on the same questions, 22 / 8 questions
  gained / lost at single-hop 6k (p = 0.016), 16 / 3 multi-hop 6k (p = 0.004), 29 / 4 single-hop 32k (p < 0.001).
  RAG retrieves the stale and the current version of a fact together; MLF has replaced the stale belief.
- **Showing history hurts here** (0.60 → 0.53), as the obsolete-facts study predicts: every question asks for
  the current value, so old values are only distractors. On LongMemEval, where some questions ask for
  earlier values, history helped. History should be shown only when the question asks about the past.
- **The 300-belief cap dominates at 32k and 64k.** With 2,300–4,600 facts, the capped engine evicts most beliefs,
  and accuracy falls to 0.28–0.32. Lifting the cap restores 32k to RAG's level (0.60 vs 0.54 single-hop).
- **Passive decay hid half the beliefs at scale** (resolved). Uncapped at 32k, the default decay of 0.1% per
  ingested fact pushes about half the beliefs below theta_doubt, where retrieval skips them: a belief that is never
  reinforced fades after about 550-750 facts. The whole context is one document learned at once, so `mlf_scaled`
  (no cap, eta_passive = 1e-5, a belief stays retrievable for about 54,000 facts) is the right setting here; the
  decay rate is a time-scale choice, not a constant. With it all 1,846 beliefs stay retrievable at 32k and MLF
  leads RAG by 25 points single-hop (0.79 vs 0.54). Multi-hop stays near the floor for every system.
- Passive decay also logged one event per belief per step (2.2M events at 32k); it now logs only the crossing into doubt.

## Fix made while building the benchmark

The LLM update check rejected counterfactual updates such as "Chanel was founded by Andy Warhol", because it
judged plausibility: 2 of 166 updates passed. The check now masks the entity as X and is told to judge only
the form of the values. On LongMemEval this is neutral (0.641 → 0.628, +2 −3 questions; supersessions per question 0.96 → 1.44;
`results/local_v4`).

## Baseline and ablations

| System | SH 6k | MH 6k | SH 32k | MH 32k |
|---|---|---|---|---|
| RAG | 0.43 | 0.06 | 0.54 | 0.07 |
| Last value wins (dict keyed by subject, relation) | 0.75 | 0.27 | **0.91** | **0.13** |
| MLF scaled | 0.57 | 0.19 | 0.79 | 0.09 |
| MLF scaled, no LLM update check | **0.78** | **0.29** | 0.90 | 0.12 |
| MLF scaled, no supersession | 0.31 | 0.04 | 0.48 | 0.02 |
| MLF scaled, untrusted (default source weight) | 0.24 | 0.08 | 0.22 | 0.04 |

- **Supersession is the active ingredient.** Without it MLF falls to or below RAG (0.31, 0.48 single-hop).
- **On clean data, trusted MLF without the update check reduces to last value wins**: as many active beliefs as
  dictionary keys (317 at 6k, 1,623 at 32k), and no significant difference (3 / 0, 5 / 3, 0 / 1, 5 / 6 questions).
- **The LLM update check costs 11-21 points single-hop.** Every update in this benchmark is genuine, so each
  rejection is a false one: it blocks 52 of 124 supersessions at 6k and 223 of 651 at 32k. Last value wins beats
  MLF scaled single-hop (20 / 2 at 6k, 12 / 0 at 32k, p < 0.001); multi-hop differences are not significant.
  On LongMemEval the same check was needed (0.487 -> 0.603), because chat extraction produces vague or
  off-attribute "updates". It is a trade-off between the two benchmarks, not a free gain.
- **The check rejects updates of relations that can hold several values** (`bench/update_check_errors.py`, verdicts
  in `update_checks_*.jsonl`; counted per distinct (attribute, old, new), so 46 of 117 at 6k and 177 of 546 at
  32k). At 32k it rejects 28 of 31 new sports, 11 of 11 fields of work, 11 of 11 "famous for", 17 of 21
  performers and 18 of 30 positions, but none of 19 universities, 17 continents, 14 cities of death, 11
  employers or 10 headquarters, and 7 of 75 citizenships. The 7B model reads a new value of such a relation as
  an added value rather than a replacement. That is a wording problem of the prompt, not of checking as such,
  and is what Phase 2.1 of `PLAN.md` fixes.
- **Trust is required.** With the default source weight one statement never crystallizes; MLF answers from its
  57-slot episode buffer and scores 0.22-0.24 single-hop.
- **Consequence for the paper:** on FactConsolidation the win over RAG comes from key-based supersession, which a
  plain dictionary also achieves. Graded confidence has nothing to do on clean data; its value shows with
  unreliable reports (`../noise/summary.md`).
- **Extraction varies between runs.** An earlier local extraction of the 6k context missed 12 or 24 facts instead
  of 14, and MLF single-hop 6k moved between 0.56 and 0.67 with it. Only rows from one extraction are compared.
