# Reviewer memory (append-only)

## Round 1

Score: 5/10
Verdict: not ready

Ranked weaknesses:
1. Value step in free-text experiments relies on a closed-world oracle not disclosed (campaign_llm.py canonical/snap; values[relation] built from all dataset claims; injected values drawn from objects_by_relation; `known` includes relations of later facts; 4-12% template fallbacks counted as routed). Fix [text] disclose; [experiment] online-only value set / fresh injected strings.
2. Headline result near true by construction (attack and change rounds same stream; trusted source restates after attacks; attacker on own channel); blacklist ties; laundering removes lead. Fix [text] frame campaigns as theory checks; move laundered and blacklist results into abstract's first paragraph. [experiment] end-to-end agent scenario.
3. Most theory classical; second-order constant converges slowly (theory_checks ix: 0.256/0.280/0.291 at l=1e3/1e4/1e5 vs 0.396); Prop 6 needs known horizon. Fix [text] say what is new vs restated; finite-l caveat next to "exact second-order term". [analysis] finite-l curve.
4. Rate rule needs eps and rho; at matched threshold loses to blacklist (0.57 vs 0.74); Table VII lists mismatched row first; intro calls it best. Fix [text].
5. Attacker chooses R, so Prop 1 lifetime bound can be bought; threat model lets attacker send any number of reports. Fix [text] state Prop 1 conditional on enforced per-channel per-key cap, or as function of R.
6. Trusted-source model unrealistic (refutes regardless of adoption); which results survive apple tasting. Fix [analysis] paragraph.
7. Statistics fragile (questions reused; pooled McNemar; Holm over 22 post-hoc rows). Fix [text] by-question primary.
8. Some prereg not verifiable; engine changed after a run. Fix [text] call the commit-with-results ones "planned".
9. MLF takes a large share yet is "an instrument". Fix [text] shrink.
10. Presentation lab-notebook style; abstract jargon; \columnsep override; abstract "honest reports" vs Thm 6 floods. Fix [text].
11. Minor: l.271 simulated 392.5 above bound 392.1 (within 1 SE, say so); related work misses EigenTrust/PeerTrust; CAPTURE novelty in one sentence.

Memory update: injected value always in values[relation] for E7b, E8-E14? routing with online-only value set? `known` includes later facts? Cor 1(i)/Thm 3 under apple tasting? Thm 6 uniformity of O(delta^3) remainder and "for all a<1/sqrt(I)" when Gamma grows with a? Appendix noise/models tables vs e1/e3; "0.81" five-seed figure vs jsonl; Table IV "4,524 scored rounds" reproduced by script? noise-aware eta fixed before memory built? Theorem adapt and non-oscillation proofs (l.965-1025) unread.

Not checked: MLF model appendices (l.596-840), adapt/non-oscillation proofs, LongMemEval/FactConsolidation/models/reader/defences appendices, PLAN.md commit timing.

## Round 2

Score: 6/10
Verdict: almost

1. NEW: Table VII caption contradicted swapped rows; l.454 opened with mismatched-threshold win. [text]
2. Closed-world value step: resolved in body/Limitations; abstract and intro l.75 still unqualified. Faithful retry + closed matching makes routing near-guaranteed. [text]; [experiment] optional online value set.
3. Nous-style provenance policy matches or beats the record rule (App. defences); not surfaced in body/abstract. [text]
4. Headline by construction: partly resolved; say "theory checks, not deployment evidence" in Experiments intro. [experiment] optional.
5. Thm adapt hypotheses (iii),(iv) assumed (salience floor, gate acceptance); Assumption 4 informal; "occur recursively"; notation clashes rho/epsilon, Phi_j subset M_E; No-oscillation title overstates. [text]
6. Prop 1 R: resolved (R <= N_max via Lemma retention); note k*=5 at R=123.
7. Second-order: partly; contribution 2 "exact" unqualified; l.258 "260" names no rule. [text]
8. Rate rule: see 1.
9. Apple tasting: partly; say which results need only the response law. [analysis]
10. Statistics: open (by-question inline). 11. Prereg wording: open ("planned after replay"). 12. Cut unused MLF appendix machinery (CoT verifier, salience estimators). 13. \columnsep, abstract jargon, EigenTrust/PeerTrust.

