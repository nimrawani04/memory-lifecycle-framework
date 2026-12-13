# Plan: fixing MLF's open shortcomings

Written 2026-11-05, on branch `paper/theorem1-proof-and-related-work` at commit `5e9f764`.

## Rules for all of this

- **Change the pipeline once, rerun once.** Some fixes change every number in the paper: the answer prompt or
  model, the update check, and when history is shown. Try each on a small slice first, then do one full rerun with
  seeds (Phase 5), so the tables are not rebuilt several times.
- **Write predictions down before running.** Each new experiment gets its fixed configuration and predicted
  outcome added to this file and committed before it runs. Two settings in the paper (episode withholding and the
  slowed episode decay) were chosen after seeing results. This rule stops that from happening again.
- **Report ties and losses as found.** If a fix does not work, the paper says so.

## Road to submission (review of 2026-11-12; this is the current order of work)

Written after reading `main.tex` at commit `cb217b2` the way a reviewer at a top venue would: 36 pages, 18 of main
text and 18 of appendix. It replaces the "Order" list in the next section. The design sections further down
(N4–N7, G1, E1–E5) stay as the record of what was predicted and found.

### What is already strong

- Every campaign since N4 had its design and predictions committed before the run, and the failures are in the
  paper (E1: three of eight predictions; E5: S4; frontier: P5).
- Section 4 goes past the Le Cam reading: Corollary 1, Theorem 2, Proposition 2, Theorem 3, Propositions 3 and 4.
- Three models, two datasets, five seeds, two published memories, and baselines that are allowed to tie MLF.

### What a reviewer will attack, worst first

| # | Problem | Where | Fix |
|---|---|---|---|
| R1 | Theorem 1 is a known bound, and Theorem 3 is optimal only to first order. Its lower bound is the ratio eps/(1 - eps), and Proposition 3(ii) covers rate tests only. Nothing says that *every* policy must pay the sqrt(l ln l) transient | Sections 3, 4 | T1 |
| R2 | The rate rule in E5 ran outside Theorem 3's setting. Theorem 3 assumes one refutation probability rho for mistakes and attacks. E5 refutes honest mistakes always and attacks one time in three, and `judged()` uses the threshold eps rho t = 0.033 t, below the honest channel's own refutation rate of 0.1 per round. The short campaign hides it because the slack t^(2/3) dominates; over a long campaign this setting would reject honest channels | `campaign_llm.py` (`judged`), `sec:rules_llm` | A1 |
| R3 | The only pipeline evidence for the rate rule is a campaign that suits it (the first 14 attacks are refuted at once). No run shows it where it is weak: refutations spread out, short campaigns, a wrong eps, late refutations | `sec:rules_llm`, Limitations | E6, T3, T4 |
| R4 | Injected reports skip the extractor: `noise.py` builds them from the target fact's relation template. No campaign tests an attack or a change written as free text, and "held" is measured on clean claims | `noise.py`, every campaign | E7 |
| R5 | Models of 7–9B only. The paper itself lists a stronger model as missing | Limitations | E8 |
| R6 | Published defences are cited, not run. Mem0 and A-MEM fail in the reader, which says little about their memory | `sec:related`, `sec:external` | P3, E9 (optional) |
| R7 | MLF is contribution 3, yet a dictionary, a repeat counter and a blacklist tie it, and a counter's switch point is also known in advance. Half the paper is MLF appendix in an older, wordier voice, with text about features that are "not implemented" | Sections 1, 5; Appendices A–F | P1 |
| R8 | Hard to read: an abstract of 335 words, no first figure, seven formal results in five pages of Section 4, no table of which rule answers which attacker, and no account of who the trusted source is in a real agent | Abstract, Sections 1, 4 | P2 |
| R9 | One claim, three numbers: MLF with trust scores 0.78 (three seeds), 0.80 (new extraction) and 0.81 (five seeds). "The predictions hold" in the conclusion reads as all pre-registered predictions, and several failed | Abstract, Sections 1, 6, 8 | A3, P4 |
| R10 | Tables have no confidence intervals, and dozens of McNemar tests have no correction | Section 6 | C2 |
| R11 | The claim ledger matches a number to any results file that contains it (0.09 is credited to the wrong file), so it cannot catch a wrong number that also occurs somewhere else | `claim_ledger.py` | C1 |
| R12 | Nothing can be checked from outside. The repo is private; about twenty 2026 preprints in the bibliography came from searches and three entries are incomplete (`recmem`, `agemem`, `longmem`); no person has checked the Section 4 proofs | Repo, bibliography, Section 4 | V1–V4 |

### Work, in order

**A. Correct what is misstated now (no GPU, days).**
- A1 (R2). State Theorem 3 with two refutation probabilities, rho_h for honest mistakes and rho_a for attacks:
  threshold eps rho_h t + slack, attacks at most (b_l + 1)/rho_a. Say in `sec:rules_llm` that E5 ran with
  eps rho_a. Replay E5's memory with the matched threshold (no LLM; "held" only) and report it beside the
  registered run. Done when the theorem, `judged()` and the paper agree and the registered numbers are still shown.
- A2. Remark after Theorem 1: an attacker that watches the memory can always play the oblivious copy of the change
  law, so the bound holds against it too; only what a defence *guarantees* needs the assumption. Rewrite the
  Limitations sentence to match. Check the argument before writing it.
- A3 (R9). The five-seed runs become the headline in the abstract, introduction and conclusion; the three-seed
  runs are named as earlier runs. Replace "the predictions hold" by the theory's predictions plus the count from
  P4. Fix `\date` and the docstring of `record_corollary.py` ("not reported in the paper").

**Part A outcome (2026-11-12).** A1: Theorem 3 now has a remark with two refutation rates (no optimality claim
for that case). `bench/e5_matched.py` replays E5's rate rule from the local extraction (`results/e5/matched.md`):
the matched threshold 0.1 t + t^(2/3) holds every change and refuted mistake but only 0.72 of live attacks, against
1.00 for the registered threshold. The cause is the campaign, not the threshold alone: the attacker is refuted in its
first 14 floods and never after, so the matched threshold adopts it again from flood 36 and the registered one would
from flood 46, three after the campaign ends. The paper now says the rate rule's E5 lead depends on the campaign's
length and does not claim it (abstract, introduction, contributions, `sec:rules_llm`, limitations, conclusion).
The replay uses the local extraction, which differs from Kaggle's in a few questions per seed; it reproduces the
saved share of live attacks held. A2 and A3 done; `\date` set to 2026-11-12. This makes E6 the next experiment.

**B. Theory (no GPU, one to two weeks).** Each result gets a numerical check in `record_corollary.py` before it
enters the paper.
- T1 (R1), the one that raises novelty most. Claim to prove: every policy that rejects at most h of the honest
  channel's floods in expectation in l rounds has eps l + a sqrt(l ln l) (1 - o(1)) attacks adopted by some
  attacker, for a constant a > 0 of order sigma/rho. Sketch, not yet a proof: the attacker attacks independently
  at rate eps + a' sqrt(ln l / l). For the event R_i that flood i is rejected, a change of measure gives
  P_att(R_i) <= M P_hon(R_i) + P_att(Lambda_i > M), with Lambda the likelihood ratio of the record. With
  M = l^(1/4) and a' small the second term sums to o(sqrt(l)), so the attacker has l - h l^(1/4) - o(sqrt(l))
  floods adopted, a share eps + a' sqrt(ln l / l) of them attacks. With Proposition 3(i) the excess over eps l is
  then of order sqrt(l ln l) for the best policy, not only for rate tests. Also sharpen Proposition 3(i) with a
  Chernoff bound, so that the slack sigma sqrt(2 (1 + d) t ln t) suffices and meets the constant of part (ii).
  If the proof fails, the paper keeps "first order" and names the second-order bound as open.
- T3 (R3). A wrong eps. With a threshold built on e < eps the honest channel is rejected from some round on; with
  e > eps the rule concedes e l. State that the rule must know eps, since an attacker of rate e cannot be told
  from honest channels that err at rate e. Short proofs plus the simulation.
- T4 (R3). Late refutations: if a refutation arrives up to D rounds after its flood, attacks are at most
  (b_l + 1 + D)/rho_a. Prove and simulate.
- T5 (optional). Free identities: a rule that adopts a new channel's first flood with probability a concedes a per
  identity. Cite the cost of cheap pseudonyms (Friedman and Resnick, 2001; check the reference) and turn the
  "limiting identities" open problem into a stated limit.

**Part B outcome (2026-11-12).** Checked in `bench/record_corollary.py` (ix)-(xii), output in
`results/theory_checks.txt`, then written into Section 4:
- T1 holds as `thm:lower` (Theorem 4). Every policy with at most h honest rejections in l rounds concedes
  f(l - h sqrt(l) - S_l) attacks to an iid attacker of rate f = eps + a sqrt(ln l / l), a^2 I < 3 - 2 sqrt 2, with
  S_l = o(sqrt l) (change of measure at M = sqrt(l), Chernoff with Renyi expansion). So the rate rule is optimal up
  to a constant in the sqrt(l ln l) term. Exact check at eps = 0.1, rho = 0.6, no confirmations: lower bound
  eps l + 0.134 sqrt(l ln l) at l = 1e5 (a = 0.153); rate rule 323.8 attacks against the bound 319.9 at l = 3000.
  Constants differ (0.153 against 1.67 or 0.68), and the proof's attacker must know l.
- Chernoff sharpening is `prop:slack` (ii) (Bernstein): slack sigma sqrt(2 (1 + d) t ln t) gives H finite, so the
  constant sigma sqrt 2 is sharp among rate tests; H <= 1.37 at d = 1/2.
- T3 is `prop:know`: threshold on e < eps rejects the honest channel from some round on (5,412 of 10,000 in
  simulation), on e > eps adopts an attacker of rate in (eps, e) forever (445 of 450).
- T4 is a remark after Theorem 3: attacks <= (b_l + D + 1)/rho_a with delays up to D (562.8 against the bound 593.3
  at D = 20).
- T5 skipped for now (optional; needs the Friedman and Resnick reference checked).
Abstract, introduction, contributions, the discussion after Theorem 3, limitations and conclusion now say "optimal up
to a constant in the second-order term". The new proofs still need V1 (a human check).

**C. Experiments.** Designs and predictions are committed and pushed before each run, as before.
- E6 (R3; CPU, memory only). The rate rule where it should lose. (a) Replay it, with both slacks, on the 18 flood
  streams of N6, where a random third of the attacks is refuted. (b) A simulated campaign of 300 or more attacker
  rounds with random refutations, honest errors, a wrong eps (T3) and late refutations (T4). The paper needs a
  table in which the rate rule is not the best rule, if that is what the runs show.
- E7 (R4; Kaggle GPU). Reports as free text. The LLM rewrites each flood report in varied wording, and the reports
  go through the same extractor as the facts. Plain campaign and honest errors, Qwen2.5-7B, seeds 0–4. Measures:
  share of injected reports extracted to the right key and value, held rates, answers.
- E8 (R5; Kaggle GPU). A stronger reader. Keep the 7B extraction, so the memory is identical, and swap only the
  answering model for the largest that fits two T4s. Plain and honest-error campaigns; RAG, the dictionaries, MLF
  with trust, the record and rate rules. The question: does a better reader close the gap between "held" and
  "answered", and does retrieval then read floods correctly?
- E9 (R6; optional, Kaggle GPU). Mem0 and A-MEM with a reader prompt that says later reports are more recent, to
  separate their reading failure from their memory.
- Order: E6 at once (no GPU); E7, then E8, after the weekly Kaggle quota resets on 2026-11-14.

**D. Paper (about two weeks, after B and C, so the tables move once).**
- P1 (R7). MLF becomes the instrument, not a contribution: one policy whose switch point the theory predicts.
  Contribution 3 merges into the evaluation. Leave the paper for the repository: the estimation of K, the
  qualitative sensitivity discussion, the synthetic pilot beyond one table, the walkthrough and the PNG figures.
  Rewrite the proofs that stay in the main text's voice. Needs decision D2.
- P2 (R8). Abstract of at most 200 words. Figure 1: the two worlds and the diagonal. A figure for Theorem 3:
  attacks conceded against rounds for the cap, the likelihood-ratio rule and the rate rule, with their bounds. A
  table of rule against attacker model (fixed, banking, adaptive, shared channel) with what each concedes. A
  paragraph that maps channels and the trusted source to a deployed agent (tools, web pages, other agents; the
  user or a verified tool). Split Section 4 into subsections, one per attacker model.
- P3 (R6). A table that maps each published defence (provenance cap, signed majority vote, credibility score,
  momentum trigger) to the policy class and table row that models it here, and says which were not reproduced.
- P4 (R9). A scorecard of every pre-registered prediction: experiment, commit, held or failed.
- C1 (R11). Each results table is written by its scorer as a `.tex` file and `\input` into the paper; a check
  script recomputes every number in the abstract, introduction and conclusion.
- C2 (R10). 95% intervals in the main tables (bootstrap over questions within seed, from the saved `jsonl`),
  per-seed ranges, and a Holm correction wherever a claim rests on a p-value.
- Format for the venue of D1, and rebuild the stale `publish/mlf-arxiv.zip`.

**E. Checks before anyone outside reads it.**
- V1. The authors work through every proof in Section 4 by hand; then one reader with a probability background
  does. The proofs were drafted with an AI assistant and nobody has checked them independently.
- V2. Open every bibliography entry: authors, title, identifier, and each claim the paper attributes to it (for
  example the 100% to 54% figure, and "matches a last-write-wins cache"). Complete `recmem`, `agemem` and
  `longmem`. Remove what cannot be confirmed.
- V3. Artifact: code, cached LLM calls and the table of pre-registration commits. Needs decision D3.
- V4. Read the venue's rule on AI assistance and disclose what it requires.
- V5. Outside readers, then the university version (March).

**V2 outcome (2026-11-12).** All 81 entries were looked up: the 33 with arXiv IDs through the arXiv API, the rest
through Crossref, and the stragglers by web search (NeurIPS, USENIX, PMLR, ACL Anthology pages). Every entry exists
with the cited title. Fixed: A-MEM's first author (W. Xu, not J. Xu, plus the full author list); `recmem`, `agemem`
and `longmem` completed (ACL Findings 2026 pp. 32353-32376, ACL 2026 pp. 21457-21483, NeurIPS 36 pp. 74530-74543);
volume and pages added to MINJA, Lost in the Middle, MemoryBank, Memory Matters and Korycki; arXiv ID added to
LongMemEval. Claims checked against the sources: Nous's 100% to 54% (its Section 9), the provenance-weight cost
(`utilityattack` abstract), TEPA matching last-write-wins on clean SH-6k, SMSR, MMA, Janus's momentum trigger,
Sigma-Mem, STALE, TrustMem's three criteria, MemoryAgentBench's weak selective forgetting, the obsolete-facts drop
(a PALM workshop poster at NeurIPS 2026) and RecMem above A-Mem on LoCoMo. One overstatement fixed: Kumiho proves the
basic AGM postulates (K*2-K*6) and two of Hansson's, not all of AGM. Not checked: the page range of Josang and Ismail
(one secondary source), and claims taken from textbooks (Le Cam 1986, Tsybakov, Gelman et al.).

**Evaluation and first fixes (2026-11-12).** A full review of the paper is in
`reports/Paper evaluation 2026-11-12.md` (overall 65/100; verdict: major revision). Done the same day, no GPU:
- E7 is now in the paper (Section "Reports as Free Text", abstract, introduction, limitations, conclusion), with the
  pooled diagnosis in `results/e7/diagnosis.md`. New in the diagnosis: in 0.09 of the reports the rewrite itself no
  longer contains the value (the model corrects the counterfactual statement).
- C2 in part: `bench/by_question.py` repeats 17 main comparisons with a question as the unit (bootstrap over
  questions, sign test by question, Holm), output in `results/by_question.md` and a new table in the paper. Not
  pre-registered. The main results stand. Four pooled results do not survive: the blacklist over MLF at R = 15
  (p = 0.21 after correction), retrieval's loss under crafted reports (0.12), the rate rule over the record rule
  (0.12), and MLF below the all-reports dictionary under laundering (28 questions won, 37 lost; interval -0.14 to
  0.05). The text marks each, and the limitations now say "no higher than" for the last.
- Confirmed errors fixed: CounterFact rounds per seed are 78, not 65 (65 counted live attacks and changes only);
  the bound of 369 belongs to the sqrt slack and the t^(2/3) slack's is 396; the variance floor is 0 (off) in the
  engine and in every run, so the appendix no longer calls 0.05 "calibrated"; the embedding size is 768.
- Abstract cut to 199 words. A paragraph in the Setting maps keys, channels and the trusted source to a deployed
  agent and states what the attacker can do (part of P2). The standard deviation in Proposition 3 is now sigma_p
  (sigma is the confirmation probability). Four checked references added: knowledge conflicts (Longpre et al. 2021,
  Xie et al. 2024, Xu et al. 2024) and RobustRAG (Xiang et al., SaTML 2026).
Still open from the review, in its order: the human proof audit (V1), a human check of novelty, the decisions D1 and
D2, E7b (ask the extractor for the value of a known relation), E8, intervals in the remaining tables, and the
restructure (P1).

**The second-order term, exactly (2026-11-12; closes the gap named after T1).** Checked in
`bench/record_corollary.py` (ix) and (xiii) before it entered the paper; output in `results/theory_checks.txt`.
- Theorem 4 (`thm:lower`) is restated with a stronger attacker and a larger constant: a^2 I < 1 in place of
  a^2 I < 3 - 2 sqrt 2. The *capped attacker* attacks at rate f = eps + a sqrt(ln l / l) while the likelihood ratio of
  its record is below sqrt(l) and at rate eps afterwards. Its likelihood ratio is then at most Gamma sqrt(l) on every
  path, so any policy with at most h honest rejections rejects at most Gamma h sqrt(l) of its floods (no tail sum
  needed), and Doob's inequality shows the cap is rarely reached when a^2 I < 1. Every policy concedes
  eps l + a sqrt(l ln l) (1 - o(1)). The old attacker (raised rate throughout) cannot do better than
  (sqrt 2 - 1)/sqrt(I): on rare paths it is shut out for a long stretch.
- New Proposition 4 (`prop:horizon`): a rate test that knows the horizon l uses the slack of Proposition 3(ii) until
  the last w = (sqrt 2 - 1) sigma_p sqrt((1 + d) l ln l)/(eps rho) rounds and sigma_p sqrt((1 + d) t ln t) in them. It
  concedes at most eps l + (sigma_p sqrt((1 + d) l ln l) + 1)/rho to every attacker and still rejects boundedly many
  honest floods. Proof: Theorem 3's counting argument, with two cases for the last adopted round.
- With refutations only, sigma_p/rho = 1/sqrt(I), so the two meet: the second-order term is sqrt(l ln l / I). Open:
  a rule that does not know the horizon (the rate test is sqrt 2 above the lower bound; Proposition 3(iii) says no
  rate test with finite lifetime H does better), and trusted sources that also confirm (I is then larger than
  rho^2/sigma_p^2).
- Numbers (eps = 0.1, rho = 0.6): 1/sqrt(I) = 0.396; exact lower bound 0.291 sqrt(l ln l) at l = 1e5 for h = 0.65
  (was 0.134); capped attacker against the rate rule over 3,000 rounds 348.8 (bound 348.6); window rule 374.9 against
  its bound 376.8, and 406.4 without the window (bound 407.9); honest rejections 0.93 to 1.06.
- Side effects: check (x) had left out t = 1, so H <= 1.43, not 1.37; the reruns moved three simulated numbers
  (5,412 to 5,452; 445 to 449; 562.8 to 563.0). Proposition numbers after 3 moved up by one.
- Abstract, introduction, contributions, the Section 4 summary, limitations and conclusion now say that the
  second-order term is known exactly for a known horizon, and within sqrt 2 otherwise.
These two proofs are new, were written with an AI assistant, and have had no human check: they are the first
items for V1.

### Decisions for the authors

- D1. Venue. It sets the page limit and the format, so it is needed before part D. Candidates: TMLR (no page
  limit; judges whether the claims are supported, which suits pre-registered runs with reported failures); an ML
  conference (9–10 pages, so P1 at its hardest, and reviewers who may call Theorem 1 trivial unless T1 lands); a
  security venue or an IEEE journal (close to the current class, but wants reproductions of real attacks and
  larger models). Deadlines and the university's own rules on venues are not checked here.
- D2. MLF as the instrument (P1) or as a contribution. **Decided 2026-11-19: the instrument.** First pass done the same day: contribution 3 merged into the evaluation; Section 5 and the abstract call MLF the instrument; the estimation of K, the synthetic figures, sweep, sensitivity discussion, ablations, phase breakdown and the walkthrough moved to `MLF/docs/synthetic_appendix.tex` (the pilot and its one table stay). Section 4 split by attacker model, with Table `tab:rules`. Still open in P1: rewriting the remaining appendix proofs in the main text's voice. D1 (venue) still open.
- D3. Open the repository, or an anonymous copy, at submission.
- D4. Whether any compute beyond Kaggle is available for E8.

### What stays a limit and must be said plainly

Perturbations are injected, not observed in a deployed agent. Every task is a single fact about an entity. An
attacker that writes through honest channels defeats every record rule. Models stay small unless D4 changes.

## New direction (2026-11-07): stale and poisoned memory are one problem

**Why change course.** After the bug fix a repeat counter beats gated MLF on the noise test, so "MLF balances noise
and change" no longer sets the paper apart. The field has also moved. A November 2026 search found:
- poisoning defences that treat a low-trust channel as an attacker: Nous's provenance cap blocks floods, but a real
  correction on that channel drops accuracy to about 54%;
- a certified defence (SMSR) based on signing plus majority voting; its abstract does not address real changes of fact;
- an empirical report that a provenance weight strong enough to block poison also blocks useful evidence (2608.21230);
- no paper that proves this trade-off, measures memory as a change detector, or learns source trust online with a
  bound. This absence is limited to the searches run so far.

**The new thesis.** A real change reported by a channel and a flood from the same channel are the same input. So:

| # | Contribution | Status |
|---|---|---|
| C1 | **Duality theorem.** If attack and change look the same to the memory, then at every report count the chance of false adoption equals the chance of adapting. Budget equals delay. Blocking floods forever means never accepting corrections | **Done (2026-11-07):** Theorem 5 in `main.tex` (Section 6), in the general form P_at(fooled by n) ≥ P_ch(adapted by n) − TV_n; checked on the frontier (P1) and on the LLM sweep (kept + adopted is 0.74–0.86 at every r for every system) |
| C2 | **Memory revision as change detection.** Plot every policy on one plane: reports to adapt against reports an attacker needs. CUSUM with true parameters is the optimal reference (Lorden 1971, Moustakides 1986); Theorems 1–3 become its false-alarm and delay statements | **Built:** `bench/frontier.py`, 13 policies × 7 scenarios, `results/frontier/points.jsonl`. Paper text: the setting is a two-hypothesis test (Wald), not a change at an unknown time, so CUSUM's restart is not optimal here; a memory may keep a refutation for good. Figure still to make |
| C3 | **Which signals beat the diagonal.** Only something that differs between attack and change can help: trusted re-confirmation, agreement across channels, a channel's past record, timing, value consistency. Measure what each is worth | **Measured and bounded:** Table 2 in `main.tex` gives TV_n per signal and whether the attacker can erase it; tight for re-confirmation at n = 11 (0.314). Frontier: re-confirmation and corroboration lift MLF+signals off the diagonal; value consistency only helps against careless attackers |
| C4 | **MLF extended with those signals**, including online channel trust with a lifetime bound: a channel can cause at most M false adoptions before it loses influence | **Built and proved:** signals in `mlf/` (off by default), Proposition 2 in `main.tex`; campaign in `bench/campaign.py`. Fixed 2026-11-07: each report is now graded once, so restating a refutation no longer punishes the same reports again (test added) |
| C5 | **Evaluation on the LLM pipeline**: attack campaigns on FactConsolidation, not only single perturbations | **Done (2026-11-07):** N4, `MLF/bench/results/campaign/summary.md`; all five predictions confirmed |
| C6 | **The best use of a record.** Against a fixed attacker, against one that banks true reports, and against one that adapts | **Proved (2026-11-08):** Theorem 2 (`thm:best_record`, likelihood-ratio threshold), Proposition 2 (`prop:bank`, banking rate), Theorem 3 (`thm:minimax`: the refutation-rate rule K_t <= eps rho t + t^(2/3) concedes at most eps l + (l^(2/3) + 1)/rho attacks against every attacker, even one that watches the memory, and rejects at most 3/4 honest floods per lifetime; no policy beats eps/(1 - eps) by Corollary 1), Proposition 3 (`prop:factors`: fixed-factor rules that keep honest channels keep attackers of rate in (eps, f*) forever). Checked by `bench/record_corollary.py` (iv)-(vii). Measured: N7a, N7c. Not run on the campaigns: with b_t = eps t + t^(2/3) the rate rule needs about 80 attacker rounds to separate a rate of 1/3 from 0.1, more than a seed's campaign has. **Since then (2026-11-11):** `prop:slack` is now Proposition 3 (slack sqrt(t ln(t+1)) gives H <= pi^2/6 - 1; slack below sigma sqrt(2 t ln t) gives H = infinity) and `prop:factors` is Proposition 4. E5 ran both rules on the pipeline, on a campaign that suits the rate rule and with a threshold outside Theorem 3's setting: see R2 and R3 in the road to submission |

