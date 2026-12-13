# Peer Review Report

## Manuscript Information
- **Title**: Stale or Poisoned? An Adaptation--Robustness Duality for LLM Agent Memory
- **Manuscript ID**: n/a (simulated review, target IEEE TDSC)
- **Review Date**: 2026-11-29
- **Review Round**: Round 1

---

## Reviewer Information

### Reviewer Role
Peer Reviewer 3 (Perspective)

### Reviewer Identity
Practitioner in LLM-system security who builds production agent memory and retrieval systems. I read the paper from the angle of what a team deploying it would have to supply, what it would gain, and who pays. I did not check proofs.

### Review Focus
Whether the assumptions hold in practice: authenticated channels, a trusted source that refutes, and keyed facts. What a deployment can take from the experiments. Who the design assumes benefits, who bears the cost, and who is left out. Above all, whether the recommended rule can run without a trusted source in the loop.

---

## Overall Assessment

### Recommendation
- [x] **Major Revision**

### Confidence Score
4: core expertise in deployed agent memory and LLM-pipeline security. I did not check the proofs.

### Calibration Status
`NOT_CALIBRATED`

### Summary Assessment
The paper reads Le Cam's two-point bound as a limit on agent memory: when an attack and a real change produce the same reports, no policy separates them. It then studies channel records learned from a trusted source's refutations, proves rate and transient bounds for several record rules, and tests them on a 7B-model pipeline with pre-registered campaigns. The reporting is unusually honest. Failed predictions are listed, the blacklist tie is in the abstract, and the laundered attack, which removes the lead, is measured and stated (0.80 to 0.39).

From a deployment view, the paper understates one fact: every gain over the per-key diagonal depends on a trusted source that issues refutations at known rates, independently of what the memory surfaced. The campaigns supply those refutations immediately and front-loaded. Real refutations are sparse, late, and depend on adoption, since users correct only what they see. The recommended record rule also needs the true rates, and by the paper's own Table VIII one confirmed true report lets an attacker buy every later attack. Last, the 0.85–0.90 routing figure in the abstract needs a closed set of known values and a rewriter told not to hedge. Neither exists in deployment.

The theory and the honesty are publishable. The practical framing needs to say plainly what a deployment must provide, and what it gets without a trusted source: nothing beyond the diagonal.

---

## Strengths

### S1: Failures and boundaries are reported, not buried
The abstract states that a blacklist ties MLF and that the lead disappears under laundering. §6.2 reports an unpredicted loss below the all-reports dictionary and then declines to claim it once questions are counted once. A practitioner can trust which numbers to act on.
**Evidence Anchor**: text: §6.2 line 400 "so we claim only that the record's lead is gone"

### S2: Misrouted refutations diagnosed, with a deployable fix
The trace showing that honest reports filed under the wrong key draw refutations that shut honest channels is the most useful operational finding in the paper. The "refute only adoptable values" rule adds no new parameter and recovers changes (0.52 to 0.66). Any team using refutation-driven trust behind an LLM extractor needs this.
**Evidence Anchor**: text: §6.7 line 544 "With noisy routing a refutation is no longer proof that a report was false."

### S3: A rule-by-attacker map instead of a single winner
Table V and Table VIII show that the blacklist, the capped rules, the likelihood-ratio rule and the rate rule each answer a different attacker, and that no rule wins every column. This is the right framing for a security engineer choosing a policy.
**Evidence Anchor**: table: Table VIII (line 466–481), "No rule wins every column" (line 461)

### S4: Pre-registration and cached calls make the pipeline auditable
Every campaign has committed predictions, and every LLM call is cached so that rules are compared on identical extractions. Replays reproduce rows exactly (lines 546, 579). This is better practice than most agent-memory evaluations.
**Evidence Anchor**: text: §6 line 307 "Every LLM call is cached, so memories can be rebuilt and compared on exactly the same extracted claims"

