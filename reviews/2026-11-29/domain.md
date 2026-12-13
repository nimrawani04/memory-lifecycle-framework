# Peer Review Report

## Manuscript Information
- **Title**: Stale or Poisoned? An Adaptation--Robustness Duality for LLM Agent Memory
- **Manuscript ID**: n/a (simulated review)
- **Review Date**: 2026-11-29
- **Review Round**: Round 1

---

## Reviewer Information

### Reviewer Role
Peer Reviewer 2 (Domain)

### Reviewer Identity
Theorist in sequential hypothesis testing and online learning (minimax lower bounds, CUSUM/SPRT, change detection, mistake bounds).

### Review Focus
I checked whether the theory in Section 3 and Section 4 (main.tex 109-291) and its proofs (Appendix "Proofs for Section 4", main.tex 1117-1199) are correct, whether the constants are what the paper says, and which results are classical results under a new name. I also checked whether the related work covers contamination limits, Byzantine learning, truth discovery and change detection. I did not assess the LLM pipeline.

---

## Overall Assessment

### Recommendation
- [x] **Major Revision**

### Confidence Score
4. The proofs are squarely in my area. I re-derived every proof step listed under Strengths, and I recomputed the stated constants in Python (scipy). I am less sure of how this venue weighs the systems contribution against the theory.

### Summary Assessment
The paper says that resisting a planted value and adapting to a real change are the same test whenever the two produce reports with the same law (Le Cam). It then studies a channel's record as the way out of this limit: a lifetime bound for capped multiplicative trust, a record-level indistinguishability corollary, a likelihood-ratio rule against a fixed attacker, a refutation-rate test against an adaptive attacker with a second-order term sqrt(l ln l / I), and the value of noisy queries. I re-derived every proof in Section 4 and found **no incorrect step**. The second-order analysis (Theorem 7 lower bound, Propositions 5 and 6) is careful and, as far as I know, new in this model. The constants check out numerically (1/sqrt(I) = 0.396; 0.485 and 0.686; w = 312; H <= 3/4 and pi^2/6 - 1; bounds 648, 560, 392.1, 483.8 and 68.1). The problems are framing, not mathematics. Three results the paper numbers as theorems, or lists as contributions, are classical results under new names: Theorem 1 is Le Cam's two-point bound applied to the event {tau <= n}, Theorem 3 is the Neyman-Pearson lemma, and Proposition 1 is the weighted-majority/DSybil potential argument. The query theorem's headline gloss, that a query is "worth exactly eps(1-2eta) attacks", depends on the units chosen and is stated inconsistently. The related work misses the closest classical precedents: Huber's robust tests, Kearns and Li on malicious errors, Byzantine quickest change detection, the impossibility of testing forecasters, and the founding truth-discovery papers. The mathematics is sound and the authors are unusually candid in places. With honest labels and fuller positioning this is a solid theory-plus-measurement paper. As written, it claims more novelty than it has.

---

## Strengths

1. **The proofs are correct.** I re-derived each of the following and found no error:
   - Theorem 4 (minimax, line 206): the bound rho * E[A] <= E[K_s] <= b_l + 1 by optional counting, and H <= 3/4 via the integral of exp(-2 t^{1/3}) = 3/4.
   - Proposition 4(i) (line 213): (t+1)^{-2} sums to pi^2/6 - 1.
   - Proposition 4(iii) (proof at line 1164): Slud's inequality for p <= 1/4. The step 4L >= 1 + 2L needs L >= 1/2, and L >= 1 holds.
   - Theorem 7 (line 220, proof at line 1174): change of measure with the cap Lambda <= Gamma sqrt(l), the submartingale Lambda^theta, Doob, and a Taylor expansion giving phi = 1 + theta(1+theta) delta^2 I / 2. The optimal theta = (1/2 - c)/(2c) gives the exponent -(1/2 - c)^2/(4c), and the O(delta^3) term vanishes because l delta^3 -> 0.
   - Proposition 6 (horizon, line 231): the case split correctly avoids the monotonicity of b_t that the minimax proof used.
   - Theorem 8 (query, line 263): the identity A - eps C/(1 - eps) = -eps(1 - 2eta) sum E[Q(D^1 - D^0)] is exact, and part (ii) attains it to first order. The rule's attack bound and the lower bound from (i) coincide at eps(1 - q(1 - eta)) l.
   - Proposition 9 (factors, line 253): the concavity argument for g_- < 0 is right.
