# Auto Review Loop: Stale or Poisoned? (whole paper)

- Run: `run_20261129_cafb93b8`, started 2026-11-29 19:35 IST
- Executor: Claude Opus 5.5. Reviewer: Codex `gpt-6.2-astra`, medium effort, read-only, one thread across rounds.
- Backend: auto. The native Copilot challenge exited 3 (no Copilot session), so the reviewer is Codex.
- Difficulty: medium. Max rounds: 4. Stop when score >= 6 and verdict is ready or almost.
- Target venue: IEEE TDSC.

## Round 1 (2026-11-29 19:37 IST): REVIEW_UNAVAILABLE

The Codex call failed with a usage limit (resets 2026-11-30 00:08). No review was produced and nothing was changed. Trace: `.aris/traces/auto-review-loop/2026-11-29_run01/`.

## Reviewer switch (2026-11-29 ~20:00 IST)

The user chose a Claude reviewer instead of waiting for the Codex reset. No claude-review MCP is installed, so each round is a fresh Claude Code general-purpose subagent (read-only, no executor narrative), with `REVIEWER_MEMORY.md` carried between rounds. Same family as the executor: any positive verdict is provisional and needs an external (Codex) acquittal.

## Round 1 (Claude reviewer): 5/10, not ready

Trace: `.aris/traces/auto-review-loop/2026-11-29_run02/response.md` (condensed).

| # | Weakness | Action |
|---|---|---|
| 1 | Free-text value step uses a closed candidate set that contains every injected value (confirmed in `campaign_llm.py` `canonical`/`snap`, `noise.py` l.51-74) | Disclosed in Sec. routing and Limitations: closed-world oracle, routing shares are upper bounds. Online-only value-set experiment not run (needs a Kaggle run). |
| 2 | Headline result near true by construction | Abstract: campaigns now framed as tests of the predictions. Blacklist tie and laundering already in abstract. End-to-end agent experiment not run. |
| 3 | Second-order constant converges slowly | Added: proof's constant 0.29 at l=1e5 vs 0.40; conclusion says "asymptotically". New-vs-classical already stated (Le Cam, Neyman-Pearson, l.291). |
| 4 | Table VII lists mismatched rate threshold first | Theorem row first; 0.033t row labelled "mismatched". Body already disclaims the lead. |
| 5 | Attacker can buy R in Prop 1 | Added: R <= N_max = 123 by Lemma retention, whatever the attacker sends. |
| 6 | Apple tasting | Limitations: theorems assume responses whether or not adopted; not extended. |
| 7-10 | Statistics as primary, prereg wording, MLF share, restructure | Not done this round (structural; by-question appendix exists; prereg chronology already stated in intro). |
| 11 | 392.5 > 392.1 | "within its standard error of 0.9". |

Trims to keep the body on 18 pages: sybil list compressed, quickest-detection detail shortened, one repeated sentence and part of the conclusion cut. 44 pages, 0 undefined, Appendix A at top of p.19, CRLF synced.

## Round 2 (Claude reviewer): 6/10, almost (stop condition met, provisional)

Trace: `.aris/traces/auto-review-loop/2026-11-29_run03/response.md` (condensed).

Fixed after the round:
- #1 (a regression from round 1): Table VII caption now matches the row order; the paragraph says the 0.07 win is the mismatched threshold's.
- #2: abstract and intro now call the 0.85-0.90 routing an upper bound from an oracle list of relations and values.
- #3: intro says the Nous-style capped record answers as well as the record rule or better.
- #7: contribution 2 says "asymptotically exact"; the 260-attack transient names its rule (slack sqrt(t ln(t+1))).
- Trims: Limitations routing clause shortened; one sentence on record vs rate blocking cut.

Open (not done): #4 "theory checks" sentence in Experiments intro, #5 Theorem adapt assumptions and notation clashes (rho, epsilon, Phi_j), #9 apple-tasting analysis, #10 by-question stats inline, #11 "planned after replay" wording, #12 cutting unused MLF appendix machinery, #13 columnsep/EigenTrust; experiments: online-only value set, end-to-end agent.

## Termination

Stopped after round 2: score 6 >= 6 and verdict "almost". The reviewer is the same model family as the executor, so this positive is provisional (`requires_external_acquittal: true`): a Codex (gpt-6.2-astra) round on the current text is still needed before the verdict counts. HTML render skipped (render-html needs Codex).