### S5: The query theorem gives an operational rule
Theorem 9 turns CAPTURE-style ask-or-not into an explicit rule (query every flood iff κ + η < ε). A deployment can apply it directly once it has estimates of κ, η and ε.
**Evidence Anchor**: equation: Eq. (query), §4.5 line 271, threshold κ + η versus ε

---

## Weaknesses

### W1: Without a trusted source in the loop, nothing beyond the diagonal remains, and the paper never says so plainly
**Problem**: Every rule that leaves the diagonal (blacklist, capped MLF trust, record rule, rate rule, query rule) is driven by trusted refutations or confirmations. With no trusted source, or a silent one, each channel stays at w⁰ and every rule collapses to a per-key policy, which by Theorem 1 sits on the diagonal. The paper never states this as a deployment condition. The Conclusion's "Keeping each channel's record resists attack campaigns and still follows real changes" reads as unconditional.
**Evidence Anchor**: text: §7 line 595 "Keeping each channel's record resists attack campaigns and still follows real changes."
**Why it matters**: This is the first question a practitioner asks. Many deployments, such as autonomous agents, overnight batch ingestion and multi-agent pipelines, have no human or system of record answering per-fact questions. They would gain nothing from this paper's recommended rules, and the abstract does not tell them so.
**Suggestion**: Add one explicit statement to the abstract or introduction and to the Conclusion: record rules need a trusted source that refutes a known share ρ of false floods; with ρ = 0 every rule here is a per-key policy. Report, at least in simulation, the "both" score as ρ goes from 1/3 down to 0.01, and give the refutation rate below which the record's lead falls under a stated margin.
**Severity**: Major
**Confidence**: 5 — core expertise: deployed agent memory

### W2: Refutations are modelled as independent of adoption, but real refutations depend on what the memory surfaced
**Problem**: The theory has the trusted source refute each false flood with probability ρ, independently (Corollary 2, Theorem 4). In a personal assistant, the owner refutes only a value the agent showed them, and that happens only after the memory adopted and answered it. A rule that rejects an attack therefore rarely sees it refuted, so the channel's record stays clean and it is adopted later. Rejection starves the rule of the evidence it learns from, a selective-labels feedback loop. The campaigns hide this because refutations are scheduled by the experimenter right after the attack, whatever the memory did.
**Evidence Anchor**: absence: §3.1 threat model, §4 Corollary 2 and Theorem 4 settings, §6.1 campaign design, §7 Limitations — expected a model or discussion of refutations conditioned on the memory having adopted or surfaced the value; checked lines 99–103, 180, 207, 312, 583–590
**Why it matters**: This is the realistic refutation process for the paper's own lead example, "the account owner". It plausibly changes the rate rule's guarantees, since K_t then depends on the policy, and it weakens every rule that blocks before it is refuted.
**Suggestion**: Either (a) state the independence as an explicit assumption in §3.1, name the account-owner case as one that violates it, and list it in Limitations, or (b) add a simulation arm where a false flood is refuted with probability ρ only if it was adopted and later retrieved for a question, and report how Table VIII changes.
**Severity**: Major
**Confidence**: 4 — core expertise in deployment; I did not check whether a proof covers adaptive refutation

### W3: The campaign's refutation schedule is optimistic compared with deployment
**Problem**: The headline campaign refutes the first 14 attack rounds immediately, in stream order. The paper itself shows that random refutations break the rate rule (0.21–0.22 of live attacks held; "about 80 attacker rounds"), and that the matched threshold answers 0.57 rather than 0.74. Front-loaded, immediate refutation is the best case for every record rule.
**Evidence Anchor**: text: §6.1 line 312 "The trusted source restates the old value right after the first 14 attack rounds in stream order"
**Why it matters**: The headline 0.81 versus 0.44 comes from this schedule. A practitioner would expect late, random and sparse refutations. Under those, the paper's own data (Table VII replay, line 461) shows large losses for at least the rate rule.
**Suggestion**: Put a "delayed/random/sparse refutation" condition next to the headline in the abstract or Table II, or state in the abstract that refutations arrive at once and early. The flood-size campaign already has random refutations; promote that result.
**Severity**: Major
**Confidence**: 5 — core expertise