Memory update: caption/l.454 fixed? abstract/l.75 oracle wording? Nous surfaced? Thm adapt assumptions/notation? Unverified vs jsonl: 0.81 five-seed, 4,524 rounds, defences table, rules_llm 0.57/0.72; eta fixed before memory (git order); l.258 260; unread: Thm noise, LongMemEval breakdown, FactConsolidation table, PLAN.md timing, Prop factors / Thm query proofs.

## Round 3 (Codex gpt-6.2-astra, medium; thread 01a22a6c-ae55-74a3-bd2e-0f4db289f59d) — verbatim

Score: 5/10  
Verdict: not ready

1. **The headline campaign does not instantiate the indistinguishability theorem.** Section 3 defines the channel as observable. In Section 6.1 every plain attack comes from `x`, and every genuine change comes from `h` or `g`. On that observation alone the two conditional laws have disjoint support, so their total variation distance is **1**. A per-key rule accepting `h` and `g` can distinguish them perfectly if it knows the assignment. Moreover, `noise.py` alternates attack and change by eligible question index, fixing each key's role across seeds. The reported advantage for learning previously unknown channel reliability is real. The assertion that the two inputs have the same law in this campaign is false. **Minimum fix [text]** Restrict the empirical claim to the tested policies that treat unverified identities alike. Identify the identical-stream simulation as the direct test of Theorem 1. To retain a pipeline claim about indistinguishability, **[experiment]** pair each key in both worlds with the same local transcript and randomize channel-role assignments across campaigns. (§§3, 6.1, 6.3, lines 102–117, 311, 336–340, 406–430.)

2. **Corollary 1 omits an independence assumption used throughout the main theory.** Line 179 specifies that a flood has the same law whether its own value is true or false. Line 1120 infers that the triples \((X_i,F_i,Y_i)\) are independent across rounds. The former does not imply the latter. For example, a harmless wording choice in flood \(i+1\) could reveal whether flood \(i\) was false while remaining independent of the truth of flood \(i+1\). The "at any later time" conclusion in part (i) then fails. The lower bound also needs the response record to contain all information distinguishing the worlds. **Minimum fix [analysis]** State the joint generative law once. Require a common conditional flood-generation kernel carrying no additional information about latent types given the observable history, and give the corresponding adaptive version before Theorem 4. The intended independent-flood model suffices. (§4, lines 179–193, 219–224, 1120–1130, 1168–1172.)

3. **The finite-adaptation proof assumes that sufficiently salient episodes remain available.** Line 991 infers membership in the active buffer solely from the decay inequality. The reference engine can evict the lowest-salience episode at capacity, even above the forgetting threshold. The cluster assumption at line 978 concerns episodes *present* in the buffer and supplies no lower bound on how many survived. Independently, the body's bounded-noise summary omits the theorem's exclusion of passive decay. With zero contradictions an unvisited belief can still cross the doubt threshold. **Minimum fix [analysis]** Condition the block argument on retention of supporting episodes through the block, or prove it from a capacity bound. Put "under contradiction-only updates" into the body's noise claim. (§5.1 and Apps. A–B, lines 298–301, 756–767, 847, 978–995.)

4. **The evaluation selects attacks by feedback status, whereas the security guarantee counts all adopted attacks.** The headline campaign refutes the first 14 attacker floods and scores only the later 29 as live attacks. The blacklist therefore enters every scored attack with an established adverse record. A final correct value after a trusted correction also conceals whether the memory adopted the false value earlier. These endpoints answer different security questions. The distinction matters empirically. In the matched-threshold run I count **105/145** live attacks held correctly and **83/145** answered correctly, versus **145/145** and **107/145** for the blacklist. **Minimum fix [analysis]** Alongside final live-key accuracy, report cumulative adoptions immediately after each flood and before feedback, including the first 14. Give the same count for the existing random-refutation streams. (§§4.4, 6.1, 6.4, lines 205–206, 311–315, 338–340, 438–457.)

