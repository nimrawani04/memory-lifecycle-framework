# Editorial decision: Major Revision

Paper: "Stale or Poisoned? An Adaptation–Robustness Duality for LLM Agent Memory" (target: IEEE TDSC)
Panel: five simulated reviewers (journal fit, methodology, theory, practice, Devil's Advocate). All five ran on one model family as separate subagents without seeing each other's reports, so their errors may be correlated. The sprint-contract checker scripts were not run.

Unanimous recommendation: **Major Revision**. No reviewer found fabricated numbers or a wrong proof step. The problems are framing, overclaiming, and one false procedural statement.

## Verified by the editor against the files

| Claim | Check | Result |
|---|---|---|
| "the design and predictions of every campaign were committed before it ran" (main.tex l.75) | PLAN.md l.1757: E14 predictions "were not committed before the run"; l.267 says the same for an earlier campaign | **False as written** |
| Table `tab:rules_llm` (l.441–452) still shows the 0.033t rate rule, labelled Theorem 4 and in bold (0.81), after E15 withdrew its lead | read the table | **Confirmed** |
| 0.57 (l.457) vs 0.72 (l.588) "disagree" | 0.72 is held in memory, 0.57 answered | Consistent but confusable; label both |
| Numbers match sources | methodology reviewer spot-checked ~130 numbers, DA checked headlines | **No mismatch found** |
| Proofs in Section 4 | theory reviewer re-derived them and recomputed constants in Python | **No wrong step** |

## Consensus issues (raised by 3 or more seats)

1. **"Duality" and "one problem" overstate Theorem 1** (EIC W1–W2, Domain M2, DA C1/M2). Theorem 1 is Le Cam's two-point bound applied to one event. The "sequential form" adds nothing, because {τ_B ≤ n} depends only on the first n reports. Table 1 and Section 4 exist because the problems can be told apart once δ > 0. *DA C1: validated (the paper itself calls the inequality "standard").*
2. **The 0.81 vs 0.44 headline holds by construction** (EIC W4, Methodology W3, DA C2). Per-key policies discard the channel label, so they are capped near 0.5. That shows the theorem at work, but it is not an effect size, and the blacklist ties MLF. *DA C2: validated as framing; the numbers are correct.*
3. **Every gain needs a trusted source that refutes, independently of what the memory did** (Perspective W1–W2, DA M4, EIC W3). With no trusted source, every record rule collapses to a per-key policy. If refutations depend on what the agent showed the user, rejected attacks are rarely refuted. Neither point is stated up front.
4. **The threat model leaves out the main real-world vector** (EIC W3, Perspective W6, DA M1/M5): writes through shared or honest channels, and cheap identities. Channel granularity is never defined.
5. **The rate-rule withdrawal is incomplete** (Methodology W2, DA M6). At the threshold the theorem asks for, the rate rule loses to the blacklist (0.57 vs 0.74 answered; 0.13 vs 0.30 with random refutations). Yet the table still bolds it, l.1526 calls the lead significant, and "recommend the record rule as proved" (l.581) remains.

## Single-seat issues judged valid

- **The pre-registration claim is false for E14 and cannot be checked for E12/E12b/E13/E15** (Methodology W1, Critical). Some "held" predictions were written after a memory-only replay had already computed them.
- **Theorem 3 is the Neyman–Pearson lemma, unnamed; Proposition 1 is the weighted-majority/DSybil argument** and is not a lifetime bound for r > 1 (Domain M1, M3).
- **The query theorem**: "worth exactly ε(1−2η) attacks" holds only at the ε/(1−ε) exchange rate, and l.271 counts the honest cost twice (Domain M4).
- **"Minimax/best" are asymptotic.** At ℓ = 3000 the second-order term (260) nearly equals the main term (300) (Domain M6).
- **The 0.85–0.90 routing figure is a closed-world upper bound** (Perspective W5, DA M8).
- **Missing related work**: Huber robust tests, Kearns–Li malicious errors, robust and Byzantine quickest change detection, Sandroni, truth-discovery founding papers, apple tasting (Domain M5).
- **Length**: 43 pages; §6.5–6.7 measure the extractor rather than security (EIC W5).

## Strengths (raised by several seats)

- Failed predictions are reported candidly.
- The adaptive-attacker lower bound √(ℓ ln ℓ / I) with an optimal constant, which the theory reviewer believes is new.
- Table 1 (what each signal is worth).
- The laundered attack is measured rather than ignored.
- Cached, reproducible runs.

Individual reports: eic.md, methodology.md, domain.md, perspective.md, da.md (this folder).
