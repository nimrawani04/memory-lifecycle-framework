# Stale or Poisoned? Telling Real Change from Attack in LLM Agent Memory

> **Authors:** Nimra Wani &amp; Milad Ajaz Bhat  
> **Affiliation:** Department of Information Technology, Central University of Kashmir  
> **Date:** December 2026
>
> **Start here:** [DOCUMENTATION.md](DOCUMENTATION.md) explains every theorem, its proof and every experiment in plain words, and lists what is left.

---

## Overview

An LLM agent's external memory must do two things at once: **follow real changes** (avoid staleness) and **resist false reports** (avoid poisoning). This project proves that the two are fundamentally the same problem and characterises exactly what any memory can and cannot achieve.

**Core result (Theorem 1 — Stale–Poisoned Duality):**  When a real change and an attack produce reports with the same distribution, every memory policy accepts a planted value exactly when it learns a real change. With any additional signal, the gap is bounded by the total variation distance between the two report streams. This is Le Cam's two-point bound read for agent memory.

The project then asks: *what breaks the tie?* It identifies four candidate signals, proves that **channel trust learned from refutations** is the only one the memory builds itself that an attacker cannot cheaply erase, derives the **optimal record rules** (against fixed, banking, and adaptive attackers), and pins down the **exact second-order term** every rule must concede.

**MLF (Memory Lifecycle Framework)** is the concrete memory system built to test these predictions: a graded-belief memory with episodic decay, recurrence-based crystallisation, evidence-weighted revision, and optional online trust learning — whose switch point, noise robustness, and adaptation time can all be computed in closed form.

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
| 7 | **What a question is worth** | Asking the trusted source about a report removes at most $\epsilon(1 - 2\eta)$ attacks of an attacker that errs as often as honest channels, $\eta$ being how often answers are wrong (Theorem 5). |
| 8 | **What a saved question costs** | A memory that loses no real change adopts at least $\epsilon$ attacks per question it does not ask; the audit rule reaches this price to first order (Theorem 6). |
| 9 | **MLF — a computable memory** | Bounded memory, noise robustness, adaptation time, and switch point all proved in closed form. |
| 10 | **LLM evaluation with written predictions** | Campaigns on 3 models (Qwen 2.5 7B, Llama 3.1 8B, Gemma 2 9B), 2 datasets (FactConsolidation, CounterFact) and up to 5 seeds, and an agent pilot. Most predictions were committed before the run. |

---

## Results at a Glance

- **Per-key policies** (repeat thresholds, dictionaries, MLF without trust) average at most **0.44** over attacked and changed facts in the main campaign.
- **MLF with learned trust** averages **0.81** (0.74 of attacked and 0.88 of changed facts answered right, though its memory holds the right value for all of them); a simple **blacklist** ties at 0.80.
- The **best record rule** (likelihood-ratio threshold) holds **0.99** of live attacks and **0.98** of unconfirmed changes in memory replay.
- The lead **vanishes** when the attacker writes through honest channels (0.80 → 0.39) — the duality's prediction.
- Of reports rewritten as **free text** and passed through the extractor, fewer than **1 in 10** reach their target fact.
- In a pilot, an agent that pays invoices from **Mem0** paid the attacker in 19 of 20 attacks, and in none with the record rule in front of it.
- In simulation the **audit rule** asks 752 questions in 3,000 reports, loses no real change and adopts at most 309 attacks.

---

## Repository Structure

```
MLF/                          ← Root
├── main.tex                  ← Paper (LaTeX, IEEE two-column)
├── sample.bib                ← Bibliography
├── DOCUMENTATION.md          ← Everything in plain words: theorems, proofs, experiments, what is left
├── PLAN.md                   ← Research plan, predictions, and outcomes
├── verify_theorem1.py        ← Numerical check of the bounded-noise theorem (Theorem 7; it was Theorem 1 at first)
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
│   │   ├── campaign_llm.py   ← LLM pipeline campaigns
│   │   ├── noise.py          ← Noise/shift perturbation tests
│   │   ├── record_corollary.py  ← Numerical checks for all theorems
│   │   ├── ask_less.py       ← What a saved question costs (Theorem 6, Fig. 2)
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

Predictions were written before each run. For most experiments they were also committed before it; Table 24 of the paper lists the exceptions. About one prediction in five failed, and every failure is recorded in [PLAN.md](PLAN.md). [DOCUMENTATION.md](DOCUMENTATION.md#4-the-experiments) lists every experiment with its question, its result and how many predictions held.

---

## Limitations

- Perturbations are injected, not observed in a deployed agent.
- Every task is a single fact about an entity.
- An attacker writing through honest channels defeats every record rule.
- Most results use models of 7–9B parameters.
- The proofs were written with the help of an AI assistant, and no person has verified them independently yet.

---

## Building the Paper

`publish/` holds the same `main.tex` with its figures. The bibliography is inside the file, and the figures need `pgfplots`:

```bash
cd publish
pdflatex main.tex   # three times, for the cross-references
```

---

## Citation

```bibtex
@article{wani2026stale,
  title   = {Stale or Poisoned? Telling Real Change from Attack in LLM Agent Memory},
  author  = {Wani, Nimra and Bhat, Milad Ajaz},
  year    = {2026},
  note    = {Central University of Kashmir}
}
```

---

## License

The engine code (`MLF/`) is released under the [MIT License](MLF/pyproject.toml). The paper and its figures are the authors' work.