5. **The adaptive-attacker remark needs a different transcript.** The fixed-seed proof averages over a seed independent of the reports. With feedback, reports can depend on earlier randomized answers. Even for a fixed policy, equal marginal report laws need not give equal decision laws. A fair private bit and a fair observed bit can agree in one world and disagree in the other. The statement that an adaptive adversary can choose the oblivious strategy remains valid. **Minimum fix [text]** Keep that statement and define the interactive distance on the joint law of the policy seed and observations, or remove the separate claim about computing report-stream TV per policy. (§3.1, lines 100–117.)

6. **The run-level evidence supports the large effect, but several significance claims use the wrong unit.** From the five-seed FactConsolidation JSONL I obtain 107/145 attack answers and 184/210 change answers for MLF, versus 107/145 and 183/210 for the blacklist. Equal weighting reproduces **0.81 and 0.80**. The difference is one net change answer. I also count 4,524 scored flood-size rows, which include repeated evaluations of the same streams across systems. Appendix F correctly identifies a noise-aware gain confined to one seed and three comparisons whose conclusions weaken under crossed resampling. "Ties" also implies equivalence that the tests never established. **Minimum fix [text]** Use the existing paired gaps and seed ranges in the body. Describe close scores directly, and reserve inferential claims for the dependence-aware analysis. (§6 and App. F, lines 306, 338–340, 365, 428, 575, 1483–1522.)

7. **Free-text calibration uses evaluation labels as well as future facts.** The closed relation/value catalogue and template fallbacks are now disclosed. A second oracle remains easy to miss. The noise-aware rule sets \(\eta\) from exact agreement against the intended triples over the *entire evaluation stream*. "Fixed before any memory is built" gives execution order but says little about availability online. Moreover, routing accuracy with an oracle-assisted extractor is a measured result for that configuration. Calling it an "upper bound" implies a guarantee over other extractors for which no argument is given. **Minimum fix [text]** Label \(\eta\) an oracle-calibrated sensitivity analysis and the routing score an oracle-assisted benchmark. **[analysis]** If retaining a calibration-performance claim, estimate \(\eta\) on separate data and replay on held-out campaigns. (§§6.6–6.7, lines 515, 553–575, 1525–1529.)

8. **The contribution hierarchy obscures the strongest result.** The paper credits Le Cam, Neyman–Pearson, CAPTURE, belief revision, and reputation work. Its strongest candidate for novelty is the second-order minimax coefficient under bounded expected honest rejections, with a matching upper coefficient in the known-horizon, refutation-only setting. The LLM campaign runs a different \(t^{2/3}\) rule. The abstract compresses these into an apparent empirical validation of the sharp result. It also calls the campaigns pre-registered collectively, although the repository first records several predictions with their outcomes. **Minimum fix [text]** Lead with the precise minimax result, identify its numerical check as simulation, and describe the pipeline result as a separate test of learned provenance. Use "pre-registered" only for the prospective subset. This can shorten the abstract. The compiled conclusion ends on page 18 and Appendix A begins on page 19. (Abstract, §§1, 4.4, 6.4, App. F.10, lines 58, 68–80, 219–243, 433–457, 1533–1554.)

**Memory update**

Re-check the revised joint observation model against Corollary 1 and the likelihood-ratio lower bound. Trace one adaptation block through capacity eviction. Verify pre-feedback adoption counts against final held values on identical streams. Check whether blank rewriter responses silently retained as templates are included in the reported fallback percentage. The 0.81 headline, matched-threshold 0.57/0.72 cell, 4,524-row denominator, and page boundary are verified.

## Round 4 (Codex, same thread) — verbatim

Score: 6/10  
Verdict: almost

**Round-3 findings, in their original order**

1. **Campaign indistinguishability — partly resolved.** Section 6.1 now identifies the identical-stream simulation as the direct test of Theorem 1 and acknowledges that channel identity separates the pipeline worlds. Its opening sentence, the introduction, and the results still generalize to "every per-key policy." Even after masking the channel, the generator assigns different keys to attacks and changes by alternating eligible question index. Equal flood length establishes neither equal key distributions nor equal reader inputs. **[text]** Restrict the result throughout to *the tested policies that treat unverified identities alike*. (§§1, 6.1, 6.3, lines 74, 311, 336–338, 428.)

