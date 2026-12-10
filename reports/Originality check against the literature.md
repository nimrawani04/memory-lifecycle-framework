# Originality check against the literature

*Stale or Poisoned? An Adaptation–Robustness Duality for LLM Agent Memory*, checked result by result. Mode: ARS `academic-paper` `lit-review` (integrative review with a gap map). Searched 28 November 2026. This builds on `reports/Poisoning staleness tradeoff prior work.md` (12 November 2026, about 80 sources) and searches only what that report did not cover.

## Verdict

One preprint changes the picture. **CAPTURE (Hossain, Shayoni and Morol, arXiv:2609.02265, submitted 2 September 2026, under review at ICLR 2027)** proves, for LLM agent memory, that any rule's rate of accepting injected claims plus its rate of rejecting genuine updates is at least 1 − TV between the two laws. A likelihood-ratio rule attains the bound. That is the one-shot form of Theorem 1, and it was posted two months before Theorem 1 first appeared in this repository (commit d5df7e6, 7 November 2026). The paper does not cite it.

Theorem 1 is still distinct: it bounds the *time* to adopt a value, over a stream, for every sequential policy, and it computes δ_n for concrete signals. CAPTURE's results concern a single candidate update, and its source trust is a fixed function of the channel label. But the paper can no longer claim the indistinguishability trade-off for agent memory as its own idea. The claim has to become "the sequential, stopping-time form, and what follows from it".

What no search found anywhere is Section 4.4: a refutation-rate rule that is first-order optimal against an attacker that adapts, with a second-order term √(ℓ ln ℓ / I) that is matched from below for every rule. That is now the paper's most original result.

| Result | Originality (of 10) | Was | Why |
|---|---|---|---|
| Thm 1, stale–poisoned trade-off | 5 | 7 | One-shot form in CAPTURE (Sep 2026); inequality is Le Cam's |
| Prop 1, lifetime bound per channel | 6 | 6 | Unchanged: DSybil's argument, new object bounded |
| Cor 1, a record has the same limit | 6 | – | No prior found; Resnick and Sami's information-cost bound is the closest analogue |
| Thm 2 and Prop 2, best record rule, banking | 5 | – | Neyman–Pearson; banking attacks are known as reputation-lag attacks |
| Thm 3 to Prop 6, adaptive attacker (Sec. 4.4) | 7.5 | – | No prior found; tools are standard (moderate deviations, change of measure) |
| MLF stability theorems (App. B) | 5 | – | No agent-memory paper proves such results; the system itself is incremental |
| Experiments: blocking poison blocks updates | 5.5 | 6.5 | Five 2026 papers now report this trade-off empirically |
| **Overall originality** | **6** | 6.5 | |

## What the paper must add

1. **Cite CAPTURE in Section 3 and in Related Work**, and rewrite the claim. Suggested wording: "CAPTURE \cite{capture} proves the one-shot form of this bound for a single candidate update: a rule's rates of accepting injected and rejecting genuine claims sum to at least 1 − TV. Theorem 1 is its sequential form. It bounds the time to adopt a value under every policy, which is what makes a channel's record, and Sections 4.2–4.4, possible."
2. **Cite "Accept Changes, Reject Attacks" (arXiv:2610.41056)**, which states informally that genuine changes and attacks "call for opposite write decisions, so no fixed write rule handles both".
3. **Cite the classical moderate-deviation result behind Prop. 5(ii)–(iii)** (Rubin and Sethuraman 1965). The √2 constant comes from P(S_t > c√(t ln t)) ≈ t^{−c²/(2σ²)}, which is summable exactly when c > σ√2. Present the sharpness as a consequence, not as new probability.
4. **Cite the reputation-lag literature for Prop. 2** (Kerr and Cohen 2009 are already cited; add Sirur and Muller 2019, who prove that without decay the worst-case attacker cooperates first and attacks later).
5. **Add the newer empirical trade-off papers to the experiments discussion**: CAPTURE, MemGauge (arXiv:2608.30177) and The Price of Safety (arXiv:2609.22818), next to the already cited `utilityattack`.
6. **Read Ye and Steinhardt (arXiv:2607.09766) Appendix F before submission.** Its Proposition 2 ("Cost of false reports") and Corollary 2 ("Adversarial budget separation") may bound what a reporter can slip past a reputation threshold, which is close to Corollary 1. Its text could not be retrieved past Appendix E.

