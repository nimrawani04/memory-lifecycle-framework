# Le Cam's two-point method, quickest change detection, and robust or adversarial lower bounds: canonical citations for the indistinguishability bound

Scope: statistical-theory foundations and citations for the paper's bound "for every memory policy and every n, P_attack(tau_A <= n) >= P_change(tau_B <= n) - delta_n, where delta_n = TV(law of first n reports in attack world, law in change world)".

How metadata was verified: every bibliographic record marked "[Crossref-verified]" was pulled from the Crossref REST API (`api.crossref.org/works/<DOI>`) on 2026-11-07. Fields: authors, title, venue, volume, issue, pages, year, publisher. Statements about content are sourced separately. Anything not checked against a primary index is marked UNVERIFIED.

## Q1. What is the canonical citation for Le Cam's two-point method and the TV form of the testing bound, and which parts of the paper's proof are standard?

### Takeaway
The TV testing identity, inf over tests of {P1(error) + P2(error)} = 1 - TV(P1, P2), is standardly credited to Le Cam. The usual citations are Le Cam (1973), Le Cam (1986), and Yu (1997, Lemma 1), with Tsybakov (2009, Ch. 2), Wainwright (2019, Ch. 15) or Duchi's notes as textbook pointers. The paper's inequality P_A(E) >= P_B(E) - TV is the definition of total variation (a supremum over events) applied to the event E = {tau <= n}. The technique is standard. The paper's contribution is the modelling step: showing that an attack world exists whose report law is within delta_n of a change world.