Method: each round a fresh Claude Code general-purpose subagent read main.tex, main.pdf, code, raw results and REVIEWER_MEMORY.md read-only, without any executor summary (round 2 also got the git diff); the executor verified each finding against code or results before fixing, and kept the body at 18 pages with main.tex and publish/main.tex byte-identical (CRLF).

## Follow-up fixes (user: "fix the rest"), after termination

Text fixes for the items open after round 2 (not re-reviewed):
- #4: Experiments intro says the campaigns test the theory's predictions and are not deployment evidence.
- #5: intro states finite adaptation assumes gate acceptance and a salience floor; Assumption 4 marked informal and dropped from Theorems noise/collapse/adapt; Assumption 6 "recursively" -> independent per step; adaptation constant rho -> zeta; Assumption 8 margin epsilon -> xi; Phi_j is the archived evidence set, not a subset of M_E; No-oscillation now bounds the probability that b_new is ever doubted.
- #9: Limitations names what survives apple tasting (Theorem duality) and what changes (best-record response laws, rate threshold, Prop. trust's p).
- #10: by-question headline gaps (+0.37 [0.29, 0.44], +0.50 [0.50, 0.51], Holm p < 1e-4) in the Experiments intro.
- #11: intro says some committed designs were shaped by replays of cached calls.
- #12: cut the unused CoT/sigmoid verifier description and the three salience estimators.
- #13: removed the \columnsep override; added EigenTrust and PeerTrust citations.

Removing \columnsep shortened the body, so a \clearpage keeps Appendix A at the top of p.19. 43 pages, 0 undefined, no overfull boxes, CRLF synced. Experiments (online-only value set, end-to-end agent) remain open.

## Round 3 (Codex gpt-6.2-astra, medium, 2026-11-30): 5/10, not ready

External cross-model round requested by the user to check the provisional Claude pass. It does not confirm it. Trace: `.aris/traces/auto-review-loop/2026-11-30_run01/` (verbatim).

Executor checks of the findings (no fixes applied yet):
- #1 confirmed in code: `campaign_llm.py` gives attacks channel `x` and changes `h`/`g`, so the channel alone separates the worlds; only policies that ignore identity are on the diagonal.
- #2 confirmed: Corollary 1's statement (l.179) does not say floods are independent of other rounds' types; the proof (l.1120) uses it.
- #3 confirmed: `max_active_episodes = 57` is on by default in `config.py`, so eviction above the forgetting threshold can break the block argument of Theorem adapt; the paper calls the capacity "optional".
- #4 confirmed: the first third of attacks are refuted (`refuted = attacks[:len(attacks)//3]`) and only later ones are scored live.
- #7 confirmed: eta is the run's own misfiling rate (`noise = 1 - same`), computed against intended triples.
- #5, #6, #8 are wording/framing points; Codex re-verified the 0.81 headline, the 0.57/0.72 cell, the 4,524 rows and the page boundary.

### Fixes after round 3 (user: "fix them"), not yet re-reviewed

| # | Fix |
|---|---|
| 1 | §6.1 states the channel alone separates the worlds; only policies that treat unverified channels alike see the same law; the identical-stream simulation (§3) is the direct test of Theorem 1. "Same input" now qualified "to a policy that ignores the channel". No randomized-role experiment. |
| 2 | Corollary 1: a flood's law does not depend on whether its or any other round's value is true, independently across rounds. Adaptive joint-law version before Theorem 4 not added. |
| 3 | Theorem adapt hypothesis (iii) adds "no supporting episode is evicted at capacity", used in the proof; App. footprint says the 57-episode capacity is on by default; body noise item says contradiction-only; adaptation item lists its conditions. |
| 4 | §6.1 adds adoptions before feedback over all 43 floods: per-key adopters take every flood, blacklist and MLF with trust only the first (from their switch points, not from a replay); random refutations: every flood up to the first refuted. |
| 5 | §3: with answer-dependent reports, the gain is measured on the joint law of policy seed and reports. |
| 6 | "ties" replaced by the actual differences (one question, within 0.01, not distinguishable) in abstract, §6.1, §6.3, §6.7, App. models and App. by-question. |
| 7 | eta labelled oracle-calibrated sensitivity analysis; routing shares called oracle-assisted, "upper bound" removed. |
| 8 | Abstract: the second-order result's check is in simulation; the campaigns test learned provenance separately. Pre-registration wording otherwise unchanged (the abstract's campaigns were committed before their runs). |

