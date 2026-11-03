# Stale or Poisoned? An Adaptation–Robustness Duality for LLM Agent Memory

> **Authors:** Nimra Wani &amp; Milad Ajaz Bhat  
> **Affiliation:** Department of Information Technology, Central University of Kashmir  
> **Date:** November 2026

---

## Overview

Any LLM agent with external memory has to walk a tightrope: it needs to **pick up real changes** quickly so it doesn't go stale, while **ignoring false or malicious reports** so it doesn't get poisoned. In this project, we show that these two goals aren't just in tension—they are two sides of the exact same coin, and we pin down what any memory system can and cannot achieve.

**Core result (Theorem 1 — Stale–Poisoned Duality):** If a real-world change and an adversarial attack produce reports with the same distribution, any memory policy will accept a planted value at the exact same rate it learns a real change. Even with an extra side signal, the gap between the two is bounded by the total variation distance between the two report streams (essentially Le Cam's two-point bound applied to agent memory).

From there, we ask: *what actually breaks the tie?* We examine four candidate signals and show that **channel trust learned from refutations** is the only signal the memory builds on its own that an attacker cannot cheaply erase. We derive the **optimal record rules** against fixed, banking, and adaptive attackers, and identify the **exact second-order term** that every rule has to concede.

**MLF (Memory Lifecycle Framework)** is the concrete memory engine we built to put these predictions to the test: a graded-belief memory with episodic decay, recurrence-based crystallisation, evidence-weighted revision, and optional online trust learning—where the switch point, noise robustness, and adaptation time can all be computed in closed form.

---

## Key Contributions

| # | Contribution | Key Result |
|---|---|---|
| 1 | **Stale–poisoned duality** | For every memory and oblivious attacker: $\Pr^{\text{at}}(\tau_A \le n) \ge \Pr^{\text{ch}}(\tau_B \le n) - \delta_n$. When $\delta_n = 0$, budget = delay for every policy. |
| 2 | **Signal analysis** | Total variation bounds for four signals (re-confirmation, consistency, corroboration, channel record) and whether an attacker can erase each. |
| 3 | **Trust learning with lifetime bound** | A channel's weight, decayed by refutations and restored by confirmations, bounds the false beliefs it can form alone (Proposition 1). |
| 4 | **Best record rule (fixed attacker)** | A likelihood-ratio threshold on the channel's record is optimal (Theorem 2); its missing cap lets an attacker bank honest reports (Proposition 2). |
| 5 | **Best rule (adaptive attacker)** | A refutation-rate test concedes $\epsilon\ell + O(\sqrt{\ell \ln \ell})/\rho$ attacks and rejects < 1 honest flood per lifetime (Theorem 3). |
| 6 | **Exact second-order term** | Every rule keeping honest channels concedes $\sqrt{\ell \ln \ell / I}$ more attacks, where $I$ is Fisher information of one response; the rate test attains this within $\sqrt{2}$ (Theorem 4, Proposition 4). |
| 7 | **MLF — a computable memory** | Bounded memory, noise robustness, adaptation time, and switch point all proved in closed form. |
| 8 | **Pre-registered LLM evaluation** | Campaigns on 3 models (Qwen 2.5 7B, Llama 3.1 8B, Gemma 2 9B), 2 datasets (FactConsolidation, CounterFact), 5 seeds, with predictions committed before each run. |

---

## Results at a Glance

- **Per-key policies** (repeat thresholds, dictionaries, Bayesian posteriors) average at most **0.44** over attacked and changed facts in campaigns.
- **MLF with learned trust** averages **0.81** (0.74 attacks held, 0.88 changes adopted); a simple **blacklist** ties at 0.80.
- The **best record rule** (likelihood-ratio threshold) holds **0.99** of live attacks and **0.98** of unconfirmed changes in memory replay.
- The lead **vanishes** when the attacker writes through honest channels (0.80 → 0.39) — the duality's prediction.
- Of reports rewritten as **free text** and passed through the extractor, fewer than **1 in 10** reach their target fact.

---

## Repository Structure

```
MLF/                          ← Root
├── main.tex                  ← Paper (LaTeX, IEEE two-column)
├── sample.bib                ← Bibliography
├── PLAN.md                   ← Research plan, predictions, and outcomes
├── verify_theorem1.py        ← Numerical check of Theorem 1
│
├── MLF/                      ← Engine and benchmarks (Python package)
│   ├── pyproject.toml        ← Package metadata (mlf-engine v0.1.0)
│   ├── README.md             ← Engine-specific documentation
│   │
│   ├── mlf/                  ← Core engine source
│   │   ├── engine.py         ← Memory lifecycle engine
│   │   ├── models.py         ← Data models (Claim, Episode, Belief, etc.)
│   │   ├── config.py         ← MLFConfig with all hyperparameters
│   │   ├── adapters.py       ← Embedder, Synthesizer, Verifier interfaces
│   │   ├── storage.py        ← SQLite persistence layer
│   │   ├── evidence.py       ← Evidence directory adapter
│   │   ├── index.py          ← Vector index (exact + pluggable ANN)
│   │   ├── tuning.py         ← Stability-guarded calibration
│   │   ├── evaluation.py     ← Synthetic evaluation harness
│   │   ├── benchmark.py      ← JSONL benchmark adapter
│   │   └── ui.py             ← Local browser dashboard
│   │
│   ├── bench/                ← Experiment scripts
│   │   ├── frontier.py       ← Duality frontier (Fig. 1)
│   │   ├── campaign.py       ← Simulated attack campaigns
│   │   ├── campaign_llm.py   ← LLM pipeline campaigns (E1–E5)
│   │   ├── noise.py          ← Noise/shift perturbation tests
│   │   ├── record_corollary.py  ← Numerical checks for all theorems
│   │   ├── switch_point.py   ← Closed-form switch point verification
│   │   ├── e6.py             ← Rate rule under adversity
│   │   ├── e7_*.py           ← Free-text report experiments
│   │   ├── factconsolidation.py ← FactConsolidation benchmark
│   │   ├── longmemeval.py    ← LongMemEval benchmark
│   │   └── ...               ← Table generators, Kaggle notebooks
│   │
│   ├── tests/                ← Unit tests
│   │   ├── test_engine.py
│   │   ├── test_evaluation.py
│   │   ├── test_persistence.py
│   │   └── ...
│   │
│   └── results/              ← Cached results (per-experiment subdirs)
│
├── reports/                  ← Research reports and evaluations
│   ├── Paper evaluation 2026-11-12.md
│   └── Poisoning staleness tradeoff prior work.md
│
├── research_notes/           ← Detailed notes on prior work
│   └── Poisoning staleness tradeoff prior work/
│       ├── lecam_and_detection_theory.md
│       ├── prior_equivalence_ml.md
│       └── trust_learning_bounds.md
│
├── related_papers/           ← Reference PDFs
│   └── pdfs/
│
└── *.png                     ← Generated figures
```

---

## Getting Started

### Prerequisites

- Python ≥ 3.10
- No external dependencies for the core engine (deterministic, dependency-free by design)

### Installation

```bash
cd MLF
pip install -e .
```

### Run the Tests

```bash
cd MLF
python -m unittest discover -s tests -v
```

### Run the Synthetic Evaluation

```bash
cd MLF
python -m mlf.evaluation --output runs/pilot.json --n-seeds 50 --no-seed-results
```

### Launch the Dashboard

```bash
cd MLF
python -m mlf.ui
# Open http://127.0.0.1:8765
```

### Reproduce the Duality Frontier (Figure 1)

```bash
cd MLF
python bench/frontier.py
```

### Verify the Theorems Numerically

```bash
cd MLF
python bench/record_corollary.py
```

---

## The Duality, Informally

```
  Attack budget (reports to plant a false value)
       ▲
       │          ╱  Policies using a signal
       │        ╱     (re-confirmation, record, ...)
       │      ╱
       │    ╱   ← Gap ≤ δ_n (total variation)
       │  ╱
       │╱─────────── Every policy with no signal
       └──────────────────────────────► Adaptation delay
                                        (reports to learn a change)
```

With one channel and no extra signal, every memory lies on the **diagonal**: the number of reports needed to plant a false value equals the number needed to learn a real change. Only signals that an attacker cannot cheaply reproduce move a policy above this line.

---

## Signals That Break the Diagonal

| Signal | δ_n | Attacker can erase? |
|---|---|---|
| None (1 channel, 1 value) | 0 | — |
| Trusted re-confirmation (prob ρ) | 1 − (1−ρ)^n | No — requires the trusted source |
| Value consistency (attacker scatters over m values) | 1 − m^(−n) | Yes — by repeating one value |
| Corroboration (k independent channels) | 0 once attacker has k channels | Yes — with k identities |
| Channel record (refutation rate ε′ vs ε) | Grows by ≤ \|ε′−ε\| max(ρ,σ) per round | Yes — by erring as rarely as honest channels |

---

## MLF Memory Lifecycle

```
  Reports ──► Episodic Buffer ──► Clustering ──► Crystallisation ──► Belief
                   │                                                   │
                   │  (decay, pruning)                    (revision, doubt,
                   │                                       replacement)
                   ▼                                           │
              Forgotten                                   Archive
```

1. **Episodic buffer** — reports enter with salience that decays exponentially; retrievals boost it; episodes below a threshold are pruned.
2. **Clustering** — density-based grouping by proposition; a dominance gate ensures the majority value wins.
3. **Crystallisation** — a cluster with sufficient recurrence, salience, and coherence becomes a **belief** with graded confidence.
4. **Revision** — contradicting evidence erodes confidence multiplicatively, weighted by how much of the evidence supports the alternative vs. the belief.
5. **Replacement** — a belief is replaced only once it is **doubted** (confidence below θ_doubt) and a successor has crystallised.
6. **Trust learning** *(optional)* — channel weights decay on refutation and restore on confirmation, bounding the false beliefs one channel can cause.

---

## Experiments

All experiment designs and predictions were **committed before the runs** (pre-registered). Failed predictions are reported in the paper.

| Experiment | What it tests | Key finding |
|---|---|---|
| **Frontier** (Fig. 1) | Duality diagonal | Every policy with no signal lies on the diagonal |
| **Noise/shift** (E1) | Single perturbations | MLF ties a tuned repeat-count rule; gap was a prompt confound |
| **Campaigns** (E2–E5) | Multi-key attack sequences | Per-key policies ≤ 0.44; MLF + trust = 0.81; blacklist ties |
| **Rate rule** (E5–E6) | Refutation-rate test | Optimal to first order; lead depends on campaign length |
| **Free text** (E7) | Reports as natural language | < 10% of rewritten reports reach their target fact |
| **Multi-model** (E8) | Llama 3.1 8B, Gemma 2 9B | Campaign results replicate; clean-update lead is model-specific |
| **External** | Mem0, A-MEM | Score near retrieval — a reader weakness, not a memory limit |
| **CounterFact** | Second dataset | Campaign result replicates across 5 seeds |

---

## Pre-Registration

Every campaign in the paper had its design, configuration, and predicted outcome committed to this repository **before** it was run. The plan and outcomes are recorded in [PLAN.md](file:///d:/projects/MLF/PLAN.md). Failed predictions (3 of 8 in E1; the rate rule's E5 lead depending on campaign length; P5 on spaced attacks) are reported as found.

---

## Limitations

- Perturbations are injected, not observed in a deployed agent.
- Every task is a single fact about an entity.
- An attacker writing through honest channels defeats every record rule.
- Models are 7–9B parameters.
- The proofs of Theorems 4 and Proposition 4 were written with an AI assistant and have not been independently verified.

---

## Building the Paper

The paper is a standard LaTeX document:

```bash
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

---

## Citation

```bibtex
@article{wani2026stale,
  title   = {Stale or Poisoned? An Adaptation--Robustness Duality for LLM Agent Memory},
  author  = {Wani, Nimra and Bhat, Milad Ajaz},
  year    = {2026},
  note    = {Central University of Kashmir}
}
```

---

## License

The engine code (`MLF/`) is released under the [MIT License](MLF/pyproject.toml). The paper and its figures are the authors' work.