## Search strategy

- **Sources:** Google Scholar and general web search, arXiv listings and HTML full text, Project Euclid, Cambridge Core. IEEE Xplore and the ACM DL were reached only through search results.
- **Strings (examples):** "preference drift" OR "legitimate update" memory poisoning LLM agent 2026; LLM agent memory poisoning versus legitimate update trade-off theorem; reputation adaptive adversary sequential test refutation rate threshold; stealthy attack sequential detection Fisher information; moderate deviations P(S_n > c√(n log n)); Neyman–Pearson reputation banking / reputation lag attack; agent memory confidence decay consolidation theorem; agent memory source reliability refutation per channel.
- **Window:** foundational work from 1945 on; agent-memory work 2023 to 28 November 2026.
- **Evidence profile:** `cs_ml` (preprints admitted). Universal relevance and quality gates applied.
- **Last searched:** 28 November 2026.

### Screening

- About 90 results screened by title and abstract. 14 new sources were included, on top of the 12 November corpus.
- Full text was read (HTML) for CAPTURE (Section 2, Appendix A), "Accept Changes, Reject Attacks" (intro and method), MemGauge, and Norm Enforcement (up to Appendix E). The rest were read at abstract level.

### Coverage distribution advisory

```
DISTRIBUTIONAL_SKEW_ADVISORY:
- Dimension: venue tier distribution
- Concentration: arXiv preprint (no venue yet) = 10/14 (71%)
- Advisory: This is a coverage-distribution signal, not a defect. Agent-memory security in 2026 is
  published mostly as preprints, and the paper's own references are similar.
- Search response: no expansion; the field's venue mix explains it. Recheck venues before submission.
```

## Annotated bibliography (new sources)

Read scope is given for each. Under the method-weaknesses rule, sources read only at abstract level are marked "not assessed".

**[1] S. M. A. Hossain, R. K. Shayoni, M. K. Morol, "CAPTURE: Disentangling Preference Drift from Memory Poisoning in Personalized LLM Agents," arXiv:2609.02265, Sep. 2026 (under review, ICLR 2027).**
- **Type, method:** System plus theory. A neural-ODE belief gate with six actions, including quarantine and asking the user, over a LoRA extractor.
- **Findings:**
  - Theorem 2: for every rule measurable in the history σ-algebra 𝒢, FUR(d; α) + RRL(d) ≥ 1 − TV(P_g|𝒢, P_α|𝒢), with equality for the likelihood-ratio rule.
  - Theorem 3: richer history never raises the achievable error (data processing).
  - Theorem 4: asking the user beats every rule that does not ask when κ + ε < ½(1 − TV).
  - Empirical: poisoning success 11.5% against a fixed policy and 24.7% against an adaptive one; genuine-update adherence 83.5%.
- **Relevance:** The closest prior work to Theorem 1. It is one-shot ("Fix a turn t at which the extractor emits a candidate claim…"), with no stopping time, no learned source trust and no adaptive-attacker bound. It does not name Le Cam.
- **Stance:** Overlaps with Theorem 1 and anticipates its core statement; neutral to Section 4.
- **Method weaknesses** (theoretical and empirical; read: Sec. 2 and App. A, HTML v1)
  - checked: found: assumptions stated, adversary model | checked: none found: sequential analysis | not checked: experiments in full
  - The adversary does not change P_g, which "is a real restriction" [author-acknowledged, section: A.2]. The bound fails as stated when attacks shift the genuine-update law.
  - The empirical estimates use one adversary policy α₀ and do not estimate δ_𝒢 [author-acknowledged, section: A].
- **Potential use:** Section 3 (Theorem 1 discussion), Related Work, experiments discussion.

**[2] R. Zhao, D. Zhou, S. K. Jha, N. D. Bastian, A. Shah, "Accept Changes, Reject Attacks: Robust Memory Management for LLM Agents," arXiv:2610.41056, Oct. 2026.**
- **Type, method:** Empirical. An SFT memory manager (ADD, UPDATE, NOOP) on LoCoMo episodes with inserted outdated facts and poisoning.
- **Findings:** It says no fixed write rule handles both cases, but gives no theorem. SFT more than doubles exact-correct answers (ECA), and robustness "remains incomplete".
- **Relevance:** An informal statement of the duality, plus a benchmark of the same two error types.
- **Stance:** Supports.
- **Method weaknesses:** not assessed (read scope: sections — intro, method).
- **Potential use:** Related Work, Section 6.

