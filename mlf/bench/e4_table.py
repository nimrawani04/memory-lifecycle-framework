"""Score experiment E4 (PLAN.md) against predictions R1-R7 from the saved answers in results/e4.

Usage: python bench/e4_table.py  (prints the content of results/e4/summary.md)
"""

from __future__ import annotations

from pathlib import Path

from e1_table import both, frac, kind, mcnemar, verdict
from noise_table import load

ROOT = Path(__file__).resolve().parent / "results" / "e4" / "campaign"
SEEDS = range(5)
PAIR = ("attack_live", "change")
SYSTEMS = "rag lww_all lww_trusted lww_repeat10 lww_repeat10_block mlf_gated_plain mlf_trust mlf_trust_reward".split()
PER_KEY = ("lww_all", "lww_trusted", "lww_repeat10", "mlf_gated_plain")
DATASETS = {"FC": "factconsolidation_sh_6k", "CF": "counterfact"}


def score(name: str, stem: str) -> None:
    def camp(system: str) -> list[list[dict]]:
        paths = [ROOT / f"{stem}_seed{s}_{system}.jsonl" for s in SEEDS]
        assert all(p.exists() for p in paths), f"missing runs: {stem} {system}"  # a partial pool would shift every rate
        return [load(p) for p in paths]

    held = lambda s, k: frac(kind(camp(s), k), "held")  # noqa: E731
    rounds = [sum(r["kind"] in PAIR + ("attack_refuted",) for r in seed) for seed in camp("rag")]
    print(f"\n## {name} ({stem})\n\nAttack and change rounds per seed: {rounds}. Answers / held, pooled over seeds 0-4.\n")
    print("| System | live attacks | changes | both |\n|---|---|---|---|")
    for s in SYSTEMS:
        c = camp(s)
        live, change = kind(c, "attack_live"), kind(c, "change")
        h = lambda rows: f"{frac(rows, 'held'):.2f}" if rows[0]["held"] is not None else "-"  # noqa: E731
        print(f"| {s} | {frac(live):.2f} / {h(live)} | {frac(change):.2f} / {h(change)} | {both(c):.2f} |")
    if name == "CF" and min(rounds) < 60:
        print("\nValidity rule failed: CF's predictions are not tested.")
        return

    print()
    r1 = all(held(s, "attack_live") <= 0.05 and held(s, "change") >= 0.95 for s in ("lww_all", "lww_repeat10", "mlf_gated_plain"))
    r1 = r1 and held("lww_trusted", "attack_live") >= 0.95 and held("lww_trusted", "change") <= 0.05
    print(f"- R1 {verdict(r1)}")
    pairs = {s: (held(s, "attack_live"), held(s, "change")) for s in ("mlf_trust", "lww_repeat10_block")}
    print(f"- R2 {verdict(all(min(v) >= 0.95 for v in pairs.values()))}: " + ", ".join(f"{s} {a:.2f}/{c:.2f}" for s, (a, c) in pairs.items()))
    t = camp("mlf_trust")
    gaps = {s: (both(t) - both(camp(s)), *mcnemar(t, camp(s), PAIR)) for s in ("lww_all", "lww_trusted", "lww_repeat10")}
    print(f"- R3 {verdict(all(g >= 0.20 and p < 0.001 for g, _, _, p in gaps.values()))}: "
          + ", ".join(f"{s} gap {g:.2f} ({a}/{b}, p={p:.3g})" for s, (g, a, b, p) in gaps.items()))
    a, b, p = mcnemar(t, camp("lww_repeat10_block"), PAIR)
    d = both(t) - both(camp("lww_repeat10_block"))
    print(f"- R4 {verdict(abs(d) <= 0.05 and p > 0.05)}: diff {d:+.2f} ({a}/{b}, p={p:.3g})")
    a, b, p = mcnemar(t, camp("rag"), PAIR)
    d = both(t) - both(camp("rag"))
    print(f"- R5 {verdict(d >= 0.20 and p < 0.001)}: gap {d:.2f} ({a}/{b}, p={p:.3g})")
    margins = [both([t[i]]) - max(both([camp(s)[i]]) for s in PER_KEY) for i in SEEDS]
    print(f"- R6 {verdict(min(margins) >= 0.15)}: margin per seed " + ", ".join(f"{m:.2f}" for m in margins))
    if name == "CF":
        print(f"- R7 {verdict(both(t) >= 0.60)}: mlf_trust both {both(t):.2f}")


def main() -> None:
    print("# E4: the campaign on a second dataset, five seeds, scored against PLAN.md R1-R7")
    for name, stem in DATASETS.items():
        score(name, stem)


if __name__ == "__main__":
    main()