### Cited Findings
**Bibliographic records (all [Crossref-verified])**
- L. Le Cam (1973). "Convergence of Estimates Under Dimensionality Restrictions." *The Annals of Statistics* 1(1): 38-53. Institute of Mathematical Statistics. DOI 10.1214/aos/1193342380 — [Crossref](https://api.crossref.org/works/10.1214/aos/1193342380)
- L. Le Cam (1986). *Asymptotic Methods in Statistical Decision Theory*. Springer Series in Statistics, Springer New York. DOI 10.1007/978-1-4612-4946-7 — [Crossref](https://api.crossref.org/works/10.1007/978-1-4612-4946-7)
- B. Yu (1997). "Assouad, Fano, and Le Cam." In D. Pollard, E. Torgersen, G. L. Yang (eds.), *Festschrift for Lucien Le Cam*, Springer New York, pp. 423-435. Chapter DOI 10.1007/978-1-4612-1880-7_29; book DOI 10.1007/978-1-4612-1880-7 — [Crossref chapter](https://api.crossref.org/works/10.1007/978-1-4612-1880-7_29), [Crossref book/editors](https://api.crossref.org/works/10.1007/978-1-4612-1880-7). The book subtitle "Research Papers in Probability and Statistics" is often cited but does not appear in the Crossref title field (UNVERIFIED).
- A. B. Tsybakov (2009). *Introduction to Nonparametric Estimation*. Springer Series in Statistics, Springer New York. Book DOI 10.1007/b13794 — [Crossref](https://api.crossref.org/works/10.1007/b13794). Chapter 2 is "Lower bounds on the minimax risk", pp. 77-135, chapter DOI 10.1007/978-0-387-79052-7_2 (Crossref online date 2008-10-25) — [Crossref](https://api.crossref.org/works/10.1007/978-0-387-79052-7_2)
- M. J. Wainwright (2019). *High-Dimensional Statistics* (Cambridge University Press). Book DOI 10.1017/9781108627771 — [Crossref](https://api.crossref.org/works/10.1017/9781108627771). Chapter 15 is "Minimax lower bounds", pp. 485-523, chapter DOI 10.1017/9781108627771.015 — [Crossref](https://api.crossref.org/works/10.1017/9781108627771.015). The subtitle "A Non-Asymptotic Viewpoint" and series volume 48 come from memory (UNVERIFIED).
- J. Duchi, *Lecture Notes on Statistics and Information Theory*. The fetched version is dated December 6, 2023, from the Stanford Stats 311 course page. — [Duchi notes PDF](https://web.stanford.edu/class/stats311/lecture-notes.pdf)

**What each source establishes and how the bound is attributed**
- Duchi, Section 2.3.1, titled "Le Cam's inequality and binary hypothesis testing", Proposition 2.3.1:
  - Statement: for any P1, P2 on X, inf over tests psi of {P1(psi != 1) + P2(psi != 2)} = 1 - ||P1 - P2||_TV.
  - Proof: write a test as an acceptance region A; then the error sum equals 1 - (P1(A) - P2(A)); take the supremum over A.
  - Attribution: Duchi calls it "a standard result of Le Cam (see [127, 177, Lemma 1])", where [127] is Le Cam 1986 and [177] is Yu 1997, pp. 423-435.
  - — [Duchi notes](https://web.stanford.edu/class/stats311/lecture-notes.pdf)
- Duchi restates the result in Section 8.3 "Le Cam's method" as equation (8.3.1) and uses it as the base of the two-point minimax lower bound (8.3.2)-(8.3.3). Chapter 8 is titled "Minimax lower bounds: the Le Cam, Fano, and Assouad methods" and cites [177] (Yu 1997) as the source of the three standard techniques. Section 10.1 presents "Le Cam's convex hull method", the generalization of the two-point method to composite hypotheses. — [Duchi notes](https://web.stanford.edu/class/stats311/lecture-notes.pdf)
- Duchi also refers to the identity as "Le Cam's testing lower bounds (Proposition 2.3.1)" and "Le Cam's testing equality (Proposition 2.3.1)" in later chapters. — [Duchi notes](https://web.stanford.edu/class/stats311/lecture-notes.pdf)
- Acharya, Sun and Zhang ("Differentially Private Assouad, Fano, and Le Cam") cite Le Cam's method as "Lemma 1 of [Yu97]". They say Yu's chapter gives an exposition of the three methods, and their own title is modelled on Yu's. This comes from a search snippet; the paper text was not opened. — [arXiv 2004.06830](https://arxiv.org/pdf/2004.06830)
- Yu 1997's publisher abstract describes the chapter as linking and comparing Le Cam's, Assouad's and Fano's methods on estimating smooth densities on [0,1]. — [Springer Professional listing](https://www.springerprofessional.de/en/assouad-fano-and-le-cam/13737444)
- Wainwright, Chapter 15:
  - A 2026 lecture outline lists the chapter topics as basic framework, divergence measures, from estimation to testing, Le Cam's two-point method, and Fano's method. It labels "Le Cam's inequality" as Lemma 15.3, a bound of TV by a Hellinger expression, and also lists Pinsker-Csiszár-Kullback. — [HDS Ch15 slides (secondary)](https://suehkim.github.io/files/260429_HDS_Ch15.pdf)
  - A 2023 paper cites "Le Cam's two-point method ... [Chapter 15.2]". — [arXiv 2506.22343 (secondary)](https://arxiv.org/pdf/2506.22343)
- Chen, Foster, Han et al. describe "Le Cam's convex hull method" as the general form of the two-point method. — [arXiv 2410.05117](https://arxiv.org/abs/2410.05117)

### Inferences
- **Name collision.** "Le Cam's inequality" means different things in different books.
  - In Duchi, it is the TV testing identity.
  - In Wainwright (according to secondary slides), and I believe in Tsybakov's "Le Cam's inequalities" (UNVERIFIED), it is the bound relating TV or affinity to the Hellinger distance or affinity.
  - Safest phrasing for the paper: "Le Cam's two-point (binary testing) bound", not "Le Cam's inequality".
- **Recommended citation string:** "the standard two-point (indistinguishability) argument of Le Cam [Le Cam 1973; Le Cam 1986]; see Yu (1997, Lemma 1), Tsybakov (2009, Ch. 2) and Wainwright (2019, Ch. 15) for textbook treatments".
  - Duchi's notes cite exactly Le Cam 1986 and Yu 1997 Lemma 1 for the TV form.
  - Le Cam 1973 is the usual primary-paper citation for the two-point and convex-hull lower-bound method in the minimax literature. I could not confirm this attribution from a fetched source (see Gaps).
- **What is standard in the paper's proof:**
  1. For any event E that depends only on the first n reports (and on the policy's own internal randomness, which is independent of the world), |P_A(E) - P_B(E)| <= TV(P_A^n, P_B^n). This is the definition of TV as sup over events of |P(E) - Q(E)|, extended to randomized decision rules by the data-processing inequality for TV.
  2. tau <= n is such an event whenever tau is a stopping time for the report filtration.
  3. Equivalently, viewing "flag at or before n" as a test of attack against change, type I error + type II error >= 1 - delta_n. This is Le Cam's two-point bound.
- **What is not standard (the paper's own contribution):** constructing the attack world and the change world whose report laws are delta_n-close, and the interpretation that one memory policy cannot be both stale-resistant and poison-resistant. The paper should claim the reduction and the modelling, not the inequality.
- **Caveat the paper should state if it applies:** if the agent's actions or memory writes influence future reports (closed loop, for example an attacker who adapts to what the agent stored), then the law of the first n reports depends on the policy. delta_n must then be defined either for the joint transcript under each policy or as a supremum over policies. Otherwise the "for every memory policy" quantifier is not justified by a policy-independent delta_n.
- **Optional useful corollaries:**
  - Pinsker: delta_n <= sqrt(KL_n/2), and KL_n = n·KL for i.i.d. reports. This connects the TV statement to the KL-based delay bounds of Lorden and Lai in Q2.
  - Bretagnolle-Huber: the error sum is at least (1/2)exp(-KL), which is informative when TV is near 1. Bretagnolle and Huber (1979), "Estimation des densités: risque minimax", *Z. Wahrscheinlichkeitstheorie verw. Gebiete* 47(2): 119-137, DOI 10.1007/BF00535278 — [Crossref](https://api.crossref.org/works/10.1007/bf00535278). Metadata verified; the exact inequality location in the paper is UNVERIFIED.

### Gaps
- I could not open the text of Le Cam (1973). Project Euclid returned HTML rather than the PDF. So I could not confirm which section or lemma of Le Cam 1973 contains the two-point or convex-hull testing bound, nor whether it is stated there in TV/affinity form. Attribution of the method to Le Cam 1973 is widespread, but my sources for it were general-knowledge statements, not a primary text.
- I could not open Yu (1997). That its Lemma 1 is "Le Cam's method" is confirmed only through secondary citations: Duchi's "[177, Lemma 1]" and Acharya et al.
- Tsybakov 2009, Chapter 2: the chapter title and pages are verified. The exact numbers of the two-hypothesis theorem (I believe Theorem 2.2 in Section 2.3, "Lower bounds based on two hypotheses") and of "Le Cam's inequalities" (I believe Lemma 2.3) are UNVERIFIED. The Springer page redirected to a login wall, and I did not use an unofficial copy.
- Wainwright Chapter 15: the subsection numbering (15.2 for Le Cam's method) comes only from secondary sources.

## Q2. Quickest change detection: is there a known no-power result, or a delay versus false-alarm trade-off expressed via a divergence?

### Takeaway
Yes, in KL form. Lorden (1971) and, for non-i.i.d. data, Lai (1998) give the asymptotic lower bound: worst-case detection delay >= |log alpha| / I x (1 + o(1)) for any procedure with false-alarm rate <= alpha, where I is the KL information number. CUSUM (Page 1954) attains it, and Moustakides (1986) proved CUSUM exactly optimal. When I = 0 (the post-change law equals the pre-change law), the bound becomes infinite: no procedure can detect faster than it false-alarms. Robust QCD (Unnikrishnan-Veeravalli-Meyn 2011) designs for least-favourable post-change laws. The robust-testing survey of Fauß-Zoubir-Poor (2021) states explicitly that if the uncertainty sets intersect, the hypotheses are indistinguishable and the minimax test reduces to random guessing. I did not find a QCD paper that states the paper's finite-n TV form; that form is the paper's own (easy) contribution.

### Cited Findings
**Bibliographic records (all [Crossref-verified])**
- E. S. Page (1954). "Continuous Inspection Schemes." *Biometrika* 41(1-2): 100-115. OUP. DOI 10.1093/biomet/41.1-2.100 — [Crossref](https://api.crossref.org/works/10.1093/biomet/41.1-2.100)
- G. Lorden (1971). "Procedures for Reacting to a Change in Distribution." *The Annals of Mathematical Statistics* 42(6): 1897-1908 (December 1971). DOI 10.1214/aoms/1177693055 — [Crossref](https://api.crossref.org/works/10.1214/aoms/1177693055)
- G. V. Moustakides (1986). "Optimal Stopping Times for Detecting Changes in Distributions." *The Annals of Statistics* 14(4): 1379-1387. DOI 10.1214/aos/1176350164 — [Crossref](https://api.crossref.org/works/10.1214/aos/1176350164)
- T. L. Lai (1998). "Information bounds and quick detection of parameter changes in stochastic systems." *IEEE Transactions on Information Theory* 44(7): 2917-2929 (November 1998). DOI 10.1109/18.737522 — [Crossref](https://api.crossref.org/works/10.1109/18.737522), [IEEE Xplore](https://ieeexplore.ieee.org/abstract/document/737522)
- J. Unnikrishnan, V. V. Veeravalli, S. P. Meyn (2011). "Minimax Robust Quickest Change Detection." *IEEE Transactions on Information Theory* 57(3): 1604-1614 (March 2011). DOI 10.1109/TIT.2011.2104993 — [Crossref](https://api.crossref.org/works/10.1109/TIT.2011.2104993), [arXiv 0911.2551](https://arxiv.org/pdf/0911.2551)
- T. L. Molloy, J. J. Ford (2017). "Misspecified and Asymptotically Minimax Robust Quickest Change Detection." *IEEE Transactions on Signal Processing* 65(21): 5730-5742. DOI 10.1109/TSP.2017.2740202 — [Crossref](https://api.crossref.org/works/10.1109/tsp.2017.2740202)
- M. Fauß, A. M. Zoubir, H. V. Poor (2021). "Minimax Robust Detection: Classic Results and Recent Advances." *IEEE Transactions on Signal Processing* 69: 2252-2283. DOI 10.1109/TSP.2021.3061298 — [Crossref search result](https://api.crossref.org/works/10.1109/tsp.2021.3061298), [arXiv 2105.09836](https://arxiv.org/pdf/2105.09836)
- C.-Z. Bai, F. Pasqualetti, V. Gupta (2017). "Data-injection attacks in stochastic control systems: Detectability and performance tradeoffs." *Automatica* 82: 251-260. DOI 10.1016/j.automatica.2017.04.047 — [Crossref](https://api.crossref.org/works/10.1016/j.automatica.2017.04.047). Metadata only; content not read in this session, see Gaps.
- V. V. Veeravalli, T. Banerjee, "Quickest Change Detection", survey chapter, arXiv:1210.5552 (v1, 19 Oct 2012). Used here as a secondary statement of the Lorden and Lai results. — [arXiv 1210.5552](https://arxiv.org/pdf/1210.5552)

**Statements of results (from the Veeravalli-Banerjee survey unless noted)**
- Lorden proposed the minimax measure of delay: worst case over change point and over pre-change history. He showed CUSUM is asymptotically optimal under it. Moustakides (1986) and Ritov (1990) later showed CUSUM is exactly optimal under Lorden's criterion. — [Veeravalli & Banerjee](https://arxiv.org/pdf/1210.5552)
- Lorden's lower bound:
  - The survey writes: "Then the exact optimality of the SPRT [25] is used to find a lower bound on the WADD of the class D".
  - The bound: inf over tau in D_alpha of WADD(tau) >= |log alpha| / D(f1||f0) x (1 + o(1)) as alpha -> 0.
  - Here D_alpha is the class of stopping times with false-alarm rate <= alpha, and [25] is Wald & Wolfowitz 1948.
  - CUSUM with threshold |log alpha| achieves WADD ~ |log alpha| / D(f1||f0).
  - The survey's Fig. 5 notes that the CADD-versus-(-log FAR) trade-off curve has slope 1/D(f1||f0).
  - — [Veeravalli & Banerjee](https://arxiv.org/pdf/1210.5552)
- Lai's information bound:
  - Lai (1998) "studied both (53) and (55) in a non-i.i.d. setting and developed a general minimax asymptotic theory". This is quoted from the survey; (53) and (55) are Lorden's and Pollak's criteria.
  - Lai shows inf WADD >= inf CADD >= |log alpha| / I x (1 + o(1)) for an information number I, and shows that a CUSUM extension attains it.
  - — [Veeravalli & Banerjee](https://arxiv.org/pdf/1210.5552)
  - Secondary descriptions say the bound requires an information number I > 0, and that I plays the role in change detection that Fisher information plays in the Cramér-Rao bound. — [search summary of IEEE 737522 citers](https://ieeexplore.ieee.org/abstract/document/737522)
- Robust QCD (Unnikrishnan-Veeravalli-Meyn): pre- and post-change laws are known only to lie in uncertainty classes. Under a condition similar to Huber's for robust testing, least favourable distributions exist, and the detector designed for them is minimax-optimal for the robust problem. The paper also bounds the Lorden-criterion delay of the robust test, which quantifies the cost of robustness. — [arXiv 0911.2551 / search summary](https://arxiv.org/pdf/0911.2551)
- Robust testing survey (Fauß-Zoubir-Poor 2021):
  - On overlapping hypotheses: "If P0 and P1 intersect, the two hypotheses ... become indistinguishable in the minimax sense since there exist distributions for which both hypotheses are true". The authors compare this to the breakdown of a robust estimator.
  - On the resulting test: "In the extreme case that the uncertainty sets intersect each other, the test reduces to random guessing and the ROC becomes entirely linear."
  - On contamination: under epsilon-contamination, increasing the outlier ratio makes the least favourable distributions identical, "meaning that in the worst case the two hypotheses become indistinguishable".
  - — [arXiv 2105.09836](https://arxiv.org/pdf/2105.09836)

### Inferences
- **Lorden and Lai as the I -> 0 limit.** Lorden 1971 and Lai 1998 are the asymptotic, KL-form, i.i.d. (Lorden) or non-i.i.d. (Lai) counterparts of the paper's finite-n TV statement. If an attacker makes the post-"change" report law equal to the change-world law (or to the no-change law), the relevant information number for distinguishing the two is 0. The delay lower bound |log alpha|/I is then infinite: no procedure separates them. This is an inference from the stated bounds, not a sentence in either paper.
- **Phrasing for the paper.** "This is the finite-sample, total-variation analogue of the information bounds of quickest change detection (Lorden 1971; Lai 1998), in which detection delay under a false-alarm constraint is lower-bounded by |log alpha| / I. Our bound concerns the regime I = 0, where the attack is indistinguishable from a genuine change." Pinsker's inequality (delta_n <= sqrt(n·KL/2) for i.i.d. reports) makes the link explicit.
- **Robust QCD.** Unnikrishnan-Veeravalli-Meyn 2011 is the right citation for "an adversary chooses the post-change law within a class". Their least-favourable-distribution framework presupposes separated classes. The paper's setting is the degenerate case where the classes for "genuine change" and "attack" coincide.
- **Closest literal statement.** Fauß-Zoubir-Poor (2021), quoted above, is the closest authoritative literal statement of "overlapping hypotheses give no power". Huber 1965 (Q3) is the primary source of that robust-testing framework.
- **Page, Lorden, Moustakides, Wald.** The paper's existing citations are correct for what they establish: CUSUM, the minimax delay criterion and asymptotic optimality, exact optimality, and the SPRT. None of them states the TV indistinguishability bound. They should be cited as context (detection-delay theory), not as the source of the proof technique.
- **Stealthy attacks in control security.** Bai-Pasqualetti-Gupta 2017 is likely the closest "stealthy attack <-> divergence bound on detectability" analogue (the attacker keeps KL small to evade any detector). Its content is UNVERIFIED here; read before citing.

### Gaps
- I could not access the full text of Lorden 1971 (the Project Euclid fetch returned empty) or Lai 1998 (IEEE paywall). The theorem numbers and exact asymptotic forms above come from the Veeravalli-Banerjee survey, not the originals. The survey's Theorem 4.3 restates Lai's result.
- I did not find a QCD paper that states the finite-n bound "P(alarm by n | attack) >= P(alarm by n | change) - TV". I believe Lai (1998) also introduced a windowed false-alarm-probability criterion that may be a close analogue (UNVERIFIED).
- Venue of the Veeravalli-Banerjee survey: it is commonly cited as a chapter in *Academic Press Library in Signal Processing*, Vol. 3 (2014) (UNVERIFIED; cite the arXiv version if unsure).
- A lead not followed: "Minimizing Information Leakage of Abrupt Changes in Stochastic Systems" (arXiv 2103.01658) appeared in search results and seems to study hiding a change from a detector. Not read. — [arXiv 2103.01658](https://arxiv.org/pdf/2103.01658)

## Q3. Do robust statistics under Huber contamination and corruption-robust online learning contain lower bounds of the form "an adversary who can mimic a genuine change forces error equal to the change"?

### Takeaway
Yes, and in nearly that form.
- **Chen, Gao, Ren.** Their general lower bound (Theorem 4.1 in arXiv v2 of the 2018 Annals paper; also restated as Theorem 3.2 in their 2016 EJS paper) shows that under epsilon-contamination the minimax error is at least the modulus of continuity omega(epsilon) = sup{L(theta1, theta2) : TV(P_theta1, P_theta2) <= epsilon/(1-epsilon)}. The proof constructs contaminations that make (1-epsilon)P_theta1 + epsilon Q1 and (1-epsilon)P_theta2 + epsilon Q2 identical. So any parameter change small enough for the adversary to mimic costs error equal to the size of that change. This is the static analogue of the paper's bound.
- **Lykouris-Mirrokni-Paes Leme 2018.** They prove that regret linear in the corruption budget C is unavoidable for algorithms that are optimal on stochastic inputs. The adversary "can make the optimal arm look sub-optimal".
- **Huber 1965.** The original robust-testing paper; it is the root of the least-favourable-pair argument.

### Cited Findings
**Bibliographic records (all [Crossref-verified])**
- P. J. Huber (1964). "Robust Estimation of a Location Parameter." *The Annals of Mathematical Statistics* 35(1): 73-101 (March 1964). DOI 10.1214/aoms/1177703732 — [Crossref](https://api.crossref.org/works/10.1214/aoms/1177703732)
- P. J. Huber (1965). "A Robust Version of the Probability Ratio Test." *The Annals of Mathematical Statistics* 36(6): 1753-1758 (December 1965). DOI 10.1214/aoms/1177699803 — [Crossref](https://api.crossref.org/works/10.1214/aoms/1177699803)
- P. J. Huber, V. Strassen (1973). "Minimax Tests and the Neyman-Pearson Lemma for Capacities." *The Annals of Statistics* 1(2): 251-263. DOI 10.1214/aos/1176342363 — [Crossref](https://api.crossref.org/works/10.1214/aos/1176342363)
- M. Chen, C. Gao, Z. Ren (2018). "Robust covariance and scatter matrix estimation under Huber's contamination model." *The Annals of Statistics* 46(5): 1932-1960. DOI 10.1214/17-AOS1607 — [Crossref](https://api.crossref.org/works/10.1214/17-AOS1607); preprint [arXiv 1506.00691](https://arxiv.org/abs/1506.00691)
- M. Chen, C. Gao, Z. Ren (2016). "A general decision theory for Huber's epsilon-contamination model." *Electronic Journal of Statistics* 10(2): 3752-3774. DOI 10.1214/16-EJS1216 — [Crossref](https://api.crossref.org/works/10.1214/16-EJS1216); preprint [arXiv 1511.04144](https://arxiv.org/abs/1511.04144)
- T. Lykouris, V. Mirrokni, R. Paes Leme (2018). "Stochastic bandits robust to adversarial corruptions." *Proceedings of the 50th Annual ACM SIGACT Symposium on Theory of Computing (STOC 2018)*, pp. 114-122. ACM. DOI 10.1145/3188745.3188918 — [Crossref](https://api.crossref.org/works/10.1145/3188745.3188918); preprint [arXiv 1803.09353](https://arxiv.org/abs/1803.09353)
- Modulus-of-continuity sources as cited by Chen-Gao-Ren (taken from CGR's reference list, not Crossref-checked):
  - D. L. Donoho, R. C. Liu (1991), "Geometrizing rates of convergence, III", *Ann. Statist.* 19(2): 668-701.
  - D. L. Donoho (1994), "Statistical estimation and optimal recovery", *Ann. Statist.* 22(1): 238-270.
  - — [arXiv 1506.00691 references](https://arxiv.org/pdf/1506.00691v2)

**Statements of results**
- Chen-Gao-Ren 2018 (arXiv v2), Section 4: a general minimax theory for epsilon-contamination.
  - Modulus of continuity: omega(epsilon, Theta) = sup{L(theta1, theta2) : TV(P_theta1, P_theta2) <= epsilon/(1-epsilon)}.
  - Interpretation, in the authors' words: "two distributions ... as close as O(epsilon) under total variation distance cannot be distinguished at the presence of arbitrary outlier distribution Q."
  - Theorem 4.1: if a lower bound M(0) holds with constant probability when epsilon = 0, then the same holds for every epsilon in [0,1] with M(epsilon) ≍ M(0) ∨ omega(epsilon, Theta).
  - The paper calls omega "the price of robustness".
  - — [arXiv 1506.00691v2](https://arxiv.org/pdf/1506.00691v2)
- Chen-Gao-Ren 2018, abstract and introduction: "the least favorable contamination distribution Q can be chosen in a way that the parameters within omega(epsilon, F) under a given loss cannot be distinguished from each other. We establish this phenomenon rigorously through a general lower bound argument." — [arXiv 1506.00691v2](https://arxiv.org/pdf/1506.00691v2)
- Chen-Gao-Ren 2018, proof of Theorem 4.1: pick theta1, theta2 attaining the modulus, with TV(P_theta1, P_theta2) = epsilon/(1-epsilon). Then define contaminations so that the two contaminated laws coincide, which is an exact two-point indistinguishability argument. — [arXiv 1506.00691v2](https://arxiv.org/pdf/1506.00691v2)
- Chen-Gao-Ren 2016 (EJS) restates the same lower bound as Theorem 3.2 and credits it to their earlier paper [4]. They credit the modulus of continuity to Donoho and Liu. They cite Huber 1964/1965 for the contamination model and robust testing, not for the modulus bound. — [ar5iv 1511.04144](https://ar5iv.labs.arxiv.org/html/1511.04144)
- Lykouris-Mirrokni-Paes Leme 2018:
  - Abstract: "We also provide a lower bound showing that this linear degradation is necessary if the algorithm achieves optimal performance in the stochastic setting (the lower bound works even for a known amount of corruption...)". — [arXiv 1803.09353](https://arxiv.org/abs/1803.09353)
  - Section 4, Theorem 4: any algorithm with pseudo-regret c·log(T)/Delta on stochastic two-arm inputs admits a C-corrupted instance with regret Omega(C) with constant probability. Theorem 5 is a variant for expected positive regret.
  - Mechanism (adapted from Auer and Chiang 2016): "By corrupting all rounds before this period, an adversary can make the optimal arm look sub-optimal and trick the learner into not pulling the optimal arm for long time."
  - — [arXiv 1803.09353](https://arxiv.org/pdf/1803.09353)
- Huber 1965:
  - Usually cited as founding robust detection. It shows that a test based on a clipped (censored) likelihood ratio is minimax under epsilon-contamination or total-variation neighbourhoods.
  - The least favourable pair has likelihood ratio max{c', min{c'', p1/p0}}.
  - — [Fauß-Zoubir-Poor arXiv 2105.09836](https://arxiv.org/pdf/2105.09836); [search summary incl. arXiv 2408.14015](https://arxiv.org/pdf/2408.14015)

### Inferences
- **Chen-Gao-Ren is the best citation for "error equal to the change".** Its omega(epsilon) bound is exactly the form "an adversary who can mimic a change of size L(theta1, theta2) forces error of that size".
  - The structural match: "attack world" = contaminated theta1 and "change world" = contaminated theta2, with identical laws.
  - The difference: CGR is static (i.i.d. sample, fixed epsilon). The paper is sequential (a stopping time over a report stream).
  - Suggested sentence: "This mirrors the modulus-of-continuity lower bound for Huber's contamination model (Chen, Gao and Ren 2018, Thm. 4.1 in the arXiv version), where any two parameters whose distributions are within epsilon/(1-epsilon) in TV cannot be distinguished by any estimator."
- **Lykouris et al. is the online-learning analogue.** A bounded-budget adversary who makes the optimal arm look like a genuinely worse arm forces Omega(C) regret on any algorithm that is efficient on clean data. This is a stability-versus-robustness trade-off of the same flavour as the paper's staleness-versus-poisoning trade-off. Their bound holds only for algorithms that are optimal in the stochastic case, which parallels the paper's "fast reaction to genuine change" premise.
- **Huber 1964 vs 1965.** Huber 1964 is the right citation for the contamination model itself. Huber 1965 (and Huber-Strassen 1973 for capacities) is the right citation for robust testing between neighbourhoods. The "indistinguishable when neighbourhoods overlap" reading of Huber 1965 is stated in the Fauß-Zoubir-Poor survey, not verified in Huber's own text.

### Gaps
- The theorem number in the published *Annals* version of Chen-Gao-Ren 2018 may differ from arXiv v2's "Theorem 4.1". Check the published PDF before citing a number.
- I did not read Huber 1964 or 1965 directly, so the exact place where overlap of neighbourhoods is discussed in Huber's original papers is UNVERIFIED.
- Gupta, Koren, Talwar, "Better Algorithms for Stochastic Bandits with Adversarial Corruptions", COLT 2019 (I recall PMLR 99: 1562-1578). I believe it gives a cleaner Omega(C) lower bound, but DBLP lookup failed and Crossref has no record (PMLR has no DOIs). UNVERIFIED.

## Q4. Confirm exact citations for sequential hypothesis testing (Wald 1945; Wald and Wolfowitz 1948)

### Takeaway
Both citations are confirmed in Crossref.
- Wald (1945) introduced the sequential probability ratio test (SPRT).
- Wald and Wolfowitz (1948) proved its optimality: among all tests with no larger error probabilities, it minimizes expected sample size under both hypotheses.
- That optimality is the tool Lorden (1971) used to obtain the change-detection delay lower bound.

### Cited Findings
- A. Wald (1945). "Sequential Tests of Statistical Hypotheses." *The Annals of Mathematical Statistics* 16(2): 117-186 (June 1945). Institute of Mathematical Statistics. DOI 10.1214/aoms/1177731118 — [Crossref](https://api.crossref.org/works/10.1214/aoms/1177731118)
- A. Wald, J. Wolfowitz (1948). "Optimum Character of the Sequential Probability Ratio Test." *The Annals of Mathematical Statistics* 19(3): 326-339 (September 1948). DOI 10.1214/aoms/1177730197 — [Crossref](https://api.crossref.org/works/10.1214/aoms/1177730197)
- The Veeravalli-Banerjee survey cites Wald & Wolfowitz 1948 as [25] and states that Lorden's lower bound on worst-case delay is derived via "the exact optimality of the SPRT [25]". — [arXiv 1210.5552](https://arxiv.org/pdf/1210.5552)
- The Fauß-Zoubir-Poor survey covers sequential detection as the route to strictly minimax-optimal robust multi-hypothesis tests. — [arXiv 2105.09836](https://arxiv.org/pdf/2105.09836)

### Inferences
- Wald 1945 is correctly cited for the SPRT itself. If the paper invokes "SPRT optimality" anywhere, it should add Wald-Wolfowitz 1948, which it does not currently cite.
- Neither Wald paper is a source for the TV indistinguishability argument. They belong with the sequential-detection context, alongside Page, Lorden and Moustakides.
- The SPRT's expected sample size scales as |log alpha| / KL. That is the sequential analogue of the n-dependence of delta_n through Pinsker (delta_n <= sqrt(n·KL/2)). It is the bridge between the paper's TV form and the classical KL-form sequential bounds (inference).

### Gaps
- The precise statement of the Wald-Wolfowitz optimality theorem (the exact conditions: i.i.d. simple-versus-simple, and both expected sample sizes minimized among tests with error probabilities no larger) is from memory and was not checked against the paper text. Only the bibliographic metadata was verified.