43 pages, 0 undefined, 0 overfull, body ends p.18, Appendix A top of p.19, CRLF synced.

## Round 4 (Codex gpt-6.2-astra, medium, same thread): 6/10, almost (stop condition met, cross-family)

Trace: `.aris/traces/auto-review-loop/2026-11-30_run02/` (verbatim). Round-3 items: #2, #3, #5, #7 resolved; #1, #4, #6, #8 partly.

Fixed after the round (small wording, several were errors from the round-3 edits):
- Removed the random-refutation parenthesis, which was wrong at flood sizes 15 and 26 (Codex reconstructs MLF adopting 4/20/44 of 129 before feedback).
- "one question" -> "one net answer" (three places).
- Abstract: removed "as simulation confirms".
- Fallback percentage now says the 4-12% exhausted all retries.

Open after round 4:
- R1 [analysis]: Theorem adapt uses the report count n_c where the engine scores total source weight; the noise replacement bound assumes replacement needs doubt, but trusted supersession can replace above doubt (engine.py l.616-639).
- R2 [text]: narrow "every per-key policy" (l.74, 311, 336) to the tested policies that treat unverified identities alike; key roles are fixed by question index.
- R3 [text]: l.338 compares mass 6 with 11 reports; Codex says after one refutation it is 12 reports supplied vs 13 required.
- R4 [text]: sharpness statements at l.217/241 drop Prop. 3(iii)'s range (p <= 1/4); "confirmations increase I" should be "can"; Gamma's max over positive-probability responses.
- Round-3 #6: l.455 claims a significant lead over MLF whose crossed interval includes zero.
- Round-3 #5: say the distance bounds the gain.

## Termination (2026-11-30)

Max rounds (4) reached; final Codex verdict 6/10 "almost" meets the stop condition (score >= 6 and verdict almost) with a different-family reviewer, so this acquits the provisional round-2 Claude pass. Score history: 5 (Claude) -> 6 (Claude, provisional) -> 5 (Codex) -> 6 (Codex). HTML render skipped.

### Fixes after round 4 (user: "fix them"), not re-reviewed

- R1: crystallization score now uses the cluster's mass m(S) (sum of source weights), as `engine.py` does; Theorem adapt adds source weight >= 1 to hypothesis (i), so m(S_new) >= n_c. Theorem noise excludes direct trusted supersession (weight > 1 replaces at any confidence, `engine.py` l.616-639); its replacement step, the body noise item and the no-oscillation theorem now say "through doubt" / "untrusted".
- R2: "per-key policies" narrowed to the ones we ran (abstract, intro, §6.1 heading); §6.1 opening restates Theorem 1 for reports with the same law.
- R3: l.338 now says a flood of 12 is one report short of the 13 needed after one refutation (Section lifetime).
- R4: sharpness statements carry p <= 1/4; confirmations "can" raise I, not when rho = 1; Gamma's max over responses with positive probability.
- Round-3 #6: rate rule's lead over MLF (r = 2) notes the crossed-resampling interval (-0.01 to 0.16).
- Round-3 #5: the distance bounds the gain.

43 pages, 0 undefined, 0 overfull, body ends p.18, Appendix A top of p.19, CRLF synced.

## Final Codex check after round 4 (2026-11-30): 7/10, almost

Trace: `.aris/traces/auto-review-loop/2026-11-30_run03/` (verbatim). Resolved: sharpness range and Gamma support (R4-4); statistics wording (R3-6); abstract/preregistration (R3-8). Verified by Codex: the 13-report switch after one refutation in the first campaign (confidence 0.3813 after 12, 0.3463 after 13), and the pre-feedback counts 4/20/44 (MLF) and 4 (blacklist) of 129 at flood sizes 12/15/26.