2. **Exact Fisher-information identity.** In the refute-only case I = rho/(eps(1 - eps rho)) = rho^2/sigma_p^2, so the upper and lower constants meet at 1/sqrt(I). The claim "attains, up to a constant factor arbitrarily close to 1, when it knows the horizon and the trusted source only refutes" (abstract, line 59) is accurate as stated. For each d > 0 the rule's limsup is at most sqrt(1+d)/sqrt(I), and for each a < 1/sqrt(I) the liminf over rules with bounded rejections is at least a.
3. **Candour.**
   - "The inequality itself is standard" (line 121) and "the rule is not new, the guarantees are" (line 291).
   - Section 4.4 states the open sqrt(2) gap for rules that do not know the horizon and the case of a trusted source that also confirms (line 242).
   - The paper admits that the threshold it ran was not the theorem's (Section 5, "The threshold was not the theorem's").
   - It names laundered attacks as defeating every guarantee.
4. **The second-order term is a genuine result, not a relabelling.** The local-alternative attacker at deviation a sqrt(ln l / l), capped at Lambda = sqrt(l), is a clean construction. Matching it with a final-window rate test settles the optimal constant in this model. The technique is standard (see M5), but I do not know of this statement elsewhere.
5. **The simulation checks have asserts.** For example, `bench/query_rule.py` lines 63 and 110, and `results/query_rule.txt` reproduces the numbers quoted at line 271.

---

## Weaknesses and Findings

Severity scale: Critical = invalidates a claim. Major = must be fixed before acceptance. Minor = should be fixed.

**No Critical findings.** I found no incorrect proof step and no hidden assumption that breaks a stated result.

### M1 (Major). Theorem 3 is the Neyman-Pearson lemma, unnamed
- **Where:** Theorem 3 "The best use of a record" (line 187; proof at line 1136); discussed at lines 71 and 196.
- **What:** The bound C - nu A <= sum (...)^+, and the fact that a threshold on Lambda attains it, are the Bayes/Neyman-Pearson test applied pair by pair (i, record). The "fractional knapsack" in the proof is the Neyman-Pearson lemma, including the randomisation at the threshold. Reading ln Lambda as a multiplicative trust weight is Wald's SPRT statistic. The paper never names Neyman-Pearson, presents the result as "the best record rule", and lists it as a contribution (line 80).
- **Fix:** Call it a Proposition and write "by the Neyman-Pearson lemma [Neyman and Pearson 1933]". Keep the useful interpretation (silence counts when sigma > rho; no cap; flood size is irrelevant) as the contribution. Cite Wald for the log-likelihood-ratio weight.

### M2 (Major). Theorem 1 is Le Cam applied to one event, and is still contribution 1
- **Where:** Theorem 1 (line 109-119), contribution 1 (line 79), intro (line 69).
- **What:** The paper concedes that the inequality is standard (line 121). It still claims "the sequential form, for a stopping time" as what distinguishes it from CAPTURE's one-shot form. But {tau_B <= n} is just an event in sigma(Z_1..n, U), so the TV inequality applies with no further argument. The equal-distribution statement for delta_n = 0 is immediate. There is no sequential content beyond what the definition of TV gives.
- **Fix:** Call it an Observation or Lemma ("Le Cam's two-point bound, read for memory"). Recast contribution 1 as the framing and the delta_n table (Table 1), not as a theorem. Delete "ours is the sequential form ... which is what lets a record ... be analysed" (line 69). The record analysis does not use Theorem 1; it uses Corollary 2's own coupling.

### M3 (Major). Proposition 1 is the weighted-majority/DSybil potential argument, but contribution 2 presents it as new
- **Where:** Proposition 1 (line 165-171; proof at line 1118), intro (line 71), contribution 2 (line 80).
- **What:** The proof has two parts. The weight satisfies w <= w0 phi^k r^j, and adoption needs w >= 2/R, so k <= log_{1/phi}(R w0 / 2). That is the halving/weighted-majority potential bound [Littlestone and Warmuth 1994]. The expected count (k* + 1)/p is a negative-binomial step, the same geometric argument DSybil uses. Section 4 (line 162) does credit DSybil and weighted majority, which I appreciate. But the intro says "We prove ..." and contribution 2 lists "a lifetime bound" as a contribution with no qualifier.
- **Also, a hidden scope limit:** With r > 1 the bound is (k*(J) + 1)/p, where J is the attacker's own number of confirmations. An attacker that mixes true reports with attacks controls J, so for r > 1 the bound is not a lifetime bound at all. Each confirmation buys ln r / ln(1/phi) refutations. The text at line 174 ("An attacker who first builds a record ... then turns, is held to the same bound") is true only for a prefix of true reports, not for a mixed record. Line 258 concedes this later, but the proposition should say it.
- **Fix:** Retitle it "Lifetime bound (adapted from [dsybil], [littlestone1994])". Move it out of the contribution list, or qualify it there. Add to the statement: "for r > 1 the bound depends on the attacker-controlled J and is not a lifetime bound against an attacker that mixes true reports with attacks."