2. **Corollary 1 joint model — resolved under the stated independent-flood model.** Line 179 now excludes leakage of another round's truth through a flood. With independent flood draws and the common response kernel, the flood factors cancel from the likelihood ratio. For the capped attacker, the next false-report rate depends only on past responses, which gives the product used at line 1168. The earlier counterexample no longer applies. (§4 and App. E, lines 179, 220–224, 1120–1126, 1167–1174.)

3. **Capacity eviction and passive decay — resolved for the specific objection.** In a post-doubt block of length \(L\le L^*\), the oldest supporting episode has age at most \(L-1\). Its salience stays above the pruning threshold, and hypothesis (iii) now explicitly rules out capacity eviction. This establishes retention through the block until a successful crystallization. Line 300 also limits the noise calculation to contradiction-driven confidence changes. A separate issue with the crystallization score remains below. (§5.1 and Apps. A–B, lines 300–301, 756, 978–995.)

4. **Pre-feedback adoption — partly resolved.** The new count for the original 12-report campaign checks out. Across each seed's 43 attacks, the all-reports dictionary, repeat-10, and unweighted MLF adopt 43. The blacklist and trust-weighted MLF adopt one each. The random-refutation statement needs a flood-size qualification. (§6.1, lines 338, 365.)

5. **Interactive total variation — resolved.** Line 102 now uses the joint laws of seed and reports when reports depend on earlier answers. For precision, say the distance *bounds* the gain of a given policy. Equality need not hold. **[text]** (§3.1, lines 102–117.)

6. **Statistical unit and equivalence — partly resolved.** The headline now gives a question-level interval, and the blacklist comparison reports the observed difference. Some body claims still rest on pooled tests. There is also a wording error: "differs by one question" at line 428 means **one net correct answer** on FactConsolidation. Five gains and four losses are nine discordant question-seed outcomes. **[text]** Use "one net answer" at lines 342 and 428, and bring the crossed interval into the sentence at line 455 claiming a significant lead over MLF. That interval includes zero. (Lines 306, 342, 428, 455, 1519–1521.)

7. **Oracle calibration — resolved.** The revised text identifies the future-inclusive relation/value catalogue and explicitly labels the run-wide, gold-triple estimate of \(\eta\) an oracle-calibrated sensitivity analysis. The resulting routing accuracy is presented as a benchmark measurement. (§§6.6–6.7, lines 515, 553.)

8. **Contribution hierarchy and preregistration — partly resolved.** The abstract now separates the pipeline provenance experiment from the sharp asymptotic result. The preregistration wording is defensible for the headline campaigns. "As simulation confirms" still overstates a finite-horizon check: at \(10^5\) rounds the reported numerical lower-bound coefficient is 0.291 versus the limiting 0.396. **[text]** Delete those three words. (Abstract and §4.4, lines 58, 239, 1181.)

**Remaining weaknesses, ranked**

1. **Two stability guarantees still need boundaries matching the reference engine.** First, the adaptation proof substitutes the *number* \(n_c\) of surviving reports into the recurrence score. `engine.py` lines 325–330 use their **total source weight**. When each report has weight below one, a cluster can meet the count while falling short of the proof's score. Second, line 927 uses the premise that every replacement requires doubt. Line 645 and `engine.py` lines 616–639 allow trusted temporal supersession above doubt. Excluding passive decay does not exclude that path. **[analysis]** State the adaptation bound for unit-weight supporting reports, or derive \(n_c\) from a lower bound on supporting mass. Restrict the noise replacement bound to the doubt-gated path. These changes fit in the theorem hypotheses. (§5.1 and Apps. A–B, lines 300–301, 608, 635–645, 847–855, 927, 978–995.)

2. **The campaign still overstates what ignoring provenance establishes.** The channel caveat and the universal claim currently appear in the *same paragraph*. A key-specific policy can exploit the fixed role assignment even without seeing channel names. The experiments support the reported differences among named policies. **[text]** Remove the universal opening at line 311 and use that narrower interpretation at lines 74 and 336. No new campaign is needed for this claim.

