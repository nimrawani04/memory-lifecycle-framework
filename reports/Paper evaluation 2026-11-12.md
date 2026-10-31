# Evaluation of "Stale or Poisoned? An Adaptation–Robustness Duality for LLM Agent Memory"

**Second version, 2026-11-12.** This version evaluates `main.tex` at commit `c842248` (40 pages, IEEEtran journal format). The first version evaluated commit `ba4cd3c` and is kept in git at `ecbb69a`. E8 is still running on Kaggle.

**Verdict in one paragraph.** The paper is stronger than it was this morning, and it is still not ready to submit. Its best asset is now a tight result: the exact second-order cost of an adaptive attacker, with a lower bound and a rule that meets it. It also reports the free-text experiment and corrects its statistics. Three things still hold it back. Nobody independent has checked the proofs or the novelty, and the paper's headline theory claim is now one of the unchecked ones. The pipeline results hold only for reports that already match the memory's keys. And MLF is still presented as a contribution although simple baselines tie it, in a manuscript that has grown to 40 pages. Overall research quality is 70/100, up from 65; publication readiness for a solid journal is about 62%, up from 55%.

**A caution about this version.** I made the changes that this version scores. It is therefore not an independent review of them, and the scores for novelty and technical quality depend on proofs that only I have checked.

---

## What changed since the first version