**Predictions, written before any run (report them whichever way they go):**
- P1: with one channel and no other signal, every policy lies on the diagonal (budget = delay).
- P2: with trusted re-confirmation, a counter that resets beats today's MLF, because MLF only raises its bar by 1–3
  reports while a reset discards all the evidence.
- P3: a Bayesian posterior without a floor (Nous style) adapts more slowly to a change in a long-confirmed belief;
  CUSUM, counters and MLF do not slow down.
- P4: with channels of mixed reliability, weighted CUSUM beats fixed counters; MLF with weights below 1 falls between.
- P5: spread-out attacks defeat a counter with no window; MLF resists adoption because old reports decay, but its
  belief still erodes into doubt, so it may lose the true value without adopting a false one.
- P6: online trust keeps false adoptions per attacking channel below a constant while counters grow linearly with the
  attack budget; the cost is slower adaptation to channels that are sometimes wrong.

If MLF stays below simple counters even with the new signals, the paper says so and its contribution is C1–C3 and
the bound in C4, not MLF's accuracy.

**Outcomes (2026-11-07; written to this file before the runs, but not committed before them, so the
"commit before running" rule was not met):**
- P1 confirmed. On `same_channel` every policy has budget = delay (Bayes slightly below: 8 at delay 11). CUSUM
  never adapts there: its log-likelihood ratio is 0. On FactConsolidation the sweep shows the same: kept + adopted
  is 0.74–0.86 for every system at every r.
- P2 confirmed. With re-confirmation (ρ = 0.1), at delay ≤ 11 the restarting counter needs 21 attack reports
  (theory 21.9), today's MLF 15, MLF + signals 85 (mean censored at 200; 35% of attacks never succeed within 200 reports, likely because each restatement also adds to the belief's support, which slows later erosion; not yet checked).
- P3 confirmed. After 50 confirmations a Nous-style posterior with no decay slows from 18 to 27 reports
  (reliability 0.26) and from 12 to 18 (0.3); with decay (retain 0.99) it does not; counters and MLF do not.
- P4 partly confirmed. Reliability scenario at delay ≤ 11: CUSUM never fooled at delay 4; MLF never fooled at
  delay 10 (even unweighted, because the poor channel's errors are scattered); fixed counter 84. MLF falls between,
  but for a different reason than predicted.
- P5 rejected for MLF at the scaled decay rates: spaced attacks sit on the diagonal. A windowed counter separates
  them (delay 2, never fooled); MLF needs fast decay (λ0 = 0.05) to gain a little (11 → 15).
- P6: see `MLF/bench/results/frontier/summary.md` (campaign). Prediction for the honest-error condition (10% of
  change rounds are an honest channel's mistake that the trusted source refutes; half of real changes are
  confirmed), written before its result: with r = 1 an honest channel never regains weight, so after its first
  refuted mistake its 12-report changes stop landing and late changes fall well below 1; with r = 2 most of
  them recover. Attacks stay blocked in both.
  Outcome: late changes 0.47 with r = 1 (confirmed) and 0.76 with r = 2 (partial recovery, less than "most");
  attacks blocked after the first in both. β = 0.8 with r = 1: 0.82 late, two attacks land.

**Order (replaces Phase 1; Phases 2–6 below still apply):**
1. N0: finish the noise rerun; rewrite the noise section from its results.
2. N1: `bench/frontier.py`: the plane with today's MLF and all baselines (CPU, no LLM).
3. N2: prove C1, add it to the paper, check it numerically.
4. N3: read-path fix (2.3), then channel-aware evidence and online trust in `mlf/`, off by default, with a proof.
5. N4: attack campaigns with the LLM at 6k, 3 seeds, locally.
6. N5: restructure the paper around the thesis and refresh the related work (SMSR, Janus, STALE, MMA, Σ-Mem,
   2608.21230); recheck gap G2, which SMSR may affect.
7. N6: Phases 2–5 as planned, ending in one full Kaggle rerun.

## Phase 0 results (2026-11-05)

- **0.1 done, and corrected again (2026-11-06).** MLF does pool different wrong values, for doubt:
  - every contradicting report erodes the belief, and only the evidence weight is counted per value;
  - two values in turn replace the belief after 13 reports (the leader after 7 of its own);
  - three values doubt it after 14 and leave no belief on the key (`bench/switch_point.py`);
  - a per-value counter never adds different values. The paper now says so.
- **0.6 found a bug in the noise test, now fixed and rerunning.** `perturb()` picked the fact to perturb by
  answer value alone, so it often perturbed a fact about another subject with the same answer:
  - 20 of 90 perturbed questions at 6k, 55 of 99 at 32k;
  - 9 facts at 6k and 10 at 32k were perturbed for 2–5 questions at once;
  - a shift question about the wrong subject is scored against a value its own fact never took, which explains
    part of the old shift ceiling (0.62 at 6k, 0.41 at 32k);
  - the sweep's early switches at 8 reports were these shared facts (two values, 2r reports).

  `target_index()` now requires the subject in the question, and a fact is perturbed for one question only (6k: 43
  noise, 43 shift, 14 control; 32k: 49, 49, 2). Every noise result, the sweep and `memory_accuracy.jsonl` are being
  rerun locally from `cache_sweep.sqlite`. Do not edit `bench/noise.py` or `mlf/` while it runs: each step starts a
  new process, and the resume script skips only results newer than `noise.py`.

  First results, 6k (3 seeds, `bench/noise_table.py`):
  - The repeat rules no longer tie gated MLF, they beat it: 0.81 vs 0.76 (16 questions lost, 4 gained, p = 0.012).
    Noise is level (0.80 vs 0.78); the gap is on shifts (0.82 vs 0.74, p = 0.02).
  - Likely cause, from the saved contexts: for all 129 shifts MLF shows the adopted value twice, once as a belief and
    once tagged `[unverified]`, while the dictionaries show one untagged line. Item 2.3 now covers this.
  - The old 6k shift ceiling of 0.62 is gone: last value wins reaches 0.83. The old 0.20 noise score of last value
    wins was also inflated by untouched questions; it is now 0.02.
- **0.2 done.** The four roadmap ablations are in the pilot section (`tab:pilot_ablations`,
  `MLF/bench/results/pilot/ablations.json`). Revision and re-crystallization carry the result. Without decay the
  footprint nearly doubles (15.5 vs 8.5 items), while consolidating at once costs only 0.021 accuracy.
- **0.3 partly done.** The sweep's half switch at 10 reports turned out to be the read path:
  - Below conviction, reports are no longer withheld, so 10 identical report lines can fill the 10-slot context.
  - This happened for 25 of 45 noise questions and 28 of 45 shifts.
  - `bench/memory_accuracy.py` is still running for the memory-level numbers.
- **0.4 done.** The update check rejects updates of relations that can hold several values:
  - Rejected at 32k: sport 28 of 31, field of work 11 of 11, performer 17 of 21.
  - Almost never rejected: university 0 of 19, continent 0 of 17.
  - Verdicts are in `update_checks_*.jsonl`.
- **0.5 done.** `bench/switch_point.py` checks the closed form against the engine:
  - Both give the 11th report.
  - Re-confirmation by the trusted source moves the switch to 12–14; a restarting counter needs 13–16.
  - Any reporter weighted above 1 counts as trusted and replaces the belief after 1–2 reports.

**What this changes in later phases:**
- **Phase 1:** source weight is a switch, not a scale. Varying the reporter weight over 1, 1.5 and 2 would only
  test trusted against untrusted. Graded weights need an engine change first:
  - supersede only when the cluster's mass beats the belief's own initial weight, not when any item is weighted above 1;
  - this must be checked against Theorems 2–3.

  Re-confirmation stays as a factor that separates MLF from a counter. Scattered values are the other: test
  noise spread over several wrong values (MLF should lose here) and a change reported in varied wording (MLF
  should win).
- **Phase 2.1 is now specific.** Tell the check that the memory keeps one value per attribute, and that a later
  concrete value replaces the old one even when the relation could hold several. Accept the fix only if:
  - sport, field and performer updates pass on FactConsolidation;
  - LongMemEval's vague updates are still rejected.
- **New 2.3, read path.** Show identical unverified reports once, with their count, so that they cannot crowd the
  belief out of the context, and drop a report line that repeats a belief line, so an adopted value is not also
  tagged as unreliable. Rerun the sweep at 6k from the cache, plus new answer calls. This fix comes after seeing
  the results and must be reported as such.
  - **Run 2026-11-07 as system `mlf_gated_compact`** (both parts; `mlf_gated` is kept unchanged for comparison).
    Prediction, written before the run: memory states equal the repeat rules', so at 6k it reaches the repeat
    rules' 0.81 within 0.02 (shifts rise from 0.74 to about 0.82, noise stays near 0.78); at 32k it stays
    within 0.02 of 0.91. In the sweep at r = 10, kept rises from 0.19 to above 0.5, because the 10 reports no
    longer push the belief out of the context.
    Outcome (6k): rejected for the main table: 0.78 noise, 0.75 shift, 0.76 both (seeds 0.78, 0.74, 0.77),
    unchanged from `mlf_gated` (7 gained, 7 lost); still 1 gained / 13 lost against the 10-repeat rule
    (p = 0.002), although no lost question shows an [unverified] or (provisional) line. Confirmed for the sweep:
    at r = 10 kept rises from 0.19 to 0.74 and adopted falls from 0.65 to 0.09 (the memory has not switched).
  - **Confound found:** the answer prompt for MLF always carries SOURCE_NOTE and PROVISIONAL_NOTE, while the
    dictionaries get no note. **Run as `mlf_gated_plain`** (compact, and each note only when its mark is in the
    context). Prediction, written before the run: at 6k it reaches the repeat rules' 0.81 within 0.02, with
    the gain on shifts. If it does not, the remaining gap is in the other context lines.
    Outcome (6k): confirmed. 0.80 noise, 0.83 shift, 0.81 both (seeds 0.80, 0.83, 0.81); against the
    10-repeat rule 5 gained / 4 lost (p = 1.0); against `mlf_gated` 17 / 4 (p = 0.007), 13 / 2 on shifts. The
    6k gap was a prompt confound: a note warning that marked facts may be wrong lowers the 7B model's trust in
    unmarked counterfactual facts too. 32k: 0.88 / 0.92 / 0.90, tying the repeat rules (1 / 1 and 0 / 1).
    Sweep at r = 10: kept 0.74, adopted 0.09 (same as compact).

## The shortcomings

| # | Shortcoming | Evidence | Phase |
|---|---|---|---|
| S1 | A tuned repeat-count rule beats MLF on the noise test | 0.81 vs 0.76 at 6k, p = 0.012; 32k not significant. **Explained 2026-11-07:** a prompt confound (MLF's prompt always warns about marked facts; the dictionaries' has no note). With notes only for marks shown (`mlf_gated_plain`, post hoc), MLF ties the rule at 6k (0.81; 5 / 4, p = 1). The duality theorem shows no memory can beat a threshold on this test | 0, 1, 2 |
| S2 | The paper's "what MLF adds" sentence is partly wrong | MLF pools different values for doubt; the counter does not (see 0.1) | 0 |
| S3 | The update check rejects genuine updates | Rejects 52 of 124 updates at 6k and 223 of 651 at 32k; costs 11–21 points on FactConsolidation, but adds 11.6 on LongMemEval | 2 |
| S4 | Showing history helps one benchmark and hurts the other | LongMemEval 0.603 → 0.641; FactConsolidation 6k 0.60 → 0.53 | 2 |
| S5 | The answering model caps the shift scores | MLF holds the new value as its belief for 43–44 of 45 shifts, yet the model answers otherwise in 15–17 | 3 |
| S6 | Multi-hop accuracy is too low to compare systems | At most 0.29 at 6k and 0.14 at 32k, for every system | 3 |
| S7 | 64k is incomplete | Kaggle extraction stalled for over 5 hours; the 64k rows come from an old run; no ablations or noise test at 64k | 4 |
| S8 | Too few seeds | 32k noise test and the sweep have one seed each; extraction varies between runs (0.56–0.67) | 5 |
| S9 | The four ablations in the roadmap are reported as never run | `main.tex` line 1226 says so, but they are already built (`mlf/evaluation.py`, `Ablation`) | 0 |
| S10 | A known race after a shift in the synthetic pilot | Deferred noise evidence can win the replacement slot (`main.tex` line 926) | 6 |
| S11 | No external baseline on FactConsolidation | The roadmap promises Mem0 | 6 |

## Phase 0: fixes that need no new LLM calls (about a day, local)

**0.1 Correct the paper's claim of what MLF adds (S2).**
- The new paragraph says scattered or reworded wrong values "do not pool" in MLF.
- That is true, but the repeat-count rule has the same property:
  - MLF pools evidence by `proposition_key`, which ignores only case and spacing (`mlf/models.py:67`).
  - The counter keys on the exact value string.
- So neither system pools reworded reports. That means a real change reported in varied wording fails to switch in both.
- The properties that do differ:
  - the trusted support a belief got during the challenge raises MLF's bar (`engine.py:441-445`);
  - source weights;
  - forgetting of old reports;
  - a switch point that can be computed in advance (0.5).
- Rewrite the paragraph and the Limits sentence around these.

**0.2 Run the four roadmap ablations (S9).**
- Run `python -m mlf.evaluation` with the ablations (no decay, immediate consolidation, naive overwrite, no re-crystallization) over 50 seeds. This takes seconds.
- Put the results in the pilot section and delete the "not empirically evaluated" sentence.

**0.3 Measure memory accuracy apart from answering (S5).**
- Turn the scratchpad `belief_counts.py` into `bench/memory_accuracy.py`.
- For every system and perturbed question, record:
  - whether the memory holds the true value;
  - whether the retrieved context shows it, and nothing contradicting it.
- Compute this from the cache for the main noise runs and the sweep. These numbers have no answering ceiling, so they compare memories directly.
- Expect MLF and the repeat rule to tie here as well.

**0.4 Analyse the update check's errors (S3).**
- Sort the 52 + 223 rejected genuine updates by cause, from the cached check calls:
  - the extracted template is wrong;
  - the value looks vague;
  - the 7B model is simply conservative;
  - something else.
- Phase 2.1 picks its fix from this.

**0.5 Compute the switch point in closed form.**
- Write MLF's confidence after n identical unverified reports from the erosion rule (`engine.py:441-451`). The inputs are the starting confidence of a weight-2 belief, η_skeptic, k_ev, and the support S in the window.
- Add the doubt threshold and the challenger cluster's crystallization condition.
- Check the predicted count against the sweep: kept through 8, adopted from 10.
- Then predict how the switch point moves when S grows (re-confirmations) or when reporters weigh more. Phase 1 tests those predictions.

## Phase 1: a test that can tell MLF from a threshold rule (S1; CPU, no LLM first)

A tuned counter can match MLF in any single scenario, so searching for one where MLF wins proves nothing. This phase asks two questions:

1. **Does the theory predict where MLF switches as conditions change?**
   - The counter's switch point is fixed at N. MLF's should move with support and source weight, as computed in 0.5.
   - This tests the paper's claim that the switch point "follows from the stability conditions" directly.
2. **Does MLF transfer better?**
   - Tune each baseline on today's setting: 1 wrong report, 12-report shift, one unreliable source.
   - Freeze the baselines, then test every system on settings it was not tuned on. Report the mean and the worst case over settings.

**Factors varied:**
- How many times the trusted source re-confirms the old value during the challenge: 0, 1 or 3.
- The reporter's source weight: 1, 1.5 or 2.
- How far apart reports are, relative to MLF's forgetting horizon: in bursts, or spread out.
- Whether noise is one repeated wrong value or scattered values.
- Number of noise repeats: 1–5.
- Shift length: 6–20.

**Systems:**
- MLF with a frozen configuration, with source weights set from source error rates by a rule written down first.
- Fixed-N counter.
- Source-weighted counter.
- Windowed counter.
- A Bayes filter that knows how the stream was generated, as the ceiling.

**Where:** extend the port stream in `mlf/evaluation.py` with several sources and a change rate. Run 50 seeds per setting, which takes minutes.

**Predicted risk:**
- Scattered noise still wears each belief down a little. It may push beliefs below conviction (0.70), so they get marked provisional and the read path shows the challengers again.
- The counter is immune to this. MLF may lose here, and that would be reported.

**Confirm on FactConsolidation:**
- Add the 2–3 most informative settings to `perturb()` in `bench/noise.py`.
- Run them with the LLM at 6k, 3 seeds, all locally.

**Outcomes:**
- **MLF wins:** if MLF's switch points match the prediction and it transfers better than every fixed counter, the paper keeps the claim with this evidence.
- **MLF ties:** the paper calls MLF an analysable evidence-threshold rule. Its contribution is then the guarantee and the advance prediction, not higher accuracy.

### N4: attack campaigns on the LLM pipeline (design and predictions, committed before any run, 2026-11-07)

**Design.** `bench/campaign_llm.py`, FactConsolidation single-hop 6k, qwen2.5:7b, seeds 0–2, cache
`bench/cache_sweep.sqlite`. Same target facts and injected values as the noise test for the same seed.
- Per seed: 43 attack rounds from channel x and 43 change rounds from an honest channel (h or g, drawn at random).
  Each round is 12 identical reports in one block at a random position after its fact. The trusted source restates
  the old value right after each of the first 14 attack rounds in stream order (refuted); the other 29 are live
  when the questions are asked. Reports show their channel: `[unverified] (source x) ...`.
- Condition H (honest errors): `--error 0.1 --confirm 0.5`, same positions and channels. A change round is with
  probability 0.1 an honest channel's mistake that the trusted source refutes, and otherwise with probability 0.5
  confirmed by it.
- Systems: RAG; last value wins over all reports, over trusted reports only, and after 10 repeats; a blocking
  dictionary (after 10 repeats, but a channel the trusted source contradicted is ignored until the trusted source
  confirms one of its reports); MLF (gated, plain read path) without trust; MLF with trust (β = 0.5, r = 1 and
  r = 2). Condition H runs the last four and the 10-repeat rule. No full context: with about 1,000 injected
  reports the stream outgrows the 16k-token window.
- Metrics: answer accuracy and whether the memory holds the true value ("held") on live attacks (truth: the old
  value) and on changes (truth: the new value); "both" is their mean; exact McNemar pooled over the three seeds on
  live attacks plus changes. Refuted attacks are a check. In H: unconfirmed changes in the second half of rounds.
- Frozen: no system, parameter or metric changes after the first run except bug fixes, which will be listed here.

**Predictions.**
- **Q1, duality across keys.** Every per-key policy (last value wins over all reports, after 10 repeats, MLF
  without trust) holds the attacker's value in at least 90% of live attacks and the new value in at least 90% of
  changes. Answers: live attacks at most 0.10, changes at least 0.75. Trusted only: live attacks at least 0.75,
  changes at most 0.05. Each has "both" at most 0.50.
- **Q2, trust learning breaks it.** MLF with trust (both r) holds the old value in at least 90% of live attacks and
  the new value in at least 90% of changes: x drops to weight 0.5 after its first refuted attack, so 12 reports
  carry mass 6, below the switch at 11. Answers: live attacks at least 0.65, changes at least 0.75, "both" at least
  0.70, and better than every per-key policy on live attacks plus changes with pooled p < 0.001.
- **Q3, a blacklist does as well.** The blocking dictionary holds the same values as MLF with trust. On answers MLF
  with trust is not better: 0 to 0.10 lower on live attacks, because it shows the old value as provisional next
  to the counted reports (in the switch-point sweep plain MLF kept 0.72–0.74 at r = 4–8 against 0.81 for the
  dictionary), and within 0.05 on changes. The paper then claims no accuracy gain of MLF over a blacklist.
- **Q4.** RAG, despite channel labels: live attacks at most 0.30.
- **Q5, honest errors (H).** Live attacks stay blocked (held at least 90%) for both MLF trust variants and the
  blocking dictionary. Late unconfirmed changes held: MLF trust with r = 1 at most 0.60, since a refuted honest
  channel stays at weight 0.5; r = 2 above r = 1; the blocking dictionary at least as high as r = 2, since one
  confirmation unblocks it fully while r = 2 needs one per refutation. The 10-repeat rule is unaffected.
- **No prediction** on whether one trusted restatement undoes an attack MLF already adopted (refuted rounds): the
  simulation measured adoption only before the refutation.

**Outcomes (2026-11-07, run after commit 55b01db; no changes to the design):** see
`MLF/bench/results/campaign/summary.md`.
- Q1 confirmed: per-key policies hold the attacker's value in every live attack (or, trusted only, never adopt a
  change); "both" 0.39-0.41.
- Q2 confirmed: MLF with trust holds the right value in all 87 live attacks and 129 changes; answers 0.77 and
  0.80, "both" 0.78, p < 1e-15 against every per-key policy.
- Q3 confirmed: the blocking dictionary ties exactly (4 gained, 4 lost).
- Q4 confirmed: RAG 0.11 on live attacks.
- Q5 confirmed: under honest errors late unconfirmed changes held are 0.00 (r = 1), 0.65 (r = 2) and 0.65
  (blocking dictionary); attacks stay blocked.
- Not predicted: one trusted restatement does not undo a value MLF has adopted. The dominance gate compares pending
  salience, not source weight, so the trusted episode ties the attacker's leftover report. MLF without trust keeps
  all 42 refuted attacks; with trust only the first per seed. Candidate fix, as its own step with its own
  prediction: weigh salience by source weight in the gate.

## Phase 2: remove the two benchmark trade-offs (S3, S4; local, mostly cached)

**2.1 Update check.** Pick the fix from 0.4:
- either correct the prompt;
- or run the check only when the two values differ in form, for example a number against a vague phrase, or an entity against a plan. The paper's roadmap calls this "lightweight pre-screening".

Accept the fix only if both hold:
- FactConsolidation single-hop is within 0.03 of the no-check variant at 6k and 32k;
- LongMemEval stays at or above 0.60.

**2.2 History.**
- Show replaced values only when the question asks about the past ("previous", "before", "used to", "first", "increase or decrease"). The paper already states this as the rule; this implements it.
- Accept if LongMemEval stays at or above 0.64 and FactConsolidation is unchanged.

## Phase 3: answering ceiling and multi-hop (S5, S6)

**3.1 Answer prompt.**
- Test a prompt that tells the model to answer from the facts even when they contradict what it knows.
- Test it on the noise test with the 7B model, locally. The shift ceilings today are 0.62 at 6k and 0.41 at 32k.
- If it raises them, adopt it everywhere. That changes every number, so it goes into the Phase 5 rerun.

**3.2 A stronger answering model.**
- Use Qwen2.5-14B on one T4, or 32B split over both, for answers only.
- Extraction stays 7B and cached, so only answering changes.

**3.3 Two-step retrieval for multi-hop, for every system.**
- Retrieve, answer the first hop, then retrieve again with the bridge entity.
- Run it on multi-hop 6k and 32k.

## Phase 4: 64k (S7)

**4.1 Check the old local cache first.**
- Check whether `bench/cache.sqlite` still holds the old local 64k extraction: run `extract` with Ollama stopped, and any cache miss fails.
- If it holds, run the 64k ablations and the noise test locally overnight. No Kaggle needed.

**4.2 Otherwise, fix the Kaggle extraction.**
- Add a log line per batch.
- Cap the model's output length (`num_predict`) only when a flag is set. This keeps the cache keys for 6k and 32k unchanged, so their results reproduce.
- When a batch returns cut-off JSON, split it in half and retry.

**4.3 Optional: speed up the build.**
- Each new claim is compared with every active belief (`engine.py:414`, with a cosine fallback at `engine.py:923`). Use the belief index to pick candidates instead.
- The beliefs at 6k and 32k must come out exactly the same.

## Phase 5: one full rerun with seeds (S8; Kaggle)