### M4 (Major). The query theorem's gloss depends on units and double-counts
- **Where:** Theorem 8 (line 263-269), gloss (line 271), intro (line 71: "is worth exactly eps(1 - 2eta) attacks").
- **What:** Eq. (query) is exact, and part (ii) attains it to first order, so the inequality is not the problem. The gloss is.
  - Per query, the rule removes eps(1 - eta) attacks and loses (1 - eps) eta true floods.
  - The number eps(1 - 2eta) is the net value only when a true flood is priced at eps/(1 - eps) attacks, which is Corollary 2's exchange rate: -eps(1 - eta) + (eps/(1 - eps))(1 - eps) eta = -eps(1 - 2eta).
  - At equal losses L, the paper's own decision rule two sentences later gives the net value eps - eta. That is why the threshold is kappa + eta < eps, not kappa < eps(1 - 2eta).
  - So line 271 ("each query is worth eps(1 - 2eta) attacks and costs the honest channel (1 - eps) eta true floods") double-counts: the cost is already netted inside eps(1 - 2eta).
- **Also:** The model leaves one point unstated. rho_q = q(1 - eta) + (1 - q) rho implies that a queried flood gets no ordinary response from the trusted source.
- **Fix:** State the units: "in the exchange rate eps/(1 - eps) of Corollary 2, a query is worth eps(1 - 2eta); it removes eps(1 - eta) attacks at a cost of (1 - eps) eta true floods". Drop "exactly" from the intro or tie it to that exchange rate. State the response model for queried floods.

### M5 (Major). Related work misses the closest classical precedents
- **Where:** Related work, last paragraph (line 93); after Theorem 1 (line 121-123); change detection (line 159); novelty paragraph (line 291).
- **What is missing, and why each item matters:**
  - **Robust testing.** Huber's robust probability ratio test [Huber 1965] and Huber-Strassen minimax tests [1973] are the origin of the statement that no test has power when the two uncertainty sets overlap. The paper cites only Fauss et al. 2021 for this.
  - **Malicious noise in learning.** Kearns and Li [1993] prove, by the same indistinguishability argument, that accuracy eps is impossible once the malicious rate reaches eps/(1 + eps). This is the closest classical cousin of the ratio eps/(1 - eps) in Corollary 2.
  - **Byzantine and robust change detection.** Byzantine-fault-tolerant quickest change detection [Bayraktar and Lai 2015; Fellouris, Bayraktar and Lai 2018] and minimax robust CUSUM [Unnikrishnan, Veeravalli and Meyn 2011] treat adversarial sensors in exactly the change-detection setting of line 159.
  - **Testing forecasters.** The impossibility of testing forecasters/experts [Sandroni 2003] is the game-theoretic form of "an attacker matching honest statistics has their record".
  - **Truth discovery.** Only an attack paper on truth discovery [Miao 2018] is cited. The founding papers should be: Dawid-Skene [1979], TruthFinder [Yin, Han and Yu 2008], source-copying detection [Dong, Berti-Equille and Srivastava 2009, which bears directly on laundering], and the survey [Li et al. 2016].
  - **Partial feedback and queries.** Apple tasting [Helmbold, Littlestone and Long 2000] and label-efficient prediction [Cesa-Bianchi, Lugosi and Stoltz 2005] are the online-learning precedents for Section 4.5 and for refutations arriving only on some rounds.
  - **Stealthy attacks.** Detectability-constrained attacks in control, where the attacker keeps its KL divergence below a detection budget [Bai, Pasqualetti and Gupta 2017], are the same idea as the capped attacker.
  - **Lower-bound technique.** Theorem 7 should be positioned against the standard change-of-measure template [Lai and Robbins 1985].
  - **The sqrt(2) constant (search lead).** The sharp sqrt(2) in Proposition 4(ii)-(iii) is a known complete-convergence fact for sums at the sqrt(n log n) scale; see work by Davis and by Gut and Spataru on precise asymptotics [UNVERIFIED]. Rubin-Sethuraman alone is not the best attribution.
