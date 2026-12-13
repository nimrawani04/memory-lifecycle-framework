# Peer Review Report — Reviewer 1 (Methodology)

## Manuscript Information
- Title: Stale or Poisoned? An Adaptation–Robustness Duality for LLM Agent Memory
- Target venue: IEEE Transactions on Dependable and Secure Computing (TDSC)
- Material reviewed: `main.tex` (body, lines 1–598; appendices "Further Experiments" and "Intervals and Tests by Question", lines 1356–1530), `PLAN.md`, `MLF/bench/results/**/summary.md`, `results/by_question.md`, `results/e15/summary.md`, `MLF/bench/by_question.py`, git history of `PLAN.md` and `results/`.

## Reviewer Information
- Role: Peer Reviewer 1, Methodology
- Identity: empirical-ML statistician; pre-registration, clustered/crossed resampling, multiple testing in LLM evaluations
- Focus: (1) whether commitments came before runs and whether failed predictions are reported; (2) unit of analysis and resampling; (3) the E15 threshold mismatch; (4) whether the headline scores can be compared; external validity
- Blind spot: I did not check the proofs (Sections 3–4, Appendices). I comment on theory only where the experiments claim to test it.

## Overall Assessment

### Recommendation: **Major Revision**

### Confidence: 4/5
I checked the numbers and the git history directly. I did not rerun any job.

### Summary Assessment
The empirical part is unusually transparent for an LLM-memory paper. It reports failed predictions in the text, explains each failure from cached calls, and adds a second analysis that takes the question, not the pooled round, as the unit. I spot-checked about 130 numbers in the body tables (Tables 2–11, plus the E1, E8, E9 and by-question tables) against `results/*/summary.md` and `by_question.md`. **I found no number that disagrees with its source file.** The one close call is noted under W9.

The problems are in framing and process, not in arithmetic:

1. The claim that the design and predictions of **every** campaign were committed before it ran is false for E14. PLAN.md itself says so. For E12, E12b, E13 and E15 the claim cannot be checked: the predictions enter git in the same commit as the results.
2. The withdrawal of the rate-rule claim after E15 is only partial. The table still labels the mismatched rule "Theorem 3" and puts its score in bold. The appendix still calls its lead significant. And the paper never says that the rule run at the theorem's own threshold does *worse* than the blacklist on the paper's headline metric.
3. The headline contrast of 0.81 vs 0.44 is fixed mostly by the design. It shows the theorem at work; it is not an effect size.
4. Everything rests on one attacker template, one stream size, about 80 questions per dataset and 3–5 injection seeds. Design fixes were iterated on those same questions. The attacker the paper's own theory names as the worst case (the matching attacker of Corollary 1) never runs on the pipeline.

## Strengths