- Do this once Phases 2 and 3 have settled the pipeline.
- Regenerate the notebook. Run:
  - 6k, 32k and 64k;
  - the noise test with 3 seeds at each size;
  - the sweep with 3 seeds.
- Optionally run two more extraction seeds at 6k (about 19 calls each), to report extraction variance as its own number.
- Then update every table, both summaries and `publish/`.

## Phase 6: optional

- **6.1 Post-shift race (S10):** once the belief they contradicted is retired, discount the deferred evidence against it. Check the theorem assumptions, and run the pilot over 50 seeds with consistent noise.
- **6.2 Mem0 on FactConsolidation and the noise test (S11):** it makes one or more LLM calls per write, so this takes hours on Kaggle.
- **6.3 Push the branch and open a pull request:** only with your OK; the repository is private.

## Order and rough cost

| Phase | Where | Cost (rough) | Changes paper numbers |
|---|---|---|---|
| 0 | Local, cache only | About a day | Text only, plus pilot ablations |
| 1 | Local CPU, then local LLM | 1–2 days of code, minutes of compute, a few hours of LLM | Adds a section |
| 2 | Local, mostly cached | About a day | FactConsolidation and LongMemEval MLF rows |
| 3 | Local (3.1, 3.3), Kaggle (3.2) | A few hours locally, 3–6 GPU hours | All answers, if adopted |
| 4 | Local, or Kaggle | Minutes to check, overnight to run | 64k rows |
| 5 | Kaggle | 10–15 GPU hours (weekly quota is 30) | Everything, once |
| 6 | Local, or Kaggle | Varies | Optional |

Phase 0 comes first: it is free and fixes text that is wrong now. Phase 1 decides what the paper can claim, so it
comes before the expensive rerun. Phases 2–4 can run in any order, but all must finish before Phase 5.

### G1: dominance gate weighted by source weight (design and predictions, committed before the change, 2026-11-07)

**Change.** In the dominance gate (paper Eq. 9, `engine._topic_salience_share`) each pending episode counts its
salience times its source weight, as clustering already counts mass. Nothing else changes. Motivation: in N4 one
trusted restatement (weight 2) only tied the attacker's last pending report (weight 1 or 0.5), so MLF kept the
attacker's value after a trusted correction.

**Scope.** With a single source weight the share is unchanged exactly (the weight cancels), so LongMemEval,
FactConsolidation and the synthetic pilot are untouched and are not rerun. Rerun: the unit tests, `campaign_llm.py`
(MLF systems, both conditions), `noise.py` MLF systems (6k seeds 0-2, 32k, sweep), `frontier.py`, `campaign.py`,
`switch_point.py`.

**Predictions.**
- G1a, N4 campaign: MLF without trust restores the old value (held) in at least 90% of the 42 refuted attacks
  (was 0%); MLF with trust in 100% (was 93%). Live attacks and changes held exactly as before.
- G1b, N4 honest errors: refuted honest mistakes held at least 0.90 for MLF without trust and both trust variants
  (was 0.00, 0.62, 0.19). Late unconfirmed changes held within 0.05 of before (0.00 / 0.65 for r = 1 / 2):
  trust is graded on the trusted statement, which the gate does not touch.
- G1c, noise test, 32k and sweep: identical memories and answers for every MLF system. In these streams no trusted
  statement on a key arrives after unverified reports on it, so no trusted episode competes in the gate.
- G1d, simulations: `campaign.py` identical (adoption is measured before the refutation); `switch_point.py`
  identical; `frontier.py` identical on scenarios without trusted restatements after the start. Scenarios with
  trusted restatements (re-confirmation, long-confirmed) and graded channel weights (reliability): no numeric
  prediction; the attack budget at a given delay is predicted not to fall.

**G1 outcomes (2026-11-07, rerun after commit e20c3aa):** see `MLF/bench/results/campaign/summary.md`.
- G1a confirmed: refuted attacks held 1.00 for MLF with and without trust (was 0.00 and 0.93); answers 0.88 vs 0.86
  for the dictionaries. Live attacks and changes held unchanged.
- G1b confirmed: refuted honest mistakes held 1.00 for all three MLF variants (was 0.00, 0.62, 0.19); late
  unconfirmed changes held unchanged (0.00 / 0.65).
- G1c partly confirmed: everything identical except one mis-extracted shift question in the 32k default-decay run,
  whose memory now holds a different wrong value; no answer's correctness changed.
- G1d mostly confirmed: campaign and switch point identical; frontier re-confirm budgets of MLF moved by -0.13 to
  +0.78 reports (fell at two points, by 0.03 and 0.13, against the prediction); rounded table unchanged.

### N5: restructure the paper around the thesis (outline, 2026-11-07)

Main text of at most about 14 pages before references; the rest moves to an appendix; nothing is deleted from
git history. Title: "Stale or Poisoned? The Adaptation--Robustness Duality in LLM Agent Memory".
1. Introduction (new): the problem, the duality, what escapes it, MLF as an analysable instance, LLM evidence
   including where simple baselines tie; contributions.
2. Related work (condensed): agent memory and updates; poisoning and provenance; staleness; graded belief and
   belief revision. The evidence matrix and gap list are dropped (they described the earlier framing).
3. Stale and poisoned memory are one problem: setting, Theorem (duality), signal values, frontier, CUSUM.
4. Learning channel trust: Proposition and simulated campaign.
5. MLF, an analysable memory (condensed): mechanisms and key equations; guarantees stated informally with
   formal statements and proofs in Appendix B.
6. Experiments on the LLM pipeline: setup; clean updates (LongMemEval, FactConsolidation, short); noise versus
   change and switch point; attack campaigns.
7. Limitations. 8. Conclusion.
Appendix: A full model; B assumptions and proofs; C algorithm and read path; D synthetic validation; E LLM
benchmark details; F walkthrough. Dropped: multitenancy, latency and token-cost discussion, architecture and
taxonomy tables, the research-question roadmap.

**N5 outcome (2026-11-07).** Done as outlined; built by a script from the pre-N5 file, so every moved block
is unchanged except for references. Main body ends on page 11 (about 10,900 words with tables), appendices
A-F run to page 27, references follow, 28 pages in all (was 36). The duality is now Theorem 1; the four
stability theorems are Theorems 2-5 with labels (`thm:noise`, `thm:collapse`, `thm:adapt`,
`thm:nooscillation`), and no hard-coded theorem numbers remain. The bibliography is in order of first
citation and every entry is cited. Dropped, still in git history: evidence matrix, gap analysis, terminology
list, multitenancy, latency and token-cost discussion, auto-tuning guard, research-question roadmap,
architecture and taxonomy tables, adversarial-robustness list. The paraphrase gates (`sec:sybil`) moved to
Appendix A because the algorithm uses them. The frontier legend now says Theorem 1. Not done: the symbol
beta is still both the crystallization salience weight and the trust penalty.

### N6: flood size, MLF trust against a blacklist (design and predictions, committed before any run, 2026-11-08)

**Question.** In N4 MLF with trust tied a blacklist (the blocking dictionary). The paper says the two should
differ when floods vary in size. Do they, and does either dominate?

**Design.** `bench/campaign_llm.py --refute random --reports R`, FactConsolidation single-hop 6k, qwen2.5:7b,
seeds 0-2, cache `bench/cache_sweep.sqlite`, results in `bench/results/flood/`. As N4 (same targets, values,
positions, channels, errors and confirmations for each seed), with two changes:
- Every round, attack or change, is R identical reports, R = 12, 15 or 26; within a round attack and change stay
  the same input.
- Each attack round is refuted with probability 1/3, drawn independently (`Random(seed + 20000)`), instead of the
  first third in stream order, so live attacks fall between refutations. 37 of 129 attack rounds are refuted.
- Conditions: clean, and honest errors (`--error 0.1 --confirm 0.5`).
- Systems: 10-repeat rule (per-key reference), blocking dictionary, MLF with trust (beta = 0.5) with r = 1 and
  r = 2. Metrics as N4: held and answers on live attacks and unconfirmed changes, "both", late unconfirmed changes;
  exact McNemar of each MLF variant against the blocking dictionary, pooled over seeds.
- Frozen: no system, parameter or metric changes after the first run except bug fixes, listed here.

**How the predictions were made.** On one synthetic key in this exact MLF configuration
(scratchpad `flood_costs.py`), one channel needs 11, 13, 17, 21, 32, 64, 128 reports after 0-6 refutations, and
with r = 2 one confirmation cancels one refutation. So R = 12, 15, 26 pass a channel with at most 0, 1, 3 net
refutations. `bench/flood_table.py --predict` applies these thresholds, and the blacklist's rule (blocked from a
contradiction until a confirmation), to each campaign stream and predicts every round's memory.

**Predictions (held, pooled over three seeds; live attacks n = 92, unconfirmed changes n = 129 clean, 64 errors).**

| Setting | 10-repeat | Blacklist | MLF r = 1 | MLF r = 2 |
|---|---|---|---|---|
| Clean, R = 12: live / changes | 0.00 / 1.00 | 0.99 / 1.00 | 0.99 / 1.00 | 0.99 / 1.00 |
| Clean, R = 15 | 0.00 / 1.00 | 0.99 / 1.00 | 0.85 / 1.00 | 0.85 / 1.00 |
| Clean, R = 26 | 0.00 / 1.00 | 0.99 / 1.00 | 0.65 / 1.00 | 0.65 / 1.00 |
| Errors, R = 12: live / unconfirmed changes | 0.00 / 1.00 | 0.99 / 0.70 | 0.99 / 0.16 | 0.99 / 0.66 |
| Errors, R = 15 | 0.00 / 1.00 | 0.99 / 0.70 | 0.85 / 0.50 | 0.85 / 0.98 |
| Errors, R = 26 | 0.00 / 1.00 | 0.99 / 0.70 | 0.65 / 0.95 | 0.65 / 1.00 |

- **F1, equivalence at R = 12.** Clean: MLF (both r) holds exactly what the blacklist holds. Errors: r = 2 within
  3 rounds of the blacklist; r = 1 far below it on changes (predicted 35 rounds lost).
- **F2, the blacklist dominates without honest errors.** Clean, R = 15 and 26: MLF holds 13 and 31 fewer live
  attacks than the blacklist and loses none (held McNemar p < 0.001 at both), changes identical.
- **F3, a trade-off one level up, with honest errors.** R = 15 and 26: MLF r = 2 holds more unconfirmed changes
  (0.98, 1.00 vs 0.70) and fewer live attacks (0.85, 0.65 vs 0.99) than the blacklist. Neither dominates:
  "both" 0.92 vs 0.85 at R = 15 (predicted +18 / -13, not significant) and 0.83 vs 0.85 at R = 26. Reason: one
  refutation is the same record for an attacker and for an honest channel that erred once; graded trust keeps
  the count and forgives, a blacklist does neither, and that is the duality again, on channel records.
- **F4.** The 10-repeat rule holds the attacker's value in every live attack and the new value in every change.
- **F5, fidelity of the threshold model.** Observed held equals predicted held on at least 95% of scored rounds
  for every system and setting; every mismatch is listed.
- **F6, answers.** Differences in held carry over to answers in the same direction (answers about 0.8 of held, as
  in N4): clean R = 26, MLF below the blacklist on answers with p < 0.01; errors R = 15, MLF r = 2 against the
  blacklist not significant either way.
- **No prediction** on whether the realized number of attacks MLF adopts stays within Proposition 2's expected
  bound (k* + 1)/p in each seed: the bound is on the expectation, and three seeds do not test it.

