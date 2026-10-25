# Research Proposal: Provable Adaptation–Robustness Trade-offs and Dynamic Trust Mechanisms for Long-Horizon LLM Agent Memory

**Project Title:** Stale or Poisoned? Provable Adaptation–Robustness Trade-offs and Dynamic Trust Mechanisms for LLM Agent Memory Systems  
**Applicant / Principal Investigator:** Nimra Wani (`nimrawani04@gmail.com`)  
**Collaborator:** Milad Ajaz Bhat (`mb4milad.bhattt@gmail.com`)  
**Institution:** Department of Information Technology, Central University of Kashmir  
**Date:** November 2026  

---

## 1. Executive Summary

Long-running autonomous agents powered by Large Language Models (LLMs) depend on external, non-parametric memory to retain user preferences, world state, and task history across sessions. Unlike static retrieval-augmented generation (RAG), an agent's memory must operate in a **non-stationary, adversarial environment**: real-world facts change over time, while untrusted tools, web pages, and multi-agent peers can inject false or noisy reports.

Every external memory system therefore faces an unavoidable fundamental tension:
1. **Staleness:** Failing to update when real-world facts legitimately change.
2. **Poisoning:** Accepting false, noisy, or malicious reports injected by untrusted channels.

Building on our **Stale–Poisoned Adaptation–Robustness Duality** (formalized via Le Cam's two-point bound), this fellowship proposal develops a complete theoretical and systems framework for **certifiably resilient, self-adapting agent memory**. We combine:
- **Information-theoretic lower bounds** that characterize the exact minimax trade-off between adaptation speed and poisoning resistance.
- **Channel-trust learning from refutations**, which we prove is the only internal signal an attacker cannot cheaply erase.
- **The Memory Lifecycle Framework (MLF)**—an open-source, deterministic, and extensible memory engine with episodic decay, recurrence-based crystallization, evidence-weighted revision, cold provenance archiving, and closed-form stability guarantees.

---

## 2. Motivation & Problem Statement

Modern LLM agents are increasingly deployed as persistent assistants, software engineering copilots, and autonomous research tools. Their effectiveness hinges on external memory systems that persist beyond a single context window. However, current agent memory architectures—whether vector databases, key-value stores, or heuristic summarization pipelines—suffer from two critical blind spots:

1. **Heuristic Update Policies Without Guarantees:** Most systems rely on ad-hoc recency weighting, fixed repeat thresholds, or uncalibrated LLM-as-a-judge prompts. When tuned to adapt quickly to new facts, they become vulnerable to single-turn or low-rate memory poisoning (e.g., *PoisonedRAG*, *AgentPoison*, *MINJA*). When tuned conservatively, they lock in stale beliefs.
2. **Lack of Channel Accountability:** Existing memory stores treat all incoming observations as equally credible or rely on static source allowlists. They lack online mechanisms to learn which channels are reliable over time without starving honest channels that occasionally make mistakes.

Our work addresses this gap by proving that **staleness and poisoning are mathematically dual**—and by designing a memory architecture that achieves the optimal trade-off between them.

---

## 3. Preliminary Results & Foundation

We have already established the theoretical core and built a working reference implementation (`mlf-engine`, 79/79 unit tests passing) with pre-registered LLM evaluations across **Qwen 2.5 7B**, **Llama 3.1 8B**, and **Gemma 2 9B** on **FactConsolidation** and **CounterFact**:

- **Theorem 1 (Stale–Poisoned Duality):** For any memory policy and oblivious attacker, $\Pr^{\text{at}}(\tau_A \le n) \ge \Pr^{\text{ch}}(\tau_B \le n) - \delta_n$, where $\delta_n$ is the total variation distance between the change and attack report streams. When $\delta_n = 0$, adaptation delay equals poisoning budget for *every* possible policy.
- **Signal Analysis:** Among four candidate tie-breaking signals (re-confirmation, internal consistency, cross-source corroboration, and channel record), **channel trust learned from refutations** is the only signal the memory constructs itself that an attacker cannot cheaply forge.
- **Optimal Record Rules (Theorems 2–4):**
  - Against a *fixed* attacker, a likelihood-ratio threshold on the channel's record is optimal (achieving **0.99** attack holdout and **0.98** unconfirmed change adoption in replay), though an uncapped rule can be exploited by *banking* honest reports.
  - Against an *adaptive* attacker, a sequential **refutation-rate test** limits accepted attacks to $\epsilon\ell + O(\sqrt{\ell \ln \ell})/\rho$ while rejecting fewer than 1 honest channel per lifetime.
  - Every rule that preserves honest channels must concede at least $\sqrt{\ell \ln \ell / I}$ additional attacks (where $I$ is the Fisher information of one response), and our rate test attains this bound within a factor of $\sqrt{2}$.
- **Empirical Validation:** In multi-seed LLM campaigns, per-key policies average at most **0.44** across attacked and changed facts, whereas **MLF with learned trust** averages **0.81** (0.74 attacks held, 0.88 changes adopted).

---

## 4. Research Objectives

During the fellowship, I will extend this foundation along four concrete directions:

1. **Non-Asymptotic & Multi-Agent Information-Theoretic Bounds:**
   - Tighten finite-horizon lower bounds for memory corruption under arbitrary, non-i.i.d. channel error distributions.
   - Extend channel-trust governance from single-verifier settings to **decentralized multi-agent consensus**, designing Sybil-resistant reputation mechanisms that bound lifetime malicious adoption to $O(1)$ without starving honest peers.

2. **Closing the Free-Text Semantic Routing Bottleneck:**
   - Our preliminary experiments show that when adversarial reports are rewritten as free text and passed through an LLM extractor, fewer than **1 in 10** reach their intended target fact—creating both a noisy defense and a measurement blind spot.
   - I will develop **contrastive semantic verification** and calibrated contradiction scoring so that unstructured episodic memories are routed, clustered, and verified with the same rigor as structured claims.

3. **Scalable MLF Architecture with Pluggable Vector Indexing:**
   - Scale the current SQLite-backed `MLF` engine to support high-throughput, distributed agent workloads with pluggable Approximate Nearest Neighbor (ANN) indices, asynchronous background consolidation, and auditable hyperparameter auto-tuning.

4. **Interactive Long-Horizon Benchmarking:**
   - Evaluate the full defense stack on realistic, interactive agent benchmarks (**WebArena**, **OSWorld**, **LoCoMo**, **LongMemEval**) against adaptive white-box and gray-box memory injection attacks.

---

## 5. Methodology & System Architecture

### 5.1 Four-Tier Memory Lifecycle Engine
The **Memory Lifecycle Framework (MLF)** organizes agent memory into four explicit, auditable tiers:
1. **Episodic Buffer ($M_E$):** Stores raw timestamped observations with exponential recency decay $\lambda_i = \lambda_0 / (1 + \gamma r_i)$ and salience-based pruning.
2. **Semantic Clustering:** Groups related episodes using density-based clustering ($\sigma_{\text{cluster}}$) and pre-crystallization embedding-variance gates to prevent noisy or conflicting-source crystallization.
3. **Durable Belief Base ($M_B$):** Synthesizes high-confidence beliefs governed by dominance gating ($\pi(S) > 0.5$) and faithfulness thresholding ($\Theta_{\text{faithful}}$), with multiplicative evidence-weighted revision and doubt-gated re-crystallization.
4. **Cold Provenance Archive ($\Phi$):** Maintains an immutable audit trail linking every belief to its supporting episodes, enabling backward lineage tracing and verifiable rollback.

### 5.2 Dynamic Refutation-Rate Calibration
Untrusted channels are governed by sequential refutation testing. For a channel $c$ observed over $t$ rounds with $K_t$ refutations:
$$\text{Admit round } t+1 \iff K_t \le \epsilon \rho t + \sigma_p \sqrt{2(1 + d) t \ln t}$$
This decision rule guarantees:
- **Honest-channel safety:** Channels with baseline error rate $\epsilon$ suffer at most $H < 1$ false rejections over an infinite horizon.
- **Adversarial containment:** Adaptive attackers are bounded to at most $\epsilon \ell + O(\sqrt{\ell \ln \ell})$ accepted attacks.

---

## 6. Work Plan & Milestones (12-Month Fellowship)

| Phase | Timeline | Milestone | Key Deliverables |
|---|---|---|---|
| **Phase I** | Months 1–3 | **Theoretical Tightening** | Finite-horizon minimax bounds and multi-agent Sybil-resistant trust proofs; journal manuscript submission. |
| **Phase II** | Months 4–6 | **Scalable Engine & ANN** | Distributed `mlf-engine` release with pluggable ANN vector indexing, async consolidation, and stability-guarded auto-tuning. |
| **Phase III** | Months 7–9 | **Free-Text & Contradiction** | Contrastive semantic parser and calibrated neural contradiction verifier for unstructured episodic streams. |
| **Phase IV** | Months 10–12 | **Interactive Benchmarking** | Full evaluation suite on WebArena, OSWorld, LoCoMo, and LongMemEval; open-source benchmark release and final report. |

---

## 7. Expected Impact & Relevance

As autonomous AI agents move from stateless demos to long-horizon collaborators, **memory security and adaptability** become first-order safety requirements. This project:
- Establishes the first rigorous theoretical foundation showing that staleness and poisoning cannot be decoupled without verifiable side signals.
- Delivers an open-source, dependency-free, and reproducible reference engine (`mlf-engine`) that practitioners can inspect, audit, and deploy.
- Bridges information theory, online learning, and LLM systems engineering—providing certified boundaries and practical defenses for the next generation of trustworthy AI agents.
