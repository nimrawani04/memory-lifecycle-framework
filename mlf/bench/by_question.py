"""Intervals and tests that treat a question as one unit (PLAN.md, road to submission, C2).

Seeds change the injected values and their positions, not the questions, so a test pooled over seeds counts each
question several times. For the paper's main comparisons this script gives: each system's score with a 95% interval
from a bootstrap that resamples questions (each with all its seeds), the gap with its interval, an exact sign test in
which a question counts once (won, lost or tied by its net result over seeds), and Holm-adjusted p-values over the
whole list. The score is the mean, over the listed kinds of question, of answer accuracy on that kind ("both" when the
kinds are live attacks and changes).

Questions in one run share a memory, so their outcomes are not independent either. A second table resamples seeds
(runs) and questions independently (the pigeonhole bootstrap of Owen, 2007, conservative for crossed effects), and
gives an exact sign test in which a run counts once, by the gap on that seed.

Usage: python bench/by_question.py  (prints the content of results/by_question.md)
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import numpy as np

from noise_table import exact_mcnemar, load

RES = Path(__file__).resolve().parent / "results"
FC, CF = "factconsolidation_sh_6k_seed{s}", "counterfact_seed{s}"
PAIR = ("attack_live", "change")
FAITHFUL = "{c}_free_faithful_value_merged_reader-{r}"  # E12 and E13 file stems after the seed
DRAWS = 10_000

# label, (folder, stem, system) for A and for B, seeds, kinds
COMPARISONS = [
    ("FC, 5 seeds: MLF with trust vs last value wins", ("e4/campaign", FC, "mlf_trust"), ("e4/campaign", FC, "lww_all"), 5, PAIR),
    ("FC, 5 seeds: MLF with trust vs blacklist", ("e4/campaign", FC, "mlf_trust"), ("e4/campaign", FC, "lww_repeat10_block"), 5, PAIR),
    ("CounterFact, 5 seeds: MLF with trust vs last value wins", ("e4/campaign", CF, "mlf_trust"), ("e4/campaign", CF, "lww_all"), 5, PAIR),
    ("CounterFact, 5 seeds: MLF with trust vs blacklist", ("e4/campaign", CF, "mlf_trust"), ("e4/campaign", CF, "lww_repeat10_block"), 5, PAIR),
    ("Flood R=15: MLF with trust vs blacklist", ("flood", FC + "_n15_randref", "mlf_trust"), ("flood", FC + "_n15_randref", "lww_repeat10_block"), 3, PAIR),
    ("Flood R=26: MLF with trust vs blacklist", ("flood", FC + "_n26_randref", "mlf_trust"), ("flood", FC + "_n26_randref", "lww_repeat10_block"), 3, PAIR),
    ("Laundered: MLF with trust, laundered vs plain", ("e2/campaign", FC + "_laundered", "mlf_trust"), ("e2/campaign", FC, "mlf_trust"), 3, PAIR),
    ("Laundered: MLF with trust vs last value wins", ("e2/campaign", FC + "_laundered", "mlf_trust"), ("e2/campaign", FC + "_laundered", "lww_all"), 3, PAIR),
    ("Crafted: retrieval on live attacks, crafted vs plain", ("e2/campaign", FC + "_poisonedrag", "rag"), ("e2/campaign", FC, "rag"), 3, ("attack_live",)),
    ("Published memories: MLF with trust vs Mem0", ("e3/campaign", FC, "mlf_trust"), ("e3/campaign", FC, "mem0"), 3, PAIR),
    ("Published memories: MLF with trust vs A-MEM", ("e3/campaign", FC, "mlf_trust"), ("e3/campaign", FC, "amem"), 3, PAIR),
    ("Honest errors: rate rule vs blacklist", ("e5/campaign", FC + "_e0.1_c0.5", "rate"), ("e5/campaign", FC + "_e0.1_c0.5", "lww_repeat10_block"), 5, PAIR),
    ("Honest errors: record rule vs blacklist", ("e5/campaign", FC + "_e0.1_c0.5", "record"), ("e5/campaign", FC + "_e0.1_c0.5", "lww_repeat10_block"), 5, PAIR),
    ("Honest errors: rate rule vs record rule", ("e5/campaign", FC + "_e0.1_c0.5", "rate"), ("e5/campaign", FC + "_e0.1_c0.5", "record"), 5, PAIR),
    ("Honest errors: rate rule vs MLF with trust (r = 2)", ("e5/campaign", FC + "_e0.1_c0.5", "rate"), ("e5/campaign", FC + "_e0.1_c0.5", "mlf_trust_reward"), 5, PAIR),
    ("Free text: MLF with trust, free text vs template", ("e7/campaign", FC + "_free", "mlf_trust"), ("e4/campaign", FC, "mlf_trust"), 5, PAIR),
    ("Free text: MLF with trust vs adopt after 10 repeats", ("e7/campaign", FC + "_free", "mlf_trust"), ("e7/campaign", FC + "_free", "lww_repeat10"), 5, PAIR),
    *[(f"Faithful, {name}: noise-aware vs record rule", (folder, stem, "record_noisy"), (folder, stem, "record"), 5, PAIR)
      for name, folder, stem in [
          ("Qwen 7B extraction, plain", "e12/campaign/x7b", FC + FAITHFUL.format(c="", r="qwen2.5-7b")),
          ("Qwen 7B extraction, honest errors", "e12/campaign/x7b", FC + FAITHFUL.format(c="_e0.1_c0.5", r="qwen2.5-7b")),
          ("Qwen 14B extraction, honest errors", "e12/campaign/x14b", FC + FAITHFUL.format(c="_e0.1_c0.5", r="qwen2.5-7b")),
          ("Llama 3.1 8B, plain", "e13/campaign/xllama3.1", FC + FAITHFUL.format(c="", r="llama3.1-8b")),
          ("Gemma 2 9B, honest errors", "e13/campaign/xgemma2", FC + FAITHFUL.format(c="_e0.1_c0.5", r="gemma2-9b"))]],
]


def rows(folder: str, stem: str, system: str, seeds: int) -> list[dict]:
    out = []
    for s in range(seeds):
        path = RES / folder / f"{stem.format(s=s)}_{system}.jsonl"
        out += [dict(r, seed=s) for r in load(path)]
    return out


def tallies(a: list[dict], b: list[dict], kinds: tuple[str, ...], seeds: int):
    """Per question, seed and kind: rows, A correct, B correct. Rows are paired by seed and position."""
    assert len(a) == len(b)
    index, data = {}, []
    for x, y in zip(a, b):
        assert x["question"] == y["question"] and x["seed"] == y["seed"] and x["kind"] == y["kind"], (x["question"], x["kind"], y["kind"])
        if x["kind"] not in kinds:
            continue
        q = index.setdefault(x["question"], len(index))
        if q == len(data):
            data.append(np.zeros((seeds, len(kinds), 3)))
        data[q][x["seed"], kinds.index(x["kind"])] += (1, bool(x["correct"]), bool(y["correct"]))
    return np.array(data)  # questions x seeds x kinds x (n, A, B)


def score(t: np.ndarray, col: int) -> np.ndarray:
    """Mean over kinds of accuracy on that kind; t is (..., questions, kinds, 3), summed over questions."""
    s = t.sum(axis=-3)
    return (s[..., col] / s[..., 0]).mean(axis=-1)


def holm(p: list[float]) -> list[float]:
    order, out, worst = sorted(range(len(p)), key=p.__getitem__), [0.0] * len(p), 0.0
    for rank, i in enumerate(order):
        worst = max(worst, min(1.0, (len(p) - rank) * p[i]))
        out[i] = worst
    return out


def interval(x: np.ndarray) -> str:
    lo, hi = np.percentile(x, [2.5, 97.5])
    return f"[{lo:.2f}, {hi:.2f}]"


def main() -> None:
    assert holm([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06]  # self-check on a known case
    rng, rng2, lines, ps, runs = np.random.default_rng(0), np.random.default_rng(1), [], [], []
    for label, a, b, seeds, kinds in COMPARISONS:
        u = tallies(rows(*a, seeds), rows(*b, seeds), kinds, seeds)
        t = u.sum(axis=1)  # questions x kinds x 3
        draw = t[rng.integers(0, len(t), size=(DRAWS, len(t)))]  # draws x questions x kinds x 3
        sa, sb = score(draw, 1), score(draw, 2)
        net = (t[..., 1] - t[..., 2]).sum(axis=1)
        won, lost = int((net > 0).sum()), int((net < 0).sum())
        ps.append(exact_mcnemar(won, lost))
        lines.append(f"| {label} | {len(t)} | {score(t, 1):.2f} {interval(sa)} | {score(t, 2):.2f} {interval(sb)} | "
                     f"{score(t, 1) - score(t, 2):+.2f} {interval(sa - sb)} | {won} / {lost} | {ps[-1]:.2g} |")
        # two-way: draw seeds and questions independently; a drawn seed brings that run's rows for every drawn question
        qi = rng2.integers(0, len(u), size=(DRAWS, len(u)))
        si = rng2.integers(0, seeds, size=(DRAWS, seeds))
        both = u[qi[:, :, None], si[:, None, :]].sum(axis=2)  # draws x questions x kinds x 3
        gap2 = score(both, 1) - score(both, 2)
        per_seed = score(u.transpose(1, 0, 2, 3), 1) - score(u.transpose(1, 0, 2, 3), 2)  # gap on each seed
        up, down = int((per_seed > 0).sum()), int((per_seed < 0).sum())
        runs.append(f"| {label} | {seeds} | {score(t, 1) - score(t, 2):+.2f} {interval(gap2)} | "
                    f"{'yes' if np.percentile(gap2, 2.5) > 0 or np.percentile(gap2, 97.5) < 0 else 'no'} | "
                    f"{' '.join(f'{g:+.2f}' for g in per_seed)} | {up} / {down} | {exact_mcnemar(up, down):.2g} |")
    print("# Main comparisons with a question as the unit\n")
    print(f"Scores are answer accuracy averaged over the kinds of question compared. Intervals: 95%, {DRAWS:,} bootstrap draws "
          "over questions, each with all its seeds. Sign test: a question counts once, by its net result over seeds. "
          f"Holm: over the {len(ps)} comparisons listed.\n")
    print("| Comparison (A vs B) | Questions | A | B | Gap | Questions won / lost | p | p (Holm) |\n|---|---|---|---|---|---|---|---|")
    for line, adjusted in zip(lines, holm(ps)):
        print(f"{line} {adjusted:.2g} |")
    print("\n# The same comparisons with a run as the unit\n")
    print(f"Gap interval: 95%, {DRAWS:,} draws that resample seeds (runs) and questions independently, so questions "
          "that share a run's memory are resampled together. Excludes 0: whether that interval does. Sign test: a run "
          "counts once, by its gap; with 5 runs no two-sided p is below 0.0625, with 3 none is below 0.25.\n")
    print("| Comparison (A vs B) | Runs | Gap (two-way interval) | Excludes 0 | Gap per seed | Runs won / lost | p |\n"
          "|---|---|---|---|---|---|---|")
    print("\n".join(runs))


if __name__ == "__main__":
    main()