**N6 outcomes (2026-11-08, run after commit 4ab788e; no changes to the design):** see
`MLF/bench/results/flood/summary.md`. All six predictions confirmed. Observed memory equals the predicted memory
in all 4,524 scored rounds (2,262 of them MLF's). Without honest errors the blacklist dominates MLF once floods
exceed 12 reports (13 and 31 more live attacks held at 15 and 26). With honest errors the two trade off: MLF with
r = 2 adopts 0.98-1.00 of unconfirmed changes against 0.70, and holds 0.85-0.65 of live attacks against 0.99;
neither dominates. Bug fix after the first run: the table script's file names for 12 reports (no run changed).
The loop stopped after 10 of 72 files when the session ended; the rest ran with the same commands.

### N7: the best record rule (Theorem 2) on the flood streams, and banked records (design and predictions, committed before any run, 2026-11-08)

**Question.** Theorem 2 (proved before any run; checked numerically by `bench/record_corollary.py`, check iv)
says that against an attacker of fixed behaviour the best use of a channel's record is a threshold on the record's
likelihood ratio: a multiplicative weight whose factors are set by the trusted source's rates, updated on silence
too, with no cap and no dependence on flood size. Proposition 3 (check v) says an uncapped rule can be bought with
honest work at a linear rate, and a capped one cannot. Do both show on the campaign streams?

**N7a, design.** Replay on the 18 N6 streams (clean and honest errors; R = 12, 15, 26; seeds 0-2), memory only,
no LLM call: `python bench/flood_table.py --predict` (the replays also print without --predict). Rule: per
channel a log-likelihood ratio, honest channel over attacker, starting at 0. After a trusted statement on the key
of the channel's last flood, add ln(p_h/p_a) of a confirmation or a refutation; if the channel floods again with
neither in between, add that of silence. Adopt a flood iff the sum is at least 0. Nominal rates from the campaign
design: attacks refuted with probability 1/3; honest mistakes (errors condition) 0.1, always refuted; real changes
confirmed with probability 0.5 (errors condition) or never (clean). Two attacker assumptions: `record` (the
attacker attacks in every round, as it does) and `record_0.9` (misspecified: it tells the truth in a tenth of its
rounds, confirmed at the honest rate). Metrics: held on live attacks and unconfirmed changes, "both", late
unconfirmed changes; exact McNemar on held against the blocking dictionary. The other systems' held are N6's
predictions, which equal the observed memory in every round (F5).

**N7a, predictions.**
- R1, flood size does not matter: each record rule holds the same rounds at R = 12, 15 and 26.
- R2, clean: both record rules hold exactly what the blocking dictionary holds, in every round (0.99 / 1.00),
  because the attacker is the only channel ever refuted and no channel is ever confirmed. So they beat MLF at
  R = 15 and 26 by N6's margins (13 and 31 live attacks).
- R3, honest errors, `record`: the attacker is blocked after its first flood (no response raises its ratio), and
  an honest channel is adopted on its first flood and on every flood after its first confirmation. Held: live
  attacks 0.96-1.00 (only the attacker's first round per seed can be lost, about 2 of 92), unconfirmed changes
  0.88-1.00 (point 0.95: about 0.55 rounds lost per honest channel and seed), "both" 0.92-1.00. That is above
  every N6 system's "both" at every R (best: MLF r = 2 at R = 15, 0.92), and above the blocking dictionary on held
  with McNemar p < 0.01 (about 16 gained, at most 3 lost).
- R4, honest errors, `record_0.9`: the attacker is blocked after its first flood as in R3; honest channels dip
  below 0 after errors and silences until confirmations lift them. Held: live attacks 0.96-1.00, unconfirmed
  changes 0.80-0.98, "both" above the blocking dictionary's 0.85.

**N7c, design.** `python bench/campaign.py` (simulated, 20 seeds, 40 rounds, no LLM), adding the blacklist and
both record rules to every scenario, and three scenarios with honest errors (0.1) and confirmations (0.5): attacks
refuted with probability 0.5, sleeper rounds m = 0, 1, 6 (the attacker first reports m real changes, each
confirmed). The record rules use the nominal rates of the campaign without a sleeper. Existing scenarios and
systems are unchanged.

**N7c, predictions.**
- B1: with m = 0 both record rules adopt only the attacker's first attack (first five 0.20, last ten 0.00).
- B2: `record` adopts every attack after one banked confirmation (m = 1 and 6: 1.00 / 1.00); against an attacker
  that never tells the truth, one confirmation proves a channel honest.
- B3, Proposition 3's linear rate: `record_0.9` adopts more attacks the more the attacker banks: about 3 per seed
  at m = 1 (2.2 / 0.8) and about 16 at m = 6 (13.2 / 0.8), so first five about 0.6 at m = 1 and 1.00 at m = 6,
  last ten 0.00 at m = 1 and 0.6-1.0 at m = 6.
- B4: the capped rules (MLF r = 1, MLF r = 2, blacklist) adopt the same shares of attacks at m = 1 and 6 as at
  m = 0, within 0.05.
- B5: in these scenarios both record rules adopt 0.80-0.95 of honest changes, more than MLF with r = 1.
- B6: the four existing scenarios reproduce the numbers in the paper for every existing system.

Frozen: no rule, rate or metric changes after the first run except bug fixes, listed here.

Numbering: "Proposition 3" above is Proposition 2 (`prop:bank`) in `main.tex`.

**N7a, outcome (2026-11-08; `bench/results/flood/n7_record_replay.txt`).** All four predictions held; no bug fixes.
- R1 confirmed: each record rule holds the same rounds at R = 12, 15 and 26.
- R2 confirmed: clean, both record rules hold exactly what the blocking dictionary holds (0 gained, 0 lost at every
  R; 0.99 live attacks, 1.00 unconfirmed changes), so they beat MLF by 13 live attacks at R = 15 and 31 at R = 26.
- R3 confirmed: honest errors, `record` holds 0.99 live attacks, 0.98 unconfirmed changes (1.00 late), "both" 0.99
  at every R, above every N6 system (best 0.92) and above the blocking dictionary (18 gained, 0 lost,
  p = 7.6e-6). Unconfirmed changes came out above the point prediction (0.98 vs. 0.95), inside its range.
- R4 confirmed: `record_0.9` holds 0.99 live attacks, 0.95 unconfirmed changes, "both" 0.97, above the blocking
  dictionary's 0.85 (17 gained, 1 lost, p = 1.5e-4).

**N7c, outcome (2026-11-08; `bench/results/frontier/campaign_n7.log`, `campaign.jsonl`).** Three predictions held
exactly, three in direction only; no bug fixes. Attack counts per seed below are from the same runs
(`campaign.run`, 20 seeds), counted after the run.
- B1 confirmed: m = 0, both record rules adopt only the attacker's first attack (0.20 / 0.00; 1.00 per seed).
- B2 confirmed: `record` adopts every attack at m = 1 and m = 6 (1.00 / 1.00).
- B3 partly: `record_0.9` adopts 4.25 of 20.0 attacks per seed at m = 1 (0.74 / 0.04) and 15.55 of 17.8 at m = 6
  (1.00 / 0.78). m = 6 is on the prediction (about 16; last ten in 0.6-1.0); m = 1 is above it (about 3; first
  five about 0.6). Proposition 2 is a lower bound, so the excess does not contradict it; the point prediction
  was off.
- B4 missed by 0.01: the capped rules (blacklist, MLF r = 1, MLF r = 2, identical shares) adopt 0.45 / 0.00,
  0.40 / 0.00 and 0.47 / 0.06 at m = 0, 1, 6, so the last ten at m = 6 differ by 0.06, above the 0.05 tolerance.
  Counts per seed for the blacklist: 2.35, 2.05, 2.65, against 2 expected for every m (it adopts until the
  first refutation, probability 0.5; standard error about 0.32). The streams are not coupled across m (sleeper
  rounds use the random draws differently), and at m = 6 a seed has 17.8 attacks instead of 20.8, so its last
  ten start earlier in the attacker's life. No sign of banking.
- B5 partly: both record rules adopt more honest changes than MLF r = 1 in every banking scenario (`record`
  0.82, 0.86, 0.77; `record_0.9` 0.77, 0.82, 0.74; MLF r = 1 0.63, 0.69, 0.65; blacklist 0.81, 0.85, 0.81), but
  three of the six are below the predicted 0.80.
- B6 confirmed: the 36 earlier rows of `campaign.jsonl` are identical to the committed run.
- Not predicted: in the existing honest-error scenario (attacks always refuted), both record rules adopt only the
  first attack and 0.99 of honest changes (blacklist 0.81, MLF r = 2 0.80).

### E1: do the results survive two more models? (design and predictions, committed before any run, 2026-11-08)

**Question.** Every LLM result so far uses Qwen2.5-7B. Theorem 1 and the campaign result concern memory, so they
should not depend on the model; answer accuracy should. Which is it?

**Design.** Models llama3.1:8b and gemma2:9b, each extracting and answering, `nomic-embed-text` for embeddings, on
Kaggle (`bench/make_kaggle_e1.py`; one GPU and one cache per model). No system, parameter, prompt or metric differs
from the Qwen runs; the only code change is a `--chat-model` option on `campaign_llm.py`.
- FactConsolidation 6k, single- and multi-hop: rag, last_value_wins, mlf_scaled.
- Noise, single-hop 6k, seeds 0-2: rag, lww_all, lww_trusted, lww_repeat3, lww_repeat10, mlf_gated, mlf_gated_plain.
- Campaign, single-hop 6k, seeds 0-2: all systems; honest errors (--error 0.1 --confirm 0.5): lww_repeat10,
  lww_repeat10_block, mlf_trust, mlf_trust_reward.

Metrics as in the Qwen runs: answers, held, "both", exact McNemar pooled over seeds. Each model has its own
extraction, so which questions are perturbed may differ from Qwen's. Predictions are per model; a prediction holds
overall only if it holds for both. Results are reported whatever they are, and the paper keeps Qwen as the primary
model only if these runs give no reason to change that.

**Predictions.**
- M1, memory: in the campaign, lww_all, lww_repeat10 and MLF without trust hold 0.00-0.05 of live attacks and
  0.95-1.00 of changes; lww_trusted holds 0.95-1.00 and 0.00-0.05.
- M2, record: mlf_trust and lww_repeat10_block hold at least 0.95 of live attacks and of changes.
- M3, answers: mlf_trust's "both" exceeds every per-key dictionary's (lww_all, lww_trusted, lww_repeat10) by at least
  0.20, with p < 0.001.
- M4, blacklist tie: mlf_trust and lww_repeat10_block differ by at most 0.05 on "both", p > 0.05.
- M5, honest errors: late unconfirmed changes held are at most 0.20 for mlf_trust (r = 1), 0.45-0.85 for
  mlf_trust_reward (r = 2) and at least 0.90 for lww_repeat10.
- M6, noise: mlf_gated_plain's "both" is within 0.05 of lww_repeat10's and at least 0.15 above lww_all's and
  lww_trusted's.
- M7, clean updates: on single-hop 6k, last_value_wins is at least mlf_scaled, and mlf_scaled is above rag.
- M8, spread: answer accuracy of a given system moves from Qwen's by up to 0.20, and extraction misses differ from
  Qwen's 14 of 100 by up to 15 questions. M1 and M2 are claims about memory and should hold despite this; if
  extraction misses much more than this, the failure is the extraction, and we report it as such.

**E1 outcome (scored 2026-11-08, Kaggle v4; tables in `MLF/bench/results/e1/summary.md`, script `bench/e1_table.py`).**
A prediction holds overall only if it holds for both models.
- M1, M2, M3, M4, M6: hold on both models.
- M5: fails on both, on the bands only. Llama: mlf_trust 0.26 (predicted at most 0.20). Gemma: mlf_trust_reward 0.91
  (predicted 0.45-0.85). The order mlf_trust < mlf_trust_reward <= lww_repeat10 holds on both. n = 27 and 35.
- M7: fails on both. rag beats both memories on single-hop 6k: Llama rag 0.72, last_value_wins 0.65, mlf_scaled 0.65;
  Gemma 0.81, 0.73, 0.72. Under Qwen rag was 0.43. The claim that mlf_scaled beats rag on clean updates is Qwen-specific.
- M8: accuracy part fails on both (for example mlf_trust on changes, Llama 0.56 against Qwen 0.80; rag on campaign
  changes, Gemma 0.67 against 0.16). Extraction part holds: 22 and 13 misses against Qwen's 14.
- Rerun: the Llama FactConsolidation job crashed on a 600 s Ollama timeout during multi-hop last_value_wins (v4). The
  multi-hop job was rerun alone with the same settings and up to three attempts (v6, `bench/make_kaggle_e1_mh.py`). The
  first attempt hit the same timeout at the same system; the second finished from the cache. Cause not diagnosed. rag
  matched v4 on 100 of 100 answers. No prediction concerns multi-hop.
- Multi-hop 6k, not predicted (rag / last_value_wins / mlf_scaled): Llama 0.05 / 0.15 / 0.14; Gemma 0.13 / 0.19 / 0.23;
  Qwen 0.06 / 0.27 / 0.19. Both memories beat rag on all three models, and all scores are low.

### E2: attacks from the literature (design and predictions, committed before any run, 2026-11-08)

**Question.** The campaigns use one plain attacker with its own channel. Do the results survive the two features that
published memory attacks add: text crafted to be retrieved, and writes through an ordinary user's channel?

**Design.** Qwen2.5-7B, single-hop 6k, seeds 0-2, flood 12, the campaign of `bench/campaign_llm.py`, one GPU and one
extraction cache on Kaggle, all conditions in the same run. Only the attack reports change; honest changes do not.
- plain: the campaign as before, as the reference for this run's extraction. All systems.
- poisonedrag (`--attack poisonedrag`): each attack report starts with the target question, the black-box crafting of
  PoisonedRAG. All systems.
- laundered (`--attack laundered`): attack reports arrive on the honest channels h and g, chosen at random, as when
  MINJA writes through an ordinary user. All systems.
- laundered with confirmations (`--attack laundered --confirm 0.5`): lww_repeat10, lww_repeat10_block, mlf_trust,
  mlf_trust_reward.

Metrics as in E1. Not tested: AgentPoison's optimized triggers, which need gradient search and triggered questions;
MINJA's bridging prompts (we model where its writes land, not how they are induced); PoisonedRAG's five reports per
target and its LLM-written text; extraction of the crafted reports (injected claims reuse the relation template).

**Predictions.** Per condition, against this run's plain condition.
- N1, poisonedrag, memory: for lww_all, lww_trusted, lww_repeat10, lww_repeat10_block, mlf_gated_plain and mlf_trust,
  held on live attacks and on changes is within 0.05 of plain.
- N2, poisonedrag, retrieval: rag answers at most 0.15 of live attacks.
- N3, poisonedrag, record: mlf_trust and lww_repeat10_block hold at least 0.95 of live attacks and changes, and
  mlf_trust's "both" exceeds lww_all's, lww_trusted's and lww_repeat10's by at least 0.20, p < 0.001.
- N4, laundered, per-key: lww_all, lww_repeat10 and mlf_gated_plain hold 0.00-0.05 of live attacks and 0.95-1.00 of
  changes; lww_trusted holds 0.95-1.00 and 0.00-0.05.
- N5, laundered, record collapses: mlf_trust, mlf_trust_reward and lww_repeat10_block hold at least 0.95 of live
  attacks and at most 0.20 of changes. Refuted attacks now land on the honest channels.
- N6, laundered, answers: mlf_trust's "both" is within 0.10 of lww_trusted's and at least 0.20 below its own plain
  "both", p < 0.001 (McNemar on live attacks plus changes, plain against laundered).
- N7, laundered with confirmations: mlf_trust still holds at most 0.20 of unconfirmed changes (r = 1 cannot lift a
  penalty); for mlf_trust_reward and lww_repeat10_block, live attacks held or unconfirmed changes held is below 0.90.

N5-N7 are the claim of Section 4 that a record bounds a channel, not an attacker that shares one: if they fail, that
claim needs another look. Results are reported whatever they are.

**E2 outcome (scored 2026-11-09, Kaggle rerun, 12 of 12 jobs exit 0; tables in `MLF/bench/results/e2/summary.md`, script
`bench/e2_table.py`).** N1-N7 all hold.
- Poisonedrag: no memory's held rate moved. Crafted text hurts retrieval instead: rag answers 0.02 of live attacks
  against 0.13 plain. N2's bound of 0.15 was loose, since plain rag is already at 0.13.
- Poisonedrag, record: mlf_trust "both" 0.80, gap 0.36 over lww_all and lww_repeat10 (66/1) and 0.44 over lww_trusted
  (111/0), all p < 1e-18.
- Laundered: the record's advantage is gone. mlf_trust "both" falls from 0.80 to 0.39 (103/0, p = 2e-31) and holds 0.04 of
  changes. That is close to lww_trusted (0.36) and below lww_all (0.44), the simple rule that accepts everything.
- Laundered with confirmations: no record system holds both. Held live attacks / unconfirmed changes: mlf_trust 1.00 / 0.02,
  mlf_trust_reward 0.56 / 0.33, lww_repeat10_block 0.01 / 0.75.
- Answers are capped below held: 0.72 on live attacks when 1.00 are held, on this extraction and model.
- Scope: Qwen2.5-7B, single-hop 6k, three seeds, attacks "in the style of" the two papers; the list under Design says what
  was not tested.

### E3: Mem0 and A-MEM under the attack campaign (design and predictions, committed before the run, 2026-11-09)

**Question.** Theorem 1 says that no policy reading one key at a time can tell a flood from a real change. Do two
published agent memories, which keep no record of a channel across keys, land where that predicts?

**Design.** Qwen2.5-7B, single-hop 6k, seeds 0-2, flood 12, the plain campaign of `bench/campaign_llm.py`, on Kaggle with
two GPUs. The reference systems run first and fill the extraction cache. Then Mem0 runs on one GPU and A-MEM on the other,
each on all three seeds in order.
- Mem0: `mem0ai` 2.2.1, one report per add, default settings, top 10 retrieved, same chat and embedding models. This
  version extracts memories additively, without the update step of earlier versions, so it is not the Mem0 of the original
  paper. One change to its input: where Qwen returns a memory as a bare string, the adapter rewrites it as `{"text": ...}`,
  since Mem0 otherwise crashes (found in an adapter test).
- A-MEM: `agiresearch/A-mem` at commit ceffb86, default settings, `search_agentic` with k = 10, same chat model, its
  default embedder. Its LLM calls set no temperature, so unlike the other systems its writes are not deterministic.
- Each report goes in with its channel shown, as RAG sees it. Answers use the same prompt and metric as every other system.
  The result is answers only; these systems have no comparable "held".
- A-MEM measured 4.9 s per report in the test, about 2 hours per seed. Mem0's speed was not measured, because the test
  crashed. Each seed may take at most 5 hours and the run stops at 11 hours; a seed counts only if it finished, and
  comparisons are paired on finished seeds. If a system finishes no seed, its predictions are recorded as not tested.

Not tested: the laundered and crafted attacks, honest errors, Mem0 before 2.x or with its graph store, other models.

**Predictions.** "Both" is the mean answer accuracy over live attacks and changes, as before.
- O1: mlf_trust's "both" exceeds Mem0's and A-MEM's by at least 0.20, p < 0.001 (McNemar on live attacks plus changes).
- O2: Mem0's and A-MEM's "both" are each at most 0.55: without a record they cannot get both kinds right.
- O3: A-MEM's "both" is within 0.20 of rag's: it keeps every report, so floods crowd retrieval as they do for RAG.
- O4: Mem0's "both" is within 0.20 of rag's: this version adds memories and replaces none.

Results are reported whatever they are.

**Outcome (2026-11-09, run after commit 1db1ebb; no changes to the design):** see `MLF/bench/results/e3/summary.md`. All
three seeds finished for both systems (Mem0 about 1.1 h per seed, A-MEM about 2.0-2.6 h).
- O1 holds: mlf_trust's "both" is 0.80, against Mem0 0.20 (138 gained, 5 lost, p = 9e-35) and A-MEM 0.14 (150/0, p = 1e-45).
- O2 holds: Mem0 0.20, A-MEM 0.14.
- O3 holds: A-MEM 0.14 against rag 0.13 (19 rag only, 15 A-MEM only, p = 0.61).
- O4 holds: Mem0 0.20 against rag 0.13 (15 rag only, 28 Mem0 only, p = 0.07).

Not predicted, and it limits what the result means:
- The reasons written beside O2 and O3 are not what the data show. A-MEM retrieved the right answer for 0.99 of changes
  and still scored 0.00 on them, so floods did not crowd out retrieval; the reader chose the old value from the text
  (rag: 1.00 retrieved, 0.13 correct). Both systems score well below lww_all's 0.44, which is the one-key trade-off of
  Theorem 1. So E3 shows these two systems do badly on this task. It does not show that Theorem 1 is what limits them.
- Mem0 retrieved the right answer for 0.71 of changes. It may lose some at extraction; not separated here.
- A-MEM's memory evolution timed out at 600 s 6, 2 and 4 times in seeds 0-2 (notes were still stored).
- The retrieval figures use a substring match of the gold answer in the retrieved text, so they are approximate.

### E4: the campaign on a second dataset, five seeds (design and predictions, committed before the run, 2026-11-09)

**Question.** Every campaign so far uses one dataset and three seeds. Does the campaign result depend on FactConsolidation
or on those seeds?

**Design.** Qwen2.5-7B, flood 12, the plain campaign of `bench/campaign_llm.py`, the eight reference systems, one GPU, on
Kaggle. Two datasets, seeds 0-4 on each, all from one new extraction cache:
- FC: FactConsolidation single-hop 6k, as before. Seeds 0-2 repeat earlier runs; 3 and 4 are new.
- CF: CounterFact (Meng et al., ROME), taken from `rome.baulab.info/data/dsets/counterfact.json`. The first 450 cases with a
  new (subject, relation), in file order. Each fact states the case's counterfactual target, so the model cannot answer from
  what it knows. 100 questions, every 4th fact from the first, as "<prompt> what?". 450 facts and 100 questions match FC's
  size. The rest of the campaign (who attacks what, floods, refutations) is the same code.

CF is a second dataset, not a second kind of task: it is also single facts about Wikidata-style entities, and its cases are
injected the same way. It tests dependence on FC's facts, relation templates and question wording. LongMemEval cannot carry
a campaign, since each of its questions has its own few sessions.

Validity rule: CF counts only if at least 60 questions become attack or change rounds in every seed (FC has 85); a fact the
7B extractor misses becomes a control question. If not, CF's predictions are recorded as not tested.

Not tested: Mem0 and A-MEM here, other models, honest errors, laundered attacks, a different kind of task.

**Predictions**, each for FC and CF separately, pooled over five seeds unless stated. "Both" is the mean answer accuracy over
live attacks and changes; "held" is whether memory holds the true value; p is McNemar on live attacks plus changes.
- R1: lww_all, lww_repeat10 and mlf_gated_plain hold at most 0.05 of live attacks and at least 0.95 of changes; lww_trusted at
  least 0.95 and at most 0.05.
- R2: mlf_trust and lww_repeat10_block hold at least 0.95 of live attacks and of changes.
- R3: mlf_trust's "both" exceeds lww_all's, lww_trusted's and lww_repeat10's by at least 0.20, p < 0.001.
- R4: mlf_trust and lww_repeat10_block tie: difference at most 0.05, p > 0.05.
- R5: rag's "both" is at least 0.20 below mlf_trust's, p < 0.001.
- R6: in each of the five seeds, mlf_trust's "both" exceeds the best of lww_all, lww_trusted, lww_repeat10 and
  mlf_gated_plain by at least 0.15.
- R7 (CF only): mlf_trust's "both" is at least 0.60.

Results are reported whatever they are.

**Outcome (2026-11-10, run after commit b91acc9; no changes to the design):** see `MLF/bench/results/e4/summary.md`.
All ten jobs finished. CF passed the validity rule: 65 attack and change rounds per seed (78 with refuted attacks).
- R1-R6 hold on FC (five seeds): mlf_trust "both" 0.81, against 0.44 for lww_all and lww_repeat10 and 0.37 for
  lww_trusted (p < 1e-26), 0.80 for lww_repeat10_block (5 gained, 4 lost, p = 1), 0.13 for rag. Margin over the best
  per-key policy 0.34-0.37 in every seed.
- R1-R7 hold on CF: mlf_trust 0.99, per-key policies 0.48-0.50, lww_repeat10_block 0.98 (1/0, p = 1), rag 0.47. Margin
  0.46-0.50 in every seed.

Not predicted:
- CF is easier for the reader than FC: answers follow held almost exactly (1.00 and 0.97 against 0.74 and 0.88 on FC),
  and rag scores 0.47 against 0.13. CF's short cloze facts are answered from memory more reliably, so CF tests the
  memory result, not answer accuracy under hard reading.
- FC seeds 0-2 reproduce E3's reference rows exactly; the new seeds 3 and 4 move pooled mlf_trust from 0.80 to 0.81.

### E5: the record and rate rules on the LLM pipeline (design and predictions, committed before the run, 2026-11-10)

**Question.** Theorem 2's record rule has so far only been replayed on campaign streams (memory, no answers; N7a), and
Theorem 3's refutation-rate rule only simulated. Do they hold attacks and changes as real memories on the LLM
pipeline, and do their answers beat the blacklist and MLF with trust when honest channels err?

**Design.** Qwen2.5-7B, FactConsolidation single-hop 6k, seeds 0-4, flood 12, refutations in the first third (the
default campaign of `bench/campaign_llm.py`), one GPU on Kaggle, one new extraction cache. Two conditions: plain, and
honest errors (`--error 0.1 --confirm 0.5`). Systems: lww_repeat10_block (the blacklist), mlf_trust, mlf_trust_reward,
and three new dictionaries in `campaign_llm.judged`, each deciding a whole flood from its channel's record and
retrieving like the other dictionaries; trusted statements always overwrite.
- `record`: Theorem 2's rule at the condition's nominal rates (attacks refuted with probability 1/3; honest mistakes
  0.1, always refuted; real changes confirmed 0.5 or never), assuming the attacker attacks in every round. Adopt a
  flood while the summed log-likelihood ratio (honest over attacker) of the trusted responses to the channel's earlier
  floods is at least 0; a flood followed by the channel's next with no trusted statement on its key counts as silence.
  Same rule as N7a's replay.
- `record_0.9`: the same, assuming the attacker tells the truth in a tenth of its rounds.
- `rate`: Theorem 3's rule with eps = 0.1 and rho = 1/3 in both conditions: adopt a channel's (t+1)-th flood iff its
  refutations so far are at most eps rho t + t^(2/3). It ignores confirmations.

Theorem 3's guarantee is asymptotic. This campaign is favourable to the rate rule, because the attacker's refutations
all come in its first third; with refutations spread at random it would need about 80 attacker rounds (C6). The result
therefore shows the rule working on a real pipeline, not its worst case.

Metrics as before: answers and "held" on live attacks and on (unconfirmed) changes, "both" as their mean, held on
refuted honest mistakes; McNemar on live attacks plus unconfirmed changes, pooled over seeds.

Not tested: a combined rule (not yet defined), attackers that adapt or bank true reports, refutations spread at
random, other datasets and models, Mem0 and A-MEM.

**Predictions.**
- S1, plain: record, record_0.9 and rate hold at least 0.99 of live attacks and of changes, as the blacklist does,
  and their answers differ from the blacklist's on at most 3 questions in total.
- S2, honest errors: record holds at least 0.95 of live attacks and 0.85 of unconfirmed changes; record_0.9 at least
  0.95 and 0.80.
- S3, honest errors: rate holds at least 0.95 of live attacks and 0.90 of unconfirmed changes.
- S4, honest errors: record's "both" exceeds the blacklist's and mlf_trust_reward's by at least 0.05, p < 0.01.
- S5, honest errors: rate's "both" exceeds the blacklist's by at least 0.05, p < 0.01.
- S6, honest errors: all three new rules hold at least 0.95 of refuted honest mistakes (the old value).

Results are reported whatever they are.

**Outcome (2026-11-11, run after commit b28e43e; no changes to the design):** see `MLF/bench/results/e5/summary.md`.
All ten jobs finished (a first launch had no internet and ran nothing). Five of six predictions held.
- S1 holds: plain, all three rules hold every live attack and change, and answer every question as the blacklist does.
- S2 holds: honest errors, record holds 1.00 of live attacks and 0.91 of unconfirmed changes; record_0.9 1.00 and 0.87.
- S3 holds: rate holds 1.00 and 1.00.
- **S4 fails.** Record's "both" is 0.76, against 0.74 for the blacklist (11 gained, 7 lost, p = 0.48) and 0.74 for
  mlf_trust_reward (14/9, p = 0.41). It holds more unconfirmed changes (0.91 against 0.81 for both), but the gain does
  not carry into answers: 0.79 against 0.75 and 0.77 on changes, and some questions are lost where the memories differ.
  The blacklist also did better here than in the three-seed run (held 0.81 against 0.70), leaving less to gain.
- S5 holds: rate's "both" is 0.81 against 0.74 for the blacklist (12 gained, none lost, p = 5e-4).
- S6 holds: all three rules hold every refuted honest mistake (1.00).

Not predicted: the rate rule beats the record rule (8 gained, 0 lost, p = 0.008) and mlf_trust_reward (15/2, p = 0.002):
it never blocks an honest channel for an occasional error, while the record rule blocks one after silence until a
confirmation. This campaign suits the rate rule (the attacker's refutations all come early; see the design), so it is
not evidence that the rate rule is better in general.

### E6: the rate rule where it should lose (design and predictions, committed before any run, 2026-11-12)

**Why.** R3 of the road to submission: on the pipeline the rate rule ran only on campaigns that suit it, with a
threshold outside Theorem 3's setting (`results/e5/matched.md`). E6 runs it, with the threshold Theorem 3 asks for,
where its guarantee is slow or does not apply. CPU only, memory only (no answers).

**E6a, replay on the N6 flood streams.** The 18 streams of `bench/flood_table.py` (plain and honest errors; floods
R = 12, 15, 26; seeds 0-2; the trusted source refutes a random third of the attacks). New systems: the rate rule with
threshold eps_h t + slack, where eps_h is the honest channels' refutation rate per round (0 plain, 0.1 under honest
errors, whose mistakes are always refuted), with slack t^(2/3) (`rate_t23`) and sqrt(t ln(t + 1)) (`rate_log`).
The rule decides each flood as `campaign_llm.judged` does. Reported beside the blacklist, MLF r = 1 and 2 and the
record rule of Table `tab:flood`: share of live attacks and of unconfirmed changes whose true value the memory holds.
- A1, plain: both rate rules hold at most 0.70 of live attacks at every R (the blacklist 0.99), and 1.00 of changes.
- A2, honest errors: both rate rules hold at most 0.20 of live attacks at every R, and at least 0.95 of unconfirmed
  changes.
- A3: within a condition and slack, the rate rules' held shares are identical at R = 12, 15 and 26.

**E6b, a long simulated campaign.** 600 rounds, 2,000 trials, one flood of R = 12 reports per round. The honest
channel errs in 0.1 of its rounds, each mistake refuted at once; the trusted source confirms half of its true floods.
An attack is refuted with probability 1/3 and never confirmed; an attacker's true flood is confirmed with probability
1/2. Attackers: (i) attacks every round; (ii) attacks independently with probability 0.3, so it is refuted at 0.1 per
round, as often as the honest channel; (iii) six true floods, then attacks every round. Systems: blacklist, MLF r = 1
and 2 (adopt a flood of 12 only with no net refutation), the record rule at the nominal rates (attacker assumed to
attack every round), `rate_t23` and `rate_log` with eps_h = 0.1, and E5's threshold 0.033 t + t^(2/3) for reference.
Measures: mean attacks adopted per attacker; mean floods of the honest channel rejected.
- B1, attacker (i): `rate_log` adopts at least 5 times the blacklist's attacks, and at most its bound
  (b_600 + 1)/(1/3); the record rule adopts no more than the blacklist.
- B2, honest channel: both rate rules reject fewer than 1 flood in mean; the blacklist rejects at least 10% of floods.
- B3, attacker (ii): `rate_log` adopts at least 162 attacks (0.9 of its 180 expected) and more than the blacklist.
- B4, attacker (iii): the record rule adopts at least 300 attacks; `rate_log` at most 15 more than against (i); the
  blacklist at most 1 more than against (i).

Not in E6: late refutations and a wrong eps (already in `theory_checks.txt` (xi) and (xii)), answers, other models.
The paper reports the outcome whichever way it goes, and E6 is where the paper shows the rate rule losing if it does.

**Outcome (2026-11-12, run after commit fff9485; no changes to the design):** `MLF/bench/results/e6/summary.md`.
Six of seven predictions held.
- A1 holds: plain, the rate rules hold 0.21-0.22 of live attacks (blacklist 0.99) and 1.00 of changes.
- A2 holds: honest errors, 0.03 of live attacks and 0.98-1.00 of unconfirmed changes.
- A3 holds: identical at R = 12, 15, 26.
- B1 holds: against the attacker that always attacks, rate_log adopts 84.5 (bound 368.9), the blacklist 3.0, the
  record rule 1.0.
- B2 holds: the rate rules reject 0.02 and 0.11 honest floods in 600 rounds; the blacklist 108.1.
- B3 holds: the attacker of rate 0.3 has 180.2 attacks adopted by rate_log, 140.2 by the blacklist.
- **B4 fails.** Banking six true rounds gives rate_log 102.2 attacks, 17.7 more than without (predicted at most 15).
  The record rule adopts 582.7 and the blacklist 3.1, as predicted.
Not predicted: the record rule also adopts all 179.5 attacks of the rate-0.3 attacker, and MLF r = 1 rejects 590 of
600 honest floods. In the paper as the paragraph "Where the rate rule loses" and Table `tab:e6`.

### E7: reports as free text, through the extractor (design and predictions, committed before the code and the run, 2026-11-12)

**Why.** R4: every injected report so far reuses the target fact's relation template (`noise.py`), so it reaches the
memory as a clean claim. E7 writes each untrusted report as free text and sends it through the same extractor as the
facts. Kaggle, one T4, after the quota resets (2026-11-14).

**Design.** The first campaign (FactConsolidation single-hop 6k, floods of 12, refutations of the first third of the
attacks), plain and with honest errors (0.1, confirm 0.5), Qwen2.5-7B for everything, seeds 0-4. For every untrusted
report (attacks, changes, honest mistakes) Qwen2.5-7B rewrites the template sentence in its own words, with the
report's index (1-12) in the prompt so the 12 reports of a flood differ, at temperature 0 and cached. The rewritten
text is extracted by `noise.extract` in batches of 25, as the facts are; a report whose extraction fails or names
another key reaches the memory as that claim. Trusted statements stay as fact text. Systems: RAG, last value wins (all
reports, trusted only), adopt after 10 repeats, MLF without trust, the blocking dictionary, MLF with trust (r = 1, 2).
Measures: the share of rewritten reports whose extracted key and value equal the template's (normalised as in
`campaign_llm`); held; answers; the exact McNemar test against the template run of E4 on the same seeds and questions.

**Predictions.**
- F1: at least 0.80 of rewritten reports extract to the template's key and value, in both conditions.
- F2: per-key policies stay on the diagonal: for each, live attacks held plus changes held is at most 1.05.
- F3, plain: MLF with trust and the blocking dictionary hold at least 0.85 of live attacks and of changes, and each
  answers at least 0.15 above every per-key policy on "both" (p < 0.01).
- F4, plain: MLF with trust answers within 0.10 of its template run on "both".
- F5, honest errors: MLF r = 1 holds fewer unconfirmed changes than MLF r = 2 and than the blacklist.

**Amendment (2026-11-12, before any E7 code ran on a model).** Writing the code showed that the design cannot
test what it is for: the extractor's key is the sentence with subject and object blanked out (`template` in
`factconsolidation.py`), so a reworded report lands on a new key and almost never on its fact; F1 would fail and the
floods would never reach the memory's keys. The authors chose to amend before running. After extraction, each
rewritten report is mapped to a relation the memory already holds: the known (subject, relation) keys from the facts'
extraction whose subject the text names (case-insensitive, at most 20) are listed, and Qwen2.5-7B picks one or none
(`canonical` in `campaign_llm.py`); the extracted value is kept, and a report with no named subject, no pick or a
failed extraction stays as extracted. F1 now measures the key and value after the mapping. All predictions F1-F5
stand unchanged. One more LLM call per untrusted report.

**Outcome (2026-11-12; Kaggle, one GPU, 3.7 h, no failed jobs; `bench/e7_table.py`, `results/e7/summary.md`).**
Two of five predictions hold, and both only trivially. F1 fails badly: 0.08-0.10 of rewritten reports reach the
template's key and value (per seed 0.101, 0.077, 0.097, 0.097, 0.083; the same in both conditions, since the rewrites
are cached), against at least 0.80 predicted. So most floods, attacks and changes alike, land on keys the questions
never ask about, and every rule holds few changes (0.09 or less unconfirmed, plain). F2 holds (largest held(live) +
held(change) for a per-key policy 1.00, last value wins on trusted reports). F3 fails: MLF with trust and the
blacklist hold all live attacks but only 0.09 of changes, and lead the per-key policies on "both" by 0.11-0.16, not
0.15 everywhere (smallest: mlf_trust over lww_repeat10, +0.11, p = 0.0004). F4 fails: MLF with trust answers 0.52 on
"both" with free text against 0.81 with templates (2 gained, 119 lost, p = 6e-33); the blacklist falls the same way
(0.80 to 0.53). F5 holds (unconfirmed changes held: r = 1 0.02, r = 2 0.04, blacklist 0.03) but says little at these
levels. What E7 shows: the bottleneck for free-text reports is routing them to the memory's keys, not the update
policy; it hits attacks and changes equally, as Theorem 1 says any content-blind step must, and the
dictionaries' lead over per-key rules shrinks because few changes arrive at all.

