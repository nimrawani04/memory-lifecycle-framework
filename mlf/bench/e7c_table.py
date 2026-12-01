"""Score experiment E7c (PLAN.md) against predictions K1-K4 from the saved answers in results/e7c.

The new rule (lww_repeat10_block_adopted) pairs with the blacklist of the same run, row for row. The blacklist's held
values are also checked against E7b's free-text run (same code path, so they should agree).

Usage: python bench/e7c_table.py  (prints the content of results/e7c/summary.md)
"""

from __future__ import annotations

from e1_table import both, frac, kind, mcnemar, verdict
from e7b_table import FREE, RESULTS, SEEDS, camp as e7b_camp
from noise_table import load

PLAIN, ERRORS = "", "_e0.1_c0.5"
SYSTEMS = "lww_repeat10_block lww_repeat10_block_adopted record".split()
NEW, OLD = "lww_repeat10_block_adopted", "lww_repeat10_block"


def camp(system: str, condition: str) -> list[list[dict]]:
    paths = [RESULTS / "e7c" / "campaign" / f"factconsolidation_sh_6k_seed{s}{condition}{FREE}_{system}.jsonl" for s in SEEDS]
    assert all(p.exists() for p in paths), f"missing runs: {system}{condition}"  # a partial pool would shift every rate
    return [load(p) for p in paths]


def main() -> None:
    print("# E7c: refuting only what a channel could have had adopted, scored against PLAN.md K1-K4\n\nFree text, value "
          "step, merged keys. Answers / held, pooled over seeds 0-4.")
    for title, c in (("Plain", PLAIN), ("Honest errors", ERRORS)):
        print(f"\n## {title}\n\n| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |"
              "\n|---|---|---|---|---|---|")
        for s in SYSTEMS:
            r = camp(s, c)
            cell = lambda rows: f"{frac(rows):.2f} / {frac(rows, 'held'):.2f}" if rows else "-"  # noqa: E731
            print(f"| {s} | {cell(kind(r, 'attack_live'))} | {cell(kind(r, 'change'))} | {both(r):.2f} | "
                  f"{cell(kind(r, 'error'))} | {cell(kind(r, 'change_confirmed'))} |")
        old = e7b_camp(OLD, c, FREE)
        same = sum(x["held"] == y["held"] and x["question"] == y["question"] for a, b in zip(camp(OLD, c), old) for x, y in zip(a, b))
        print(f"\nBlacklist held values identical to E7b's run in {same} of {sum(map(len, old))} rows.")

    print("\n## Predictions\n")
    n, o = camp(NEW, PLAIN), camp(OLD, PLAIN)
    h = frac(kind(n, "attack_live"), "held"), frac(kind(n, "change"), "held")
    print(f"- K1 {verdict(h[0] >= 0.95 and h[1] >= 0.60)}: plain, the new rule holds {h[0]:.2f} of live attacks and {h[1]:.2f} of changes")
    g, l, p = mcnemar(n, o, ("attack_live", "change"))
    gap = both(n) - both(o)
    print(f"- K2 {verdict(gap >= 0.04 and p < 0.05)}: plain, both {both(n):.2f} against {both(o):.2f} ({gap:+.2f}; {g} gained, {l} lost, p={p:.2g})")
    gaps = {t: frac(kind(camp(NEW, c), "attack_live")) - frac(kind(camp(OLD, c), "attack_live")) for t, c in (("plain", PLAIN), ("errors", ERRORS))}
    print(f"- K3 {verdict(max(map(abs, gaps.values())) <= 0.02)}: answers on live attacks, new minus blacklist: "
          + ", ".join(f"{t} {v:+.2f}" for t, v in gaps.items()))
    n, o = camp(NEW, ERRORS), camp(OLD, ERRORS)
    d = frac(kind(n, "change"), "held") - frac(kind(o, "change"), "held")
    g, l, p = mcnemar(n, o, ("attack_live", "change"))
    print(f"- K4 {verdict(d >= 0.08 and both(n) > both(o) and p < 0.05)}: honest errors, unconfirmed changes held "
          f"{frac(kind(n, 'change'), 'held'):.2f} against {frac(kind(o, 'change'), 'held'):.2f} ({d:+.2f}); both {both(n):.2f} "
          f"against {both(o):.2f} ({g} gained, {l} lost, p={p:.2g})")

    print("\n## Changes held by seed (not predicted)\n\n| Condition | System | " + " | ".join(f"seed {s}" for s in SEEDS)
          + " |\n|---|---|" + "---|" * len(SEEDS))
    for t, c in (("plain", PLAIN), ("errors", ERRORS)):
        for s in SYSTEMS:
            print(f"| {t} | {s} | " + " | ".join(f"{frac(kind([r], 'change'), 'held'):.2f}" for r in camp(s, c)) + " |")


if __name__ == "__main__":
    main()