**[3] C. Zang et al., "Understanding Stage-Wise Utility-Risk Trade-offs in LLM Agent Memory," arXiv:2608.30177, Aug. 2026.**
- **Type, method:** Empirical. The MemGauge framework varies writing, management and retrieval one stage at a time, across 11 LLMs.
- **Findings:** Risk changes like a threshold at writing, and utility and risk grow together at retrieval. No formal result.
- **Relevance:** Independent evidence for the paper's empirical claim.
- **Stance:** Supports.
- **Method weaknesses:** not assessed (read scope: sections).
- **Potential use:** Section 6 discussion.

**[4] P. Bhowmik, "The Price of Safety: Benign-Case Utility and Token Overhead of Memory-Poisoning Defenses in LLM Agents," arXiv:2609.22818, v3 Nov. 2026.**
- **Type, method:** Empirical, on LoCoMo with four defences.
- **Findings:** No detectable accuracy cost, but a reranker withheld memories from 14.9% of questions, and only 2 of 50 drops had a justification in the content.
- **Relevance:** Measures the benign cost of defences on traffic without changes. That is the setting in which the paper predicts no cost.
- **Stance:** Neutral.
- **Method weaknesses:** not assessed (read scope: abstract_only).
- **Potential use:** Section 6.

**[5] Y. Ye, J. Steinhardt, "Norm Enforcement for AI Agents: Robustly Shaping Behavior in Multi-Agent Systems," arXiv:2607.09766, Jul. 2026 (ICML 2026 workshop).**
- **Type, method:** Mechanism design plus simulation. RepVote weights reports by a Beta reliability and verifies them at a threshold θ.
- **Findings:** Symmetric reputation updates are open to laundering, and asymmetric penalties plateau.
- **Relevance:** A reputation threshold against agents that file false reports; possibly close to Corollary 1.
- **Stance:** Neutral, pending a full read.
- **Method weaknesses:** not assessed (read scope: sections — up to App. E). Appendix F, with Propositions 1–2 and Corollaries 1–2, was not read.
- **Potential use:** Section 4.2, if Appendix F overlaps.

**[6] R. Chard et al., "Reputation as Community Memory for the Agentic Web," arXiv:2609.19502, Sep. 2026.**
- **Type, method:** System. A time-decayed Beta reputation with shrinkage.
- **Findings:** Simulated camouflage attackers are detected in 95% of cases. No theorem.
- **Relevance:** The kind of fixed-factor rule that Proposition 6 says concedes more.
- **Stance:** Neutral.
- **Method weaknesses:** not assessed (read scope: sections).
- **Potential use:** Section 4.4 discussion.

**[7] H. Rubin, J. Sethuraman, "Probabilities of moderate deviations," *Sankhyā Ser. A*, vol. 27, pp. 325–346, 1965.**
- **Type, method:** Probability theory.
- **Findings:** Gives asymptotics of P(|S_n| > c σ √(n log n)) under moment conditions. The convergence threshold c > √2 follows from them.
- **Relevance:** The classical source for the sharp constant in Proposition 5(ii)–(iii).
- **Stance:** Supports; shows the tool is standard.
- **Method weaknesses:** not assessed (read scope: unknown; citation verified through secondary sources).
- **Potential use:** Proposition 5.

**[8] S. Sirur, T. Muller, "The Reputation Lag Attack," IFIPTM 2019, IFIP AICT 563.**
- **Type, method:** Formal model.
- **Findings:** Without reputation decay, the worst-case attacker cooperates first, waits, then defects. Maximizing the number of negative interactions is NP-hard.
- **Relevance:** Prior formal treatment of banking (Proposition 2).
- **Stance:** Supports.
- **Method weaknesses:** not assessed (read scope: abstract_only).
- **Potential use:** Section 4.3.

**[9] B. A. Bash, D. Goeckel, D. Towsley, "Limits of Reliable Communication with Low Probability of Detection on AWGN Channels," *IEEE JSAC* 31(9), 2013; arXiv:1202.6423.**
- **Type, method:** Information theory.
- **Findings:** Covert data scale as √n, a square-root law from hypothesis testing.
- **Relevance:** An analogue of Theorem 3's capped attacker. The undetectable deviation shrinks as the square root of the horizon, here √(ln ℓ / ℓ).
- **Stance:** Neutral analogue.
- **Method weaknesses:** not assessed (read scope: abstract_only).
- **Potential use:** One sentence after Theorem 3, optional.