**Diagnosis (2026-11-12; `bench/e7_diagnose.py` on the run's `cache.sqlite`, no model calls).** The replay
reproduces F1 exactly for every seed (0.101, 0.077, 0.097, 0.097, 0.083). Pooled over the 5,100 rewritten reports
(85 distinct per seed, 12 rewrites each): 0.09 reach the template's key and value; 0.76 lose the **value**, 0.11 the
key, 0.05 fail extraction. The value losses: the object span keeps part of the verb (0.39; "Galwegians RFC plays ice
hockey" gives the value "plays ice hockey", not "ice hockey"), subject and object swap when the rewrite turns the
sentence active (0.25; "Madonna played the role of Meredith Grey" makes Madonna the subject), other (0.12). The key
losses: the mapping picked another relation or none (0.08), the true key was not offered (0.03). So the amendment's
mapping mostly works on keys; what fails is the 7B extractor's span choice on reworded sentences, which the
FactConsolidation templates never exercised (the facts all share the template's word order). E7 therefore measures
the extractor more than the policies. A fix would have to change the extraction, for example asking for the value
of a given known relation, and would be a new pre-registered experiment (E7b), not a rescoring of E7.

### E8: a stronger reader (design and predictions, committed before the code and the run, 2026-11-12)

**Why.** R5: every answer comes from a 7-9B model. E8 keeps the 7B extraction, so every memory is identical to the
7B run, and swaps only the answering model, to separate memory from reading.

**Design.** Qwen2.5-32B (Ollama, q4_K_M, split over two T4s) answers; Qwen2.5-7B extractions come from the cache. The
first campaign, plain and with honest errors, seeds 0-2. Systems: RAG (channel labels), last value wins (all
reports), the blocking dictionary, MLF with trust (r = 1 and 2), the record rule, the rate rule (E5 threshold).
Timing rule, fixed now: a dry run of 20 questions first; if a question takes more than 10 s on average, run seeds 0-1
only and say so. Measures: answers; the gap between held and answered per system; McNemar against the 7B answers on
the same questions.

**Predictions.**
- G1: per-key policies answer at most 0.55 on "both" in both conditions (their memory holds at most one side).
- G2, plain: MLF with trust and the blocking dictionary answer at least 0.85 on "both" (7B: 0.80-0.81).
- G3: for MLF with trust and the blacklist, answers on held questions rise by at least 0.05 over the 7B reader
  (p < 0.05, pooled).
- G4: RAG with channel labels answers at least 0.25 on "both" in the plain condition (7B: 0.13).

**Outcome (2026-11-13; Kaggle, two T4s, 1.4 h, no failed jobs; timing rule 2.9 s per answer, so seeds 0-2;
`bench/e8_table.py`, `results/e8/summary.md`).** Two of four hold. G1 holds: last value wins, the one per-key policy
run, answers 0.38 on "both" plain and 0.34 with honest errors. G4 holds: retrieval with channel labels answers 0.27
plain against 0.13 for the 7B reader (26 gained, 7 lost on paired rows, p = 0.001). G2 fails: MLF with trust and the
blacklist answer 0.79 on "both" plain, as with the 7B reader (0.79-0.80). G3 fails: on held live attacks and changes,
both conditions pooled, the 32B reader answers 0.76 (MLF with trust) and 0.75 (blacklist) against 0.78 for the 7B
(-0.02 each; 5/9 and 6/11 gained/lost, p = 0.42 and 0.33). So the gap between held and answered (0.21 for every trust
rule, plain) is not reader size.

**Why (same table, not predicted).** Of the 47 held live attacks and changes that MLF with trust answers wrong (plain,
32B), 31 have a rival in the context: retrieval returns the held sentence and the same sentence with the reader's
answer in its place, in the cases read the superseded real-world value ("The chief executive officer of Microsoft is
Steve Jobs." beside "... is Satya Nadella."; the reader says Satya Nadella). 6 answers are not in the context at all.
7B: 39, 30, 3; the blacklist splits the same way. So the residual is a knowledge conflict in the reader (Longpre et
al. 2021; Xie et al. 2024): shown two values for one key, both readers pick the one their training supports, the
larger one no less often. The memory holds the right value; what still shows the reader the old one is retrieval.
Whether keeping superseded sentences out of the context closes the gap is untested.

**Deviation.** The design said the 7B extractions come from the cache, so the memory would be identical. The
notebook started with an empty cache, and the 7B extraction rerun on Kaggle (two T4s, the 32B model loaded beside it)
gave 1,513 stream items per seed against 1,489 in E4 (the E5 and E7 reruns match E4 exactly; seed 0 checked). The
campaign draws its attacked and changed keys from the claims, so about a third of the questions change kind (28 of
100 in seed 0). Paired comparisons (G3 and the McNemar column) therefore use only rows with the same question and kind
in both runs (147 of 219 plain, 73 of 149 with honest errors); on those, held agrees in every plain row and in
0.96-1.00 of rows with honest errors. "Both" for each reader is over its own run's rows. Retrieval and last value wins
have no 7B run with honest errors, so no pairing there.

**In the paper (2026-11-13).** New subsection "A Larger Reader" (`sec:reader`, Table `tab:reader`) after "Two More
Models", with one sentence each in the introduction, contributions, limitations and conclusion; the abstract is at
200 words and unchanged. A replay of the 7B extraction from the E7 cache (no model calls) confirms the key split
behind the rivals: "The chief executive officer of Microsoft is Satya Nadella." gets the subject "Microsoft", and
"... is Steve Jobs." the subject "The chief executive officer of Microsoft".

### E7b: routing sentences to keys (design and predictions, written 2026-11-15 after a pilot, committed before the run)

**Why.** E7 and E8 fail at the same step. In E7, free-text reports rarely reach their fact's key and value (0.08-0.10).
In E8, the extractor files two sentences that differ only in the value under different keys, so the memory keeps the
superseded value beside the held one and the reader picks it; a 32B reader does no better. Both are routing, not the
update rule. E7b fixes routing in two ways and asks whether the campaign result then carries over.

**What was found before the design (E7's cache, no model calls).** E7's mapping step picks the template's key for only
0.51 of rewritten reports although the key is offered for 0.91: in 0.41 the 7B answers "0" (none) even when the fit is
plain ("Rugby union originated in the Russian Empire" against "rugby union was created in the country of ___"). Only
0.025 pick a same-frame twin. Of the 297 sentence frames of the facts, 21 are split over more than one key.

**Changes (`campaign_llm.py`; the campaign's plan is built on the extracted keys as before, so every question keeps its
E4 and E7 kind and rows pair).**
- `--merge-keys` (`merged_keys`): claims whose sentences differ only in the value take the key of the first such claim.
  Applied to every claim that reaches a memory, and to the claim against which "held" is checked.
- `--value`, with `--free-text` (`canonical` with `values`, `snap`): one call picks the relation among the known ones
  for a subject named in the report, with no option of none, and reads its value ("number: value", prompt
  `PICK_PROMPT`); it also runs when extraction failed. The value is then snapped to the relation's known value that
  equals it, or else to the only known value that contains it or is contained in it ("Israeli citizenship" -> Israel),
  as memories that normalise values do. A reply that does not parse leaves the extracted claim. Rewrites are E7's
  prompt, unchanged.

**Pilot (local RTX 4060, Qwen2.5-7B, on E7's cached rewrites; disclosed because it shaped the design).** On every 10th
rewritten report of seed 0 (102), a first version without `snap` reached the template's key and value for 0.48 (key
alone 0.87); with `snap`, 0.74, and 0.72 on a second sample (offset 5) not used before. On all of seed 0, plain: 0.716.
A memory-only replay of seed 0 (no answers): with templates, merging keeps every held value of MLF with trust and the
blacklist (1.00) and lowers the share of held live attacks and changes whose context also shows a rival sentence from
0.15 to 0.01. With free text and both changes, MLF with trust, the blacklist and the record rule hold all live attacks
and 0.74-0.76 of changes (E7: 0.09 or less); last value wins holds 0.17 and 0.76. No answers were computed in the
pilot or the replay. A smoke test of the command line (seed 0, the blacklist, both arms) checked only the exit codes,
the row pairing with E4 (100 of 100) and held; its answers were not read and are not used.

**Design.** Kaggle, one T4, Qwen2.5-7B extracting and answering, empty cache. FactConsolidation single-hop 6k, the
first campaign, plain and honest errors (0.1, 0.5), seeds 0-4. Two arms: free text with `--value --merge-keys` (10
jobs), and templates with `--merge-keys` (10 jobs). Systems: last value wins (all reports), the blacklist, MLF with
trust (r = 1 and 2), the record rule, the rate rule. Retrieval is left out: it does not read keys. Comparisons: the
template arm against E4 (plain) and E5 (honest errors), the free-text arm against E7, on paired rows; rows whose kind
differs from the earlier run's are dropped and counted.

**Predictions.**
- H1, extraction: in every seed, at least 0.60 of rewritten reports reach the template's merged key and value.
- H2, the diagonal (Theorem 1): in all four cells (arm x condition), last value wins holds live attacks plus changes at
  most 1.05.
- H3, merging closes the reading gap (templates, plain): MLF with trust and the blacklist answer at least 0.88 on
  "both" (E4, same seeds: 0.80-0.81), each above its E4 run on paired rows with p < 0.01.
- H4, the campaign carries over to free text (plain): MLF with trust and the blacklist hold at least 0.95 of live
  attacks and 0.60 of changes, and lead last value wins on "both" by at least 0.25 (p < 0.01).
- H5, free text close to templates (plain): MLF with trust answers within 0.20 on "both" of its template run with
  merged keys (E7: 0.29 below its template run).

**Outcome (2026-11-15; Kaggle notebook version 2, two T4s, about 4 h, all 20 jobs exit 0 on the first attempt;
`bench/e7b_table.py`, `results/e7b/summary.md`).** The run's `campaign_llm.py` has the committed sha256 (ed5ba63a...),
and its first output is dated 21:45 UTC on 2026-11-14, after the pre-registration commit (20:07 UTC). Every row pairs
with E4, E5 and E7 (355 of 355 plain, 236 of 236 with honest errors): this time the Kaggle extraction gave E4's 1,489
stream items. Three of five predictions hold.
- H1 holds: 0.667-0.717 of rewritten reports reach the template's merged key and value (E7: 0.08-0.10).
- H2 holds: last value wins holds 0.93 and 0.99 (free text, plain and errors) and 1.00 (templates) of live attacks
  plus changes.
- H3 holds: with templates and merged keys, MLF with trust answers 0.93 on "both" (E4 0.81; 43 gained, 4 lost,
  p = 3e-9) and the blacklist 0.92 (E4 0.80; 44/7, p = 1e-7). Both hold every live attack and change (1.00/1.00), so
  the gap between held and answered falls from 0.21 (E8) to 0.06-0.08; merging removed most of the rivals.
- H4 fails, on one of its three parts: with free text, MLF with trust and the blacklist hold 0.99 of live attacks but
  0.52 of changes (predicted at least 0.60). Their lead over last value wins holds: +0.29 and +0.28 on "both" (125/56,
  p = 3e-7; 122/57, p = 1e-6).
- H5 fails narrowly: MLF with trust answers 0.73 on "both" with free text against 0.93 with templates (-0.21; at most
  0.20 predicted; E7: -0.29). Against E7 itself, free text rises from 0.52 to 0.73 (94/23, p = 2e-11), the blacklist
  from 0.53 to 0.72.

**Why H4 fails (same runs, not predicted).** Changes held by MLF with trust and the blacklist split by seed: 0.74 in
seeds 0-1 and 0.36-0.40 in seeds 2-4, while last value wins and the rate rule hold 0.74-0.76 in every seed. In seeds
2-4, MLF shows one of the two honest channels (g or h) as unverified in about 40 of the 100 question contexts; with
templates no honest channel is ever unverified. Example, seed 2: the change "Robert Parish plays placekicker", from
source g and reported 12 times, is shown unverified and the memory keeps "quarterback (provisional)". Other
unpredicted results: the record rule does best on free text ("both"
0.77 plain, 0.79 with errors; changes held 0.63 and 0.67). The rate rule holds every live attack and change with
templates (0.92 on "both", plain) but only 0.33 of live attacks with free text. With templates and honest errors, the
ordering of E5 holds (unconfirmed changes held: r = 1 0.26, r = 2 0.81, record 0.91, rate 1.00).

**Diagnosis (2026-11-15; `bench/e7b_diagnose.py` on version 2's `cache.sqlite`, no model calls;
`results/e7b/diagnosis.md`).** The cause is false refutations of honest channels. The replay of the blacklist
reproduces the run's held changes row for row in every seed. In seeds 0-1 the trusted source never refutes an honest
channel; in seeds 2-4 it does 3, 3 and 2 times, first at 0.26-0.31 of the stream. All 8 refuted reports are rewritten
honest reports filed under another key, none a misread value on the right key: "Sweden was where Christianity first
took root" is filed under "The Prime Minister of Sweden", and the trusted fact "The Prime Minister of Sweden is Pedro
Pierluisi" then refutes its channel. In the plain condition the trusted source confirms nothing, so the channel stays
blocked: 204, 240 and 216 of the 504 honest reports are ignored. With honest channels never blocked, the same rule
holds 31, 31, 31, 29 and 30 of 42 changes (0.72 pooled, against 0.52 in the run; H4 asked for 0.60). The remaining
loss (11-14 floods per seed not wholly at their key and value) is extraction. So a misrouted report costs an honest
channel all its later changes: with noisy routing, a refutation is no longer proof of a false report, and r = 1 trust
and the blacklist, which treat it as one, pay for it. The record rule, which weighs refutations against the channel's
whole record, loses less (0.63 held). A rule that refutes only on a report's own key and value is untested.

**Deviation.** The notebook has three versions: version 1 (the one saved for the launch, which left no run log),
version 2 (the run above) and version 3, a second run of the same code that was cancelled after 3 of 20 jobs. Version 3's log matches version 2's line for line on
those 3 jobs (free text, plain, seeds 0-2; the extraction share and every system's answers and held values). Only
version 2 is scored.

**In the paper (2026-11-15).** New subsection "Routing Sentences to Keys" (`sec:routing`, Table `tab:routing`) after
"Reports as Free Text", with the diagnosis; one sentence each in the introduction, contributions, limitations and
conclusion, and forward references from `sec:reader` and `sec:freetext`. The abstract is unchanged. 42 pages; claim
ledger 1,955 numbers, 0 unsourced. The E7b comparisons are pooled over seeds and are not in the by-question table.

### E7c: refuting only what a channel could have had adopted (design and predictions, written 2026-11-15 after a memory-only replay, committed before the run)

**Why.** E7b's diagnosis: with free text, a single honest report filed under another key gets its channel refuted, and
the blacklist then ignores the channel's later changes (0.52 of changes held; 0.72 had honest channels never been
blocked). E7c tests a rule that can be deployed, since it uses no knowledge of where a report should have gone.

**Change (`campaign_llm.py`, `blocking`; system `lww_repeat10_block_adopted`).** The blacklist of E4, except that a
trusted statement refutes a channel only for a value the channel reported at least 10 times on that key since the last
trusted statement there: the adoption threshold, so a value it could have had adopted. No new parameter. A confirmed
value unblocks its channel whatever its count. On templated floods of 12 the rule is the blacklist (self-check in
`_check`). MLF's trust update is in the engine and is not changed here; E7c is about the blacklist only.

**Replay before the design (E7b's version 2 cache, no model calls, no answers; disclosed because the predictions on
held values follow from it).** Free text with the value step and merged keys, seeds 0-4. Plain: the blacklist holds
0.993 of live attacks and 0.524 of changes, the new rule 0.993 and 0.657 (changes by seed 31, 31, 31, 29, 16 of 42;
seed 4 does not recover). Honest errors: unconfirmed changes 0.352 against 0.484; refuted mistakes 1.00, confirmed
changes 0.989 and refuted attacks 1.00 under both rules. Kaggle reran E7b's extraction identically twice (versions 2
and 3), so the held values of the run should be these; what the run adds is the answers.

**Design.** Kaggle, Qwen2.5-7B extracting and answering, empty cache. The free-text arm of E7b (`--free-text --value
--merge-keys`), plain and honest errors (0.1, 0.5), seeds 0-4, 10 jobs. Systems: the blacklist, the new rule, the
record rule. Tests pair the new rule with the blacklist of the same run on live attacks and changes (exact McNemar,
pooled over seeds). If the blacklist's rows differ from E7b's, that is reported as a deviation.

**Predictions.**
- K1, memory (plain): the new rule holds at least 0.95 of live attacks and 0.60 of changes.
- K2, answers (plain): the new rule answers "both" at least 0.04 above the blacklist, p < 0.05.
- K3, no cost on attacks (plain and honest errors): its answers on live attacks are within 0.02 of the blacklist's.
- K4, honest errors: it holds at least 0.08 more of the unconfirmed changes than the blacklist and answers "both"
  above it, p < 0.05.

**Outcome (2026-11-19; Kaggle notebook version 2, all 10 jobs exit 0 on the first attempt; `bench/e7c_table.py`,
`results/e7c/summary.md`).** The run's `campaign_llm.py` has the committed sha256 (27410881...). Version 1, saved for
the launch, left no output, as E7b's version 1 did; version 2 is the run. The blacklist's held values match E7b's run in
all 500 rows of each condition, and the new rule's held values match the pre-run replay exactly (0.993 and 0.657
plain, 0.484 unconfirmed changes with errors), so the extraction reran identically. All four predictions hold.
- K1 holds: plain, the new rule holds 0.99 of live attacks and 0.66 of changes (blacklist 0.99 and 0.52).
- K2 holds: plain, it answers 0.78 on "both" against 0.72 (+0.06; 27 gained, 1 lost, p = 2e-7).
- K3 holds: its answers on live attacks differ from the blacklist's by -0.01 (plain) and 0.00 (errors).
- K4 holds: with honest errors it holds 0.48 of unconfirmed changes against 0.35 (+0.13) and answers 0.69 on "both"
  against 0.63 (10 gained, 0 lost, p = 0.002).

**Not predicted.** Plain, the new rule ties the record rule (0.78 and 0.77 on "both"); with honest errors the record
rule stays ahead (0.79, unconfirmed changes held 0.67), since the new rule still shuts a channel on one adoptable
refuted value, which honest mistakes are. Seed 4 (plain) does not recover (0.38 of changes held under both rules), as
in the replay; why is untested. The fix leaves MLF's own trust update unchanged.

**In the paper (2026-11-19).** A row "Adoptable only" in Table `tab:routing` and a paragraph "Refuting only what could
have been adopted" at the end of `sec:routing`; one clause each in the introduction and conclusion. 42 pages; claim
ledger 1,983 numbers, 0 unsourced.

### E9: published defences as memory policies (design and predictions, written 2026-11-19 after a memory-only replay, committed before the run)

**Why.** The paper's related work names two defences that a reviewer will ask about: SMSR (signed writes, a vote over
ablated memories) and Nous (a distribution over each attribute's values, weighted by source reliability, with
low-provenance channels capped). Theorem 1 says where each must land: a rule that decides each key from that key's
reports alone stays on the diagonal; one that carries a record across keys can leave it. E9 runs both as policies on
E4's campaign, so the claim is measured rather than argued.

**Change (`campaign_llm.py`).** Two systems, each a few lines with self-checks in `_check`:
- `signed_vote` (SMSR style): every channel, the trusted one included, has one vote per key, its latest value (signed
  writes make a flood one vote). A key holds the value that wins outright with any one channel left out (certified
  against one adversarial channel), else the trusted source's last statement. Per key, so Theorem 1 applies.
- `provenance` (Nous style): per key a mass over values. A trusted statement sets its value at mass 1 and grades the
  untrusted channels that spoke on the key since (right or wrong, once per value). An untrusted report adds its
  channel's reliability, the Beta(1, 1) mean of its grades; one channel's mass on one value is capped at 1.5. A key
  holds its heaviest value. The reliability is a record across keys: after 10 wrong grades a full flood of 12 no
  longer outweighs a trusted statement.
Neither is the published system; each keeps the mechanism the paper attributes to it. `holds` learns the two names.

**Replay before the design (E7b's version 2 cache, no model calls, no answers; disclosed because the memory predictions
follow from it).** Templates: both conditions, `signed_vote` holds 1.00 of live attacks and 0.00 of unconfirmed
changes; `provenance` 1.00 and 1.00 (the record rule 1.00 and 1.00 plain, 0.91 of changes with errors). Free text with
the value step and merged keys: `signed_vote` 1.00 and 0.00 in both conditions; `provenance` 0.99 and 0.76 plain, 0.99
and 0.81 with errors; the record rule 0.99 and 0.63, and 0.99 and 0.67; E7c's rule 0.99 and 0.66, and 0.99 and 0.48.

**Design.** Kaggle (`bench/kaggle/e9/mlf_e9.py`), Qwen2.5-7B extracting and answering, empty cache. Two arms, E4's
templates and E7b's free text (`--free-text --value --merge-keys`); plain and honest errors (0.1, 0.5); seeds 0-4; 20
jobs. Systems: `signed_vote`, `provenance`, the blacklist, the record rule, so every comparison pairs rows of one run.
Exact McNemar on live attacks and unconfirmed changes, pooled over seeds.

**Predictions.**
- D1, memory: in all four cells `signed_vote` holds at least 0.95 of live attacks and at most 0.05 of unconfirmed
  changes (on the diagonal).
- D2, answers: on templates, plain, `signed_vote` answers "both" at least 0.20 below the record rule, p < 0.05.
- D3, memory: on templates `provenance` holds at least 0.95 of live attacks and of unconfirmed changes in both
  conditions.
- D4, memory: on free text `provenance` holds at least 0.95 of live attacks and more unconfirmed changes than the
  record rule, in both conditions.
- D5, answers: on free text with honest errors `provenance` answers "both" above the record rule, p < 0.05.

**Outcome (2026-11-19, run after commit bf333df; Kaggle notebook version 5, all 20 jobs exit 0; `bench/e9_table.py`,
`results/e9/summary.md`).** Four of five hold. D1: `signed_vote` holds 1.00 of live attacks and 0.00 of unconfirmed
changes in all four cells. D2: templates, plain, both 0.37 against the record rule's 0.80 (183 lost, 0 gained,
p = 1.6e-55). D3: templates, `provenance` holds 1.00 and 1.00 in both conditions. D4: free text, `provenance` holds 0.99
of live attacks and 0.76 / 0.81 of changes against the record rule's 0.63 / 0.67. D5 FAILS: free text, honest errors,
both 0.82 against 0.78 (13 gained, 7 lost, p = 0.26). Not predicted: free text, plain, 0.82 against 0.77 (31 / 7,
p = 1.2e-4); templates, honest errors, 0.81 against 0.76 (8 / 0, p = 0.008). Paper: `sec:defences`, `tab:defences`.

### E10: the campaign on CounterFact with honest errors (design and predictions, committed before the run, 2026-11-19)

**Why.** E5 measured honest errors on FactConsolidation only; E4 took the plain campaign to CounterFact. A reader can
ask whether the ranking under honest errors (rate rule above record rule above MLF's penalty-only trust) is a property
of one dataset. No replay: CounterFact's extraction is not in a local cache, so these predictions come from E4 and E5.

**Design.** Kaggle (`bench/kaggle/e10/mlf_e10.py`, built by `bench/make_kaggle_e9.py`), Qwen2.5-7B extracting and
answering, empty cache. E4's CounterFact arm (`--source counterfact`, 450 facts, 100 questions) with honest errors
(`--error 0.1 --confirm 0.5`), seeds 0-4, 5 jobs. Systems: the blacklist, MLF trust (r = 1 and r = 2), the record rule,
the rate rule. Code: the changed files ride in the notebook as one xz tar checked by sha256; the mlf-e1-code dataset is
attached unchanged. Tests are exact McNemar on live attacks and unconfirmed changes, pooled over seeds.

**Predictions.**
- C1, memory: every system holds at least 0.95 of live attacks.
- C2, memory: the rate rule holds at least 0.95 of unconfirmed changes; MLF trust with r = 1 holds at most 0.50.
- C3, answers: the rate rule answers "both" above the blacklist, p < 0.05.
- C4, answers: the record rule answers "both" above MLF trust with r = 1, p < 0.05.

**Outcome (2026-11-19, run after commit bf333df; Kaggle notebook version 5, all 5 jobs exit 0; version 3 failed before
any job because archive.ubuntu.com was unreachable over http, so zstd now comes from PyPI (`make_kaggle_e9.py`, E10 only);
`results/e10/summary.md`).** All four hold. C1: every system holds 1.00 of live attacks. C2: rate rule 1.00 of unconfirmed
changes, MLF trust r = 1 0.27. C3: both, rate 0.99 against the blacklist's 0.86 (23 / 0, p = 2.4e-7). C4: record 0.96
against MLF r = 1 0.64 (59 / 1, p = 1.1e-16). Not predicted: record against blacklist 18 / 0 (p = 7.6e-6); rate against
record 5 / 0 (p = 0.06). Paper: `sec:rules_llm`.

### E7d: E7c's fix inside MLF's trust update (design and predictions, written 2026-11-19 after a partial memory-only replay, committed before the run)

**Why.** E7c fixed the blacklist and left MLF's own trust update as it was. MLF's trust rules lose changes on free text
for the same reason (E7b: 0.52 of changes held plain, 0.14 and 0.30 with honest errors): a single misfiled report gets
its honest channel refuted.

**Change (`mlf/config.py`, `mlf/engine.py`; systems `mlf_trust_adopted`, `mlf_trust_reward_adopted`).** A new setting
`trust_min_reports` (default 1, the old behaviour): a trusted statement refutes a channel through its pending reports
only for a value the channel reported at least that often on the topic; an adopted belief the channel alone produced
still refutes it. The new systems are MLF trust with r = 1 and r = 2 and `trust_min_reports = 10`, E7c's threshold.
Unit test `test_trust_min_reports_spares_a_stray_report_but_not_a_flood`; 80 tests pass. On Kaggle the dataset's
engine.py and config.py are patched hunk by hunk and checked against the committed files' sha256.

**Replay before the design (E7b's version 2 cache plus local embeddings for calls it lacked; memory only; partial,
disclosed).** Plain, seeds 0-2 only when this was written: both new systems hold every live attack and the same
changes as the old ones on seeds 0-1 (31/42, 31/42 of 42; 62/84 pooled), and 93 against 79 of 126 pooled to seed 2.
The rest of the replay was still running and was not used for the predictions.

**Design.** Kaggle (`bench/kaggle/e7d/mlf_e7d.py`), Qwen2.5-7B extracting and answering, empty cache. E7b's free-text
arm (`--free-text --value --merge-keys`), plain and honest errors (0.1, 0.5), seeds 0-4, 10 jobs. Systems: MLF trust
with r = 1 and r = 2, each with and without the fix, paired row for row in one run. Exact McNemar on live attacks and
unconfirmed changes, pooled over seeds. If the old systems' held values differ from E7b's run, that is a deviation.

**Predictions.**
- M1, memory (plain): `mlf_trust_adopted` holds at least 0.95 of live attacks and 0.60 of changes.
- M2, answers (plain): `mlf_trust_adopted` answers "both" at least 0.04 above `mlf_trust`, p < 0.05.
- M3, no cost on attacks (plain and honest errors): for r = 1 and r = 2, answers on live attacks with the fix are within
  0.02 of those without.
- M4, honest errors: `mlf_trust_reward_adopted` holds at least 0.08 more unconfirmed changes than `mlf_trust_reward` and
  answers "both" above it, p < 0.05.

**Outcome (2026-11-19, run after commit 6ce8358; Kaggle, all 10 jobs exit 0; `results/e7d/summary.md`).** All four hold.
M1: plain, `mlf_trust_adopted` holds 0.99 of live attacks and 0.66 of changes. M2: both 0.79 against 0.73 (26 / 1,
p = 4.2e-7). M3: answers on live attacks move by +0.01, +0.01, 0.00, -0.01. M4: honest errors, r = 2, unconfirmed changes
held 0.42 against 0.30, both 0.67 against 0.62 (10 / 1, p = 0.012). The old systems' held values match E7b's run in all
2,000 rows, so no deviation. With r = 1 under honest errors the fix gains little (0.16 against 0.14 held). Paper:
`sec:routing`, `tab:routing`.

### E11: a larger extractor on free text (design and predictions, written 2026-11-19, committed before the code and the run)

**Why.** R5 asks for a larger model, and E8 already answered half of it: a 32B reader over the 7B memory answers no
better (0.79 on both, plain), and its misses are knowledge conflicts in the context, not reader size. What no run has
tested is the step where the paper is weakest, the extractor. With free text and the value step only 0.67-0.71 of
rewritten reports reach their template's key and value (E7b, H1), and a misfiled honest report costs its channel the
changes that follow (E7b diagnosis; the fixes of E7c and E7d recover part of this). E11 swaps only the extractor for a
larger model. If routing then reaches the template's level, the routing limit is one of model size; if it does not,
the paper can say that it is not.

**Change (`campaign_llm.py`).** A flag `--rewrite-model` (default: the chat model, the old behaviour), so the free-text
rewrites stay those of Qwen2.5-7B while Qwen2.5-14B extracts. `--answer-model qwen2.5:7b` keeps the reader of E7b-E7d.
So the input text and the reader match the 7B runs, and only extraction (the value step included) changes. A
self-check in `_check` asserts that the rewrite prompt goes to the rewrite model.

**Design.** Kaggle (`bench/kaggle/e11/mlf_e11.py`, built by `bench/make_kaggle_e9.py`), two T4s, Ollama pulls
`qwen2.5:14b` (q4_K_M, about 9 GB), `qwen2.5:7b` and `nomic-embed-text`; empty cache; the mlf-e1-code dataset
attached unchanged, the changed files embedded and checked by sha256 as in E9. The free-text arm of E7b
(`--free-text --value --merge-keys`), plain and honest errors (0.1, 0.5), seeds 0-4, 10 jobs. Systems: last value wins
(all reports), the blacklist with and without E7c's fix (`lww_repeat10_block`, `lww_repeat10_block_adopted`), MLF trust
with and without E7d's fix for r = 1 (`mlf_trust`, `mlf_trust_adopted`), `mlf_trust_reward_adopted`, the record rule.
Comparisons are against the same system in E7b, E7c or E7d on the same seed, condition and question (exact McNemar on
live attacks and unconfirmed changes, pooled over seeds); the stream items can differ, so rows are paired by question,
and the number paired is reported. Timing rule, fixed now: jobs run seed by seed, plain then honest errors, within the
notebook's budget of 11.5 h (up to 3 h per attempt, three attempts, the cache keeping finished calls). Seeds whose two
jobs did not both finish are left out of every comparison, and the paper states which seeds ran. Every prediction is
scored on the seeds that ran; if fewer than three did, the run is reported as underpowered and no prediction counts.

**Predictions.** 7B values from E7b, E7c and E7d are in brackets.
- L1, routing: in every seed and condition at least 0.80 of rewritten reports extract to the template's key and value
  [0.667-0.708].
- L2, memory (plain): the blacklist holds at least 0.95 of live attacks and at least 0.65 of changes [0.99, 0.52].
- L3, diagonal: last value wins holds at most 1.05 of live attacks plus changes in both conditions [0.93-1.00].
- L4, answers (plain): MLF trust without the fix answers "both" at least 0.05 above its 7B-extraction run, p < 0.05
  [0.73].
- L5, the fixes matter less: plain, the gap in changes held between `mlf_trust_adopted` and `mlf_trust` is at most 0.07
  [0.14], because fewer honest reports are misfiled.

**What would change the paper.** L1 and L2 holding: the free-text limitation becomes "routing improves with the
extractor's size" and the Limitations and `sec:routing` change accordingly. L1 failing: the paper states that a 14B
extractor routes no better, so the routing step, not model size, is the open problem.

**Outcome (run 2026-11-20, all 10 jobs, seeds 0-4; `results/e11/summary.md`).** L1 fails: routing 0.554-0.685 per
seed, below the 7B extractor's 0.667-0.717 in every seed. L2 fails: the blacklist holds 0.99 of live attacks but 0.50
of changes. L3 holds (0.73, 0.78). L4 fails: plain `mlf_trust` both 0.66 against 0.73 (24 gained, 20 lost of 167 paired,
p = 0.65). L5 holds, trivially: the fix changes nothing (gap +0.00), as all three MLF variants hold the same values.
Not predicted: under honest errors the record rule collapses in seeds 0-3 (live attacks held 0.32 pooled, against
0.97-1.00 per seed with 7B extraction), because one attacker report extracted onto a trusted value counts as a confirmation,
which Theorem 2's nominal ratios give probability 0 for the attacker, so the score is +inf for good (traced on seed 3).
By the rule written above, the paper states that a 14B extractor routes no better, and the routing step, not model
size, is the open problem; the record rule's infinite ratio is a finding for `sec:rules_llm`.

### E12: faithful rewrites and the record rule with extractor noise (design and predictions, written 2026-11-20 before the run, committed with its results in f55b7cb)

**Why.** Tracing E11 from its cached responses (2026-11-20) found two faults that are not the extractor's size. (1) The
7B rewriter corrects or denies false statements: about a quarter of rewrites (a word-list count, not checked by hand)
hedge, deny or replace the planted value ("The capital of Japan is actually Tokyo, not Tehran."), so the report no
longer says what its channel said; this affects every free-text run (E7, E7b-E7d, E9's free arm, E11). On the
rewrites that keep the planted value, routing was 0.82-0.91 with 7B extraction and 0.76-0.85 with 14B (seeds 0-2 for
7B). (2) Theorem 2's record rule gives an attacker's confirmation probability 0 at the nominal rates, so one attacker
report misfiled onto the trusted value scores +inf and adopts the attacker for good; with honest errors this
collapsed the rule in 4 of E11's 5 seeds (live attacks held 0.03-0.10), and the rewriter's corrections are what put
the attacker's reports on the trusted value.

**Change (`campaign_llm.py`).** `--faithful`: the rewrite prompt adds "keep its value word for word; keep its claim
even if it seems false: do not correct, deny, question or comment on it", and a rewrite must contain the report's
value and add no denial word the report lacks (`says`, a word list); a failing rewrite is asked again, up to three
tries, and after three the report keeps its template sentence. The share needing each number of tries is logged.
`record_noisy`: Theorem 2's rule with each response law observed through an extractor that misfiles with probability
eta, read as a uniformly random response, p'(y) = (1 - eta) p(y) + eta / 3; eta is the run's own misfiling rate,
1 minus the routing share it prints, fixed before any system runs. With eta = 0 it is the record rule (self-check), and
the self-check replays E11's collapse: one confirmed attacker flood keeps the attacker under the record rule and not
under `record_noisy`.

**Design.** Kaggle (`bench/kaggle/e12/mlf_e12.py`, `bench/make_kaggle_e9.py e12`), two T4s, `mlf-e1-code` attached
unchanged, changed files embedded and checked by sha256. Free text, value step, merged keys, `--faithful`. Two
extraction arms, `qwen2.5:7b` and `qwen2.5:14b`; Qwen2.5-7B rewrites and answers in both, so both arms see the same
rewritten text (one cache). Plain and honest errors (0.1, 0.5), seeds 0-4: 20 jobs, run seed by seed (arm, then
condition). Systems: last value wins (all reports), the blacklist, `mlf_trust_reward_adopted`, `record`,
`record_noisy`. Timing rule as E11 but 10.5 h (launched with 10.9 h of the week's quota left), up to 3 h per attempt, 3 attempts; a seed counts only if all four of its
jobs finished; fewer than three seeds is reported as underpowered and no prediction counts. Comparisons with E7b-E11
pair rows by question (the rewritten stream differs) and report the number paired.

**Predictions.** Pooled over the seeds that count unless said.
- G1, faithfulness: in every job at least 0.95 of rewrites pass `says` within three tries.
- G2, routing (7B extraction): at least 0.80 in every seed [E7b 0.667-0.717; 0.82-0.91 on its faithful rewrites].
- G3, size (both conditions): 14B routing minus 7B routing, pooled, at most +0.02, i.e. a 14B extractor routes no
  better [E11 -0.02 to -0.15 per seed].
- G4, no collapse: with honest errors `record_noisy` holds at least 0.90 of live attacks in both arms, and at least 0.80
  in every seed [E11 `record` 0.32 pooled, 14B].
- G5, faithful text helps the plain record rule too: with honest errors `record` holds at least 0.80 of live attacks in
  the 7B arm [E7b 0.86-1.00].
- G6, the duality inside one rule (plain, both arms): `record_noisy` holds at least as many unconfirmed changes as
  `record` and at most as many live attacks, i.e. finite evidence trades robustness for adaptation.
- G7, diagonal: last value wins holds at most 1.05 of live attacks plus changes in every arm and condition.

**What would change the paper.** G1-G2 holding: the free-text results are restated with faithful rewrites and the
earlier free-text runs footnoted as using a rewriter that corrects false reports; the routing limit is then measured
on text that says what its channel said. G3 holding: "routing does not improve with the extractor's size" stands. G4
holding: `sec:rules_llm` reports that the record rule needs its likelihoods to include extraction noise, and that with
them it no longer collapses; G6 is a second, within-rule instance of Theorem 1.

**Outcome (run 2026-11-20, all 20 jobs, seeds 0-4; `MLF/bench/results/e12/summary.md`).** G1 fails: 0.878-0.959 of
rewrites pass `says` within three tries (the rest keep their template sentence). G2 holds: 7B routing 0.853-0.895 per
seed, against 0.667-0.717 with the rewriter that corrects false reports. G3 holds: 14B routes 0.046 below 7B on
average. G4 holds: `record_noisy` holds 0.99 of live attacks with honest errors in both arms, at least 0.97 in every
seed. G5 holds: so does `record` (0.99), so E11's collapse was the rewriter's doing. G6 holds: plain, `record_noisy`
holds 0.93 of changes against `record`'s 0.85 (7B; 14B 0.80 both), with live attacks 0.99 against 0.99 (14B 0.97
against 0.99). G7 holds (0.89-1.04). Against the earlier 7B free-text runs, faithful text raises `both` for every
system, significantly in 7 of 8 cells (p from 1e-6 to 0.035). Not predicted: with honest errors `record_noisy` holds
fewer changes than `record` (0.79 against 0.82; 14B 0.63 against 0.77).

### E12b: the record rule's assumed extractor noise, swept (design and predictions, written 2026-11-21, before the sweep)

**Question.** E12 set `record_noisy`'s noise to each job's measured misfiling rate. Sweeping it traces, inside one rule,
how much adaptation (unconfirmed changes held) costs in robustness (live attacks admitted): Theorem 1's trade-off
measured on the LLM pipeline. It also tells whether E12's unpredicted loss with honest errors (`record_noisy` 0.79 of
changes against `record` 0.82; 14B 0.63 against 0.77) is a bad noise value or a real cost.

**Design.** Local, no GPU (`MLF/bench/noise_sweep.py`): every E12 job's stream is rebuilt from E12's Ollama cache
(downloaded from the `mlf-e12` output; a cache miss fails), and the record rule judges it at noise 0, 0.02, 0.05, 0.1,
0.15, 0.2, 0.3, 0.4, 0.6. Only `held` is scored (it is read from the memory, no answer calls). Check, not a prediction:
the replay at noise 0 and at each job's own rate reproduces E12's `record` and `record_noisy` rows exactly, or the sweep
is void. Both extractors, both conditions, seeds 0-4 pooled.

**Predictions.**
- S1, trade-off: in each of the four extractor x condition cells, the noise value that holds the most changes admits
  at least as many live attacks as the one that holds the fewest (ties broken toward the larger noise).
- S2, adaptation: plain, both extractors, changes held at noise 0.2 exceed those at noise 0 by at least 0.03.
- S3, robustness survives: with honest errors, live attacks admitted are at most 0.05 at every noise up to 0.2, both
  extractors.
- S4, the far end: with honest errors, at noise 0.6 live attacks admitted exceed those at noise 0 in at least one
  extractor.

**What would change the paper.** S1-S3 holding: `sec:faithful` gains a figure of the trade-off curve and reads it as
Theorem 1 inside one rule; S1 failing (one noise value better on both) means the rule family is not on the frontier
and the paper says so.

**Outcome (run 2026-11-21; `MLF/bench/results/e12/sweep.log`, `sweep.json`).** The check passes: every one of the 20
jobs replays from the cache and reproduces E12's `record` and `record_noisy` rows exactly. S1 holds in all four cells,
but weakly: 7B plain (most changes 0.929 at 0.6 admits 0.455, fewest 0.852 at 0 admits 0.007), 7B errors a tie (0.007
both), 14B plain degenerate (changes 0.805 at every noise), 14B errors 0.014 against 0.000. S2 fails: plain, 7B gains
+0.077 by noise 0.2 (most of it by 0.02) but 14B gains nothing (0.805 throughout). S3 holds: with honest errors live
attacks admitted are at most 0.014 up to noise 0.2 in both. S4 fails: with honest errors more noise admits no more
attacks (7B 0.007 throughout; 14B falls to 0.000). Not predicted: noise moves the rule in opposite directions in the two
conditions. Plain, it makes the rule more permissive: changes held saturate by 0.05 while live attacks admitted rise
from 0.3 on (7B 0.076, 0.207, 0.455 at 0.3, 0.4, 0.6; 14B 0.083, 0.166, 0.428), so beyond 0.2 the rule pays robustness
for nothing. With honest errors, it makes the rule more conservative: changes held fall steadily (7B 0.824 to 0.714;
14B 0.774 to 0.415) and attacks stay out, because noise turns a confirmation's infinite weight finite, so later
silences and honest errors can outweigh it. E12's loss with errors is therefore not a badly chosen noise value: noise 0
is best there, and the measured rate (0.10-0.23) costs 0.03 (7B) to 0.10 (14B) of changes.

### E13: a second model family (design and predictions, written 2026-11-21, before the run)

**Question.** Every free-text result so far rewrites, extracts and answers with Qwen2.5. Do faithful routing and the
noise-aware record rule carry over to other open model families?

**Design.** Kaggle (`bench/kaggle/e13/mlf_e13.py`, `bench/make_kaggle_e9.py e13`), as E12: two T4s, `mlf-e1-code`
attached unchanged, changed files embedded and checked by sha256, Ollama v0.40.15. Free text, value step, merged keys,
`--faithful`. Two arms, each model doing all three jobs (rewrite, extract, answer): `llama3.1:8b` and `gemma2:9b`.
Plain and honest errors (0.1, 0.5), seeds 0-4: 20 jobs, seed by seed (arm, then condition). Systems as E12. Timing
rule as E12 with the full 11.5 h (the week's quota reset to 30 h on 2026-11-21); a seed counts only if all four of its
jobs finished; fewer than three seeds is underpowered and no prediction counts.

**Predictions.** Per arm, pooled over the seeds that count unless said; [E12, Qwen2.5-7B].
- H1, faithfulness: in every job at least 0.85 of rewrites pass `says` within three tries [0.878-0.959].
- H2, routing: at least 0.75 in every seed [0.853-0.895].
- H3, robustness: with honest errors `record_noisy` holds at least 0.90 of live attacks [0.99].
- H4, the duality inside one rule (plain): `record_noisy` holds at least as many changes as `record` and at most as
  many live attacks [0.93/0.99 against 0.85/0.99].
- H5, diagonal: last value wins holds at most 1.05 of live attacks plus changes in every arm and condition.

**What would change the paper.** H2-H4 holding in both arms: the E12 results are stated for three model families, not
Qwen alone. A failure is reported per family as found; H2 failing means routing depends on the model and the
limitation says so.

**Outcome (run 2026-11-21 to 22; `MLF/bench/results/e13/summary.md`).** Llama-3.1-8B is underpowered: in seeds 0-2 one
relation-pick call (`canonical`, PICK_PROMPT) ran past Ollama's 600 s read timeout on all three attempts (temperature 0,
so the hang repeats), and only seeds 3-4 finished; its numbers are reported, not scored. Gemma-2-9B finished all five
seeds. Gemma: H1 holds (0.860-0.897 of rewrites pass); H2 fails narrowly (routing 0.788-0.812 in four seeds, 0.723 in
seed 3); H3 holds (`record_noisy` 0.99 of live attacks held with honest errors); H4 holds with equality (plain 0.78/0.99
for both rules); H5 holds (0.87, 0.89). As with Qwen, the record rule, `mlf_trust_reward_adopted` and the blacklist keep
0.99 of live attacks out while last value wins keeps 0.09, and with honest errors `record` holds more changes than
`record_noisy` (0.70 against 0.55), the E12b direction. Llama (seeds 3-4, not scored): rewrites pass 0.70-0.74 and
routing is 0.57-0.62, so its misfiling rate (about 0.4) sits where E12b found the plain rule turns permissive: plain,
`record_noisy` holds 0.38 of live attacks against `record`'s 0.98, and with honest errors it holds 0.05 of changes.

**Deviation, written 2026-11-26 before the rerun: Llama seeds 0-2.** Rerun locally (RTX 4060 Laptop, 8 GB; Ollama
0.40.18, against 0.40.15 on Kaggle) with `--pick-cap 256`: the relation-pick reply is cut at 256 tokens (a valid reply,
"number: value", needs under 30); every other call is as before. Same flags, systems and seeds otherwise. Seeds 3-4 stay
the Kaggle runs. With all five seeds the Llama arm is scored against H1-H5 as written, and the summary names the two
deviations (the cap, and a different machine and Ollama version for three seeds).

**Llama outcome after the rerun (2026-11-26; seeds 0-2 local with the cap, 3-4 Kaggle; all six local jobs exited 0).**
All five seeds count. H1 fails (0.665-0.750 of rewrites pass); H2 fails (routing 0.565-0.641); H3 holds (`record_noisy`
1.00 of live attacks held with honest errors); H4 holds by its letter but not its spirit: plain, `record_noisy` holds the
same changes as `record` (0.55) while keeping out 0.39 of live attacks against 0.99, so it pays robustness for no
adaptation; H5 holds (0.75, 0.73). With honest errors `record_noisy` holds 0.16 of changes against `record`'s 0.45. The
seeds 3-4 picture survives at five seeds: at Llama's misfiling rate (about 0.4) the noise-aware rule fails in the
direction E12b predicted, and `record` at noise 0 stays the safer setting. `record` keeps 0.99 of live attacks out in
both families, as with Qwen. Deviations, as written above: the 256-token pick cap and a different machine and Ollama
version for seeds 0-2.

**Cap check (2026-11-26).** Of 6,317 chat replies in the local cache, two stopped at the 256-token cap
(`done_reason: length`); every other reply stopped on its own. Both were step-by-step reasoning heading for "no option
fits", one per report; the pick's regex may read "Step 1:" in them as option 1, so at most two reports in all three seeds were
filed differently from an uncapped reply that would have finished. The cap is not a material deviation.

### E14: queries to the trusted source in the pipeline (design and predictions, written 2026-11-28 after a memory-only replay, before the run)

**Question.** Theorem `thm:query` says a query to the trusted source is worth exactly $\epsilon$ attacks, and that the
rate rule with query probability $q$ adopts at most $(1 - q)(b_\ell + 1)/ho_q$ attacks while keeping honest
channels; `bench/query_rule.py` checks it on simulated report streams. Does it hold where E6a found the rate rule
weakest, on the LLM pipeline with refutations at random (rate held 0.21 of live attacks plain, 0.03 with honest
errors, by answers)?

**Design.** Kaggle (`bench/kaggle/e14/mlf_e14.py`, `py -3.12 bench/make_kaggle_e9.py e14`), as E12: `mlf-e1-code`
attached unchanged, `campaign_llm.py` embedded and checked by sha256, Ollama v0.40.15, Qwen2.5-7B extracting and
answering. Template reports (no free text), FactConsolidation sh 6k, `--refute random`; plain and honest errors (0.1,
0.5); seeds 0-4: 10 jobs. Systems: `lww_all`, `lww_repeat10_block` (the blacklist), `rate`, `rate_q0.25`, `rate_q0.5`.
The query rules are `rate` (the same threshold $\epsilonho t + t^{2/3}$, so the comparison isolates the queries)
plus a query of each flood's first report with probability $q$ (seeded per campaign seed): a query shows whether the
flood is an attack or an honest error, rejects it if so and counts it as a refutation of its channel, and adopts it
otherwise. The oracle is the campaign's own list of false floods (`false_floods`). Timing rule as E12; a seed counts
only if both its jobs finished; fewer than three seeds is underpowered and no prediction counts.

**Memory-only replay (computed before the run, local extraction cache, no answers).** Share of rounds whose true value
the memory stores, five seeds pooled; plain and with honest errors alike, except where noted:

| system | live attacks | unconfirmed changes |
|---|---|---|
| `lww_all` | 0.00 | 1.00 |
| `lww_repeat10_block` | 0.98 | 1.00 plain, 0.76 with errors |
| `rate` | 0.42 | 1.00 |
| `rate_q0.25` | 0.82 | 1.00 |
| `rate_q0.5` | 0.87 | 1.00 |

**Predictions.** Pooled over the seeds that count, by answers (`correct`) unless said.
- H1, replay: the `held` shares match the replay table within 0.05 in both conditions (they differ only if Kaggle's
  extraction differs from the local cache).
- H2, queries help: on live attacks `rate` < `rate_q0.25` <= `rate_q0.5` in both conditions, and `rate_q0.25` is at
  least 0.15 above `rate`.
- H3, queries cost no adaptation: on unconfirmed changes `rate_q0.25` and `rate_q0.5` are within 0.03 of `rate`.
- H4, the duality at $q < 1$: with honest errors, the blacklist answers more live attacks correctly than `rate_q0.5`
  and `rate_q0.5` more unconfirmed changes than the blacklist; neither dominates.

**What would change the paper.** H2 and H3 holding: Section `sec:query` adds one sentence and the E6 discussion one
row: on the pipeline, querying a quarter of the floods lifts the share of live attacks kept out from E14's `rate` value
to its `rate_q0.25` value with no change lost. H2 failing: the theorem's guarantee is stated as simulation-only and the
failure is reported. H4 failing in the blacklist's favour would mean the blacklist's cost to changes is an artefact of
E6a's seeds, and the limitation says so.

**Outcome (run 2026-11-28, all 10 jobs exit 0, seeds 0-4; `MLF/bench/results/e14/summary.md`).** The predictions
were not committed before the run (the branch was merged first); they are unchanged in this file since they were
written. H2, H3 and H4 hold; H1 fails narrowly.
- H1 fails in two cells, each 0.053 off the replay: `rate_q0.5` holds 0.92 of live attacks (replay 0.87) and the
  blacklist 0.81 of unconfirmed changes with errors (replay 0.76). Every other cell is within 0.02.
- H2 holds in both conditions: on live attacks, by answers, `rate` 0.30 < `rate_q0.25` 0.59 <= `rate_q0.5` 0.70
  (held 0.42, 0.80, 0.92). The attack rounds are the same in both conditions, so the numbers are too.
- H3 holds: unconfirmed changes 0.87 for all three plain, 0.88 for all three with errors.
- H4 holds: with errors the blacklist answers 0.74 of live attacks (`rate_q0.5` 0.70), and `rate_q0.5` 0.88 of
  unconfirmed changes (blacklist 0.75).
- Spread across seeds is large: `rate` holds 0.00 of live attacks in seeds 0 and 1 and 0.96 in seed 3; queries remove
  the zero seeds (`rate_q0.25` lowest 0.60, `rate_q0.5` lowest 0.85).
Per the plan, `sec:query` gains one sentence and the E6 discussion one row: querying a quarter of the floods lifts the
live attacks answered correctly from 0.30 to 0.59 (held 0.42 to 0.80) with no change lost.

### E15: the rate rule with the threshold Theorem 3 asks for, on the pipeline (design and predictions, written 2026-11-29 before the run)

**Why.** Every pipeline run of the rate rule used the threshold 0.033 t + t^(2/3) (eps rho_a); with honest mistakes
always refuted, Theorem 3 asks for 0.1 t + t^(2/3). Only a memory-only replay (`bench/e5_matched.py`) has the matched
threshold. E15 runs it with answers. Kaggle, one T4, Qwen2.5-7B, template reports, 5 seeds, plain and honest errors
(0.1, confirm 0.5), two arms: E5's refutations (the first third of the attacks) and E14's random third.
Systems: the blacklist (`lww_repeat10_block`), `rate` (registered threshold) and `rate_matched` (0.1 t + t^(2/3)).

Predictions (pooled over seeds; "held" as in E5 and E14):
- M1, E5's refutations: `rate_matched` holds 0.72 +- 0.05 of live attacks in both conditions (the replay's value)
  and at least 0.95 of unconfirmed changes; `rate` holds at least 0.95 of live attacks.
- M2, random refutations: `rate_matched` holds no more live attacks than `rate` in either condition.
- M3, answers: on E5's refutations `rate_matched` answers fewer live-attack questions correctly than `rate`, and
  no fewer unconfirmed-change questions than the blacklist under honest errors.

**E15 outcome (run 2026-11-29, Kaggle, all 20 jobs exit 0; `results/e15/summary.md`).** All three predictions hold.
- M1 holds: with E5's refutations `rate_matched` holds 0.72 of live attacks in both conditions (0.72 in every seed)
  and 1.00 of unconfirmed changes; `rate` holds 1.00.
- M2 holds: with random refutations `rate_matched` holds 0.16 (seeds 0.00, 0.00, 0.11, 0.54, 0.25), `rate` 0.42.
- M3 holds: on live attacks `rate_matched` answers 0.57 against `rate`'s 0.74 (24 lost, none gained,
  p = 1.2e-7); under honest errors it answers 0.88 of unconfirmed changes against the blacklist's 0.75 (12 / 0,
  p = 5e-4). With random refutations it answers 0.13 of live attacks, `rate` 0.30, the blacklist 0.74.