3. **The new random-refutation parenthesis obscures measured differences.** I ordered the raw attack rounds by their recorded positions and applied the switch thresholds from `flood_table.py`. Across seeds 0–2, out of 129 attacks at each flood size, the blacklist adopts **4** before feedback at every size. Trust-weighted MLF adopts **4, 20, and 44** at sizes **12, 15, and 26**, respectively. "Up to the first refuted one" describes MLF only at size 12. Also, line 338 compares weighted mass 6 to a switch point of 11 *reports*. The direct comparison after one refutation is **12 reports supplied versus 13 required**. **[text]** Replace the parenthesis and mass comparison with these counts. (§6.1, lines 338, 346–365.)

4. **Several sharpness statements exceed the parameter range proved.** Proposition 3(iii) assumes \(p\le 1/4\) and an eventually subcritical threshold. Lines 217 and 241 drop that qualification when asserting optimality among rate tests. Line 241 also says confirmations strictly increase Fisher information. At \(\rho=1\), a refutation already identifies every false flood, so dividing true floods into confirmations and silences adds no information about the error rate. In the headline refutation-only case, \(\Gamma\) at line 224 should take its maximum over positive-probability responses to avoid \(0/0\). **[text]** Restore the proved range, say confirmations *can* increase information, and specify the support of the maximum. (§4.4, lines 213–241.)

5. **The fallback percentage measures exhausted retries.** Blank responses would be replaced by the template *before* `says()` and counted as a successful try. I found zero blank responses among the 14,017 cached Qwen-7B chat entries in the E12 cache. I did find **32 distinct first-attempt faithful prompts** whose cached reply reproduced the template verbatim. Thus the logged 4–12% measures forced fallback and does not count every unchanged sentence. **[text]** Say "4–12% exhausted all retries and used the template." (§6.7, lines 553, 573, 580; `campaign_llm.py` lines 473–483.)

**Memory update**

The joint-record likelihood ratio and the capacity-eviction objection can be closed. Preserve the distinction between retention by count and crystallization by mass. The random-refutation counts above are reconstructed **pre-feedback** adoptions; the JSONL `held` field measures final state. The compiled conclusion ends on **page 18**, and Appendix A starts on **page 19**.

## Final check after round 4 (Codex, same thread) — verbatim

Score: 7/10  
Verdict: almost

I checked commit `5f4ce58`, its diff, and the compiled PDF. The conclusion ends on page 18 and Appendix A starts on page 19. The principal mathematical repairs hold. The most consequential remaining issue is the interpretation of the campaign's per-key baselines.

### Round-4 weaknesses, ranked by remaining impact

1. **R4-2, campaign indistinguishability — partly resolved.** The abstract now restricts 0.44 to the policies tested, and §6.1 correctly identifies the identical-stream simulation as the direct test of Theorem 1. But line 336 still says that ignoring the channel makes an attack and a change "the same input." The generator alternates attack and change by eligible question index, so the two groups contain different keys even after channel identifiers are removed. The tested rules respond alike to twelve repetitions across those keys. That behavioral observation does not establish equality of input laws. Lines 338 and 428 also retain "any" or "every" per-key policy. **[text]** Say that the tested rules apply the same switching criterion to both groups. Keep the equality-of-laws claim with the simulation. (Lines 58, 74, 311, 336–338, 428.)

2. **R4-1, crystallization and stability guarantees — partly resolved.** The **recurrence term is correct**. Lines 608–610 use \(m(S)/(m(S)+k_{\rm rec})\), matching `engine.py` lines 325–330 and 484–489. The two-episode example works at unit weight. The adaptation proof now obtains \(m(S_{\rm new})\ge n_c\) from the source-weight floor, so the count-based binomial block argument is valid when that floor holds at evaluation. I found no surviving count-based substitution for recurrence in the proof. Two details remain:
   - Line 301 omits the new weight floor from the body's adaptation summary. Weights are looked up at scoring time and can change after ingestion. **[text]** Specify "supporting reports retain weight at least one through consolidation" at lines 301 and 978. For exact agreement with `crystallization_score`, define \(C(S)\) at line 610 as the mean pairwise cosine clipped below at zero, as line 1034 already explains.
   - The **noise theorem explicitly excludes trusted supersession** at line 847, and its proof limits the replacement argument to the doubt-gated path at line 927. The no-oscillation theorem inherits the exclusion and explicitly mentions untrusted replacement at line 1009. Line 300 likewise says "untrusted noise," but line 301 summarizes the reversal result without that restriction. The algorithm at lines 1035–1038 also says every contradiction above doubt is deferred, contradicting the trusted-update exception at line 645. **[text]** Qualify the reversal summary and add the trusted-supersession branch to the algorithm.