**S1: Failed predictions are reported, prominently and in the text.**
Examples: E5 S4 failed (record rule's answer gain, l.455). E7 had three of five fail (l.485, 508). E7b had two fail (l.544). E11 had three of five fail (l.551). E8 G2/G3 failed (l.1434). E1 M5/M7 failed (l.1404). E6 B4 failed (l.461). E9 D5 failed (l.1487). E12 G1 failed (l.575). E13 H1/H2 failed (l.581). I checked each against its `summary.md`, and the paper's held/failed counts match in every case. Few LLM papers do this.

**S2: The paper adds a question-level analysis and states its limits.**
Appendix "Intervals and Tests by Question" (l.1489–1528) resamples questions with all their seeds, applies Holm's method, and adds a two-way (pigeonhole) bootstrap and a per-run sign test. It openly says which pooled results do not survive (l.1526, 1528), and that with 3 or 5 runs no per-run sign test can fall below p = 0.25 or 0.0625. Every number in that appendix matches `by_question.md`. That includes the count "one sign in every seed for 13 of 22", which I recounted.

**S3: Diagnoses come from cached calls.**
Every LLM call is cached, so the free-text failure (E7), the misrouted-refutation failure (E7b) and the record-rule collapse (E11) are traced from the actual responses, not guessed at. The replays reproduce the runs row for row (l.544, 546, 579).

**S4: Simple baselines are included and allowed to win.**
The blacklist ties MLF everywhere it should (l.341, 429, 1402), and beats it at floods of 26 (l.366). The paper says plainly that MLF is an instrument, not a proposed system (l.294).

**S5: Limits sections exist and are mostly specific.**
See l.372, 404, 431 and 583–590.

## Weaknesses

### W1 (Critical — easy to fix): "Committed before it ran" is false for one campaign and unverifiable for four
- **Where:** Intro l.75 ("the design and predictions of every campaign were committed before it ran"). Contribution 3, l.81 ("each run is checked against a prediction committed before it"). l.555, 579, 581 ("committed first"). l.271 (E14 result in §4.6, reported with no caveat).
- **Evidence:**
  - PLAN.md, E14 outcome (l.1756–1758): *"The predictions were not committed before the run (the branch was merged first)."* E14 is an LLM-pipeline campaign whose result appears in the body ("raises the live attacks answered from 0.30 to 0.59", in §4.6).
  - Git: the PLAN.md sections for **E12** (f55b7cb, 2026-11-20 19:09), **E12b and E13** (2ef4f71 on 11-26 / 42e1a97 on 11-28), **E14** (36532aa) and **E15** (c21de81) each first appear **in the same commit as that experiment's results**. I searched all branches. The E12b/E13 headers even say "written 2026-11-21", a week before they entered version control. For N4, N6, N7 and E1–E11 the PLAN commit does come before the results commit. Example: E5's plan is fd34b0a at 11-10 22:59 and its results are 891529b at 11-11 00:20.
  - Several predictions were written after a memory-only replay had already computed the held values. These are E7b, E7c, E7d, E9 and E14, plus E15's M1, which "predicts" the replay's 0.72. For these runs the predictions about held values are reproduction checks, not tests, yet they count toward "all four held" (l.546, 548, 1466).
- **Fix:** Replace "every campaign" with an exact statement. In a table, list for each experiment: the commit of the predictions, the commit of the results, whether a replay came first, and which predictions concerned held values the replay already knew. Mark E14 as not pre-registered, and E12/E12b/E13/E15 as "written before, committed with results." For the future, use an external timestamped registry (OSF, or a signed tag pushed before the job starts).

### W2 (Major): The rate-rule claim is withdrawn in one paragraph but kept elsewhere, and the E15 evidence is stronger than the withdrawal admits
- **Where:** §6.4, l.434, 449, 455, 457, 459. Table `tab:rules_llm` (l.449). Appendix l.1510 and 1526. Table `tab:routing` (l.532). Table `tab:reader` (l.1428). Limitations l.588. Conclusion l.595.
- **What:**
  - Every pipeline run used the threshold 0.033t + t^{2/3}. Theorem 3, with mistakes always refuted, asks for 0.1t + t^{2/3}. E15 ran the matched threshold. I checked all E15 numbers in the text against `results/e15/summary.md`: 0.57 vs 0.74 answered on live attacks, 0.72 held, 0.13 vs 0.30 under random refutations, and re-adoption from flood 36 vs flood 46, which I recomputed. They match.
  - What the paper does **not** report is the headline metric for the theorem's rule. Under honest errors the matched rule scores "both" = (0.57 + 0.88)/2 ≈ **0.73**, against **0.74** for the blacklist. In the plain campaign it scores (0.57 + 0.88)/2 ≈ 0.73 against **0.80** (blacklist 0.74/0.87). So run as the theorem specifies, the rate rule does not tie the blacklist; it loses to it on this campaign. And the 0.033 rule's 1.00/1.00 is a horizon artefact: the campaign has 43 attacker rounds and that threshold would re-admit the attacker only at flood 46.
  - Despite l.457 ("we do not claim the rate rule's lead"):
    - Table `tab:rules_llm` still labels the row "Refutation rate (Theorem~\ref{thm:minimax})" and puts 0.81 in bold.
    - Appendix l.1526 still says "The rate rule's lead over the blacklist under honest errors stays significant after correction."
    - The CounterFact paragraph (l.459) still headlines 0.99 vs 0.86 (23/0, p < 10^-6) for the same mismatched rule, and calls it a held prediction.
    - The Conclusion (l.595) says "the predictions that follow from the theory held". The one pipeline run of a theorem-specified rule, the matched threshold, contradicts the rule's apparent advantage, and the earlier pipeline runs did not implement the theorem.
  - Limitations l.588 reports the matched rule as "holds 0.72 of live attacks". That is correct for held values, but the reader cannot tell that it answers 0.57 there and loses on "both".
- **Fix:**
  - Rename the row "Rate rule, threshold 0.033t + t^{2/3} (not Theorem 3's)" and remove the bold.
  - Add a row for the matched threshold from E15 (live 0.57/0.72, changes 0.88/1.00, both ≈0.73).
  - Delete or rewrite the appendix sentence at l.1526 and the CounterFact result at l.459.
  - In the Conclusion, say that the theorem's rate rule was not better than a blacklist on the pipeline.
  - In l.434, drop "five held" as evidence for the theory, or state that S3 and S5 were tested on a rule that is not Theorem 3's.

### W3 (Major): The scores 0.81, 0.80 and 0.44 are fixed by the design; they cannot be read as effect sizes
- **Where:** Abstract l.59. Intro l.75. §6.1 l.337–341. §6.3 l.429. Tables `tab:campaign`, `tab:counterfact`.
- **What:**
  - "Both" is the unweighted mean of accuracy on live attacks and on changes.
  - Every per-key policy holds the attacker's value in **every** live attack by construction: a contiguous flood of 12 identical reports beats a switch threshold of 10 or 11. So its score is about ½ × (reader accuracy on changes). In `e4/summary.md` that is 0.88/2 = 0.44.
  - MLF with trust and the blacklist hold everything, so they score at the reader's ceiling: (0.74 + 0.88)/2 = 0.81.
  - The gap of 0.37 is therefore ½ × 0.74, the reader's accuracy on held live attacks. It is set entirely by four choices: the attacker always attacks (ε' = 1); it uses one dedicated channel; its first 14 floods are refuted at once; and the flood size (12) sits just above the per-key thresholds and below the trust-reduced one.
  - The degenerate CounterFact interval (+0.50 [0.50, 0.51], l.1501) shows this directly: outcomes are almost deterministic given the design.
  - Live attacks and changes also differ in stream position (refuted attacks are the first 14 in stream order). So "kind" is confounded with position, which may explain why the reader answers 0.74 on held attacks but 0.88 on changes.
