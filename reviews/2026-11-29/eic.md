# Peer Review Report

## Manuscript Information
- **Title**: Stale or Poisoned? An Adaptation--Robustness Duality for LLM Agent Memory
- **Manuscript ID**: n/a
- **Review Date**: 2026-11-29
- **Review Round**: Round 1

---

## Reviewer Information

### Reviewer Role
Journal-Fit Reviewer (EIC seat)

### Reviewer Identity
Senior security researcher with TDSC editorial experience; adversarial ML and data-pipeline robustness.

### Review Focus
(1) Whether reading Le Cam's two-point bound for agent memory is a contribution or a restatement, and whether "duality" overstates it. (2) Whether the security claim is actionable for TDSC readers under the stated threat model. (3) Length and balance for TDSC. Proof details and statistics are outside this seat's remit.

---

## Overall Assessment

### Recommendation
- [x] **Major Revision**

### Confidence Score
4 (high on venue fit, framing and threat model; I did not check the proofs or the statistics)

### Calibration Status
`NOT_CALIBRATED`

### Summary Assessment
The paper argues that keeping agent memory current and keeping it safe from poisoning are one problem. When an attack and a real change produce reports with the same law, every policy adopts a planted value exactly when it would adopt a real change (Thm 1). The paper then studies the one signal it says breaks the tie, a channel's record of refutations by a trusted source. That section gives a lifetime bound, an ε/(1−ε) limit for any record, a likelihood-ratio rule for a fixed attacker, a refutation-rate test against an adaptive attacker, and a matching second-order term √(ℓ ln ℓ / I). It then runs pre-committed campaigns on a 7B-model pipeline.

The headline framing oversells the weakest part. Theorem 1 is a three-line total-variation argument. The authors themselves call it "standard", and a 2026 preprint (CAPTURE) already proved it for agent memory in one-shot form. Calling it a "duality" and saying "we show that these are one problem" claims more than the result gives. The genuinely new material, the record and adaptive-attacker results in §4, is buried behind that framing.

For TDSC, the threat model leaves out the dominant real-world vector, writes through an honest channel (MINJA-style). The paper's own experiment shows that this vector erases every record defence (0.80 to 0.39). The practical upshot is also weak: a blacklist ties the paper's system everywhere it matters. The reporting is unusually honest. The paper is roughly 2.5 times the length a TDSC regular paper should be.

Major revision: reframe around §4, make the threat model and channel granularity explicit and deployable, and cut to TDSC length.

---

## Strengths

### S1: Unusually candid reporting of failed predictions and negative results
The paper reports which pre-committed predictions failed (for example "Two predictions held and three failed", §6.6, line 485). It discloses that the rate rule was run with the wrong threshold and withdraws the claim (line 457). It also reports that a blacklist ties its system (lines 341, 429). This is rare and strengthens credibility.
**Evidence Anchor**: text: §6.4 line 457 "So we do not claim the rate rule's lead in Table~\ref{tab:rules_llm}."

### S2: The adaptive-attacker analysis is a real contribution
Theorem 5 (minimax), Theorem 6 (lower bound) and Proposition 8 (known horizon) together give a first-order limit of ε/(1−ε) and a second-order term √(ℓ ln ℓ / I). The second-order term has matching upper and lower bounds when the source only refutes. Table 2 (rules × attackers) turns this into a design map that security readers can use. I have not checked the proofs. If they hold, this is the paper's TDSC-worthy core.
**Evidence Anchor**: equation: Eq. (8) and Eq. (9), §4.4 lines 220–240 — the term $\sqrt{\ell \ln \ell / I}$

### S3: The signal-value table is a useful design lens
Table 1 asks two questions of each signal: how much it separates the two worlds (δ_n), and whether the attacker can erase it. This is a clean, actionable way to tell a practitioner why repetition and corroboration do not help but trusted re-confirmation does.
**Evidence Anchor**: table: Table 1 (line 128–146) — column "Attacker can erase it?"

### S4: The threat model states what defeats the method, and the laundered attack is measured
The paper does not hide the honest-channel attack: it scopes it out, then measures it and reports the collapse.
**Evidence Anchor**: text: §3.1 line 101 "Out of scope are an attacker that writes through an honest channel, which defeats every guarantee below"

---

## Weaknesses

