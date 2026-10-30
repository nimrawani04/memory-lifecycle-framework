# LongMemEval knowledge-update: error analysis

Runs analysed: `kaggle/` (full_context, rag, mem0, mlf, mlf_trusted without update check) and
`kaggle_v3/mlf_trusted` (with the LLM update check, rejected updates coexist). 78 questions, Qwen2.5-7B
as extractor, answerer and judge.

MLF's memory was rebuilt per question by replaying the Kaggle LLM cache (`kaggle_v3/cache_gpu0.sqlite`,
not committed). The trusted replay reproduces the Kaggle context on 78/78 questions; default MLF on 72/78
(6 belief embeddings were missing from the cache and came from the local Ollama).

## 1. Accuracy by question type

| Questions | n | full_context | rag | mem0 | mlf | trusted, no check | trusted, check |
|---|---|---|---|---|---|---|---|
| Current value | 58 | 46 | 45 | 47 | 43 | 37 | 42 |
| Earlier value or direction of change | 14 | 9 | 9 | 10 | 5 | 0 | 3 |
| Abstention (`_abs`, answer not in memory) | 6 | 1 | 1 | 1 | 1 | 1 | 2 |

"Earlier value" questions ask for the value before an update ("What was my previous personal best?",
"before I got the Air Fryer?") or the direction of the change ("did I increase or decrease…?").
**Most of the gap to Mem0 is here:** trusted MLF is 11 questions behind Mem0 (47 vs 58 correct).
7 of those come from this group (3/14 vs 10/14) and 5 from current values (42 vs 47), offset by
1 on abstention.

Cause: MLF does what it is designed to do. A superseded or retired belief moves to the archive,
and retrieval reads only the active state. The old value is still stored but never reaches the
answering model. Without the update check, trusted MLF scores 0/14 on these questions.

## 2. Where trusted MLF (with check) fails: 31 wrong answers

| Stage | Count | Examples |
|---|---|---|
| Update not extracted, or extracted without the key value | 9 | "Rachel moved back to the suburbs" mentioned in passing; "moved 3 months ago" extracted as `lives_in: harajuku`; `location place: bedroom` with no subject; `team size: not stated` |
| Earlier value needed but archived | 9 | 07741c44, 50635ada, e66b632c, 0ddfec37, 10e09553, 0977f2af, 9bbe84a2, dfde3500, c6853660 |
| Right value stored, ranked below top 8 | 2 | `issue of magazine: 5` ranked below 8 other National Geographic facts (8fb83627, 72e3ee87) |
| Right value in context, answerer wrong | 6 | both `6:00 pm` (May) and `7:00 pm` (Feb) shown, answered 7 pm; `count: 32` next to a junk `count: unknown`; 6→5 oz per tbsp called "more water" |
| Abstention: answered about a similar entity | 4 | Dr. Johnson → answered for Dr. Smith |
| Judge too strict | 1 | 22d2cb42 |

Recurring extraction problems:
- Junk values such as `unknown`, `not stated`, `true` and `new` become beliefs next to the real value, and they confuse the answerer.
- Facts mentioned in passing inside an unrelated request get skipped.

## 3. Judge audit (manual, 156 verdicts: trusted MLF with check, and Mem0)

| | Judge says correct, actually wrong | Judge says wrong, actually right | Ambiguous |
|---|---|---|---|
| mem0 | 1 (69fee5aa: "37 coins", gold 38) | 3 (42ec0761, 07741c45, 0ddfec37_abs) | 1 (22d2cb42) |
| trusted MLF | 1 (01493427: "added 7… total 25", gold 25 added) | 0 | 1 (22d2cb42) |

The 7B judge is wrong on about 3% of verdicts, and on balance it **understates** Mem0
(≈0.77 instead of 0.744). It doesn't explain MLF's gap. `bench/rejudge.py` re-scores saved
results with a stronger judge; with the same model and cache it reproduces all 78 verdicts.

## 4. What this implies

1. **Expose history at retrieval.** Render archived beliefs that a newer belief replaced as
   history (`previously X, until <date>`). This targets the 9 failures where the earlier value was archived,
   and it is the paper's own read-only archive put to use.
2. **Filter junk values at ingestion.** Drop placeholder values (`unknown`, `not stated`, booleans
   with no attribute) before they reach the engine.
3. **Extraction recall.** 9 failures are the extractor's, not MLF's. A stronger extractor or
   a second pass over turns marked as containing updates would raise all MLF variants equally.
   This is a property of the pipeline, not of the memory model, and the paper should say so.
4. **Abstention** is weak in every system (1–2/6) and is not specific to MLF.

## 5. Follow-up: history at retrieval

`MemoryLifecycleEngine.belief_history()` returns the archived beliefs that a newer belief on the same
subject and predicate replaced. The benchmark renders them inline, as
`running personal best: 26:30 (as of 2023/07/30; previously: 27:45 (as of 2023/04/11))`.

Replayed from the Kaggle cache (`history_replay/mlf_trusted.jsonl`). Memory building makes no new LLM
calls. The 47 questions whose context changed were answered and judged by the same Qwen2.5-7B
model on a local RTX 4060 instead of a T4. None of the 31 questions with unchanged context changed verdict.

| | Before | With history |
|---|---|---|
| Accuracy (n=78) | 0.603 | **0.641** |
| Earlier value / direction (14) | 3 | 6 |
| Current value (58) | 42 | 43 |
| Abstention (6) | 2 | 1 |

Gained: e66b632c (previous 5K best), dfde3500 (previous tutor's day), c6853660 (increase or decrease),
a2f3aa27 (the answerer now picks 1300 over the junk `unknown` belief). Lost: 0ddfec37_abs, where the
history line made the answerer more confident about a similar entity (baseballs vs footballs).

Default MLF never replaces a belief on this benchmark (0 retirements per question), so history doesn't change it.