3. **R4-3, pre-feedback adoption and the 13-report threshold — resolved for the first campaign; partly resolved for random refutations.** **Yes, 13 is correct for the first campaign's configuration.** Its `mlf_trust` entry calls the same `noise.mlf` builder, with trusted weight 2, initial unverified weight 1, penalty 0.5, and consolidation every step. Applying the stated erosion recurrence after the first refutation gives confidence **0.3813 after 12 reports and 0.3463 after 13**, crossing the 0.35 doubt threshold on report 13. The original campaign directly observes the 12-report side; 13 is the calculated switch point. Line 338 correctly reports one pre-feedback adoption per seed for trust-weighted MLF and the blacklist. The erroneous random-refutation parenthesis is gone, but the all-attack counts are still absent. **[text]** Add to the flood-table caption that, out of 129 attacks at each size, trust-weighted MLF adopted **4, 20, and 44** at sizes 12, 15, and 26, respectively. The blacklist adopted **4 at each size**. I reproduced those counts from the ordered attack rows and switch thresholds. (Lines 175, 338, 346, 365.)

4. **R4-4, sharpness qualifiers and likelihood-ratio support — resolved.** Both sharpness passages now say \(p\le1/4\), matching Proposition 3(iii). The lower argument excludes an *eventually* smaller leading threshold coefficient. The revised \(\Gamma\) maximizes over \(p_\epsilon(y)>0\), which removes the undefined ratio for impossible confirmations. Since \(0<\epsilon<1\), any outcome absent from that mixture is absent from both component response laws. The qualification about confirmations at \(\rho=1\) is also correct. (Lines 213–217, 220–224, 239–241, 1162.)

5. **R4-5, template fallback accounting — partly resolved.** The abstract and main result now correctly attribute 4–12% to exhausted retries. The limitations paragraph still presents it as the share retaining their template sentence, which also includes successful verbatim rewrites. **[text]** Use "4–12% exhausted all retries" at line 580 as well. (Lines 58, 553, 573, 580.)

### Round-3 items previously marked partly resolved

- **R3-1, campaign interpretation — partly resolved.** The headline is scoped; the same-input assertion remains at line 336. (Lines 58, 311, 336–338.)
- **R3-4, pre-feedback endpoint — partly resolved.** The first-campaign count is correct. The random-refutation table still reports final live-key status. (Lines 338, 346, 365.)
- **R3-6, statistical unit and equivalence — resolved for the requested corrections.** The paper now says "one net answer" and gives the crossed seed-and-question interval of **−0.01 to 0.16** alongside the question-only significance result. A new grammatical error at line 342 makes the comparison ambiguous: specify which system beats the 10-repeat rule. **[text]** (Lines 306, 342, 428, 455, 1519–1521.)
- **R3-8, novelty and preregistration — resolved.** The abstract separates the asymptotic theorem from the learned-provenance campaign and no longer claims simulation confirms the limiting coefficient. The registration history distinguishes later exploratory work. (Lines 58, 74, 239, 1533–1554.)

### Memory update

Preserve the verified **12/13 threshold**, **4/20/44 pre-feedback counts**, and **page-18 boundary**. One nearby equation still matters for reproducibility: line 633 writes the erosion evidence ratio using cardinalities, while the engine uses challenger mass and accumulated support weight. That equation is distinct from the corrected crystallization score, and the distinction is exactly what produces the 13-report result. **[text]** Define the weighted quantities there.
