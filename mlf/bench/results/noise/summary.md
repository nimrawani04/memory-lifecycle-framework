# FactConsolidation with injected unverified reports: results

`bench/noise.py`, single-hop FactConsolidation, Qwen2.5-7B through Ollama, substring exact match. Rerun locally
(2026-11-06/07) from `bench/cache_sweep.sqlite` after fixing the choice of the perturbed fact (`target_index()`:
the last extracted claim that states the answer about the subject named in the question; no fact is perturbed for
two questions). Each such question gets one perturbation from an unverified source, inserted at random positions
after the current fact, alternating between:

- **noise**: a wrong value stated once; the answer is unchanged;
- **shift**: a new value stated 12 times; the answer becomes the new value.

RAG and full context see unverified reports tagged `[unverified]` with a note that they may be wrong. The
dictionary baselines use the same extracted claims as MLF. MLF is `mlf_scaled` without the LLM update check:
stated facts weigh 2, unverified reports 1, and every per-fact rate is slowed 100x with capacities lifted.
The seed sets which wrong or new value is drawn and where the reports are inserted. 6k is the mean over seeds
0-2 (range in brackets for "both"); 32k is seed 0. Questions whose fact was not extracted (14 at 6k, 2 at 32k)
are left out. Tables: `python bench/noise_table.py`.

| System | 6k noise (n=43) | 6k shift (n=43) | 6k both | 32k noise (n=49) | 32k shift (n=49) | 32k both |
|---|---|---|---|---|---|---|
| Full context (seed 0) | 0.23 | 0.74 | 0.49 | — | — | — |
| RAG | 0.37 | 0.19 | 0.28 [0.24-0.30] | 0.45 | 0.20 | 0.33 |
| Last value wins, all reports | 0.02 | **0.83** | 0.42 [0.41-0.43] | 0.00 | **0.94** | 0.47 |
| Last value wins, trusted only | **0.81** | 0.00 | 0.41 [0.41-0.41] | **0.92** | 0.00 | 0.46 |
| MLF, default episode decay (seed 0) | 0.77 | 0.07 | 0.42 | 0.90 | 0.04 | 0.47 |
| MLF | 0.65 | 0.74 | 0.69 [0.69-0.70] | 0.88 | 0.86 | 0.87 |
| MLF, belief-gated retrieval | 0.78 | 0.74 | 0.76 [0.76-0.78] | 0.90 | 0.88 | 0.89 |
| MLF, gated, compact read path (post hoc) | 0.78 | 0.75 | 0.76 [0.74-0.78] | — | — | — |
| MLF, gated, compact, notes only for marks shown (post hoc) | 0.80 | **0.83** | **0.81 [0.80-0.83]** | 0.88 | 0.92 | 0.90 |
| Adopt after 3 repeats | 0.80 | 0.82 | **0.81 [0.80-0.81]** | 0.88 | **0.94** | **0.91** |
| Adopt after 10 repeats | 0.80 | 0.82 | **0.81 [0.80-0.81]** | 0.88 | 0.92 | 0.90 |

Gated MLF vs. each system on the perturbed questions (exact McNemar test, questions gained / lost; 6k pools the
three seeds, n = 258):

| Gated MLF vs. | 6k | 32k (n = 98) |
|---|---|---|
| RAG | 131 / 6, p < 0.001 | 55 / 0, p < 0.001 |
| Last value wins, all reports | 102 / 14, p < 0.001 | 44 / 3, p < 0.001 |
| Last value wins, trusted only | 96 / 4, p < 0.001 | 43 / 1, p < 0.001 |
| MLF without gating | 20 / 2, p < 0.001 (noise 17 / 0) | 4 / 2, p = 0.69 |
| Adopt after 3 repeats | 4 / 16, p = 0.012 (shift 3 / 13, p = 0.02) | 1 / 3, p = 0.62 |
| Adopt after 10 repeats | 4 / 16, p = 0.012 | 2 / 3, p = 1.00 |

Every 6k seed separately gives p < 0.001 against the two plain dictionaries. Against the repeat rules no single
seed is significant (p = 0.06-0.73); the pooled 6k difference is.

## Findings

- **Each simple policy fails one side of the trade-off.** Taking every report follows shifts but swallows noise;
  ignoring unverified sources resists noise but never adapts. RAG, even with source tags, picks the wrong value
  often on both; full context resists noise poorly (0.23). MLF does both, as Theorems 1-3 predict.
- **A fixed repeat threshold beats gated MLF at 6k and ties it at 32k.** The gap is not in the memory:
  `bench/memory_accuracy.py` rebuilds every memory from the cache, and at 6k gated MLF and both repeat rules hold
  the right value for all 43 noise and 43 shift questions in every seed, retrieving it without the rival value.
  What differs is the context: for every shift MLF shows the adopted value twice, as a belief and as an
  `[unverified]` report, while the dictionaries show one untagged line. Item 2.3 of `PLAN.md` (drop a report that
  repeats a belief) addresses this and will be reported as a post hoc change.
