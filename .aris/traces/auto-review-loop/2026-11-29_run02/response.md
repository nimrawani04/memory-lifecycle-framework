# Round 1 reviewer response, condensed by the executor (Claude Code general-purpose subagent, fresh context, read-only; same family as executor). Full text is in the session transcript.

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
