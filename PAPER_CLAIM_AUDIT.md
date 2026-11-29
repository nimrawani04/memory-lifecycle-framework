# Paper Claim Audit Report

**Run**: run13, 2026-12-24  
**Trace**: .aris/traces/paper-claim-audit/2026-12-24_run13/ (previous: run12, FAIL, X01-X19)

**Auditor**: Claude Opus 5.6, in the working session. Codex was unavailable. This is a self-audit: it is not zero-context,
and the auditor is from the same model family as the text's author, so it does not replace a cross-family run.
**Input**: main.tex cd205a29... **After fixes**: main.tex b5b662d9... (fixes not independently reviewed)

## Verdict on the input: FAIL on wording. Numbers: no mismatch found.
VERDICT: FAIL

## Numbers
Scripts in this folder read the raw jsonl rows and do not import the project's scorers.
- Empirical body tables: 335 entries, 0 mismatches (`tables13.py`).
- Appendix tables models, reader, external, defences: 134 entries, 0 mismatches (`app13.py`).
- FactConsolidation and its ablation, noise, switch point (48 cells), LongMemEval: recomputed from raw rows, all match
  (one-off commands; compared by eye except the switch point).
- McNemar counts quoted in the text that were tested: all match (`pairs13.py`).
- Rerun with the project's own code, output identical to the saved file: `record_corollary.py`, `query_rule.py`,
  `by_question.py`, `e6.py`, `flood_table.py --predict`. The synthetic pilot, rerun, matches its table.
  These reruns show reproducibility, not that the project's code is right.

## Findings, fixed in main.tex and publish/main.tex
| ID | Status | Issue | Fix |
|---|---|---|---|
| Y01 | scope_overclaim | Abstract and introduction: per-key policies "at most 0.44" (run 12's X03, partly fixed). Other FactConsolidation arms reach 0.46-0.48 | Scoped to the main campaign; introduction states 0.48 |
| Y02 | scope_overclaim | Conclusion: "the theory's predictions held", though several pre-registered numerical predictions failed | States what held and that some failed |
| Y03 | scope_overclaim | Conclusion: record bound given without its conditions (X05) | Conditions added |
| Y04 | scope_overclaim | App. by-question: matched rate rule "loses to the blacklist" (X10); significant on live attacks only | "on live attacks" |
| Y05 | unsupported_claim | App. Llama reruns: "that one reply capped" (X15); a call type was capped | "relation-pick replies" |
| Y06 | scope_overclaim | "every campaign" had its design written first and is in the commitment table; the first simulations are missing, and PLAN.md says their predictions were not committed before the runs | Scoped to the pipeline; disclosed in the appendix |
| Y07 | config_mismatch | Algorithm phase 7: collection after T_garbage steps below theta_garbage. The engine counts steps in doubt (engine.py, `_garbage_collect`) | Matches the engine; "at most T_garbage steps later" in App. footprint |
| Y08 | number_mismatch | Algorithm phase 6: "one of four cases", five listed | "five" |
| Y09 | typography | `event\'s` prints an accented s | `event's` |

## Run 12 findings
X01, X02, X04-X09, X11-X14, X16: fixed in the text. X03, X10, X15: finished here (Y01, Y04, Y05).
X17: git history supports the commitment table, with the gap in Y06.

## Open
- X18: the word-list quarter, one mis-extracted question and the frontier movement have no paired artifacts here.
- X19: numbers quoted from other papers were not checked against those papers.
- Proofs were read, and some constants recomputed; this is not a proof check.
- PDF and arXiv zip rebuilt with MiKTeX 25.12 after five trims (`trim13.py`) for length: 43 pages, body ends p.18,
  Appendix A top of p.19, 0 undefined references, 0 overfull boxes. The zip compiles alone to the same text.
- The abstract is over 320 words by a rough count; check the venue's limit.

## After run 13: a self-check of the new text (2026-12-25)
Not an audit run. The author of the new text (Claude Opus 5.6) checked its own work, so the verdict above stands and the
new text has had no independent reader. main.tex now: sha256 30904cf763a6... (LF line endings).

Added since run 13: the agent pilot (E16, E17), Theorem 6 with its proof, Fig. 2 and Section 4.5's audit rule (E18), a
shorter introduction and body, eleven references.
- Run 13's scripts, run again on the raw rows: 335 body and 134 appendix entries, 0 mismatches. Every table row they
  cover is still word for word in the paper, except the pre-registration row that E18 changed.
- E18: `ask_less.py` rerun, output identical to the saved file; the worst case was also computed exactly, by dynamic
  programming (308.57 against the bound of 309.10 at 3,000 reports).
- "1,700 of 1,700 rows" recounted from the raw rows.
- `claim_ledger.py`: 2,305 numbers, 0 without a source. A source is a file that holds the same number, so this finds
  numbers from nowhere, not numbers in the wrong place.
- Eleven new references: each sentence that cites them checked against the source's text; for the 2011 audit paper only
  the poster and abstract were available.

- Every proof read again, line by line, by the same model. No theorem fell. Corrected in main.tex: the derivative in the
  proof of Proposition 6 (at least 0, not 0), the case I = 0 in Theorem 4, the window's end point in Theorem 7 (step 10),
  a strict bound in Proposition 7, the least cluster mass in Theorem 9 (2, not 1) with its hypothesis (iii), and the
  remark after Lemma 2 on when eviction is only a safeguard.
- Two outdated sentences corrected: the threat model (an attacker writing through an honest channel does not defeat the
  audit rule's bound) and what the repository holds (Appendix C).

Not checked: the proofs, Theorem 6's included, by anyone but this model; X18 and X19 as before.