**[10] Also screened and relevant, at abstract level:**
- "From Untrusted Input to Trusted Memory" (arXiv:2606.04329): poisoned writes look like valid memory commands at the input.
- Memory Provenance Laundering (arXiv:2607.29167): consolidation turns observations into apparent user history.
- MemSecBench (arXiv:2607.27080): 84.2% of malicious memories persist.
- "Retrieval Observability Bounds" (arXiv:2606.30566).
- "Governing Evolving Memory" (arXiv:2603.11768): separates drift from poisoning by stage, with no theorem.
- "Manufactured Confidence" (arXiv:2606.29279).

None contains a theorem that overlaps the paper.

## Literature matrix

| Source | Thm 1 duality | Trust and records (4.1–4.3) | Adaptive attacker (4.4) | Empirical trade-off | Method | Quality |
|---|---|---|---|---|---|---|
| CAPTURE 2026 [1] | main (one-shot) | x (fixed channel trust) | | x | Theory + system | High |
| Accept Changes 2026 [2] | x (informal) | | | main | Empirical | Medium |
| MemGauge 2026 [3] | | | | main | Empirical | Medium |
| Price of Safety 2026 [4] | | | | x | Empirical | Medium |
| Ye, Steinhardt 2026 [5] | | main | x | | Mechanism + sim | Medium |
| Chard et al. 2026 [6] | | x | | | System | Low |
| Rubin, Sethuraman 1965 [7] | | | main (tool) | | Probability | High |
| Sirur, Muller 2019 [8] | | main (banking) | | | Formal | Medium |
| Bash et al. 2013 [9] | | | x (analogue) | | Info theory | High |
| *12 Nov corpus:* Le Cam; Karimireddy et al.; Chen, Gao, Ren | main | | | | Theory | High |
| *12 Nov corpus:* DSybil; Resnick, Sami; weighted majority | | main | | | Theory | High |
| *12 Nov corpus:* Lorden; Lai | x | | x (delay form) | | Theory | High |

## Identified gaps (what the paper fills)

1. **Sequential form of the trade-off.** Prior work, CAPTURE included, bounds one decision. No source bounds the adoption time of every policy over a stream.
2. **An adaptive attacker against a record.** No source gives a rule that is first-order optimal against an attacker that adapts, even to the memory, or a matching second-order lower bound in terms of the Fisher information of a response. Reputation work evaluates adaptive attackers in simulation (Ye and Steinhardt; Chard et al.) or bounds fixed strategies (Sirur and Muller; DSybil).
3. **Guarantees for graded agent memory.** No agent-memory paper found proves bounded-noise, collapse, adaptation or no-oscillation results like those in Appendix B.
4. **A pre-registered measurement of the trade-off.** The five 2026 empirical papers measure the trade-off, but none commits its predictions before the runs or tests them by question.

## Recommended sources by paper section

| Section | Key sources |
|---|---|
| Introduction | CAPTURE [1], Accept Changes [2] |
| Sec. 3 (Theorem 1) | CAPTURE [1], Le Cam (already cited) |
| Sec. 4.1–4.3 | DSybil, Resnick and Sami (cited), Sirur and Muller [8], Ye and Steinhardt [5] |
| Sec. 4.4 | Rubin and Sethuraman [7], Lorden and Lai (cited), Bash et al. [9] (optional) |
| Experiments and Related Work | MemGauge [3], Price of Safety [4], `utilityattack` (cited) |

## Limits of this check

- **The search was not exhaustive.** A search engine cannot rule out a paper that uses other words. In particular, no source was found for a refutation-rate rule against an adaptive attacker, but the reputation and online-learning literatures are large.
- **Partly read:** Ye and Steinhardt's Appendix F was not read. The Spătaru (2010) paper on moderate-deviation series returned HTTP 403. The Rubin–Sethuraman statement was confirmed only through secondary sources.
- **Dates:** the dates for CAPTURE and the other arXiv items come from their arXiv abstract pages. Whether this paper was posted anywhere before 2 September 2026 was not checked. The repository's first appearance of Theorem 1 is 7 November 2026.
- **Scores:** the originality scores are the reviewer's judgement, not a measure.