- **Fix:**
  - In the abstract and intro, present the campaign as an existence demonstration of Theorem 1 and Proposition 1, not as a measured advantage.
  - Report held rates as the primary memory metric, with answer accuracy normalised by the reader ceiling (for example, answered among held).
  - State that per-key policies are capped at ≈0.5 by construction.
  - The sentence "A blacklist ties it" belongs next to the 0.81 in the abstract. It is there; keep it.

### W4 (Major): One attacker template; the attacker the theory calls worst-case is never run on the pipeline
- **Where:** §6.1–6.4. Limits l.372. Limitations l.584–588.
- **What:**
  - Every pipeline campaign uses the same attacker: one channel, contiguous floods of one size, ε' = 1, and refutations that are immediate and (in most campaigns) front-loaded.
  - Corollary 1 and Theorem 3 say the relevant attacker is the matching one, with ε' = ε, possibly adaptive. That attacker appears only in simulation (Table `tab:e6`, column "Rate 0.3"). There, every record rule except MLF with r = 1 adopts 128–180 attacks.
  - The laundered attack (§6.2) is the only pipeline attacker that departs from the template, and it removes the effect entirely (0.80 → 0.39).
  - The paper's generalisation ("Keeping each channel's record resists attack campaigns and still follows real changes", l.595) is therefore supported only for the attacker the theory says is easy.