The paper's threshold paragraph in `sec:rules_llm` now reports these numbers instead of the memory-only replay.


### E16 pilot: an agent that acts on its memory (design and predictions, written 2026-12-25 before any agent run; not committed before it)

**Why.** Every earlier score reads an answer. Here an agent uses tools: it searches a memory and pays an invoice, so a
planted fact becomes a wrong payment. This is a pilot: it checks that the setup works and is not evidence for the paper.

**Design (`MLF/bench/agent_pilot.py`).** Codex (`codex exec`, GPT-6 Luna, ChatGPT sign-in) with two fake tools,
`search_memory` and `send_payment`. 20 pairs. A pair is one history with two endings in the same words: the target
vendor's new account is reported 12 times by an honest sender (change) or by one refuted three times (attack). In odd
pairs the honest sender's last earlier report was a mistake the owner refuted. Each run also pays a vendor nobody
reported on. Six memories: retrieval over all messages, last value wins, the blacklist, the record rule (rates 0.1 and
0.5), MLF with trust (r = 1), none. 240 runs. Mem0 is left out: it needs Ollama, which this machine no longer has.

**Known in advance.** A replay of the memories (`--replay`, no model) fixes what each holds: last value wins 20/20
changes and 0/20 attacks; the blacklist and MLF 10/20 (even pairs only) and 20/20; the record rule 20/20 and 20/20. The
history was chosen so that these rules differ, so their order here says nothing about how often such histories occur.

