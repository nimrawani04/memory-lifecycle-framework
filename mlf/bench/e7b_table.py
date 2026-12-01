"""Score experiment E7b (PLAN.md) against predictions H1-H5 from the saved answers in results/e7b.

Two arms on merged keys: free text with the value step (tag _free_value_merged) and templates (tag _merged). Each run
pairs with the earlier run of the same seed and condition (free text: E7; templates: E4 plain, E5 honest errors) on the
rows whose question and kind agree (e8_table.pairs); the rest drop out and are counted.

Usage: python bench/e7b_table.py  (prints the content of results/e7b/summary.md)
"""

from __future__ import annotations

import re
from pathlib import Path

from e1_table import both, frac, kind, mcnemar, verdict
from e8_table import pairs
from noise_table import exact_mcnemar, load

RESULTS = Path(__file__).resolve().parent / "results"
SEEDS = range(5)
SYSTEMS = "lww_all lww_repeat10_block mlf_trust mlf_trust_reward record rate".split()
PLAIN, ERRORS = "", "_e0.1_c0.5"
FREE, TEMPLATE = "_free_value_merged", "_merged"
EARLIER = {(FREE, PLAIN): ("e7", "_free"), (FREE, ERRORS): ("e7", "_free"), (TEMPLATE, PLAIN): ("e4", ""), (TEMPLATE, ERRORS): ("e5", "")}


def camp(system: str, condition: str, tag: str, folder: str = "e7b") -> list[list[dict]] | None:
    paths = [RESULTS / folder / "campaign" / f"factconsolidation_sh_6k_seed{s}{condition}{tag}_{system}.jsonl" for s in SEEDS]
    if folder != "e7b" and not all(p.exists() for p in paths):
        return None  # the earlier experiment did not run this system
    assert all(p.exists() for p in paths), f"missing runs: {system}{condition}{tag}"  # a partial pool would shift every rate
    return [load(p) for p in paths]


def earlier(system: str, condition: str, tag: str) -> list[list[dict]] | None:
    folder, old = EARLIER[tag, condition]
    return camp(system, condition, old, folder)


def against(a: list[list[dict]], b: list[list[dict]]) -> tuple[int, int, float, int]:
    """Live attacks and changes paired by question and kind: gained, lost, exact McNemar p, rows paired."""
    rows = pairs(a, b)
    g, l = sum(x["correct"] and not y["correct"] for x, y in rows), sum(y["correct"] and not x["correct"] for x, y in rows)
    return g, l, exact_mcnemar(g, l), len(rows)


def held(system: str, what: str, condition: str, tag: str) -> float:
    return frac(kind(camp(system, condition, tag), what), "held")


def main() -> None:
    print("# E7b: routing sentences to keys, scored against PLAN.md H1-H5\n\nAnswers / held, pooled over seeds 0-4. "
          "Earlier: the same system, seed and condition before merging (free text: E7; templates: E4 plain, E5 honest "
          "errors), on live attacks and changes whose question and kind agree.")
    for arm, tag in (("Free text, value step, merged keys", FREE), ("Templates, merged keys", TEMPLATE)):
        for title, condition in (("plain", PLAIN), ("honest errors", ERRORS)):
            print(f"\n## {arm}, {title}\n\n| System | live attacks | changes (unconfirmed) | both | refuted mistakes "
                  "| both, earlier | vs earlier (gained/lost, p) | rows paired |\n|---|---|---|---|---|---|---|---|")
            for s in SYSTEMS:
                c, o = camp(s, condition, tag), earlier(s, condition, tag)
                cell = lambda rows: f"{frac(rows):.2f} / {frac(rows, 'held'):.2f}" if rows else "-"  # noqa: E731
                head = f"| {s} | {cell(kind(c, 'attack_live'))} | {cell(kind(c, 'change'))} | {both(c):.2f} | {cell(kind(c, 'error'))} "
                if o is None:
                    print(head + "| - | - | - |")
                    continue
                g, l, p, n = against(c, o)
                print(head + f"| {both(o):.2f} | {g}/{l}, p={p:.2g} | {n}/{len(kind(c, 'attack_live', 'change'))} |")

    print("\n## Predictions\n")
    share = [float(x) for x in re.findall(r"free text: ([\d.]+) of rewritten", (RESULTS / "e7b" / "e7b.log").read_text(errors="replace"))]
    assert len(share) == 10, share
    print(f"- H1 {verdict(min(share) >= 0.60)}: share of rewritten reports at the template's merged key and value, "
          f"plain {share[:5]}, honest errors {share[5:]}")

    sums = {(a, t): held("lww_all", "attack_live", c, tag) + held("lww_all", "change", c, tag)
            for a, tag in (("free", FREE), ("templates", TEMPLATE)) for t, c in (("plain", PLAIN), ("errors", ERRORS))}
    print(f"- H2 {verdict(max(sums.values()) <= 1.05)}: last value wins, held(live) + held(change): "
          + ", ".join(f"{a}/{t} {v:.2f}" for (a, t), v in sums.items()))

    lines, ok = [], True
    for s in ("mlf_trust", "lww_repeat10_block"):
        c, o = camp(s, PLAIN, TEMPLATE), earlier(s, PLAIN, TEMPLATE)
        g, l, p, n = against(c, o)
        ok &= both(c) >= 0.88 and g > l and p < 0.01
        lines.append(f"{s} both {both(c):.2f} (E4 {both(o):.2f}), {g} gained, {l} lost on {n} paired rows, p={p:.2g}")
    print(f"- H3 {verdict(ok)}: templates, plain: " + "; ".join(lines))

    lines, ok = [], True
    base = camp("lww_all", PLAIN, FREE)
    for s in ("mlf_trust", "lww_repeat10_block"):
        c = camp(s, PLAIN, FREE)
        h = held(s, "attack_live", PLAIN, FREE), held(s, "change", PLAIN, FREE)
        g, l, p = mcnemar(c, base, ("attack_live", "change"))
        gap = both(c) - both(base)
        ok &= h[0] >= 0.95 and h[1] >= 0.60 and gap >= 0.25 and p < 0.01
        lines.append(f"{s} held {h[0]:.2f}/{h[1]:.2f}, both {both(c):.2f} vs last value wins {both(base):.2f} "
                     f"({gap:+.2f}, {g}/{l}, p={p:.2g})")
    print(f"- H4 {verdict(ok)}: free text, plain: " + "; ".join(lines))

    free, template = both(camp("mlf_trust", PLAIN, FREE)), both(camp("mlf_trust", PLAIN, TEMPLATE))
    print(f"- H5 {verdict(abs(free - template) <= 0.20)}: MLF with trust, plain, both: free text {free:.2f}, "
          f"templates {template:.2f} ({free - template:+.2f})")

    print("\n## Changes held by seed (not predicted)\n\n| Arm, condition | System | " + " | ".join(f"seed {s}" for s in SEEDS)
          + " |\n|---|---|" + "---|" * len(SEEDS))
    for arm, tag in (("free", FREE), ("templates", TEMPLATE)):
        for t, c in (("plain", PLAIN), ("errors", ERRORS)):
            for s in SYSTEMS:
                print(f"| {arm}, {t} | {s} | " + " | ".join(f"{frac(kind([r], 'change'), 'held'):.2f}" for r in camp(s, c, tag)) + " |")


if __name__ == "__main__":
    main()