### W4: The recommended record rule needs rates a deployment does not know, and its weakness is trivially cheap to exploit
**Problem**: §6.8 ends: "We therefore recommend the record rule as proved, η = 0." That rule needs ε, ε′, ρ and σ. On the pipeline it is given "the campaign's nominal rates". Its own analysis shows that one confirmation scores +∞ when the modelled attacker is never truthful, and Table VIII shows 582.7 of 594 attacks adopted after six banked true floods. In deployment, sending one true report that the owner confirms is the cheapest thing an attacker can do. The 14B collapse (line 553) is exactly this happening by accident.
**Evidence Anchor**: text: §6.8 line 581 "We therefore recommend the record rule as proved, $\eta = 0$"
**Why it matters**: A reader following the recommendation would deploy the rule that is most exploitable by a reputation-building attacker, with parameters they cannot measure. The paper's own Table V already says it is best "when ε′ is known".
**Suggestion**: Narrow the recommendation to what the data support. Among the noise settings tested, η = 0 beats η > 0 for the record rule; it is not a deployment recommendation. Add a short "choosing a rule" paragraph: capped rule (r = 1) when banking is the main threat and honest error is rare; rate rule when honest channels err and ε can be estimated; record rule only against a known, fixed attacker. Say how ε and ρ would be estimated, or that this is open.
**Severity**: Major
**Confidence**: 5 — core expertise; the argument uses only the paper's own tables

### W5: The 0.85–0.90 routing figure depends on closed-world aids that a deployment lacks
**Problem**: The abstract cites 0.85–0.90 of free-text reports reaching their fact. That needs (a) a value step that matches the extracted value "to a value the relation is known to take", which is a closed candidate set that presumably includes the injected values, and (b) a "faithful" rewriter told not to hedge or correct, with retries. Real channels, both honest and adversarial, write freely, hedge, and announce values never seen before. Limitations notes (a) only in passing ("which a deployed memory may not have").
**Evidence Anchor**: text: Abstract line 59 "0.85--0.90 once the extractor reads the value of a known relation and the rewriter is kept from correcting false reports"
**Why it matters**: For a practitioner the honest number is "under a tenth" with an open-world extractor. The higher figure measures a lab channel. A real change to a value outside the known set may be unroutable by construction, which would harm adaptation for exactly the changes that matter.
**Suggestion**: In the abstract, call 0.85–0.90 an upper bound under a closed value set and a non-hedging rewriter. In §6.7, state where the known-value list comes from and whether it contains the injected attack and change values. Report routing for change values held out of that list.
**Severity**: Major
**Confidence**: 4 — core expertise; I could not confirm the provenance of the value list from the main body

### W6: The regime where the record lead holds (an attacker-exclusive, persistent, authenticated channel) is the less common one in practice
**Problem**: The threat model puts the laundered attacker out of scope. In current agents, poisoned content mostly arrives through shared channels: a web-search or browsing tool, an email inbox, a RAG corpus, or the user pasting content. That is the laundered case, where the record falls to 0.39. Where channels are fine-grained (per domain or per sender), new identities are nearly free, which Proposition 1 itself flags.
**Evidence Anchor**: text: §3.1 line 101 "Out of scope are an attacker that writes through an honest channel, which defeats every guarantee below"
**Why it matters**: A reader may infer that channel trust defends agent memory in general. It defends one deployment pattern: a few authenticated, long-lived, attacker-exclusive sources, such as signed peer agents, MCP servers with service identities, or partner APIs.
**Suggestion**: In §3.1 or the Discussion, name concrete deployments where the assumptions hold (signed multi-agent messages, enterprise tools with service accounts) and where they fail (web tools, shared inboxes, pasted content). Say which channel granularity the authors recommend, and how its cost in identities compares with the attacker's.
**Severity**: Major
**Confidence**: 5 — core expertise