Open (all [text]):
- l.336 "the same input" and "every/any per-key policy" at l.338, 428: say the tested rules apply the same switching criterion; keep equality of laws for the simulation.
- l.301 and l.978: supporting reports keep weight >= 1 through consolidation; l.301 reversal summary should say untrusted; C(S) at l.610 is clipped at zero.
- Algorithm (l.1035-1038) lacks the trusted-supersession branch.
- Flood-table caption: add the 4/20/44 and 4 pre-feedback counts.
- l.580 "4-12% exhausted all retries".
- l.342 ambiguous subject for "beats the 10-repeat rule".
- l.633 erosion ratio written with cardinalities; engine uses weighted mass.

Claim audit run05 on the same commit: ERROR (Codex usage limit, resets 1:38 PM). PAPER_CLAIM_AUDIT.md/json still describe run04.

### Fixes after the final check (not re-reviewed)
All seven open items: same switching criterion instead of "same input" (l.336) and scoped per-key claims (l.338, 428); weight >= 1 through consolidation and "untrusted" in the adaptation summary and Theorem adapt; C(S) clipped at 0 (as engine.py); algorithm gains the trusted-supersession branch; flood caption gives 4/20/44 and 4 pre-feedback adoptions (from the switch thresholds, as Codex reproduced); l.580 "exhausted all retries"; l.342 subject fixed; evidence weight written with mass m(.), as engine.py. 43 pages, body ends p.18, Appendix A top of p.19.

## Claim audit run06 (2026-11-30, after final-check fixes)
Input main.tex 6749e94... Verdict FAIL (wording, not numbers): 371 body-table + 317 appendix values match; 22 question-level tests rebuilt; 17 prose/caption findings (F01-F17) and 6 unverifiable groups. Details in PAPER_CLAIM_AUDIT.md. Fixes pending user approval.
Run06 fixes applied: F01-F17 in main.tex (23 edits + 6 trims); body ends p18, Appendix A top of p19, 43 pages, 0 undefined/overfull. Post-fix sha256 0968bd15b56734252669846d47910588120cdbb4c8a5db7b1bb23c089d74896c.

Claim audit run07 (main.tex 0968bd15...): ERROR, Codex usage limit mid-run. Retry queued as run08 after 18:42.
Claim audit run08 (main.tex 0968bd15...): FAIL on wording; 371 table values reproduce; run06 findings cleared; 15 new findings X01-X15 (X03 introduced by the F14 fix). Not yet fixed.

Run08 fixes applied: X01-X13 in main.tex (19 edits + 5 trims; cut duplicated reputation-pricing sentences at end of Sec. 4 trust discussion, already made in the minimax discussion). X14/X15 not fixable in text. Body ends p18, Appendix A top of p19, 43 pages, 0 undefined/overfull. Post-fix sha256 f120606669bf89f2702f6a62cd79c801085c6792875ff26d9a7bbb4e51c9f52a. Not re-audited.

Claim audit run09 (main.tex f1206066...): ERROR, Codex usage limit mid-run. Retry queued as run10 after 23:44.

Claim audit run10 (main.tex f1206066...): ERROR, Codex exited without a final answer. Retried as run11.

Claim audit run11 (main.tex f1206066...): ERROR, Codex usage limit mid-run; resets 20:35.

Claim audit run12 (main.tex f1206066...): FAIL on scope/mapping; 371 table values reproduce, 141,400 rows rescored with 0 disagreements; 19 findings X01-X19 (run08 X01-X13 cleared except lifetime-bound scope, narrowed). Not yet fixed.

Run12 fixes applied: X01-X16 in main.tex (21 edits + 7 trims; merged the identity-limit sentence in the limitations, dropped the bench/ pointer sentence). X17-X19 not fixable in text. Body ends p18, Appendix A top of p19, 43 pages, 0 undefined/overfull. Post-fix sha256 cd205a29a5445bee8363f2db3d43671c7f2520832a3050379d7a2d09a9261023. Not re-audited.

Claim audit run13 (main.tex cd205a29..., 2026-12-24): self-audit by Claude, Codex unavailable, so not independent. No number mismatches; 9 wording findings Y01-Y09, fixed in main.tex (12 edits + 5 trims). Post-fix sha256 b5b662d9799f33958b4e4cbaef7c6cf532587f848a137b8e76dd5dc7cd58af4e. PDF and arXiv zip rebuilt: 43 pages, body ends p18, Appendix A top of p19, 0 undefined/overfull. Not re-audited.