**Done, and the weakness it answers (numbers from the first version's list):**
- **E7 is in the paper** (weakness 1). Section 6.10 reports the free-text run, its failed predictions and the diagnosis. The abstract, introduction, limitations and conclusion say the pipeline results hold for reports that already match the memory's keys.
- **Tests that count each question once** (weakness 5). Section 6.11 and `bench/by_question.py` repeat 17 main comparisons with bootstrap intervals over questions and Holm-corrected p-values.
- **Confirmed errors fixed** (weakness 10). The CounterFact round count, the bound quoted for two slacks, the "calibrated" variance floor that is switched off in every run, and the embedding size.
- **Abstract cut to 200 words** (part of weakness 7).
- **Deployment mapping and threat model** (part of weakness 6). One paragraph in Section 3.1.
- **Four checked references** on knowledge conflicts and certified retrieval defences.
- **A new result** (not in the first version's roadmap as a certainty). Theorem 4 is restated with a stronger attacker, and a new Proposition 4 gives a matching rule. Together they fix the second-order term at √(ℓ ln ℓ / I).

**Found while doing this:**
- Four pooled results do not survive when a question counts once. The paper now marks each.
- One bound in the theory checks had left out a term: H ≤ 1.43, not 1.37.
- In 9% of the free-text reports, the rewriting model changed the value itself.

**Not done:** the independent proof audit, a human novelty check, the decisions on venue and MLF's role, a fixed extraction for free text (E7b), E8, the restructure, the artifact and the disclosures.

---

## 0. What I checked, and what this evaluation cannot tell you

**Checked directly:**
- Read the whole source for the first version; for this one, reread every changed passage. The paper now has about 25,000 words of main text, 14,000 of appendix and 85 references.
- Re-derived every proof in Section 4. That now includes the new Theorem 4 and Proposition 4, which I wrote, so this is not an independent check of those two.
- Checked the new results numerically. The capped attacker has 348.8 attacks adopted by the rate rule against a bound of 348.6. The rule with a final window concedes 374.9 against a bound of 376.8, and 406.4 without the window against 407.9.
- Reran the 79 unit tests (all pass), the claim ledger (1,789 numbers, 0 unsourced), the theory checks (all pass) and the scorers for E2–E5 and E7.
- Verified the bibliography entry by entry, including the four new references.

**Not checked, or not assessable:**
- I did not rerun any LLM experiment.
- I read the appendix proofs (Theorems 5–8) but did not re-derive them as closely.
- I did not search the literature for the new second-order result.
- **Plagiarism and text similarity: Not Assessable.** I have no similarity checker.
- **Venue compliance: Not Assessable** until a venue is chosen. I did not check any deadline.
- My proof check is a careful reading by an AI, not a formal verification and not a substitute for an expert human reader.

All scores and percentages below are heuristic judgments, not measured probabilities.

---

## 1–2. Parameter-by-parameter evaluation

A score of 8 means genuinely strong work by the standard of a selective venue.

| # | Parameter | First version | Now | % |
|---|---|---|---|---|
| 1 | Research novelty | 6.5 | **7.5** | 75 |
| 2 | Research significance | 7.0 | 7.0 | 70 |
| 3 | Problem formulation | 8.0 | **8.5** | 85 |
| 4 | Literature review | 7.0 | **7.5** | 75 |
| 5 | Research gap | 7.0 | 7.0 | 70 |
| 6 | Methodology | 7.0 | **7.5** | 75 |
| 7 | Technical quality | 7.5 | **7.75** | 78 |
| 8 | Experimental design | 5.5 | **6.0** | 60 |
| 9 | Results and analysis | 6.5 | **7.0** | 70 |
| 10 | Statistical rigor | 5.0 | **7.0** | 70 |
| 11 | Comparative evaluation | 5.5 | 5.5 | 55 |
| 12 | Discussion | 7.0 | 7.0 | 70 |
| 13 | Limitations | 8.5 | **9.0** | 90 |
| 14 | Conclusion | 7.0 | 7.0 | 70 |
| 15 | Writing quality | 6.0 | **6.5** | 65 |
| 16 | Structure and organization | 5.0 | 5.0 | 50 |
| 17 | References | 7.5 | 7.5 | 75 |
| 18 | Figures and tables | 5.0 | 5.0 | 50 |
| 19 | Reproducibility | 6.0 | 6.0 | 60 |
| 20 | Ethical compliance | 5.0 | 5.0 | 50 |
| 21 | Threat-model realism (domain) | 6.0 | **6.5** | 65 |
| 22 | Research-integrity practice (domain) | 9.0 | 9.0 | 90 |
| 23 | External validity (domain) | 4.5 | 4.5 | 45 |

Parameters 21–23 are specific to this field. They are reported but kept out of the composite scores, because 8, 6 and 7 already count the same strengths and weaknesses.

### 1. Research novelty — 7.5/10 (was 6.5)
- **Why:** The paper now has a tight result, which it lacked. The model is still stylized, the central Theorem 1 is still a known bound, and no one has confirmed that the new result is new.
- **Strengths:** The second-order cost of an adaptive attacker is found exactly: √(ℓ ln ℓ / I), where I is the Fisher information of one response. The lower bound uses a capped attacker that becomes indistinguishable from an honest channel once its record starts to give it away. A rate test with a final window meets the bound. The constant is interpretable: the less one response reveals, the more every rule concedes.
- **Weaknesses:** The match is exact only when the trusted source refutes but does not confirm and the rule knows the horizon. Theorem 2 is the Neyman–Pearson lemma. MLF adds no novelty of its own.
- **Evidence:** "Theorem 4 and Proposition 4 give the second-order term exactly when the trusted source refutes but does not confirm" and "Two gaps remain" (Section 4).
- **Missing:** A human search of sequential testing, anytime-valid inference and reputation systems for the capped-attacker argument and the windowed boundary. The paper's "we found no earlier statement" covers them without a search behind it.
- **For 9–10:** Close the factor √2 for a rule that does not know the horizon, prove what any record rule concedes when attackers share an honest channel, or show empirically that deployed memory systems sit on the diagonal.

### 2. Research significance — 7.0/10 (unchanged)
- **Why:** The problem matters and the unifying view is useful. Practical impact is still limited by the model's assumptions.
- **Strengths:** Memory poisoning and staleness are both active problems. The paper explains an observed trade-off as a limit, says which signals can escape it, and now prices the escape exactly.
- **Weaknesses:** The practical advice still reduces to "keep a per-channel record and have a trusted source", and a blacklist already does this on the paper's own campaigns.
- **Evidence:** Table 1 (signals); Section 6.6: "an attacker writing through honest channels removes the record's lead (0.80 to 0.39)".
- **Missing:** Any evidence from a deployed agent.
- **For 9–10:** Show the limit binding in real systems, or give a defence that practitioners would adopt because of the theory.

### 3. Problem formulation — 8.5/10 (was 8.0)
- **Why:** The setting was already precise, and the paper now says what its terms mean in a real agent.
- **Strengths:** Two worlds, τ_A and τ_B, δ_n, and a table of what each signal is worth. Section 3.1 now maps keys, channels and the trusted source to tools, pages, agents and users, and states what the attacker controls and can observe.
- **Weaknesses:** The record model still allows one flood per round, each on a new key. Shared channels are declared out of scope, not modelled.
- **Evidence:** Section 3.1, "What the terms stand for".
- **For 9–10:** A model that covers shared channels and floods that overlap.

### 4. Literature review — 7.5/10 (was 7.0)
- **Why:** Broad, verified, and the missing strand is now cited. It still leans on unreviewed preprints.
- **Strengths:** 85 references, all confirmed to exist. The reader errors in Sections 6.3 and 6.7 are now tied to the knowledge-conflict literature, and a certified retrieval defence is discussed.
- **Weaknesses:** 12 of the 85 are 2026 arXiv preprints, four of them single-author, and two of those carry the motivation (the "100% to 54%" figure). There is still no table relating each published defence to a policy class. The new theory is not related to sequential testing beyond two citations.
- **For 9–10:** The mapping table, and a paragraph placing the second-order result against boundary-crossing and anytime-valid testing.

### 5. Research gap — 7.0/10 (unchanged)
- **Why:** The gap is real and argued, but its strongest support is thin.
- **Weaknesses:** "We are not aware of a statement for agent memory" rests on an AI-assisted search, and the new result has had no search at all. The empirical motivation comes from two single-author preprints.
- **For 9–10:** An expert confirms the gap, and the motivation is backed by a peer-reviewed measurement or your own.

### 6. Methodology — 7.5/10 (was 7.0)
- **Why:** The paper now tests its own weakest assumption and corrects its unit of analysis.
- **Strengths:** Predictions committed before each run. Every LLM call cached. The free-text run is reported with its failures. The by-question analysis is flagged as computed after the runs.
- **Weaknesses:** The main campaigns still inject reports that reuse the target fact's template. "Held" is still a deterministic consequence of each rule. Read-path changes were made after seeing results.
- **Evidence:** Section 6.10: "This experiment measures the extractor more than the policies." Section 6.11: "We computed it after all runs, so it is not pre-registered."
- **Missing:** A run where reports arrive as natural text and still reach their keys.
- **For 9–10:** The same discipline on natural input, with a larger pool of questions.

### 7. Technical quality — 7.75/10 (was 7.5)
- **Why:** The theory is deeper and the known errors are fixed, but more of it is now unverified by anyone but its author.
- **Strengths:** Every step I re-derived holds. Each result has a numerical check, and the new ones agree closely with simulation. The engine has 79 passing tests.
- **Weaknesses:** No human has checked any proof, and the two new ones are a day old. The capped attacker must know the horizon and see the responses to its floods. Appendix Theorem 7 assumes much of what it concludes. Symbols other than σ are still reused (ρ, δ, ε, r, D, L).
- **Confirmed small imprecision:** The summary paragraph of Section 4 says the rate test rejects "fewer than one honest flood in expectation over a lifetime" and, in the same sentence, cites the slack of Proposition 3(ii), for which the paper gives H ≤ 1.43. The first statement belongs to the other slacks.
- **For 9–10:** An independent expert signs off on the proofs, the notation is unified, and the unknown-horizon case is settled.

### 8. Experimental design — 6.0/10 (was 5.5)
- **Why:** The design now includes the test a reviewer would ask for first. It is still narrow.
- **Strengths:** Diagnostic baselines, two datasets, three models, pre-registered campaigns, and a run that sends reports through the extractor.
- **Weaknesses:** One task family. About 80 questions per dataset, reused in every seed. Local 7–9B models only. Attacks and changes are simulated. The free-text run failed at extraction and was not repeated with a fix.
- **Evidence:** Section 6.10: 0.09 of 5,100 rewritten reports reach their fact. Section 7: "a stronger model remain[s] to be run".
- **Missing:** E8, an E7b with extraction keyed to known relations, floods that are not contiguous or uniform.
- **For 9–10:** Natural-text input that works, a model of a different class, several hundred independent questions, and one published attack reproduced.

### 9. Results and analysis — 7.0/10 (was 6.5)
- **Why:** The analysis now says which claims survive a stricter test and which do not.
- **Strengths:** Errors traced to their cause. The free-text failure is broken down by stage, with examples. Four results that do not survive are marked where they are made.
- **Weaknesses:** The memory-level results still confirm that deterministic rules behave as written. Answer accuracy is capped by the reader at 0.72–0.88.
- **Evidence:** Section 6.11: "Four smaller differences do not survive the correction".
- **For 9–10:** Results that could have come out otherwise and that bear on the theory's assumptions.

### 10. Statistical rigor — 7.0/10 (was 5.0)
- **Why:** The main comparisons are now tested with the right unit and corrected for their number. The rest of the paper is not.
- **Strengths:** Table 16 gives 17 comparisons with 95% intervals from a bootstrap over questions, a sign test by question, and Holm's correction. The headline gap is 0.37 with interval 0.29 to 0.44.
- **Weaknesses:** Table 16 covers comparisons drawn from Tables 8, 10–13 and 15. Tables 3–7 and 9 are not covered and carry no intervals. Simulation tables report means without standard errors. The analysis was done after the runs. Intervals are wide, about ±0.09, because each dataset has about 80 questions.
- **Effect on conclusions:** The main results stand. Four pooled results fail: the blacklist over MLF on floods of 15, retrieval's loss under crafted reports, the rate rule over the record rule, and MLF below the all-reports dictionary under laundering.
- **For 9–10:** Intervals in every table that carries a claim, standard errors on simulations, and more questions.

### 11. Comparative evaluation — 5.5/10 (unchanged)
- **Why:** The simple baselines are the right ones. The published systems are still not compared fairly enough to conclude anything.
- **Weaknesses:** Mem0 and A-MEM fail in the reader, not the memory. No provenance cap, signed vote or credibility score from the cited defences was run on the pipeline.
- **Evidence:** Section 6.7: "These results do not show that Theorem 1 is what limits the two systems."
- **For 9–10:** Each published defence run as a policy class on the same streams, and the external memories probed at the memory level.

### 12. Discussion — 7.0/10 (unchanged)
- **Why:** Failures are interpreted, and the new term is given a reading. The discussion is still scattered across eleven subsections.
- **For 9–10:** One discussion section: what the theory implies for a deployed agent, and which rule to use against which attacker.

### 13. Limitations — 9.0/10 (was 8.5)
- **Why:** Two of the three gaps I named are closed.
- **Strengths:** The section now states that the pipeline results hold for reports that match the memory's keys, that seeds reuse questions, and that the second-order term is exact only under two conditions.
- **Weaknesses:** Nothing about AI assistance or about the proofs being unaudited.
- **For 9–10:** Add that.

### 14. Conclusion — 7.0/10 (unchanged)
- **Why:** Accurate and not overclaimed, but it is one paragraph of about 530 words, longer than before.
- **For 9–10:** Five or six sentences, with the count of predictions that held and failed.

### 15. Writing quality — 6.5/10 (was 6.0)
- **Why:** The abstract is now readable. The rest is unchanged.
- **Strengths:** A 200-word abstract with five numbers. Plain sentences in the main text.
- **Weaknesses:** Introduction paragraphs still run to 300–400 words, and the third is longer than it was. The appendix keeps its inflated register.
- **For 9–10:** One idea per paragraph, and one voice throughout.

### 16. Structure and organization — 5.0/10 (unchanged)
- **Why:** The fixes added material without removing any.
- **Weaknesses:** 22 pages of main text and 16 of appendix. Section 4 now holds ten formal results. Section 6 has eleven subsections and still narrates the order of the work. The appendix still describes mechanisms the experiments never use.
- **For 9–10:** A main text organised by claim, at the venue's length, with unused mechanisms removed.

### 17. References — 7.5/10 (unchanged)
- **Why:** Every entry exists and is complete; four were added and checked.
- **Weaknesses:** Heavy share of unreviewed preprints. The list is typed by hand.
- **For 9–10:** BibTeX with DOIs, and peer-reviewed versions wherever they exist.

### 18. Figures and tables — 5.0/10 (unchanged)
- **Why:** The new table is useful, but the balance got worse.
- **Weaknesses:** One figure in the main text against 21 tables. No schematic of the two worlds. The new theorem and proposition have no plot, although a plot of bound against simulation would carry them.
- **For 9–10:** A first-page schematic, a figure for Theorems 3 and 4 with Proposition 4, and a single table of rule against attacker model.

### 19. Reproducibility — 6.0/10 (unchanged)
- **Why:** Internally excellent, externally nil today.
- **Strengths:** Cached calls, scorers that regenerate every table, a claim ledger, and now a check for each new result.
- **Weaknesses:** The repository is private. The pre-registration commits are not listed. Model quantization is not stated.
- **For 9–10:** A public or anonymised artifact with the cache, a table of pre-registration commit hashes, and one command per table.

### 20. Ethical compliance — 5.0/10 (unchanged)
- **Weaknesses:** No disclosure of AI assistance, although proofs and code were drafted with it. No statement on dual use. No data-licence statement.
- **Not Assessable:** plagiarism and similarity.
- **For 9–10:** The venue's AI-use disclosure, a short ethics paragraph and a data statement.

### 21. Threat-model realism — 6.5/10 (was 6.0)
The paper now says what the attacker controls and that shared channels are outside every guarantee. The rate rule still needs the honest error rate and the refutation rate to be known, and the exact result needs the horizon as well.

### 22. Research-integrity practice — 9.0/10 (unchanged)
Pre-registered designs, failed predictions reported, an amendment logged before the run, and now a failed experiment and four weakened claims reported the day they were found.

### 23. External validity — 4.5/10 (unchanged)
Reporting E7 makes the limit visible; it does not remove it. Every pipeline result still depends on reports that match the memory's keys.

---

## 3. Overall research quality

**Method.** Each of the 20 standard parameters has one weight, and each appears in exactly one sub-score, so no weakness is counted twice. Weights reflect what decides acceptance at a selective venue.

| Parameter | Weight | Score | Points |
|---|---|---|---|
| Novelty | 12 | 7.5 | 90.0 |
| Technical quality | 12 | 7.75 | 93.0 |
| Experimental design | 10 | 6.0 | 60.0 |
| Methodology | 8 | 7.5 | 60.0 |
| Results and analysis | 7 | 7.0 | 49.0 |
| Significance | 6 | 7.0 | 42.0 |
| Statistical rigor | 6 | 7.0 | 42.0 |
| Comparative evaluation | 5 | 5.5 | 27.5 |
| Problem formulation | 4 | 8.5 | 34.0 |
| Literature review | 4 | 7.5 | 30.0 |
| Writing quality | 4 | 6.5 | 26.0 |
| Research gap | 3 | 7.0 | 21.0 |
| Discussion | 3 | 7.0 | 21.0 |
| Limitations | 3 | 9.0 | 27.0 |
| Structure | 3 | 5.0 | 15.0 |
| Reproducibility | 3 | 6.0 | 18.0 |
| Conclusion | 2 | 7.0 | 14.0 |
| References | 2 | 7.5 | 15.0 |
| Figures and tables | 2 | 5.0 | 10.0 |
| Ethical compliance | 1 | 5.0 | 5.0 |
| **Total** | **100** | | **699.5** |

**Overall Research Quality: 70/100** (699.5 ÷ 10), up from 65.

| Sub-score | Built from (weights) | First version | Now |
|---|---|---|---|
| Technical Quality | Technical quality ×3, problem formulation ×1 | 76 | **79** |
| Novelty & Contribution | Novelty ×2, significance ×1, gap ×1 | 68 | **73** |
| Methodological Rigor | Methodology ×2, statistical rigor ×1 | 63 | **73** |
| Experimental Validation | Design ×2, results ×1.5, comparisons ×1 | 58 | **62** |
| Academic Writing | Writing ×2, structure ×1.5, figures ×1, discussion ×0.75, limitations ×0.5, conclusion ×0.5 | 60 | **62** |
| Literature & Related Work | Literature review ×2, references ×1 | 72 | **75** |
| Reproducibility | Parameter 19 alone | 60 | 60 |
| Publication Readiness | Judged separately in Section 4 | 55 | **62** |

---

## 4. Publication readiness

**Current Publication Readiness: 62%**, measured against a respectable journal that judges whether claims are supported (TMLR or JAIR class). It was 55%.

**What the number means.** Of the work needed to send a defensible submission to such a venue, a little under two thirds is done. It is not a probability of acceptance.

| Component | First version | Now | Main reason |
|---|---|---|---|
| Research completeness | 70% | 75% | E7 reported; E8 unfinished; no natural-text result that works |
| Technical correctness | 80% | 80% | Errors fixed, but two new proofs join the unchecked ones |
| Novelty and contribution | 65% | 73% | A tight result; MLF's role still unclear |
| Experimental validation | 50% | 57% | Scope stated honestly; still narrow |
| Writing and presentation | 50% | 53% | Abstract fixed; paper longer |
| Citation and literature quality | 80% | 85% | Missing strand added |
| Submission compliance | 30% | 30% | No venue, 40 pages, no disclosures, private repo |

**Five different things:**

| | Level | Comment |
|---|---|---|
| 1. Research idea maturity | 90% | The idea now has a sharp theorem behind it |
| 2. Research execution maturity | 70% | Theory strong; experiments narrow |
| 3. Manuscript maturity | 52% | Needs restructuring, not polishing |
| 4. Actual submission readiness | 32% | The hard blockers are unchanged |
| 5. Acceptance likelihood | See below | Depends on venue |

**By venue tier (heuristic estimates):**

| Tier | Manuscript readiness now | Acceptance likelihood now | After the full roadmap |
|---|---|---|---|
| Legitimate lower tier: workshop, regional IEEE conference | 80% | 65–75% | about 85% |
| Respectable mid tier: TMLR, JAIR, SaTML, Findings | 62% | 30–40%, probably after a major revision | 60–70% |
| Competitive top tier: NeurIPS, ICLR, ICML main track; S&P, USENIX Security | 40% | about 8% | 20–30% |

These figures are my expert-style estimates. They are not statistically validated. All of them assume the new proofs are correct.

---

## 5. Simulated peer review

### Reviewer 1 — technical

**Major strengths**
- Section 4 now ends in a tight statement: a lower bound for every policy and a rule that meets it, with the constant identified as a Fisher information.
- The capped attacker is a clean device. It bounds the likelihood ratio on every path, so the proof needs no tail estimate for the policy's rejections.
- The paper reports its free-text experiment, in which only 9% of reports reach their fact, and marks four results that fail a stricter test.

**Major concerns**
- The exact result needs the rule to know the horizon and the trusted source to refute without confirming. Without the first, a factor √2 is open. The paper says so, but the abstract's "attains" should not be read more widely.
- The pipeline claims hold only for templated reports. The free-text run was not repeated with a repaired extractor.
- The memory-level results are deterministic, so they test the code, not the theory.
- The rate rule needs ε and the refutation rate, and the paper gives no way to obtain them.

**Minor concerns**
- The capped attacker must see the responses to its own floods.
- The window's length depends on ε and ρ; nothing shows what a misjudged horizon costs.
- Notation is still reused across sections.

**Critical issues:** none that I can see in the proofs. I would ask the authors whether anyone else has checked them.

**Questions for the authors**
1. What does the windowed rule concede if the true horizon is half or twice the one it assumes?
2. Can the factor √2 be closed for a rule that does not know the horizon, or shown to be necessary?
3. With confirmations, is there a rule that uses the extra information and still resists banking?
4. With extraction keyed to known relations, what share of free-text reports reaches its fact?
5. How many pre-registered predictions were made in total, and how many failed?

**Recommendation: Major Revision.** The theory alone would be a minor revision.

### Reviewer 2 — novelty and literature

**Major strengths**
- The second-order term with matching bounds is a real result, not a reading of a known one.
- The paper remains candid that Theorem 1 is Le Cam's bound.

**Major concerns**
- The new result sits close to classical sequential analysis: likelihood-ratio caps, boundary crossing, and tests of power one. I would want the authors to show it is not a restatement of something there. The related-work section does not engage with that literature.
- MLF is still listed as a contribution, yet a dictionary, a counter and a blacklist match it, and retrieval beats it on two of three models for clean updates.
- Much of the motivation is drawn from 2026 preprints that have not been reviewed.

**Minor concerns**
- No table relates published defences to the policy classes analysed.

**Questions for the authors**
1. How does Proposition 4's boundary relate to known optimal boundaries for fixed-horizon sequential tests?
2. Is the ε/(1 − ε) rate of Corollary 1 stated in the on-off or disguise-attack literature?
3. What does MLF add that a blacklist with a repeat counter does not?

**Recommendation: Major Revision.** At a top-tier conference this is now borderline, where before I would have leaned to reject.

### Reviewer 3 — writing and presentation

**Major strengths**
- The abstract now states the contribution in 200 words.
- Figure 1 conveys the main idea, and Table 16 is a model of how to report comparisons.

**Major concerns**
- 40 pages in a two-column journal format, with one figure in the main text and 21 tables.
- Section 4 has ten formal results in about eight pages, with no table that lays them out.
- Section 6 has eleven subsections and narrates the order of the work.
- The appendices are written in a different register and describe mechanisms that were never evaluated.

**Minor concerns**
- "Held", "live", "late" and "both" are defined in captions, not in the text.
- The conclusion is one paragraph of about 530 words.

**Questions for the authors**
1. Which of the 21 tables does the argument need?
2. Can the new theorem and proposition be shown in one figure?

**Recommendation: Major Revision.**

### Consolidated editorial decision

**Major Revision** for a journal. For a selective conference the decision would still be reject with encouragement to resubmit, but closer than before. The reviewers agree that the theory is the paper's contribution and is now strong enough to carry it. They ask for an independent check of it, for MLF to be repositioned, and for the manuscript to be cut and reorganised.

---

## 6. The ten most important weaknesses

Ordered by effect on publication readiness. The second column shows where each stood in the first version.

| # | Was | Weakness | Where | Severity |
|---|---|---|---|---|
| 1 | 2 | Proofs and novelty have had no independent check, and the headline theory claim is now among them | §3–4 | Critical blocker |
| 2 | 1 | Pipeline results hold only for templated reports; the free-text failure is reported but not repaired | §6.4–6.10 | Major |
| 3 | 3 | MLF is a contribution in name but is tied by simple baselines and fills half the paper | §1, §5, App. A–F | Major |
| 4 | 4 | Narrow empirical base: one task family, about 80 reused questions, 7–9B models | §6 | Major |
| 5 | 7 | Presentation: 40 pages, one figure, ten formal results in a row, chronological Section 6 | Whole paper | Major |
| 6 | 8 | Published defences cited but not run; Mem0 and A-MEM rows uninformative | §2, §6.7 | Major |
| 7 | 9 | Nothing can be checked from outside; no AI-use, ethics or data statements | Repo, front matter | Blocker for submission, cheap to fix |
| 8 | 6 | The exact result needs a known horizon and refutation only; the rule needs ε | §4, §7 | Moderate |
| 9 | 5 | Most tables still lack intervals; the corrected analysis is post hoc | §6 | Moderate |
| 10 | 10 | Remaining small issues: reused symbols, one imprecise sentence in §4, long conclusion | §4, §8 | Minor |

**1. No independent check of proofs or novelty.**
- *Problem:* PLAN.md records that the proofs were drafted with an AI assistant and that nobody has checked them independently. Theorem 4 and Proposition 4 were written today, and the abstract now rests on them.
- *Why it matters:* An error in the capped-attacker argument, or an earlier paper containing it, would remove the paper's main claim. My check and the simulations agree with the proofs, but neither is independent of the tool that wrote them.
- *Resolution:* Both authors work each proof by hand, starting with these two. Then a reader with a probability background does. Search sequential analysis for the result.
- *Possible gain:* Technical quality +0.5 to +1; protects the novelty score.

**2. Free text.**
- *Problem:* Section 6.10 shows 9% of reworded reports reach their fact, so MLF with trust falls from 0.81 to 0.52.
- *Why it matters:* The paper's practical claims are about agents that read natural text.
- *Resolution:* An extraction that asks for the value of a known relation (E7b), pre-registered.
- *Possible gain:* Experimental design +1, external validity +1.5 if it works.

**3. MLF's role.**
- *Problem:* Contribution 3 is "MLF … with proofs", yet Table 4 has a dictionary at 0.75 against MLF's 0.57, Table 5 has repeat rules tying it, and Table 7 has the blacklist tying it.
- *Resolution:* Make MLF the instrument: one policy whose switch point the theory predicts. Move its model, proofs, pilot and walkthrough to a supplement or the repository.
- *Possible gain:* Structure +2, writing +1.

**4. Narrow empirical base.**
- *Resolution:* Finish E8. Run the campaign on the 32k context and on CounterFact with honest errors. Vary flood shape.
- *Possible gain:* Experimental design +1, results +0.5.

**5. Presentation.**
- *Problem:* The paper grew by two pages today.
- *Resolution:* The restructure in 3 removes about 16 pages. Add a figure for the new theorem and a table that lays out the ten results.
- *Possible gain:* Writing +1, structure +2.5, figures +2.5.

**6. Comparisons with published work.**
- *Resolution:* A table mapping each cited defence to the policy class that models it. Run a provenance cap and a signed vote as policies on the campaign streams.
- *Possible gain:* Comparative evaluation +1.5 to +2.

**7. Checkability and compliance.**
- *Resolution:* Public or anonymised artifact, a table of pre-registration commits, AI-use disclosure, ethics and data statements.
- *Possible gain:* Reproducibility +2.5 to +3, ethics +3.

**8. Conditions on the exact result.**
- *Problem:* A deployed memory rarely knows the number of rounds over which attacks will be counted.
- *Resolution:* Simulate the windowed rule with a misjudged horizon, and state the unknown-horizon question as open in the abstract's terms.
- *Possible gain:* Threat-model realism +0.5.

**9. Statistics.**
- *Resolution:* Intervals in the remaining tables and standard errors on the simulations.
- *Possible gain:* Statistical rigor +1.

**10. Small issues.**
- The Section 4 summary sentence that mixes two slacks.
- ρ, δ, ε, r, D, L reused.
- The conclusion's length.
- *Possible gain:* Technical quality +0.25.

---

## 7. Improvement roadmap

Effort is for two authors working part-time with Kaggle's 30 GPU-hours a week.

### Done on 2026-11-12

| Item | What was done |
|---|---|
| 1.1 Report E7 in the paper | Section 6.10, plus abstract, introduction, limitations and conclusion |
| 1.4 Fix confirmed errors | Four errors and two unsupported statements corrected |
| 2.3 Statistics, in part | 17 main comparisons by question, with intervals and Holm's correction |
| 2.6 Deployment mapping and threat model | One paragraph in Section 3.1 |
| 2.8 One further theorem | The second-order term, exactly, for a known horizon |
| 3.2 Abstract, in part | 200 words |
| 3.4 Notation, in part | σ no longer has two meanings |

### Phase 1 — critical research issues

**1.2 Independent proof audit** — P0
- *Why:* Weakness 1.
- *Steps:* Start with Theorem 4 and Proposition 4. Each author rewrites the proof without looking at the text, then compares. For Theorem 4, check three steps in particular: that the likelihood ratio is at most Γ√ℓ on every path, the use of Doob's inequality on Λ^θ, and the Taylor expansion of φ. Then do Corollary 1 and Theorems 2–3. Give Section 4 to one reader with a probability background.
- *Outcome:* A signed-off Section 4, or a list of repairs.
- *Improves:* Technical quality.
- *Effort:* 1–2 weeks elapsed. *Dependencies:* a willing reader. *Type:* checking.
- *Done when:* The reader's written comments are resolved.

**1.3 Human novelty check** — P0
- *Why:* The gap claim rests on an AI search, and the new result on none.
- *Steps:* Read the papers already cited as closest for any statement of Corollary 1 or Theorem 3. For the second-order term, search sequential analysis: fixed-horizon tests with a false-alarm budget, boundary-crossing probabilities, tests of power one. Ask one researcher in sequential testing or reputation systems.
- *Outcome:* Either the claim stands, or the paper cites what it finds and narrows its claim.
- *Improves:* Novelty, research gap.
- *Effort:* 4–6 days. *Type:* reading.
- *Done when:* A dated note in PLAN.md lists what was read and what was found.

**1.5 Decide the venue and MLF's role** — P0
- *Why:* Both decisions gate Phase 3.
- *Recommendation:* A journal without a page limit, and MLF as the instrument.
- *Effort:* 1 hour of discussion, plus checking your university's rules on venues.

### Phase 2 — research strengthening

**2.1 E7b: extract the value of a known relation** — P1
- *Why:* E7 failed at extraction, not at the update rule.
- *Steps:* Write the design and predictions in PLAN.md, commit and push. After the mapping step picks a known key, ask the model for the value of that relation in the sentence. Also ask the rewriter to keep the stated value, since 9% of rewrites changed it. Reuse E7's cached rewrites where they kept the value. Score with a copy of `e7_table.py` and rerun `e7_diagnose.py`.
- *Outcome:* Either free-text reports reach their keys and the campaign result carries over, or the paper reports a second, sharper limit.
- *Improves:* Experimental design, external validity.
- *Effort:* 3–5 days, about 4 GPU-hours. *Type:* coding and one experiment.
- *Done when:* The share reaching the right key and value is reported with an interval, whichever way it comes out.

**2.2 Finish and score E8** — P1
- *Steps:* Download the results when the run ends, write `e8_table.py`, score against the registered predictions, add one table and its rows in Table 16.
- *Effort:* 1–2 days. *Dependencies:* the run completing within quota.

**2.3 Statistics, the rest** — P1
- *Steps:* Bootstrap intervals over questions in Tables 3–7 and 9, which Table 16 does not cover. Standard errors on Table 14 and on the simulated numbers in Section 4.
- *Effort:* 2–3 days, CPU only.
- *Done when:* Every table that carries a claim has an interval.

**2.4 Widen the evidence** — P1
- *Steps:* Run the plain and honest-error campaigns on the 32k context, which has a different set of questions. Run honest errors on CounterFact. Add one campaign with interleaved floods of mixed size.
- *Effort:* 1–2 weeks of quota. *Type:* experiments, pre-registered.
- *Done when:* The headline result is reported on at least three disjoint question sets.

**2.5 Published defences as policies** — P1
- *Steps:* Implement a provenance cap, a signed majority vote and a credibility score as dictionary policies. Replay them on the campaign streams, and run answers for one condition. Add the mapping table.
- *Effort:* 4–6 days. *Type:* coding, light GPU.

**2.7 Diagonal audit of published memories** — P2, optional, highest upside
- *Why:* It would turn Theorem 1 into a measurement that others can repeat.
- *Steps:* For Mem0, A-MEM and one more system, feed n = 1 to 15 identical reports as an attack and as a change, and read the stored state directly. Plot adaptation delay against attack budget on Figure 1's axes.
- *Effort:* 1–2 weeks. *Type:* coding and experiments, pre-registered.

**2.9 What the window costs when the horizon is wrong** — P1, new
- *Why:* Reviewer 1's first question, and it is cheap.
- *Steps:* Simulate the rule of Proposition 4 when the true horizon is 0.5, 0.75, 1.5 and 2 times the assumed one. Report attacks conceded and honest floods rejected beside the rate rule without a window.
- *Effort:* half a day, CPU only. *Type:* coding.
- *Done when:* One short table or two sentences in Section 4.

**2.10 The unknown-horizon case** — P2, optional
- *Why:* It would close the remaining factor √2 and is the natural next theorem.
- *Options:* Show that every rule with a finite expected number of honest rejections over an unbounded lifetime concedes the factor √2 at infinitely many horizons, or find a rule that avoids it.
- *Effort:* 1–3 weeks, uncertain. *Type:* theory.

### Phase 3 — manuscript improvement

**3.1 Restructure around the theory** — P1
- *Steps:* Contributions become: the duality reading, the record theory with its exact second-order term, and a pre-registered evaluation. MLF becomes a two-page section on the instrument. Appendices A–F move to a supplement.
- *Effort:* 1 week. *Dependencies:* 1.5.
- *Done when:* The main text fits the venue and no listed contribution is tied by a baseline.

**3.2 Introduction and figures** — P1
- *Steps:* A first-page schematic of the two worlds. A figure of attacks conceded against rounds for the capped attacker's lower bound, the windowed rule and the rate rule without a window. One table of the ten results in Section 4: what is assumed, what is shown. One table of rule against attacker model.
- *Effort:* 4–5 days.

**3.3 Rewrite Section 6 by claim** — P2
- *Steps:* One subsection per claim. Move the chronology and the bug history to an appendix. Add a scorecard of every pre-registered prediction.
- *Effort:* 1 week.

**3.4 Notation, the rest** — P2
- *Steps:* One notation table. Rename ρ, δ, ε, r, D and L where they collide. Fix the Section 4 summary sentence.
- *Effort:* 1 day.

**3.5 Tables written by the scorers** — P2
- *Steps:* Each scorer writes a `.tex` file that the paper inputs; a script recomputes every number in the abstract, introduction and conclusion.
- *Effort:* 3–4 days.

### Phase 4 — publication preparation

**4.1 Artifact** — P0 for submission
- *Steps:* Open the repository or make an anonymised copy. Include the cached calls, a table of pre-registration commit hashes, and one command per table.
- *Effort:* 2–3 days.

**4.2 Disclosures** — P0 for submission
- *Steps:* Read the venue's policy on AI assistance and write what it requires. Add a short ethics paragraph on dual use and a data and licence statement.
- *Effort:* half a day.

**4.3 Formatting** — P3
- *Steps:* Venue template, BibTeX with DOIs, rebuild the arXiv package.
- *Effort:* 1–2 days.

**4.4 Outside readers** — P1
- *Steps:* Two readers, one for theory and one for presentation, before the university version in March.
- *Effort:* 2 weeks elapsed.

---

## 8. Score forecast

| Metric | First version | Now | After P0 | After P0 + P1 | After all tasks |
|---|---|---|---|---|---|
| Overall Research Quality | 65 | 70 | 72 | 78 | 81 |
| Technical Quality | 76 | 79 | 84 | 85 | 86 |
| Novelty | 68 | 73 | 73 | 74 | 78 |
| Methodology | 63 | 73 | 74 | 79 | 80 |
| Experiments | 58 | 62 | 62 | 71 | 74 |
| Writing | 60 | 62 | 63 | 73 | 79 |
| Publication Readiness | 55% | 62% | 70% | 82% | 90% |

**Assumptions behind each column:**
- *After P0:* The proof audit finds nothing serious, the novelty check finds no prior statement, and the disclosures and artifact exist. Technical quality rises because it is then independently confirmed.
- *After P0 + P1:* E8 completes, E7b gives a usable result in either direction, the remaining tables get intervals, and the restructure is done.
- *After all:* The diagonal audit or the unknown-horizon theorem succeeds. Novelty moves again only here.

**What could lower the forecast:**
- An error in the new Theorem 4 would return novelty to about 68 and cost about 4 points of technical quality. The earlier, weaker bound would still stand.
- Prior work containing the second-order term would cost about 6 points of novelty; prior work containing Theorem 3 as well, about 12.
- If E7b fails, experiments stay near 64.

**On your target of novelty 8–9.** The parameter is at 7.5 now, up from 6.5, and the composite at 73. Reaching 8 needs the result to survive the audit and the literature check, and one more of: the unknown-horizon case, a theorem for shared channels, or the diagonal audit. A 9 would need a result that holds outside the stylized model.

---

## 9. Venue recommendations

I have not checked any deadline, page limit or fee. Check each, and your university's rules on recognised venues, before choosing.

**Ambitious**
- **NeurIPS, ICLR or ICML main track.** Fits the topic, and the tight result makes it more plausible than before. Needs a 9–10 page main text, a stronger model, natural-text input and probably the diagonal audit.
- **IEEE S&P, USENIX Security, ACM CCS.** These venues expect real attacks reproduced on real systems, which the paper does not have.

**Realistic**
- **TMLR.** No page limit, and its criteria are whether the claims are supported and of interest to some readers. Pre-registered runs with reported failures suit it. Still my first recommendation.
- **JAIR.** Accepts long papers that combine theory and experiment.
- **IEEE SaTML.** A selective venue for trustworthy machine learning that values formal treatment of security questions. A better fit now that the paper has a sharp theorem.
- **ACL, EMNLP or their Findings.** Agent memory is in scope; the theory would need to be compressed.

**Safer**
- **A workshop at a major conference** on agent memory or AI security. Usually non-archival, so a journal version can follow.
- **An arXiv preprint** once the proof audit is done, to establish priority for the second-order result.

**Venues to avoid.** Be wary of any venue that promises acceptance in days, solicits you by email, charges a fee without indexing in Scopus or Web of Science, or holds a "conference" whose proceedings do not appear in IEEE Xplore, the ACM Digital Library, PMLR or the ACL Anthology. Check the publisher against COPE membership and the journal against DOAJ. Check that a journal's website is the real one, since well-known titles are sometimes cloned.

**Further research or manuscript work?** Both. Roughly 35% of the remaining work is research (E7b, E8, the remaining statistics, baselines) and 65% is checking and rewriting.

---

## 10. Dashboard

| | First version | Now |
|---|---|---|
| Overall Research Quality | 65/100 | **70/100** |
| Technical Quality | 76/100 | **79/100** |
| Novelty | 68/100 | **73/100** |
| Methodological Rigor | 63/100 | **73/100** |
| Experimental Validation | 58/100 | **62/100** |
| Academic Writing | 60/100 | **62/100** |
| Publication Readiness | 55% (solid journal); 35% (top tier) | **62%** (solid journal); 40% (top tier) |

| | |
|---|---|
| Current research stage | Developed research in a manuscript draft; not submission ready |
| Most serious weakness | The paper's headline theory claim, like every proof in it, has been checked by no one but the tool that wrote it |
| Most valuable strength | An exact second-order result with matching bounds, in a paper that reports its own failed experiment and weakened claims |
| Biggest opportunity | Reorganise around the theory with MLF as the instrument, and repair free-text extraction |
| Most important next action | The independent proof audit, starting with Theorem 4 and Proposition 4 |
| Recommended target | A journal without a page limit that judges support for claims (TMLR or JAIR class); SaTML as the selective option |
| Estimated work remaining | 9–13 weeks part-time; the remaining P0 items are 2–3 weeks |
| Final reviewer verdict | **Major revision.** Publishable at a solid venue after the roadmap. A top-tier venue is now a reasonable ambition if the new result survives checking |