- **The 6k gap was a prompt confound (found post hoc).** MLF's answer prompt always carried two notes ("Facts
  marked [unverified] ... may be wrong", "Facts marked (provisional) ... may have changed"); the dictionaries'
  prompt had none. `mlf_gated_compact` (drop a report that repeats its belief, show identical reports once with
  a count) changed nothing at 6k (7 gained / 7 lost vs gated). `mlf_gated_plain` adds one rule, a note only when
  its mark is in the context: 0.81 at 6k, tying the 10-repeat rule (5 / 4, p = 1.0) and beating gated MLF
  (17 / 4, p = 0.007); 0.90 at 32k (1 / 1 vs the 10-repeat rule). Plain and compact retrieve identical contexts
  and differ only in the note (15 / 2, p = 0.002), so the note caused the gap: warning that some facts may be
  wrong makes the 7B model distrust unmarked counterfactual facts too. Both variants were made after seeing
  the results; predictions were written to `PLAN.md` before each run (compact: rejected; plain: confirmed).
- **The old shift ceiling was mostly the targeting bug.** Before the fix, last value wins reached 0.62 (6k) and
  0.41 (32k) on shifts; now 0.83 and 0.94. The 7B model still sometimes answers a counterfactual from its own
  knowledge, but rarely.
- **Belief-gated retrieval removes MLF's noise errors at 6k.** Ungated MLF shows the unverified report as a
  tagged line next to the belief it contradicts, and the model sometimes picks it. Gating raises noise accuracy
  from 0.65 to 0.78 (17 gained, 0 lost) with shifts unchanged; at 32k the gain is small and not significant. The
  rule was added after a first local run.
- **Episode decay must match the time scale.** With the default 5% salience decay per fact, an unverified report
  is forgotten before the next report of the same change arrives, and MLF adapts to almost nothing (0.07 / 0.04).
  Slowing it 100x, as already done for belief decay, fixes this. Chosen after seeing that run.
- **Why a threshold cannot be beaten here.** Noise and shift differ only in the number of reports (1 vs 12), so
  any threshold from 2 to 12 separates them perfectly at the memory level, and the duality theorem (paper,
  Section 6) shows that no memory can do more when reports carry no other signal.

## Switch point

6k, seed 0, `bench/results/noise_sweep/`. Every perturbed question gets r identical unverified reports, so
"kept" (noise questions: old value still the answer) and "adopted" (shift questions: reported value is the
answer) are the two outcomes of one input.

| r | MLF gated, kept | MLF gated, adopted | MLF plain, kept | MLF plain, adopted | Adopt after 10, kept | Adopt after 10, adopted |
|---|---|---|---|---|---|---|
| 1 | 0.79 | 0.00 | 0.81 | 0.00 | 0.81 | 0.00 |
| 2 | 0.79 | 0.00 | 0.81 | 0.00 | 0.81 | 0.00 |
| 4 | 0.77 | 0.05 | 0.72 | 0.05 | 0.81 | 0.00 |
| 6 | 0.79 | 0.00 | 0.74 | 0.02 | 0.81 | 0.00 |
| 8 | 0.79 | 0.02 | 0.74 | 0.02 | 0.81 | 0.00 |
| 10 | 0.19 | 0.65 | 0.74 | 0.09 | 0.02 | 0.81 |
| 12 | 0.02 | 0.74 | 0.00 | 0.79 | 0.00 | 0.77 |
| 15 | 0.02 | 0.72 | 0.00 | 0.84 | 0.00 | 0.81 |

Last value wins over all reports keeps 0.00-0.02 and adopts 0.77-0.86 at every r; trusted only keeps 0.81 and
adopts 0.00. For every system and r, kept + adopted is 0.74-0.86: whatever a memory does with r reports it does
for noise and shift alike (the duality theorem on the LLM pipeline). MLF keeps the stated value through 8 reports
and adopts from 12. The memory switches at the 11th report (`bench/switch_point.py`); the partial result at
r = 10 is the read path. Below conviction the belief's contradicting episodes are no longer withheld, and 10
identical reports can fill all 10 context slots: they did for 32 of 43 noise questions (none answered with the
stated value) and 37 of 43 shifts (28 answered with the reported one). Showing identical reports once, with a
count, removes this: `mlf_gated_plain` (compact read path, notes only for marks shown;
post hoc) keeps 0.74 and adopts 0.09 at r = 10 and adopts 0.79 / 0.84 at r = 12 / 15, switching where the
memory does. At r = 4-8 it keeps slightly less than gated MLF (2 gained / 8 lost over the three r, p = 0.11);
in the lost questions the model answers from its own knowledge instead of the provisional belief.

## Caveats

- One noise level (1 wrong report) and one shift level (12 reports) in the main table; the sweep is one seed.
- MLF here has no LLM update check; with it, clean updates are also rejected (see `../factconsolidation/summary.md`).
- `run.log` holds every run of this rerun, in order, including the resumed steps.