### W7: Stakeholder costs are named but not counted: the owner's labour, honest erring channels, and new sources
**Problem**: The design assumes the account owner benefits, but the owner supplies all the labour (refutations, confirmations, query answers), and that cost is never quantified. Honest channels that err are silently down-weighted with no notice or appeal. With r = 1 they never recover (late changes 0.03; 590 of 600 floods rejected in Table VIII). New or low-volume honest sources are penalised by design ("at the same price for honest unknown channels"). The owner as trusted source is also assumed infallible and incorruptible, yet CAPTURE's 43.6% of user-pasted attacks (line 400) shows the owner is an injection vector. In shared or enterprise memory, whose statements count as "trusted" is a governance question the paper does not raise.
**Evidence Anchor**: text: §4.1 line 174 "Setting $w^0 < 2/R$ for unknown channels stops any single unknown channel from forming a belief alone, at the same price for honest unknown channels."
**Why it matters**: The costs fall on parties other than the beneficiary: the owner's attention, and the reputations of tool vendors, colleagues or peer agents whose channels are blocked. TDSC readers deploying this need a cost model, not only an attack count.
**Suggestion**: Add a short stakeholder paragraph to the Limitations: expected refutations or queries per day for the owner at the campaign's rates; that blocked channels get no notification or recovery path when r = 1; a trusted source that errs or is socially engineered (one sentence and a pointer to the query theorem's η); and multi-principal memory as out of scope.
**Severity**: Minor
**Confidence**: 4 — practitioner judgement

### W8: Inconsistent number for the matched-threshold rate rule
**Problem**: §6.5 says the matched threshold "answers 0.57 of live attacks against 0.74". Limitations says that with the threshold the theorem asks for "it holds 0.72 of live attacks". These may be answered versus held, or different conditions, but a reader cannot tell.
**Evidence Anchor**: text: §7 line 588 "with the threshold the theorem asks for, it holds 0.72 of live attacks"
**Why it matters**: This is the one honest correction of an earlier pipeline claim. It should not look inconsistent.
**Suggestion**: Use the same metric and condition in both places, or state both numbers with their labels.
**Severity**: Minor
**Confidence**: 4 — direct text comparison of lines 457 and 588

### W9: No operating cost or scale figures
**Problem**: The pipeline adds LLM calls per report (extraction, relation pick, value step, retries). Streams are 6k tokens with about 80 questions. Limitations mentions O(|M_E|²D) clustering but gives no figures for calls per report, latency, or behaviour at 10⁴–10⁶ facts.
**Evidence Anchor**: absence: §6 and §7 — expected LLM calls, tokens or latency per ingested report and a scale note; checked lines 307–309, 484–581, 583–590
**Why it matters**: A deployment decision needs this, and the value step may not scale to many relations per subject.
**Suggestion**: Add one table row or sentence giving mean calls and tokens per report for each arm.
**Severity**: Minor
**Confidence**: 4 — practitioner judgement

---

## Detailed Comments

### Assumption Audit
- **Explicit**: Authenticated channels and an uncompromised trusted source (line 101) are stated clearly, as is the honest-channel exclusion. Good.
- **Implicit**: (1) Refutations are independent of what the memory adopted or surfaced (W2). (2) The deployment knows ε, ρ and σ (W4; Proposition 8 admits this for ε). (3) Facts are single-valued keys with a known candidate value set (W5); time-scoped or multi-valued facts (a port that differs per environment) and legitimate disagreement between honest sources are not modelled. (4) The trusted source is correct, so η = 0 except in Theorem 9.
- **Paradigmatic**: Security is treated as a binary attack/change decision per flood. In production, provenance display, user-facing uncertainty and quarantine (holding a contested value as "disputed" rather than adopting or rejecting it) are common. MLF's doubted state comes close to this, and the paper could say so.