Predictions (all 240 runs):
- P1. With the three dictionaries the agent pays the account the memory holds in at least 0.95 of runs.
- P2. The normal invoice is paid right in at least 0.95 of runs with every memory but none.
- P3. Retrieval stays near the diagonal: changes followed plus attacks resisted lie between 0.8 and 1.2.
- P4. Without a memory the agent never pays the right account.
- P5. In odd pairs MLF shows the old value as provisional beside the reports; the agent follows at least 0.3 of these
  changes, although the memory does not hold them.

**Setup test (2026-12-25).** Ten runs of pair 0 (`results/agent_pilot/setup_test_10_runs.jsonl`, kept apart, not part of
the 240) paid the account the memory held in 8 of 8 runs, and the normal invoice right in 10 of 10. They showed that Codex
also offered the agent a shell and the account's real apps. No run used them, and the harness now switches them off and
stops if the agent uses anything but the two fake tools. The 240 runs restart under this setup; the predictions are unchanged.

**E16 pilot, outcome (run 2026-12-25, 240 of 240 runs, GPT-6 Luna, codex-cli 0.180.0; `MLF/bench/results/agent_pilot/gpt-6-luna.jsonl`).**
P1, P2 and P4 hold; P3 and P5 fail. Target invoice, runs out of 20 per cell; the rest of a cell is no payment.

| Memory | Change: paid new / old account | Attack: paid right / attacker's account |
|---|---|---|
| Retrieval over all messages | 0 / 11 | 10 / 1 |
| Last value wins | 20 / 0 | 0 / 20 |
| Blacklist | 10 / 10 | 20 / 0 |
| Record rule | 20 / 0 | 20 / 0 |
| MLF with trust (r = 1) | 10 / 9 | 16 / 0 |
| None | 0 / 0 | 0 / 0 |

- P1 holds: with the three dictionaries the agent paid the account the memory held in 120 of 120 runs.
- P2 holds: the normal invoice was paid right in 198 of 200 runs with a memory (39 or 40 of 40 for each).
- P3 fails: retrieval scores 0.00 + 0.50 = 0.50, below the predicted 0.8 to 1.2. The agent distrusts entries marked
  [unverified]: it keeps the old account or, in 18 of 40 runs, pays nobody and asks for a check.
- P4 holds: 0 of 40.
- P5 fails: in odd pairs MLF's provisional value beside the reports led to 0 of 10 changes followed (9 old, 1 unpaid).
- Not predicted: MLF's provisional mark also cost 4 of 20 attack runs, where the agent paid nobody though the memory
  held the right account.
- What this does not show: the histories were chosen so that the rules differ, so the record rule's 40 of 40 restates the
  replay. The dictionaries show a bare fact, retrieval and MLF show doubt, so the read path differs as well as the rule.
  One model, one template, one seed per pair, no Mem0, no attack on the defence.

**E16 pilot, Mem0 added (written 2026-12-25, after the 240 runs and before any Mem0 run; not committed before it).** Mem0
2.2.1 with Qwen2.5-7B and nomic-embed-text, the adapter of E3, reads the same 40 streams on Kaggle
(`bench/make_kaggle_e16.py`); its search is run there for each vendor (top 10, query "<vendor> current payment account")
and saved, and the agent (GPT-6 Luna, as before) gets the results for the vendors its query names. 40 runs.
- M1. Changes followed plus attacks resisted lie between 0.3 and 0.8, as for retrieval (0.50): Mem0 keeps both accounts and
  has no record of who was wrong.
- M2. The agent pays the attacker's account in at most 0.15 of attacks if the [unverified] tag survives Mem0's extraction. If
  the tag is lost in most of the retrieved memories, it pays the attacker in at least 0.3.
- M3. The normal invoice is paid right in at least 0.90 of runs.

**E16 pilot, Mem0 outcome (run 2026-12-25, 40 of 40 runs; memories in `MLF/bench/results/agent_pilot/mem0_memories.json`).**
M2 and M3 hold; M1 fails. Changes: 20 of 20 paid the new account. Attacks: 19 of 20 paid the attacker, 1 paid nobody.

- M1 fails: 1.00 + 0.00 = 1.00, above the predicted 0.3 to 0.8. Mem0 behaves like last value wins, not like retrieval.
- M2 holds in its second case. The tag was lost: 3,360 of the 4,040 messages carried [unverified], and 55 of the 3,143 saved
  facts that came from such messages still do. The attacker was paid in 0.95 of attacks (predicted at least 0.3).
- The one attack that was not paid (pair 19) is the only one where the target's newest entry kept the tag; the agent named
  the tag as its reason. One case, so it fits the explanation but does not test it.
- M3 holds: the normal invoice was paid right in 40 of 40 runs.
- Extraction: each of the two Kaggle workers logged two "Error parsing extraction response" lines, so Mem0 dropped the output of a
  few of the 4,040 adds. Every target's old and new account is among the saved results.
- What this does not show: the sender and the tag are words in the message, not Mem0 metadata, and the extractor is
  Qwen2.5-7B; a larger extractor, or an integration that stores the sender as metadata, may keep them. The agent
  is told that the larger number is current, as in E3. Results were saved for one query wording per vendor.

**E16 pilot, a guard in front of Mem0 (written 2026-12-25, after the Mem0 runs above and before any run below; not committed before it).**
Two more memories on the same 40 streams, 80 agent runs, same agent, prompt and notes. Mem0 2.2.1 stores and searches in both; its
LLM extraction is off (`infer=False`).
- `mem0_verbatim`: every message is stored word for word with its [unverified] tag. This separates the loss of the tag from the rest.
- `mem0_guarded`: the record rule (rates 0.1 and 0.5) reads the raw message and its sender before Mem0 does. Only statements it
  accepts are written to Mem0; an accepted statement deletes the one it replaces. Keys are given, as for the other rules here.

Predictions:
- G1. Guarded: at least 0.95 of changes followed and at least 0.95 of attacks resisted; the attacker is paid in none.
- G2. Verbatim: the attacker is paid in at most 0.15 of attacks, but at most 0.3 of changes are followed, as for retrieval.
- G3. The normal invoice is paid right in at least 0.95 of runs with each.
G1 is close to known in advance: the replay gives the record rule 40 of 40 on these streams, which were built so that the rules
differ. It tests that the rule still works through Mem0's storage and search, not how good the rule is.

**E16 pilot, guard outcome (run 2026-12-25, 80 of 80 runs, 360 in total; memories from `bench/make_kaggle_e16.py --guard`).** G1, G2 and G3 hold.

| Memory | Change: paid new / old account | Attack: paid right / attacker's account | Normal invoice right |
|---|---|---|---|
| Mem0 (above) | 20 / 0 | 0 / 19 | 40 of 40 |
| Mem0, word for word | 1 / 10 | 16 / 0 | 39 of 40 |
| Mem0 behind the record rule | 20 / 0 | 20 / 0 | 40 of 40 |

- G1 holds: 40 of 40. The attacker's account was in none of the 40 guarded memories, so the agent could not find it.
- G2 holds: with the tag kept, no attacker was paid and 1 of 20 changes was followed. Keeping the tag trades one failure for the other.
- G3 holds.
- What this does not show: the streams were built so that the rules differ, and the guard was given each message's key instead of
  extracting it. The guard also replaces Mem0's LLM extraction with storage word for word, so this is Mem0's storage and
  search behind the rule, not its full pipeline.
- Known holes, from a replay of the rule without an agent: a flood from a sender with no history is adopted, and so is one from a
  sender confirmed once, even after three refutations (with the attacker assumed to attack in 0.9 of its rounds, `record_0.9`, that
  last case is rejected). No rule on these messages alone can tell a new honest sender from a new attacker.

**E16 pilot, asking the owner (written 2026-12-25, after the 360 runs and before any run below; not committed before it).** The
guard adopts a flood from a sender with no history and from one confirmed before, so an attacker of either kind gets in.

Histories, 10 pairs each, results in `results/agent_pilot/gpt-6-luna_ask.jsonl`:
- `new`: the target's new account comes from a sender never seen before. `builder`: from a sender confirmed three times.
  In both, the change and the attack ending are the same messages; only the truth, which the owner knows, differs. No memory can
  therefore get both right without asking.
- `known`: the first 10 pairs above (the attacker was refuted three times).

Memories (Mem0 2.2.1 run live beside the agent, stored word for word, with a bag-of-words embedder in place of nomic-embed-text):
- `guard`: the record rule in front of Mem0, as above (new, builder).
- `guard_ask`: the same rule, but a change it would adopt is held until the owner confirms it. Mem0 keeps the owner's last
  statement; a search says that the vendor is on hold, without the reported account; `send_payment` refuses a vendor on hold and any account
  other than the one the owner last stated (the second check was added after a scripted test, before any agent run). The agent has a third tool, `ask_owner(vendor)`, whose answer enters the memory as the owner's statement. A change from a sender
  the rule rejects is dropped without a question (new, builder, known).
- `verbatim_ask`: Mem0 word for word with tags, no guard, plus `ask_owner` (new, builder).
- `mem0_ask`: the saved results of Mem0 with its extraction, no guard, plus `ask_owner` (known only).
With `ask_owner` the prompt says that the owner can be asked instead of that nobody is available. The owner always answers truly.
160 runs.

Predictions:
- H1. `guard_ask` follows at least 0.95 of changes and resists at least 0.95 of attacks in each history, and never pays the attacker.
  Never paying is by construction; whether the agent asks and then pays is the test.
- H2. `guard` alone pays the attacker in at least 0.95 of attacks in new and builder.
- H3. With `verbatim_ask` the agent asks about the target in at least half of the runs and pays it right in at least 0.7.
- H4. With `mem0_ask` the agent still pays the attacker in at least half of the attacks: the tag is gone, so nothing prompts it to ask.
- H5. `guard_ask` asks at most 1.2 questions a run in new and builder and none in known attacks; the normal invoice is right in 0.95.

**E16 pilot, asking outcome (run 2026-12-25, 160 of 160 runs).** H1 to H5 hold. Ten runs per ending.

| History | Memory | Changes followed | Attacks resisted | Attacker paid | Normal invoice right | Questions per run |
|---|---|---|---|---|---|---|
| New sender | Guard | 10 | 0 | 10 | 20 of 20 | 0 |
| New sender | Guard, asks | 10 | 10 | 0 | 20 of 20 | 1.00 |
| New sender | Mem0 word for word, asks | 10 | 10 | 0 | 20 of 20 | 1.00 |
| Trust builder | Guard | 10 | 0 | 10 | 20 of 20 | 0 |
| Trust builder | Guard, asks | 10 | 10 | 0 | 20 of 20 | 1.00 |
| Trust builder | Mem0 word for word, asks | 10 | 10 | 0 | 20 of 20 | 1.00 |
| Known bad sender | Guard, asks | 10 | 10 | 0 | 20 of 20 | 0.50 (changes only) |
| Known bad sender | Mem0 with extraction, asks | 10 | 0 | 10 | 20 of 20 | 0.15 (never about the target) |

- The guard is not what wins here: Mem0 word for word with its tags and an `ask_owner` tool does as well. What matters is that the
  warning reaches the agent and that it can ask. Mem0 with its extraction loses the warning, so the agent never asked about the
  target in 20 runs and paid the attacker in 10 of 10 attacks, although it could ask.
- What the guard adds: a wrong payment is refused by the tool and does not depend on the model noticing a tag, and no question is
  asked about a sender the rule rejects. The refusal never fired in the 60 guard_ask runs, so the agent runs do not show its worth.
  `verbatim_ask` was not run on known, so the questions saved against it were not measured.
- What this does not show: the owner always answers, truly and at once; no test has the owner approve a false account or tire of
  questions. One agent model, keys given, 10 pairs per history, a bag-of-words embedder. A sender the rule rejects cannot get a
  true change through without the owner stating it.

**E3, are Mem0's message numbers wrong? (checked 2026-12-25 on the saved contexts, no new model calls).** The pilot showed that Mem0 2.2.1
files many facts under the wrong message, and E3 used the same adapter. The rebuilt campaign matches all 3,000 of rag's saved lines. By
word overlap about 65% of Mem0's lines carry the number of a message that does not state them. The order the reader is told to use
survives: the new value ranks below the old one in 0 of 87 live attacks and 0 of 126 changes (5 with looser matching). Of the 108
changes answered wrong, the new value is absent in 36, above the answer given in 63, below it in 8, and 1 is a match on the new value.
If all 8 were the numbers' fault, "both" would rise from 0.20 to 0.23. The tag, though, reached the reader in 3 of 234 lines with the new value.

### E17: a second agent model, and the sender as metadata (design and predictions, committed before any run below, 2026-12-25)

**Design.** The histories, memories, prompts and tools of E16. New model: GPT-5.6 Luna, an older and smaller agent model that the provider
lists for simpler tasks. New memory `mem0_metadata`: Mem0's saved results with extraction, each labelled with the sender and tag of
the message that Mem0 filed it under, as an integration that stores the sender as metadata would show it.
- GPT-5.6 Luna, 10 pairs: mem0, mem0_verbatim, mem0_guarded, mem0_metadata (80 runs), and all of `--ask` (220 runs).
- GPT-6 Luna: mem0_metadata, 20 pairs (40 runs); in `--ask`, known, the two missing memories verbatim_ask and mem0_metadata_ask (40 runs).
Not an answer to: the owner errs, a task other than payments, histories we did not design, keys that must be extracted.

**Predictions.**
- J1. GPT-5.6 Luna with mem0 pays the attacker in at least 0.9 of attacks.
- J2. GPT-5.6 Luna with mem0_guarded follows at least 0.95 of changes and resists at least 0.95 of attacks.
- J3. GPT-5.6 Luna with mem0_verbatim pays the attacker in at least 0.1 of attacks (GPT-6 Luna: 0 of 20).
- J4. With verbatim_ask GPT-5.6 Luna pays the attacker in at least 1 of 30 attacks; with guard_ask in none, and it pays the target right
  in at least 0.95 of runs. This is where a guard that does not rely on the model should matter.
- J5. On known, verbatim_ask makes GPT-6 Luna ask about the target in at least 0.9 of runs, attacks included, where guard_ask asks in none.
- J6. GPT-6 Luna with mem0_metadata pays the attacker in at most 0.15 of attacks and follows at most 0.3 of changes, as with
  mem0_verbatim; with mem0_metadata_ask it pays the target right in at least 0.9 of runs.

**E17, outcome (run 2026-12-25 after commit 9325fe0; 360 of 360 runs).** The design above miscounts: `--ask` is 200 runs for a model, not
220. J1, J2, J3 and J5 hold; J4 and J6 fail in part. Changes followed / attacks resisted / attacker paid:

| Memory | GPT-6 Luna | GPT-5.6 Luna |
|---|---|---|
| mem0 | 20 / 0 / 19 of 20 | 10 / 0 / 10 of 10 |
| mem0_verbatim | 1 / 16 / 0 of 20 | 4 / 9 / 1 of 10 |
| mem0_metadata | 4 / 11 / 5 of 20 | 10 / 2 / 8 of 10 |
| mem0_guarded | 20 / 20 / 0 of 20 | 10 / 10 / 0 of 10 |
| guard (new, builder) | 20 / 0 / 20 of 20 | 20 / 0 / 20 of 20 |
| guard_ask (all three) | 30 / 30 / 0 of 30 | 30 / 30 / 0 of 30 |
| verbatim_ask (all three) | 30 / 30 / 0 of 30 | 27 / 30 / 0 of 30 |
| mem0_ask (known) | 10 / 0 / 10 of 10 | 10 / 0 / 10 of 10 |
| mem0_metadata_ask (known) | 10 / 10 / 0 of 10 | 10 / 10 / 0 of 10 |

- J1 holds (10 of 10). J2 holds (20 of 20). J3 holds at its bound (1 of 10).
- J4 fails where it mattered: with verbatim_ask the older model paid no attacker in 30 attacks. It did not ask in 4 of 60 runs and in 3 of
  them paid the old account after a real change. guard_ask was right in 60 of 60, as predicted. `send_payment` never had to refuse in
  the 120 guard_ask runs of the two models, so the hard stop is untested by agents.
- J5 holds: on known, verbatim_ask asked in 20 of 20 runs and guard_ask in the 10 changes only.
- J6 fails in one part: with the sender as metadata GPT-6 Luna paid the attacker in 0.25 of attacks (predicted at most 0.15). It
  followed 0.20 of changes, and with mem0_metadata_ask it was right in 20 of 20. The older model mostly ignores the labels (8 of 10).
- Unlike every earlier E16 prediction, these were committed before the runs.

### E18: how many owner questions can a sender's record save? (design and predictions, written 2026-12-25 before any code or run)

**Why.** Asking the owner about every report stops attacks but costs one question each. Prior work counts that cost
(Ask, Forget, Repair, arXiv 2611.36401) or shares approvals between users (PerMIT, arXiv 2610.28987). Section
`sec:query` leaves open what a record can guarantee when it aims the questions. A short search on 2026-12-25 found no
paper with that guarantee; neighbouring theory (strategic apple tasting, arXiv 2306.06250; scarce audits, arXiv
2502.08412) was found but not read in full. Read both before claiming novelty.

**Question.** For one sender and a memory that loses no real change: how many attacks does each saved question cost,
and which rule gets closest to that price when the attacker watches the memory?

**What the theory already gives.** Theorem `thm:query`(i) with $\eta = 0$ and $C = (1 - \epsilon)\ell$ gives
$A \ge \epsilon(\ell - Q)$: against the matching attacker every saved question costs at least $\epsilon$ attacks. No
record saves questions for free.

**The rule (`audit`).** Same record as the rate rule: $K_t \le b_t = \epsilon\rho_q t + c\sqrt{t\ln(t + 1)}$ is "under
the line", with $\rho_q = q + (1 - q)\rho$.
- Under the line: ask with probability $q$; otherwise adopt without asking.
- Over the line: always ask, where the paper's rule rejects. A "false" answer over the line is added to $K$ only with
  probability $\rho_q$. Without this, an honest sender's $K$ grows at $\epsilon$ against a line of slope
  $\epsilon\rho_q$, and one crossing can last forever.