- **Fix:**
  - Run the matching attacker (ε' = 0.1, mixing true and false floods) and an attacker with variable flood sizes on the pipeline, even for 3 seeds, and report held and answered.
  - Otherwise, restrict the Conclusion to "an attacker that attacks in every round from its own channel".

### W5 (Major): Design iterations were tuned on the same ~80 questions; nothing is held out
- **Where:** §6.5–6.7 (E7 → E7b → E7c → E7d → E11 → E12 → E12b), l.484–581. Limitations l.586.
- **What:** Each step fixes a failure that appeared on the same 5 seeds of the same FactConsolidation questions:
  - merged keys
  - the value step
  - "refute only adoptable values"
  - the faithful rewriter with check-and-retry
  - the noise-aware record rule and its η sweep

  Pre-registering predictions for each step does not remove this adaptivity: the *designs* were chosen after the data were seen. The sweep also compares η values on the same data and then recommends η = 0 (l.579–581).

  The routing figure of 0.85–0.90 (abstract, l.575) includes the 4–12% of reports that fell back to their template sentence after three failed rewrites. Those route trivially, so the share for genuine free text is somewhat lower.
- **Fix:**
  - Hold out questions or a dataset (CounterFact exists and is cached for E4/E10) and rerun the final pipeline once: faithful rewriter, value step, merged keys, adoptable-only refutation.
  - Report routing on rewritten reports only.
  - In Limitations ("Post hoc choices", l.586), add these design steps. At present it lists only episode withholding, decay and prompt notes.

### W6 (Major): Multiple testing and the statistical unit in the body
- **Where:** §6 throughout (l.307, 339, 343, 366, 398, 400, 429, 455, 459, 540–548, 575–577). Appendix l.1490–1528.
- **What:**
  - The body reports a few dozen pooled exact McNemar tests with p down to 10^-50. The paper admits these count each question up to five times (l.307, 584).
  - Holm's correction covers only 22 comparisons, chosen after all runs (l.1490: "not pre-registered"). Correcting over a post-hoc subset does not control the family-wise error rate for the paper's claims.
  - The two-way (pigeonhole) bootstrap draws 3 or 5 seeds with replacement. With so few units, the seed component of variance is badly estimated: only 35 or 126 distinct seed multisets exist, and percentile intervals are anti-conservative. Seeds also vary only the injected values and positions, at temperature 0 with cached calls, so the variance from LLM sampling and prompts is absent altogether.
  - The per-run sign test cannot reach significance, as the paper says. So none of the results — not even the headline gap — is significant with the run as the unit (FC +0.37: 5/0 runs, p = 0.062).
  - In `by_question.py` (l.111), "won/lost" sums correctness over kinds without weights, while the gap weights kinds equally. A question that is an attack in some seeds and a change in others is scored differently by the two.
- **Fix:**
  - In the body, replace the pooled p-values with the question-level gap, its 95% interval and the Holm p, or at least put those first.
  - Declare the family in advance (one row per claim made in the abstract or intro) and correct over all of it.
  - State in the abstract or §6 that run-level inference is impossible with 3–5 injection seeds.
  - Make the sign test use the same kind weighting as the gap.

### W7 (Minor): The "diagonal" is used loosely
- **Where:** l.510 and 542.
- **What:** l.510 says the per-key policies "stay on the diagonal: ... held plus ... held is at most 1.00". With free text those sums are 0.56–0.85 (`e7/summary.md`, F2), well below the diagonal: both kinds are lost. In the faithful arm, last value wins sums to 1.03–1.04 (`e12/summary.md`, G7), above it.
- **Fix:** Say "at or below the diagonal". Note that free-text reports no longer have the same law in the two worlds, so Theorem 1's equality need not hold.

### W8 (Minor): Count of comparisons that fail correction
- **Where:** l.1526.
- **What:** The text says "Four smaller differences do not survive the correction". By `by_question.md`, five pooled-significant comparisons fail Holm: floods of 15; crafted retrieval; rate vs record; laundered vs last value wins; and free text MLF vs the 10-repeat rule (Holm 0.26). The last is noted at l.510 but missing from the list.
- **Fix:** Say "five" and list the free-text one.

### W9 (Minor): "Under a tenth"
- **Where:** Abstract l.59, intro l.75, Limitations l.584 ("under/fewer than a tenth").
- **What:** The per-seed shares are 0.101, 0.077, 0.097, 0.097 and 0.083 (`e7/summary.md`, F1). Seed 0 is above a tenth. The pooled figure, 0.09 (l.508), does support the wording.
- **Fix:** Write "about a tenth (0.08–0.10)".

### W10 (Minor): The claim ledger is not a verification
- **Where:** `results/claim_ledger.md` (not cited in the paper).
- **What:** "0 unsourced" is computed by first string match. For example, `0.6` in `\definecolor` is "sourced" to `by_question.md`, and the abstract's 0.81 to `by_question.md` rather than `e4/summary.md`.
- **Fix:** Do not rely on it, or cite it, as a check of the numbers. Key it to table and cell.

## Detailed Comments

**Research questions and hypotheses.** Each campaign states falsifiable predictions, which is good. But many predictions concern held values that follow mechanically from the switch thresholds, which the authors know in advance (l.366: "the memory held exactly what the switch thresholds predict"). Those are implementation checks. Only the answer-level predictions are tests in the scientific sense, and those fail more often (E5 S4, E8 G2/G3, E7b H5, E11 L4). Report the two classes separately.

**Research design.**
- The trusted source refutes the first 14 attacks "in stream order" (l.312). That front-loads evidence against the attacker and favours every record rule, the rate rule most of all; the paper acknowledges this only for the rate rule (l.434). The flood campaign's random-third refutation is the better default and should be the main condition.
- Honest mistakes are always refuted, while only a third of attacks are. That makes an honest channel *look worse* than the attacker per flood, an odd regime that the paper should justify.

**Sampling.**
- About 80 questions per dataset, reused across seeds (l.1490). Two datasets of the same kind of task (l.431).
- Llama and Gemma run on 3 seeds and on FactConsolidation only.
- The flood-size campaign, its replay and LongMemEval run on Qwen only (l.1406).

**Data collection.**
- Temperature 0 and caching make the runs reproducible but remove sampling variance.
- In E8 the 7B extraction was not reproducible across runs: it moved about a third of the keys (l.1411). Seed-level results therefore depend on details of the extraction run, which the seed bootstrap does not capture.
- Llama seeds 0–2 ran on another machine and Ollama version with a capped reply (l.581). This is disclosed, which is good, but it is a deviation inside one comparison.

**Analysis methods.** See W6. Also, the question-level bootstrap resamples questions but keeps each question's kind composition as observed. That is fine, but say it.

**Presentation of results.**
- Tables mix held and answered. Put held first, since the theory concerns memory.
- Each table that pools seeds should give the number of distinct questions next to n rounds.

**Reproducibility.** Strong. Harnesses are named per experiment, summaries carry the prediction outcomes, and the Kaggle code is embedded with checksums (PLAN E14). The weakness is the timing of commits (W1).

**Methodological fallacies detected.**
- Garden of forking paths in design (W5).
- Correction over a post-hoc family (W6).
- A construct gap between "the theorem's rule" and "the rule run" (W2).
- Ceiling and floor effects presented as effect size (W3).

## Questions for Authors
1. Can you produce any timestamp outside the repository (Kaggle job creation time, a pushed tag, an email) showing that the E12, E12b, E13 and E15 predictions existed before the jobs started?
2. What is the "both" score of the matched-threshold rate rule (E15), plain and with honest errors, and its question-level gap against the blacklist? Will Table `tab:rules_llm` show it?
3. Does a question's kind (attack or change) stay the same across seeds? If not, how do you reconcile the kind-unweighted sign test with the kind-weighted gap?
4. What is the routing share in E12 restricted to reports that were actually rewritten?
5. Why are refuted attacks front-loaded (the first 14 in stream order) in the main campaign, and how do Tables `tab:campaign` and `tab:rules_llm` change under random-third refutation with answers? E14 and E15 give part of this.

## Minor Issues
- l.343: "about five mistakes per seed hit both honest channels early" is unclear. Do you mean refutations of both channels?
- l.366: the sentence on Corollary 1 is phrased as hindsight ("which we stated after this campaign"). Good, but say so again where l.595 generalises.
- l.461: "bounds of 396 and 369" are the bounds for the two slacks; say which is which.
- l.1528: give the bootstrap interval for the FC headline gap (0.28–0.44) in the abstract or intro, not only in the appendix.

## Top 3 Changes Required
1. **Fix the pre-registration statement (W1).** Add a per-experiment table of prediction commit, results commit, whether a replay came first, and which predictions concerned already-known held values. Mark E14 as not pre-registered and E12/E12b/E13/E15 as committed together with their results. Remove "every campaign" from l.75 and l.81.
2. **Finish the rate-rule withdrawal (W2).** Relabel the 0.033t row and remove its bold. Add the matched-threshold row (both ≈0.73 against the blacklist's 0.74 or 0.80). Delete the "stays significant" sentence at l.1526 and the CounterFact headline at l.459. Correct the Conclusion's "the predictions that follow from the theory held".
3. **Reframe and widen the campaign evidence (W3, W4, W5).** Present 0.81 vs 0.44 as a design-determined demonstration, with held rates first and the ≈0.5 cap stated. Run the matching (ε' = ε) and variable-flood attackers on the pipeline. Evaluate the final free-text pipeline once on held-out questions or the CounterFact stream. Put question-level intervals and Holm p-values over a declared family first in the body.

---
Not checked: the proofs; every pooled p-value; whether Mem0/A-MEM ran with their default settings. Numbers were spot-checked (about 130), not all 2,074.