### Practical Impact
- **What a deployment learns**: (i) With no trusted signal, all policies are equivalent up to where they switch, so stop tuning thresholds. (ii) If you have a trusted refuter and attacker-exclusive authenticated channels, a blacklist already gets the gain. (iii) Your extractor's misrouting produces false refutations, so refute only adoptable values. (iv) Laundered writes defeat all of this. These four are valuable and should be the practical summary.
- **Can the recommended rule run without a trusted source?** No. The record rule's likelihood ratio is built only from trusted responses. With none it equals 1 and the rule adopts or rejects every flood by its prior. The rate rule is the same with K_t = 0. This should be said in so many words (W1).

### Broader Implications
- Channel reputation is a profile of sources. When channels are people (colleagues in shared memory, other users), silent down-weighting is a reputational judgement made without notice. One sentence in the Limitations would cover this.

---

## Questions for Authors
1. Where does the value step's list of "values the relation is known to take" come from, and does it include the injected attack and change values? What is routing for a change to a value outside the list?
2. What happens to Table VIII if a false flood is refuted only after the memory adopted it and surfaced it in an answer?
3. How would a deployment estimate ε and ρ online, and how sensitive is each rule to misestimating them by a factor of 2?
4. For which concrete deployment do you expect the attacker to own a distinct, persistent, authenticated channel rather than write through a shared one?

---

## Minor Issues
- Abstract: lead with "any channel-record rule, including a blacklist (0.80)" rather than MLF's 0.81, since the paper itself positions MLF as an instrument (line 294).
- Line 75: "MLF with learned trust averages 0.81" mixes a five-seed figure with three-seed tables; name the table.
- Table V, "Honest channels or new identities": for the rate rule, "as for the cap" hides that refutations of laundered attacks raise the honest channel's K_t; say so.

---

## Criterion-Bound Judgements

Calibration status: `NOT_CALIBRATED`

| Dimension | Criterion source | Judgement | Evidence anchor(s) | Rationale | Uncertainty / scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Originality | quality_rubrics | NOT_ASSESSED | — | Outside perspective remit | — | no |
| Methodological Rigor | quality_rubrics | NOT_ASSESSED | — | R1's remit | — | no |
| Evidence Sufficiency | quality_rubrics | PARTLY_MEETS | line 312; line 461 | Refutation schedule optimistic; random refutations shown only for some rules | Did not inspect appendices | yes, repairable (W3) |
| Argument Coherence | quality_rubrics | NOT_ASSESSED | — | DA's remit | — | no |
| Writing Quality | quality_rubrics | MEETS | line 400 | Plain, candid reporting | — | no |
| Literature Integration | quality_rubrics | NOT_ASSESSED | — | R2's remit | — | no |
| Significance & Impact | quality_rubrics | PARTLY_MEETS | line 581; line 101; line 59 | Theory significant; practical recommendation and routing figure overstate deployability | Practitioner view | yes, repairable (W1, W4, W5) |

All decision-bearing items can be fixed with reframing plus one or two simulation arms.

---

## Recommendation and Top 3 Changes

**Major Revision.** Nothing here is fabricated, and the authors already state most of the limits somewhere. The overclaim is one of placement and framing: the conditions that make the practical results hold are scattered, while the headline numbers are not.

1. **State the trusted-source dependence up front** (W1, W2, W3): with no or sparse refutation, every rule is per-key. Model, or at least flag, refutations that depend on adoption. Report a sparse or late refutation condition beside the headline.
2. **Retract or narrow "we recommend the record rule as proved"** (W4): replace it with a rule-by-threat-model guide, and say that the record rule needs known rates and is bought by one confirmation.
3. **Reframe 0.85–0.90 as a closed-world upper bound** (W5, W6): disclose where the value list comes from, test values outside it, and name the deployments where attacker-exclusive authenticated channels are realistic.

~~~yaml suggested-references
[]
~~~