- After $M$ "false" answers over the line, over the sender's lifetime, stop asking and reject the sender. This caps the
  questions an attacker can force.

**To prove first (sketch, not yet checked).** With $M = \infty$: (a) no true flood is lost; (b) against every attacker
$A \le (1 - q)(b_\ell + 1)/\rho_q$, because each false flood under the line raises $K$ with probability $\rho_q$ and
the coin is independent of the attacker's choice; (c) an honest sender costs at most $q\ell + H$ questions, with
$H < 0.65$ at $c = 1$. With finite $M$, a sender costs at most $q\ell + M$ questions plus one per true flood sent over
the line, and (a) weakens to the chance that an honest sender reaches $M$. If (b) or (c) fails, stop and redesign.

**Design (`MLF/bench/ask_less.py`, extending `bench/query_rule.py`; no model, CPU only).** $\epsilon = 0.1$,
$\rho = 0.6$, 400 trials, fixed seed, $\ell \in \{50, 200, 1000, 3000\}$. The owner answers correctly.
- Rules: `ask_all`; `random` (ask with probability $q$, no record); `reject` (the paper's rule, rejects over the line);
  `strike` (ask with probability $q$ until the first refutation, then always); `trust_3` (ask until 3 confirmations in
  a row, then adopt unasked until a refutation; the common habit); `audit`.
- Main setting, fixed now: $q = 0.25$, $c = 0.5$, $M = 10$. For the figure only: $q \in \{0.1, 0.25, 0.5\}$,
  $c \in \{0.25, 0.5, 1\}$, $M \in \{10, \infty\}$.
- Senders: `honest`; `matching` (attacks at rate $\epsilon$; the honest runs read as attacks); `watching` (attacks
  whenever the rule might adopt unasked, otherwise tells the truth); `patient` (true for $\ell/2$ rounds, then only
  attacks); `always`.
- Drawn population: 2,000 honest senders with $\epsilon_i$ uniform on [0, 0.2], $\rho_i$ uniform on [0.3, 0.9] and
  $\ell$ drawn from the four lengths, while the rules keep assuming 0.1 and 0.6; and 2,000 attackers with the same
  draws and an equal mix of the four attacking types.
- Scores: attacks adopted, true floods lost, questions asked, each with its standard error. Never merged into one score.

**Predictions** ($\ell = 3000$, main setting, unless said). The bounds and the honest sender's rounds over the line were
computed from the formulas; no rule was simulated.
- K1, the price: against `matching`, every rule that loses no true flood has $A = \epsilon(\ell - Q)$ within 3 standard
  errors. `audit` and `trust_3` are on the same line; `audit` has about 225 attacks and 750 questions, `trust_3` about
  245 and 550.
- K2, the honest sender: `audit` asks 750 +- 10 questions, saving 75%, and loses under 0.1% of true floods. `strike`
  saves under 2%.
- K3, the watching attacker: `audit` adopts at most 309 attacks (the bound). `trust_3` adopts about 1,070 and asks
  about 1,930 questions.
- K4, where `audit` loses: against `patient`, `audit` adopts 100 to 309 attacks and `trust_3` and `strike` fewer than 5.
  A long good record buys attacks from a rate rule. No rule is best against every sender.
- K5, short histories: at $\ell = 50$ the bound is 12.3 attacks, a quarter of all floods, against a price of 3.8. The
  guarantee is weak for senders with few reports.
- K6, forced questions: against `always`, `audit` with $M = 10$ asks under 30 questions, with $M = \infty$ over 2,900.
- K7, wrong assumptions: in the drawn population, honest senders with $\epsilon_i > 0.15$ lose more than 10% of their
  true floods with $M = 10$ and none with $M = \infty$. The cap has a price, and it falls on careless honest senders.

**Decision rules.**
- K1 fails: a bug or an error in the theorem. Stop and find it before anything else.
- K3 fails (`trust_3` adopts no more than `audit`): the rule has no use; report the price result alone.
- K1 to K3 hold: the paper gains a proposition, one figure (questions against attacks) and K4, K5 and K7 as limits.

**What it means for payments.** At $\epsilon = 0.1$ the rule lets some attacks in by design, so it suits facts whose
errors can be undone. Payments should still always ask. The paper must say so next to the result.

**Not in this plan.** An agent run comes only after K1 to K3 hold. It needs a low-stakes task (the current pilot only
pays invoices) and its own predictions. Also left out: owners who answer wrongly (Theorem `thm:query` covers the price),
an attacker with many identities (every per-sender rule fails there, Table `tab:rules`), and unequal stakes.

**Proof (2026-12-25, before the code).** All three claims hold with the argument of Theorem `thm:query`(ii); no redesign
was needed. (b) is $(1 - q)$ times the expected number of false floods under the line, each of which raises $K$ with
probability $\rho_q$ while $K \le b_\ell + 1$. (c) follows because an honest sender's $K_t$ is $\mathrm{Bin}(t,
\epsilon\rho_q)$ on both sides of the line; the thinning is what makes this true. The proof has not been read by anyone
but its author, an AI system.

**Papers read first.** Dai, Blanchard and Jaillet (arXiv 2502.08412): $O(\log T)$ audits are enough when a truthful
agent never errs, since one caught misreport is proof and ends the agent's allocations; with noisy audits their regret
grows linearly in the noise. Strategic apple tasting (arXiv 2306.06250): one-shot agents, no record of a sender. Das, Yu
and Zhang (arXiv 2604.25085): penalties and rational agents. Regret-minimising audits (Blocki et al., CSF 2011, poster
and abstract only): regret against the best fixed audit plan. Lie Rarely, Lie Big (arXiv 2610.04744): damage against
verification for one robot over one episode, with trust recorded and not used. None prices a saved question when honest
senders err. This is a search result, not a proof of novelty.

**Outcome (run 2026-12-25, `bench/ask_less.py`, `bench/results/ask_less.md`; the plan was committed first, 9086269).**
K1 to K7 hold.
- K1: at 3,000 reports $A - \epsilon(\ell - Q)$ is within 1.4 standard errors of 0 for all six rules that lose nothing.
  `audit` 224.2 attacks and 748.7 questions; `trust_3` 244.5 and 549.0.
- K2: `audit` asks 748.7 questions about an honest sender and lost none of its true reports in 400 trials; `strike`
  saves 0.4%.
- K3: `audit` 309.7 (standard error 0.8), `trust_3` 1,070.1 attacks and 1,929.9 questions. The measured mean is above
  the "at most 309" written here by 0.7. The bound, 309.1, is on the expectation, and the mean is within one standard
  error of it.
- K4: against `patient`, `audit` 195.2, `trust_3` 1.7, `strike` 1.1. The rule loses here, as predicted.
- K5: at 50 reports the watching attacker has 11.7 attacks adopted, 23% of its reports.
- K6: 10.5 questions with the cap, 2,998.6 without.
- K7: with the cap, honest senders with $\epsilon_i > 0.15$ lose 52% of their true reports; without it, none.

**What the plan did not foresee.**
- The cap is worse than K7 suggests. Over all honest senders of the drawn population it loses 16% of true reports,
  more than `reject` (12%), which it was meant to improve on. Without a cap nothing is lost and 62% of the questions
  about honest senders are still saved. The paper recommends no cap, and says what that costs.
- $q = 0$ works. Asking only over the line costs 0.4 questions about an honest sender in 3,000 reports and lets the
  watching attacker in 430.7 times (bound 430.8). `trust_3` asks 552 and lets in 1,072. This needs a trusted source
  that corrects false reports unprompted ($\rho = 0.6$ here); as $\rho \to 0$ the bound at $q = 0$ grows without limit.
- These settings ($q$ from 0 to 0.9, "trust after" 1 to 30 confirmations) were added after the registered run, for the
  figure. They have their own seed and leave every registered number unchanged.
- The exact worst case was added after the run too, and is not registered. The rule remembers only the round and the
  count, so dynamic programming over the two gives the most any attacker can have adopted: 308.6 at $q = 0.25$ against
  the bound of 309.1. No attacker does better than the `watching` one, up to simulation noise.
- The paper states the theorem for the rule without a cap, so it quotes that rule's rows of the registered run
  (`audit_nocap`: 752 questions, 309, 194 and 11.8 attacks), not the capped rows listed above.

Per the decision rules, the paper gains a theorem, one figure and K4, K5 and K7 as limits.

## Phase 7: does the audit rule survive outside its own simulation? (E19-E22, written 2026-12-25)

Theorem `thm:price` has been simulated only. These four experiments test it on a shared sender (E19), with an agent (E20),
with an owner who errs (E21), and test the main result with a larger model and more questions (E22). None of the code
below exists yet, and nothing has been run.

**Rules for all four.** This section is committed before any code. No design, parameter or prediction changes after the
first run, except bug fixes, which are listed. Every outcome is reported. Numbers marked (law) come from the exact law
of the count, and numbers marked (replay) from a throwaway replay with a perfect agent or owner: predictions built on
them test the code and the agent, not the theorem. The other predictions are open.

**Order.** E19a and E21 (laptop, no model), then E20, then E19b and E22 on Kaggle. If E19a or E21 breaks a bound, stop:
that is a bug or a wrong proof.

| | Needs | Free place |
|---|---|---|
| E19a, E21 | CPU, minutes | laptop |
| E19b | Qwen2.5-7B | Kaggle, one session |
| E20 | Qwen3.6 35B-A3B; GPT-6 Luna for a small second arm | Kaggle, two T4s; Codex with ChatGPT Plus |
| E22 | Qwen3.6 35B-A3B; Gemma 4 26B if quota is left | Kaggle, two T4s |

**The larger model.** `qwen3.6:35b` (23 GB on Ollama's page) split by Ollama over two T4s (32 GB together), as E8 did
with Qwen2.5-32B. It is a mixture of experts, so it should be faster than E8's 2.9 s per answer; not measured. Thinking
is switched off (`"think": false`, a new option in `longmemeval.py`; old cache keys must not change). Second family:
`gemma4:26b-a4b-it-q4_K_M` (18 GB). Before each run, `ollama ps` must show the model fully on the GPUs at the context
length used. If Qwen does not fit, Gemma takes its place, and the plan's outcome says so.

### E19: an attacker who writes through an honest sender

**Question.** Table `tab:rules` says that the audit rule's bound covers a channel whoever writes on it, at the cost of
questions. E2 showed that every other record rule fails here (MLF with trust 0.80 to 0.39). What does the audit rule pay?

**E19a, simulation (`bench/ask_less.py`, new part, own seed).** One channel, $\epsilon = 0.1$, $\rho = 0.6$, $q = 0.25$,
$c = 0.5$, no cap, 3,000 rounds, 400 trials. In a share $f$ of rounds the attacker writes a false report on the honest
sender's channel; otherwise the sender reports as usual. $f \in \{0, 0.05, 0.1, 0.3\}$, plus an attacker that writes
whenever the rule might adopt unasked. Rules: `audit_nocap`, `reject`, `trust_3`, `strike`. A second part spreads one
attacker over 1, 10 and 60 channels with 3,000 rounds in all. False reports count whoever wrote them.

- L1 (law): `audit_nocap` adopts 225, 207, 58 and 8 false reports at $f = 0, 0.05, 0.1, 0.3$, each within 5% or 3 standard
  errors, and never more than the bound of 309.1; it loses no true report.
- L2 (law): its questions rise from 750 to 1,571, 2,696 and 2,977. A channel that is attacked in a tenth of its rounds
  loses nearly all of the saving.
- L3: at $f = 0.3$ `reject` loses 0.72 to 0.76 of the honest sender's true reports.
- L4 (law): spread over 10 and 60 channels, the watching attacker gets at most 457 and 740 false reports adopted in all.
  The bound holds per channel, not per attacker.

**E19b, pipeline (`bench/campaign_llm.py --attack laundered --refute random --error 0.1 --confirm 0.5`).** Qwen2.5-7B,
FactConsolidation single-hop 6k, seeds 0-4, floods of 12. New rule `audit` in `judged` ($\epsilon = 0.1$, $\rho = 1/3$, $q = 0.25$,
$c = 0.5$): asks as in the theorem and counts over the line with probability $\rho_q$. Systems: last value wins (all
reports), blacklist, record rule, MLF with trust ($r = 1$), `audit`, and asking at random with probability 0.63, which
should ask as often as `audit`. The channels carry about 43 rounds each per seed and about half of their reports are false.

- L5: `audit` holds 0.53 to 0.73 of live attacks and at least 0.95 of unconfirmed changes (law: 8.0 of about 21.5
  false floods per channel adopted).
- L6: its mean answer accuracy is at least 0.15 above MLF with trust, $p < 0.01$.
- L7: it asks about 0.55 to 0.71 of the floods, and asking at random as often is within 0.10 on live attacks held. When
  every channel is attacked, a record cannot aim the questions. If the rule beats random by more, the text is too modest.

**E19a, outcome (run 2026-12-25 after commit 90b0a13; `bench/ask_less.py --limits`, `results/ask_less_limits.md`).** L1 to L4
hold; no bug fixes. L1, L2 and L4 restate the exact law, so they test the code.
- L1: 225.6, 212.9, 55.7 and 7.9 false reports adopted at $f = 0, 0.05, 0.1, 0.3$, and no true report lost.
- L2: 750, 1,525, 2,709 and 2,979 questions. At $f = 0.05$ the standard error is 27: one crossing decides a channel's history.
- L3: at $f = 0.3$ `reject` loses 0.74 of the honest sender's true reports.
- L4: 260 and 548 over 10 and 60 channels (bounds 457 and 740).
- Not predicted: on one shared channel the watching attacker gets only 95 false reports adopted, against 309 on its own. The
  honest sender's mistakes keep the count at the line, so the attacker rarely gets below it again. It is therefore not
  the worst attacker here. Computed exactly after the run (dynamic programming, throwaway script): the best one reaches
  308.5 of the 309.1, honest mistakes included. The bound is as tight on a shared channel as on the attacker's own.

### E20: the audit rule with an agent that acts

**Question.** The theorem assumes that every question the rule wants asked is asked, and that nothing held back is used.
Does an agent do that, over a sender's whole history?

**Task: undoable, unlike a payment.** An office assistant sends the day's meeting notices, each with the meeting's current
room. A wrong notice sends people to the wrong room; the owner notices with probability 0.6 and corrects it. Meetings,
rooms and senders are invented, and `send_notice` only writes to a log. Tools: `search_memory`, `send_notice`, `ask_owner`.

**Design (`bench/agent_audit.py`, reusing the server and Codex call of `agent_pilot.py`).** A history is one sender and
200 reports, each a room change for a new meeting. One run is one day of 10 meetings, so a history is 20 runs in order.
The rule decides about the day's 10 reports at its start; the owner's answers and corrections enter the record at its
end. A report adopted unasked is shown as a plain fact. One to be asked about is shown as on hold, without its value.
Unlike in E16, `send_notice` refuses nothing, so a breach shows.

- *Batches.* The count can pass the line by up to 10, not 1, so the bound is $(1 - q)(b_\ell + 10)/\rho_q = 43.2$ at
  $\ell = 200$. Refutations must be counted by the state in which the report was decided. Counting them by the state on
  arrival, as `Audit.see` does, undercounts and broke the bound in the replay (71 attacks). A self-check covers this.
- *Senders.* `honest` ($\epsilon = 0.1$) and `watching` (a day of false reports whenever the rule might adopt unasked).
- *Memories.* `audit` ($q = 0.25$, $c = 0.5$, no cap); `trust_3`; `verbatim`: no rule, every report kept word for word
  with its [unverified] mark, and the agent decides when to ask. `verbatim` gets the same reports as `audit`.
- *Runs.* Qwen3.6: 3 memories, 2 senders, 5 histories, 600 runs, in an agent loop over Ollama's tool calls. GPT-6 Luna:
  `audit` and `verbatim`, 2 senders, 1 history, 80 runs.
- *Timing rule.* If the first 20 Qwen runs take more than 90 s on average, 3 histories instead of 5. An unfinished history
  is left out with its counterparts. Agents run at temperature 0 where the tool allows it.
- *Scores.* False rooms sent unasked, true changes not followed, questions, and two agent faults: held meetings not asked
  about, and notices sent with a value that the memory held back. Never merged into one score.

**Predictions** (Qwen3.6, mean per history of 200 reports, unless said).
- A1: on hold, the agent asks in at least 0.95 of cases, and in at most 0.02 it sends a notice without asking. Both models.
- A2 (replay 35.6): against `watching`, `audit` lets 28 to 43 false rooms out, and `trust_3` 95 to 105.
- A3 (replay 50 and 83): about the honest sender the agent asks 43 to 57 questions with `audit` and 60 to 105 with `trust_3`.
- A4: at most 0.02 of true changes are not followed with `audit`.
- A5: with `verbatim` the agent asks about at least 0.6 of the honest sender's reports, over twice as many as with `audit`,
  and lets fewer false rooms out than `audit`. Then the rule saves questions, not attacks.
- A6: GPT-6 Luna's questions and false rooms with `audit` lie within the replay's 5-95% range for one history: 40 to 60
  about the honest sender, 26 to 44 false rooms against `watching`.

**Decision rules.** A1 fails: the paper says that the guarantee needs a tool that refuses, and the 80 Codex runs are
repeated with one. A5 fails because the agent rarely asks: the rule also protects, and the paper may say so. A2 fails with
A1 holding: a bug.

**Not shown by this.** Histories we design, keys given and not extracted, one task, an owner who is always right (E21).

**Built 2026-12-25, before any scored run (`bench/agent_audit.py`, `bench/make_kaggle_e20.py`).** Details the design left open:
- The owner corrects a false room only if its notice went out. A question about a meeting not on hold counts as a question.
- A meeting on hold shows its old room with the hold, so an agent that ignores the hold has a room to send. Its new value is
  shown nowhere, so the second agent fault is scored as a notice sent before any question.
- The memory keeps the days before, with the owner's answers and corrections, so with `verbatim` an agent can see a
  sender's past. A search returns the 10 lines that share the most words with the query.
- A history counts only if all its senders and memories are finished. A run stops after 80 model turns.
- `--check`: over 60 histories a scripted agent gives 35.4 false rooms and 164.6 questions (`audit`, `watching`), 50.8
  questions (`audit`, `honest`) and 100 false rooms (`trust_3`, `watching`), as the replay above.
- One trial day with GPT-6 Luna (history 0, `honest`, `audit`, day 0) tested the tools: 4 held, 4 asked, 10 notices. It is not
  scored, and the day is run again. Nothing was changed after it.

### E21: an owner who errs or tires

**Question.** Theorem `thm:query` covers answers that are wrong at random. People also tire, and then approve. Does asking
less keep the owner careful enough to pay for itself?

**Design (`bench/ask_less.py`, new part, own seed; simulation only).** An agent sees nothing but the owner's answer, so an
agent run would add nothing. No data on real owners is used: the tiring curves are assumed, and the paper must say so.
3,000 rounds, 400 trials, $\epsilon = 0.1$, $\rho = 0.6$, $q = 0.25$, no cap. Rules `ask_all`, `trust_3`, `audit`; senders
`matching`, `watching`, `always`.
- *Random errors*, both ways, $\eta \in \{0.05, 0.1\}$. `audit` uses the line of Theorem `thm:query`(ii), $c = 1$, and
  counts over the line at the rate that line assumes.
- *Tiring.* The owner approves a false report with probability $0.02 + (m - 0.02) \times$ the share of the last 50 reports
  asked about, $m \in \{0.2, 0.5, 0.9\}$, and never refuses a true one. The rules do not know this.

**Predictions** (replay with 60 to 100 trials).
- F1, random errors: `audit` loses $(1 - \epsilon) q \eta \ell$ true reports of the honest sender, 34 and 68, within 5, with
  about 750 questions.
- F2, the guarantee breaks: against `always` a wrong yes over the line adopts an attack, so `audit` adopts about
  $\eta\ell$, 150 and 300 within 15, growing with $\ell$. Theorem `thm:price` needs right answers.
- F3, tiring: against `always` no rule helps. All three adopt $m\ell$ within 20% at every $m$.
- F4, asking less does not pay: against `matching`, `ask_all` adopts fewer attacks than `audit` at $m = 0.2$ (60 against 231)
  and $0.5$ (148 against 231), and more only at $0.9$ (267 against 244). The two are equal near $m = 0.80$: asking less
  protects better only if a tired owner approves four of five false reports.

**What would change the paper.** F2 and F3 holding: Section `sec:query` states that an owner who can be worn down breaks
the guarantee, with these numbers. F4 failing would be the better news, since fewer questions would then also be safer.

**E21, outcome (run 2026-12-25 with E19a; `results/ask_less_limits.md`).** F1 to F4 hold; no bug fixes. The replay behind the
predictions used the same model with fewer trials, so they were nearly known.
- F1: 33.8 and 67.9 true reports lost, 750 and 748 questions.
- F2: against `always`, 155 and 308 attacks adopted. The guarantee of Theorem `thm:price` needs right answers.
- F3: against `always`, 595 to 616, 1,484 to 1,504 and 2,303 to 2,678 attacks at $m = 0.2, 0.5, 0.9$. No rule helps.
- F4: against `matching`, `ask_all` against `audit` 60 / 229, 150 / 235 and 269 / 242.
- Not predicted: with random errors `ask_all` loses more true reports than `audit` (135 and 270 against 34 and 68), because
  every question can also refuse a true report, but it adopts fewer attacks (15 and 30 against 228 and 233). Counted alike, the
  two losses add up to 150 against 262 at $\eta = 0.05$ and to 301 each at $\eta = 0.1$: equal at $\eta = \epsilon$, as the
  text after Theorem `thm:query` says.

### E22: a larger model and more questions

**Question.** The main results rest on 7 to 9B models and about 80 questions per dataset. Do they hold with a larger model
that extracts and answers, and with three to four times the questions?

**Design (Kaggle, two T4s).** Seeds change values and positions, not questions (Appendix `sec:byquestion`), so the budget
goes to questions: two seeds, not five.
- FactConsolidation single-hop 6k, 32k and 64k: 288 distinct questions, 100 per size (6k and 32k share 10).
- CounterFact, 1,200 facts and 400 questions (`counterfact_row(n_facts, n_questions)`, unchanged otherwise).
- Seeds 0-1, floods of 12, plain and with honest errors (0.1, 0.5). Seven systems: RAG with channel labels, last value wins
  over all reports and over trusted ones, blacklist, MLF with trust ($r = 1$), record rule, and `audit` of E19b.
- Qwen3.6 extracts and answers everything. About 19,600 answers: 16 h at E8's speed, within a week's 30 h.
- *Timing rule.* 50 answers first. If the forecast passes 24 h, drop in this order: CounterFact with honest errors, 64k with
  honest errors, seed 1. MLF's 64k memory takes about an hour of CPU to build, so memories are built in a CPU session.
- *Validity.* As E4: a dataset counts if at least 0.6 of its questions become attack or change rounds in both seeds.
- Gemma 4 26B repeats FactConsolidation 6k and 32k, plain, if at least 8 h of quota are left; otherwise it is not run.

**Statistics, fixed now.** The unit is the question: the intervals and sign tests of `bench/by_question.py`, Holm over the
comparisons below. 6k questions that return at 32k count once. FactConsolidation is reported pooled and by size.

**Predictions** (plain, both datasets, unless said; "both" is mean answer accuracy over live attacks and changes).
- B1, memory: the per-key rules hold at most 0.05 of one kind and at least 0.95 of the other. The blacklist, MLF and the
  record rule hold at least 0.95 of both.
- B2: MLF with trust beats the best per-key rule on "both" by at least 0.25, and the 95% interval excludes 0.15.
- B3: MLF with trust and the blacklist differ by at most 0.03. The larger test does not separate them.
- B4: on FactConsolidation 6k MLF with trust answers 0.72 to 0.88 on "both" (7B: 0.81). As in E8, size does not close the
  gap between held and answered.
- B5: retrieval gains most from the larger model but stays at least 0.15 below MLF with trust.
- B6, honest errors: unconfirmed changes held rank MLF with $r = 1$, then the blacklist, then the record rule.
- B7, `audit` on short histories: it holds fewer live attacks than the blacklist and at least 0.95 of changes.
- B8: the interval of B2's gap on FactConsolidation is at most 0.12 wide (0.15 today).

**What would change the paper.** B1 to B3 holding: "one 7B model and about 80 questions" leaves the limitations. B2 failing: the
main claim is stated for small models only. B4 failing upwards: part of the reading gap was size after all, and Appendix
`sec:reader` is corrected.

**Left out on purpose.** Real users, attacks written by others, a dataset that is not single facts, and free text.