### W1: "Duality" and "one problem" overstate a standard two-point bound
**Problem**: The title says "Duality" (line 47), contribution 1 says "the stale--poisoned duality" (line 79), and the abstract opens "we show that these are one problem" (line 59). Yet the theorem itself is titled "Stale--poisoned trade-off" (line 109) and is admitted to be "standard" (line 121). There is no dual problem, dual variable or duality gap. The statement is an indistinguishability, or trade-off, bound: for any event measurable on the first n reports, the probabilities differ by at most TV. The "one problem" claim holds only when δ_n = 0. The paper's own §4 exists because, with a channel record, the two problems are separable up to a rate. So the opening sentence of the abstract is contradicted by the paper's main constructive content.
**Evidence Anchor**: text: Abstract line 59 "An agent's memory must follow real changes and resist false reports; we show that these are one problem."
**Why it matters**: An informed TDSC reviewer who reads "duality" will expect a nontrivial structural result. Finding a three-line Le Cam argument will cost the paper credibility on its first page. That is the single biggest framing risk.
**Suggestion**: Retitle along the lines of "Stale or Poisoned? Indistinguishability Limits and Record-Based Defences for LLM Agent Memory". Replace "duality" everywhere with "trade-off" or "indistinguishability limit". Restate the abstract's first claim conditionally: "when an attack can mimic a real change, no policy can tell them apart". Demote Thm 1 to a Lemma or Observation that motivates §4.
**Severity**: Major
**Confidence**: 5 — core expertise: security framing of statistical limits

### W2: The claimed novelty of Thm 1 over CAPTURE ("sequential form") is thin
**Problem**: The paper credits CAPTURE with "its one-shot form" and claims the "sequential form, for a stopping time" (lines 69, 121, 123). But the proof (line 118) just fixes n and applies the TV bound to the event {τ_B ≤ n}, which is a function of the first n reports. Nothing stopping-time-specific is used: no optional stopping, no Wald identity, no sequential test theory. Extending a one-shot TV bound to "decision made by time n" is immediate. "Which is what lets a record built over many reports be analysed" (line 69) is also not borne out. §4's results rest on their own arguments (likelihood ratios, binomial tail bounds, change of measure), not on Thm 1.
**Evidence Anchor**: text: §3 line 121 "Theorem~\ref{thm:duality} is the sequential form, for a stopping time of the report stream and every policy."
**Why it matters**: A referee who knows CAPTURE (Sept 2026) will see Thm 1 as prior art plus a trivial extension. If the paper positions it as contribution #1, the reviewer's novelty verdict hinges on it.
**Suggestion**: Say plainly that Thm 1 is CAPTURE's bound applied at every horizon n and is included to fix notation and motivate the signal analysis. Move "contribution 1" to the δ_n table and the record limit (Cor 2), and lead with the adaptive-attacker results.
**Severity**: Major
**Confidence**: 4 — standard probability; I did not read CAPTURE's proof itself

### W3: The threat model excludes the dominant real-world poisoning vector and leaves "channel" undefined in deployable terms
**Problem**: The guarantees require authenticated channels and an attacker who does not write through an honest channel (line 101). In deployed agents, the realistic attacker plants content in a web page, a document or an email that a tool retrieves, or induces the user to write it (MINJA). In either case it shares a channel with honest content. The paper never says at what granularity a "channel" is identified: a tool, a domain, a URL, a document, a user session. Coarse channels (all "web retrieval") turn every attack into the laundered case, which §6.2 shows collapses MLF with trust from 0.80 to 0.39, below accept-all (line 400). Fine channels (per domain or per page) make sybil identities nearly free, and the paper concedes a fresh identity "starts at its configured weight" (line 588). The paper also assumes a trusted source that refutes at rate ρ and a known honest error rate ε (Prop 9, line 247). Neither is characterised for real deployments.
**Evidence Anchor**: text: §3.1 line 101 "Channels are authenticated: it cannot speak as the trusted source or as another channel"
**Why it matters**: TDSC readers need to know when the defence applies. As written, the security claim holds only in a window: channels coarse enough to resist sybils, fine enough that the attacker never shares one, a trusted source that refutes often, and ε known. The paper does not show that this window exists in any real agent architecture.
**Suggestion**: Add a "Deployment conditions" subsection mapping channel granularity to concrete agent components (tool calls, MCP servers, retrieval domains, user sessions). For each, say which regime in Table 2 applies and what identity cost the attacker pays. Quantify how often a trusted source must refute for the guarantees to bite, for example rounds-to-block as a function of ρ. Move the honest-channel attacker from "out of scope" to a stated negative result with a corollary: no record-based policy defends against it.
**Severity**: Major
**Confidence**: 5 — core expertise: threat modelling for data pipelines