- **Fix:** Add a short paragraph on each item. Soften the claim at line 123 that the authors are "not aware of a statement for agent memory".

### M6 (Major). "Best guarantee against every attacker" for the rate test is asymptotic and misleads at realistic horizons
- **Where:** Line 258 ("a refutation-rate test is the best guarantee against every attacker, after a transient"), Table 6 (line 273-289), and the intro (line 71: "the best rule to first order").
- **What:** At l = 3000 with eps = 0.1 and rho = 0.6, the transient is 260 attacks (557.7 against eps l = 300, line 1152), so the "second-order" term almost equals the first-order term. The paper's own Table e6 (line 466-480) shows the rate rule conceding 85 attacks where the capped rules concede 1 to 3. The first-order optimality is also close to trivial. The lower bound is just the matching attacker of Corollary 2, so any rule that keeps (1 - eps) l true floods concedes eps l.
- **Fix:**
  - Call Theorem 4 what it is, "first-order optimal; adaptive-attacker upper bound", not "minimax".
  - State the horizon at which the transient falls below eps l. That needs roughly l >> (sigma_p / (rho eps))^2 ln l, which is thousands of rounds for these parameters.
  - Qualify "best" in the abstract-level claims.

### m1 (Minor). The scope of "no rate test has a smaller constant"
- **Where:** Line 217 and line 242; Proposition 4(iii) (line 213).
- **What:** Part (iii) needs p <= 1/4 (Slud's inequality) and b_t <= pt + sigma_p sqrt(2 t ln t) - 1 for all large t. Oscillating boundaries, and p > 1/4, are not covered.
- **Fix:** Say so where the sharpness claim is made.

### m2 (Minor). "Arbitrarily close to 1" hides a cost
- **Where:** Proposition 6 (line 231).
- **What:** The bounded honest-rejection constant, and the "large l" threshold, both blow up as d -> 0. "Arbitrarily close to 1" describes a family of rules, one per d, not one rule.
- **Fix:** Add one sentence saying this.

### m3 (Minor). The l^{0.55} illustration is not asymptotically valid
- **Where:** The paragraph after the proof of Proposition 6 (line 1188).
- **What:** The illustration uses a cap of l^{0.55}. Since l^{0.55} eventually dominates sqrt(l ln l), the term f Gamma h M overwhelms the bound for large l. The value at l = 10^5 is a finite-l illustration only.
- **Fix:** Say so, or use M = sqrt(l) as the theorem does.

### m4 (Minor). Proposition 9's message is the classical non-robustness of a mis-specified SPRT
- **Where:** Proposition 9 (line 253).
- **What:** A likelihood-ratio test built for one alternative fails against intermediate alternatives. This is what motivates mixture and GLR tests [Lorden 1971; Lai 1998, already cited].
- **Fix:** Say so and cite them there.

### m5 (Minor). The simulation checks sit on the bounds
- **Where:** `results/query_rule.txt`; line 271 and line 1152.
- **What:** The watching attacker keeps K_t at b_t, so the simulated means equal the bounds: 392.5 against 392.1 and 247.6 against 247.5, both less than 1 s.e. above. These runs test tightness. They cannot detect a bound that is wrong by less than 3 s.e., which is the tolerance in the asserts.
- **Fix:** Report this and the s.e. explicitly. Add a check that runs off the bound, for example with a sub-optimal attacker.

### m6 (Minor). The two-rate case is incomplete
- **Where:** Theorem 4 (line 206); extension at line 1154.
- **What:** The theorem assumes that honest mistakes and attacks are refuted at the same rate rho. The extension to two rates gives no optimality part.
- **Fix:** Point to this case in Table 6, where "refutation rate" currently reads as unconditional.

---

## Questions for Authors
1. Is any part of Theorem 1's "sequential form" not implied by applying TV to the single event {tau_B <= n}? If not, will you relabel it?
2. For r > 1, what lifetime guarantee does Proposition 1 give against an attacker that mixes true reports with attacks? If none, will you restrict the lifetime claim to r = 1?
3. In Theorem 8, which currency does "worth exactly eps(1 - 2eta)" use, and why does the deployment rule then use eps - eta?
4. Does the lower bound of Theorem 7 survive an attacker that does not know l, for example a doubling-trick attacker? That would bear on the open sqrt(2) gap for rules that do not know the horizon.

---

## References I Suggest

~~~yaml suggested-references
- title: "On the problem of the most efficient tests of statistical hypotheses"
  authors: ["Neyman, J.", "Pearson, E. S."]
  year: "1933"
  doi: null
  arxiv_id: null
- title: "A robust version of the probability ratio test"
  authors: ["Huber, P. J."]
  year: "1965"
  doi: null
  arxiv_id: null
- title: "Minimax tests and the Neyman-Pearson lemma for capacities"
  authors: ["Huber, P. J.", "Strassen, V."]
  year: "1973"
  doi: null
  arxiv_id: null
- title: "Learning in the presence of malicious errors"
  authors: ["Kearns, M.", "Li, M."]
  year: "1993"
  doi: null
  arxiv_id: null
- title: "Byzantine fault tolerant distributed quickest change detection"
  authors: ["Bayraktar, E.", "Lai, L."]
  year: "2015"
  doi: null
  arxiv_id: null
- title: "Efficient Byzantine sequential change detection"
  authors: ["Fellouris, G.", "Bayraktar, E.", "Lai, L."]
  year: "2018"
  doi: null
  arxiv_id: null
- title: "Minimax robust quickest change detection"
  authors: ["Unnikrishnan, J.", "Veeravalli, V. V.", "Meyn, S. P."]
  year: "2011"
  doi: null
  arxiv_id: null
- title: "The reproducible properties of correct forecasts"
  authors: ["Sandroni, A."]
  year: "2003"
  doi: null
  arxiv_id: null
- title: "Maximum likelihood estimation of observer error-rates using the EM algorithm"
  authors: ["Dawid, A. P.", "Skene, A. M."]
  year: "1979"
  doi: null
  arxiv_id: null
- title: "Truth discovery with multiple conflicting information providers on the web"
  authors: ["Yin, X.", "Han, J.", "Yu, P. S."]
  year: "2008"
  doi: null
  arxiv_id: null
- title: "Integrating conflicting data: the role of source dependence"
  authors: ["Dong, X. L.", "Berti-Equille, L.", "Srivastava, D."]
  year: "2009"
  doi: null
  arxiv_id: null
- title: "A survey on truth discovery"
  authors: ["Li, Y.", "Gao, J.", "Meng, C.", "Li, Q.", "Su, L.", "Zhao, B.", "Fan, W.", "Han, J."]
  year: "2016"
  doi: null
  arxiv_id: null
- title: "Apple tasting"
  authors: ["Helmbold, D. P.", "Littlestone, N.", "Long, P. M."]
  year: "2000"
  doi: null
  arxiv_id: null
- title: "Minimizing regret with label efficient prediction"
  authors: ["Cesa-Bianchi, N.", "Lugosi, G.", "Stoltz, G."]
  year: "2005"
  doi: null
  arxiv_id: null
- title: "Asymptotically efficient adaptive allocation rules"
  authors: ["Lai, T. L.", "Robbins, H."]
  year: "1985"
  doi: null
  arxiv_id: null
- title: "Data-injection attacks in stochastic control systems: Detectability and performance tradeoffs"
  authors: ["Bai, C.-Z.", "Pasqualetti, F.", "Gupta, V."]
  year: "2017"
  doi: null
  arxiv_id: null
~~~

---

## Minor Issues
- Theorem 4's label is `thm:minimax`, but the theorem is first-order only. Rename the label and the prose to match.
- Table 6 (line 279-288) puts "within sqrt(2) of the least" under the refutation-rate rule without saying "refute-only". Add the condition.
- Line 217 credits Rubin-Sethuraman's moderate deviations for the sqrt(2) constant. The relevant result is complete convergence at the sqrt(n ln n) scale (see M5).

## Recommendation and Top 3 Changes
**Major Revision.** The mathematics holds up. The novelty labels and the positioning do not.
1. **Relabel the classical results.** Theorem 1 becomes Le Cam's bound applied to an event. Theorem 3 becomes the Neyman-Pearson lemma, with the Wald/SPRT reading of the weight. Proposition 1 becomes "adapted from DSybil and weighted majority", with its r > 1 scope stated. Rewrite contributions 1 and 2 to match.
2. **Fix the query gloss.** State the exchange-rate units of eps(1 - 2eta), remove the double count at line 271, drop "exactly" in the intro, and state the response model for queried floods. Qualify "minimax" and "best guarantee" for the rate test with the size of the transient at realistic horizons.
3. **Add the missing related work and position Theorem 7.** Add Huber's robust tests, Kearns-Li, Byzantine and robust quickest change detection, testing forecasters, foundational truth discovery and source copying, apple tasting and label-efficient prediction, and stealthy attacks. Place Theorem 7 against the Lai-Robbins change-of-measure template and the complete-convergence results.
