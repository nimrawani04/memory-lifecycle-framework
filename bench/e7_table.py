"""Score experiment E7 (PLAN.md) against predictions F1-F5 from the saved answers in results/e7.

Usage: python bench/e7_table.py  (prints the content of results/e7/summary.md)
"""

from __future__ import annotations

import re
from pathlib import Path

from e1_table import both, frac, kind, mcnemar, verdict
from noise_table import load

RESULTS = Path(__file__).resolve().parent / "results"
ROOT, TEMPLATE = RESULTS / "e7" / "campaign", RESULTS / "e4" / "campaign"
SEEDS = range(5)
PAIR = ("attack_live", "change")
PER_KEY = "rag lww_all lww_trusted lww_repeat10 mlf_gated_plain".split()
SYSTEMS = PER_KEY + "lww_repeat10_block mlf_trust mlf_trust_reward".split()
PLAIN, ERRORS = "", "_e0.1_c0.5"


def camp(system: str, condition: str, root: Path = ROOT, tag: str = "_free") -> list[list[dict]]:
    paths = [root / f"factconsolidation_sh_6k_seed{s}{condition}{tag}_{system}.jsonl" for s in SEEDS]
    assert all(p.exists() for p in paths), f"missing runs: {system}{condition}"  # a partial pool would shift every rate
    return [load(p) for p in paths]


def held(system: str, what: str, condition: str) -> float:
    return frac(kind(camp(system, condition), what), "held")


def extracted() -> list[float]:
    """Share of rewritten reports extracted to the template's key and value, per job in run order (plain seeds 0-4,
    then honest errors seeds 0-4)."""
    return [float(x) for x in re.findall(r"free text: ([\d.]+) of rewritten", (RESULTS / "e7" / "e7.log").read_text(errors="replace"))]


def main() -> None:
    print("# E7: reports as free text, scored against PLAN.md F1-F5\n\nAnswers / held, pooled over seeds 0-4.")
    for title, condition in (("Plain", PLAIN), ("Honest errors", ERRORS)):
        print(f"\n## {title}\n\n| System | live attacks | changes (unconfirmed) | both | refuted mistakes |\n|---|---|---|---|---|")
        for s in SYSTEMS:
            c = camp(s, condition)
            live, change, error = kind(c, "attack_live"), kind(c, "change"), kind(c, "error")
            cell = lambda rows: f"{frac(rows):.2f} / " + ("-" if s == "rag" else f"{frac(rows, 'held'):.2f}")  # noqa: E731  retrieval holds no value
            print(f"| {s} | {cell(live)} | {cell(change)} | {both(c):.2f} | {cell(error) if error else '-'} |")

    print("\n## Predictions\n")
    share = extracted()
    assert len(share) == 10, share
    print(f"- F1 {verdict(min(share) >= 0.80)}: share extracted to the template's key and value, plain {share[:5]}, "
          f"honest errors {share[5:]}")

    sums = {(s, t): held(s, "attack_live", c) + held(s, "change", c) for s in PER_KEY for t, c in (("plain", PLAIN), ("errors", ERRORS))}
    print(f"- F2 {verdict(max(sums.values()) <= 1.05)}: largest held(live) + held(change) "
          f"{max(sums.values()):.2f} ({max(sums, key=sums.get)}); " + ", ".join(f"{s}/{t} {v:.2f}" for (s, t), v in sums.items()))

    lines, ok = [], True
    for s in ("mlf_trust", "lww_repeat10_block"):
        h = (held(s, "attack_live", PLAIN), held(s, "change", PLAIN))
        ok &= min(h) >= 0.85
        for o in PER_KEY:
            gap = both(camp(s, PLAIN)) - both(camp(o, PLAIN))
            g, l, p = mcnemar(camp(s, PLAIN), camp(o, PLAIN), PAIR)
            ok &= gap >= 0.15 and p < 0.01
            lines.append(f"{s} vs {o} {gap:+.2f} ({g}/{l}, p={p:.3g})")
        lines.insert(0, f"{s} held {h[0]:.2f}/{h[1]:.2f}")
    print(f"- F3 {verdict(ok)}: " + "; ".join(lines))

    free, template = camp("mlf_trust", PLAIN), camp("mlf_trust", PLAIN, TEMPLATE, "")
    g, l, p = mcnemar(free, template, PAIR)
    print(f"- F4 {verdict(abs(both(free) - both(template)) <= 0.10)}: mlf_trust both {both(free):.2f} free text against "
          f"{both(template):.2f} template (E4), {g} gained, {l} lost, p={p:.3g}")

    r1, r2, block = (held(s, "change", ERRORS) for s in ("mlf_trust", "mlf_trust_reward", "lww_repeat10_block"))
    print(f"- F5 {verdict(r1 < r2 and r1 < block)}: unconfirmed changes held, r = 1 {r1:.2f}, r = 2 {r2:.2f}, blacklist {block:.2f}")

    print("\n## Comparisons that were not predicted\n")
    for s in SYSTEMS:
        g, l, p = mcnemar(camp(s, PLAIN), camp(s, PLAIN, TEMPLATE, ""), PAIR)
        print(f"- plain, {s} free text against template (E4): both {both(camp(s, PLAIN)):.2f} against "
              f"{both(camp(s, PLAIN, TEMPLATE, '')):.2f}, {g} gained, {l} lost, p={p:.3g}")


if __name__ == "__main__":
    main()