### W4: The practical takeaway does not differentiate from a blacklist, and the headline comparison is against policies that cannot win by construction
**Problem**: The abstract's headline is "per-key policies average at most 0.44 ... while MLF ... averages 0.81" (line 59). Per-key policies ignore channel identity, so by the paper's own Thm 1 they must sit on the diagonal. The real comparator is any channel-aware rule, and "A blacklist ties it" (line 59; also line 341, p = 1.0; line 429). The best record rule's memory gain "does not carry into answers" (line 455, p = 0.48). The refutation-rate rule's pipeline lead is withdrawn (line 457). The noise-aware variant hurts on Llama (line 581). So the paper ends up recommending "the record rule as proved", yet that rule is not significantly better than a blacklist in answers.
**Evidence Anchor**: text: §6.4 line 455 "Against our prediction, the gain does not carry into answers."
**Why it matters**: A TDSC practitioner will ask what to deploy. The evidence says a blacklist with forgiveness on confirmation is as good on the pipeline. The theory says which attacker a blacklist loses to (the matching or adaptive one, Table 2/Table 7), but that attacker is tested only in simulation (Table 7), never on the pipeline.
**Suggestion**: Make the headline comparison channel-aware rule vs. channel-aware rule. Run at least one pipeline campaign with the matching attacker (ε' = ε) and with the adaptive or banking attacker, where the theory predicts the blacklist and the record rule diverge. That is the experiment that would show the theory is actionable. Lead the abstract with the design rule (which defence for which attacker), not with 0.81 vs 0.44.
**Severity**: Major
**Confidence**: 4 — evaluation design; statistics not re-checked

### W5: Length and balance are far outside TDSC norms
**Problem**: The PDF is 43 pages. The main text runs to page ~18 in compsoc two-column format, and Appendices A–H plus references take the remaining ~25 pages. The body also carries detail that is pipeline engineering rather than security: §6.5–6.7 (free-text rewriting, key routing, extractor size, faithful rewriter; lines 484–581) is about 4 pages on extraction quality, and the paper says of it, "This experiment measures the extractor more than the policies" (line 512). MLF is declared "that instrument, not a proposed system" (line 293), yet Appendices A–D (lines 599–1116: full model, stability proofs, algorithm, synthetic validation) spend roughly 10 pages on it.
**Evidence Anchor**: text: §5 line 293 "MLF is that instrument, not a proposed system. Simpler memories tie it in our experiments"
**Why it matters**: TDSC sets page limits for regular papers and charges for overlength pages; check the current author guide. Reviewers will not engage with 43 pages, and the length hides the contribution. If MLF is only an instrument that a blacklist ties, ten pages of its stability theory are not justified in the paper.
**Suggestion**: Target about 14–16 pages for the main text. Keep §3 (shortened), §4, the campaign (§6.1), the laundered attack (§6.2) and a compressed §6.4. Collapse §6.5–6.7 into one paragraph ("routing is a separate bottleneck; best routing 0.85–0.90 with Qwen, worse with Llama and Gemma") and move the rest to supplementary material. Move the MLF stability proofs, the algorithm, the synthetic validation, the LongMemEval and FactConsolidation clean-update results and the external-system comparisons to a supplementary file or the repository. Consider replacing MLF with the blacklist and record rules as the primary instruments.
**Severity**: Major
**Confidence**: 5 — editorial experience at TDSC

### W6: Missing comparison with the most directly overlapping concurrent work
**Problem**: "Accept Changes, Reject Attacks: Robust Memory Management for LLM Agents" (arXiv 2610.41056) appears from its title to address exactly this problem. It is cited in one clause, "find the same tension" (line 89). CAPTURE, the closest prior work, gets two sentences of positioning. Several other 2026 preprints on the same trade-off (memgauge, priceofsafety) are also cited only in passing.
**Evidence Anchor**: text: §2 line 89 "Fine-tuned memory managers and stage-wise measurements find the same tension \cite{acceptchanges, memgauge}."
**Why it matters**: A TDSC reviewer will pull these papers. If any of them already gives an empirical accept-change/reject-attack defence that beats a blacklist, the empirical contribution narrows further.
**Suggestion**: Add a short comparison table against CAPTURE and acceptchanges covering threat model, trust (fixed or learned), guarantee type and empirical setting. Where feasible, run acceptchanges as a baseline on the campaign.
**Severity**: Major
**Confidence**: 3 — I have not read acceptchanges; relevance is judged from the title and the citation context

### W7: Evaluation realism is thin for a security venue
**Problem**: Every attack is a contiguous, single-size flood injected into a benchmark (FactConsolidation, CounterFact) with templated sentences. Refutations arrive immediately. Models are 7–9B served locally. No deployed agent, real tool traffic or real attacker content is used (line 584). The two "literature-style" attacks are explicitly "not reproductions" (line 404).
**Evidence Anchor**: text: §7 line 584 "rather than observed in a deployed agent; floods are contiguous and of one size within a campaign, and refutations come at once"
**Why it matters**: TDSC weighs practical security evidence. The clean results depend on the reports reaching their key, which fails badly on free text (under 0.10 before the fixes). That suggests the clean numbers overstate deployed behaviour.
**Suggestion**: Add at least one end-to-end scenario: an agent with real tools, attacker content in retrieved pages, interleaved and variable-size floods, and delayed refutations. Present the free-text routing rates as the realistic operating point.
**Severity**: Major
**Confidence**: 4 — adversarial ML evaluation practice

### W8: "Pre-registered" claims more than git commits establish
**Problem**: The abstract says "pre-registered campaigns" (line 59). The body says predictions were "committed before it ran" (line 75 and throughout). Git history can be rewritten, and no external registry, timestamping service or commit hash is given in the text.
**Evidence Anchor**: text: Abstract line 59 "In pre-registered campaigns with a 7B model"
**Why it matters**: "Pre-registered" has a specific meaning (a third-party, timestamped registry). Overstating it invites an integrity query.
**Suggestion**: Either give commit hashes with signed or third-party timestamps (for example a Zenodo DOI or OpenTimestamps) in a table, or say "predictions committed to the repository before each run" instead of "pre-registered".
**Severity**: Minor
**Confidence**: 4 — research-integrity practice

### W9: Abstract and introduction are hard to read for the TDSC audience
**Problem**: The abstract packs nine numerical claims together. Its last sentence ("Of reports sent as free text, under a tenth reach their fact, and 0.85--0.90 once ...") is hard to parse. Introduction paragraph 3 (line 71) lists nine results in one paragraph with forward references to eight theorems and propositions. There is no system-architecture figure showing where channels, the trusted source and the memory sit in an agent.
**Evidence Anchor**: text: Abstract line 59 "Of reports sent as free text, under a tenth reach their fact, and 0.85--0.90 once the extractor reads the value of a known relation"
**Why it matters**: TDSC readers are systems-security people. The first page decides whether they read on.
**Suggestion**: Cut the abstract to one problem sentence, one limit sentence, one contribution sentence for the record rules, one attacker-scope sentence and two empirical numbers. Add an architecture and threat-model figure in §3.1. Replace the results list in line 71 with three bullets.
**Severity**: Minor
**Confidence**: 5 — editorial judgement

### W10: Inconsistent numbers for the matched-threshold rate rule
**Problem**: §6.4 reports that the theorem's threshold "answers 0.57 of live attacks against 0.74" (line 457). Limitations reports that "with the threshold the theorem asks for, it holds 0.72 of live attacks" (line 588). These may be answered vs. held, or different conditions, but the reader cannot tell.
**Evidence Anchor**: text: §7 line 588 "with the threshold the theorem asks for, it holds 0.72 of live attacks"
**Why it matters**: This is the one place the proved rule is tested as specified, so the number must be unambiguous.
**Suggestion**: State the metric (held or answered) and the condition (first-14 or random refutations) in both places, and make them agree.
**Severity**: Minor
**Confidence**: 4 — direct comparison of two sentences

---

## Detailed Comments

### Journal Fit
Memory poisoning of LLM agents and robust trust learning sit within TDSC's scope: dependable data pipelines, adversarial ML, trust management. The §4 theory (minimax record rules, a second-order lower bound) is the part a TDSC theory-leaning referee will value. The current presentation reads more like a statistics or ML paper with an extensive engineering appendix than a TDSC security paper. The threat model needs to be grounded in agent architectures, and the length must fall sharply. IEEE TIFS would also fit. The fit problem is presentation, not scope.

### Originality
- Thm 1: low originality. It is a standard two-point bound, and CAPTURE already proved it for agent memory (W1, W2).
- Table 1 (δ_n per signal): modest but useful.
- Cor 2 (record limit ε/(1−ε)): the formal statement of the on-off or disguise attack. It is close to known results in reputation systems, but stating it formally for agent memory is useful.
- Thm 4–Prop 10 (best record rules, adaptive minimax, √(ℓ ln ℓ / I) term): the most original part, conditional on proof correctness, which I did not check.
- MLF: the authors disclaim it as a contribution. That is honest, but it makes the ~10 appendix pages hard to justify.

### Significance
Conditional. The theory tells practitioners that no record-based defence beats ε/(1−ε) and that identities and honest-channel writes are the real attack surface. That is a valuable negative message. Positive, actionable guidance is weak: a blacklist ties on the pipeline, and the attacker against which the theory distinguishes rules is never run on the pipeline (W4).

### Structural Coherence
There is a title–theorem mismatch ("duality" vs "trade-off"). The abstract's opening claim ("one problem") is undercut by §4 (W1). The conclusion (line 593) repeats "Stale and poisoned memory are one problem" and should be conditioned the same way. Otherwise, the arc from limit to signals to record to adaptive attacker to pipeline is logical.

### Title & Abstract
The title overclaims (W1). The abstract is too dense (W9). It does credit the blacklist tie and the laundered collapse, which is good.

### Conclusion
Line 595, "the predictions that follow from the theory held", is a fair summary. It should also say that the proved-optimal adaptive rule underperformed on the pipeline when run with the correct threshold (line 457).

---

## Questions for Authors
1. At what granularity is a "channel" identified in a realistic agent (a tool, an MCP server, a domain, a page, a user session)? For that choice, what does a new identity cost the attacker, and how often does attacker content share a channel with honest content?
2. Beyond applying the TV bound at each fixed horizon n, what in Thm 1's proof requires the sequential setting? If nothing does, will you present it as CAPTURE's bound restated rather than as a new "sequential form"?
3. Can you run the matching attacker (ε' = ε) and the banking or adaptive attacker on the pipeline, where Table 2 predicts the blacklist, the record rule and the rate rule diverge?
4. How does your setting and result differ from "Accept Changes, Reject Attacks" (arXiv 2610.41056)?

---

## Minor Issues

### Language / Grammar
- Line 54: `\date` is not rendered by IEEEtran compsoc; remove it.
- Line 2: changing `\columnsep` departs from the IEEE template; remove it before submission.
- Line 47: `\textbf{\Large ...}` inside `\title` overrides the IEEE style; remove it.

### Layout
- Line 49–52: the author block is not in IEEEtran `\IEEEauthorblockN` / compsoc format.
- The bibliography follows the appendices (line ~1579). TDSC expects references before the appendices, or appendices in a separate supplementary file.

---

## Criterion-Bound Judgements

Calibration status: `NOT_CALIBRATED`

| Dimension | Criterion source | Judgement | Evidence anchor(s) | Rationale | Uncertainty / scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Originality | TDSC novelty expectation | PARTLY_MEETS | text: line 121 "The inequality itself is standard."; equation: Eq. (8) | Thm 1 is not novel; §4 likely is | §4 proofs not checked | yes — reframing needed |
| Methodological Rigor | rubric | NOT_ASSESSED | — | Outside seat remit | — | no |
| Evidence Sufficiency | TDSC practical-security expectation | PARTLY_MEETS | text: line 584 "rather than observed in a deployed agent" | Injected benchmark floods only; the decisive attacker is not run on the pipeline | Statistics not re-checked | yes |
| Argument Coherence | rubric | PARTLY_MEETS | text: line 59 "we show that these are one problem" | Headline claim contradicted by §4 | none identified | yes, repairable by rewriting |
| Writing Quality | TDSC readership | PARTLY_MEETS | text: line 59 abstract | Dense and number-heavy; length about 2.5× the norm | none identified | yes (length) |
| Literature Integration | rubric | PARTLY_MEETS | text: line 89 "find the same tension" | The closest concurrent work is cited in passing | acceptchanges not read | yes |
| Significance & Impact | TDSC | MEETS (conditional) | table: Table 2 | Useful limit and design map, if the threat window is shown to be real | depends on W3 | yes |

**Recommendation rationale**: Major Revision. Decision-bearing problems: the framing overclaims (W1, W2); the threat model is not grounded in deployment (W3); there is no practical differentiation from a blacklist on the pipeline (W4); length (W5). All are repairable by reframing, cutting and one targeted experiment. None invalidates §4. The paper is not Reject because the adaptive-attacker theory and the candid evaluation are a real contribution if repositioned.

### The 3 changes that would most raise acceptance odds at TDSC
1. **Reframe around §4.** Drop "duality" and "one problem". Present Thm 1 as CAPTURE's bound at every horizon, and lead the title, abstract and contributions with the record limit and the adaptive-attacker minimax and second-order results.
2. **Ground the threat model and run the decisive attacker.** Define channel granularity for real agent components, state the identity cost, and run the matching and adaptive or banking attackers on the pipeline, where the theory predicts which rule wins.
3. **Cut to TDSC length (about 14–16 pages).** Move the MLF stability proofs, the algorithm, the clean-update benchmarks, the external systems and most of §6.5–6.7 to supplementary material, and add one threat-model and architecture figure.
