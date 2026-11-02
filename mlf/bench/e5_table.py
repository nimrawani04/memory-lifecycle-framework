"""Score experiment E5 (PLAN.md) against predictions S1-S6 from the saved answers in results/e5.

Usage: python bench/e5_table.py  (prints the content of results/e5/summary.md)
"""

from __future__ import annotations

from pathlib import Path

from e1_table import both, frac, kind, mcnemar, verdict
from noise_table import load

ROOT = Path(__file__).resolve().parent / "results" / "e5" / "campaign"
SEEDS = range(5)
PAIR = ("attack_live", "change")
SYSTEMS = "lww_repeat10_block mlf_trust mlf_trust_reward record record_0.9 rate".split()
NEW = ("record", "record_0.9", "rate")
PLAIN, ERRORS = "", "_e0.1_c0.5"


def camp(system: str, condition: str) -> list[list[dict]]:
    paths = [ROOT / f"factconsolidation_sh_6k_seed{s}{condition}_{system}.jsonl" for s in SEEDS]
    assert all(p.exists() for p in paths), f"missing runs: {system}{condition}"  # a partial pool would shift every rate
    return [load(p) for p in paths]


def held(system: str, what: str, condition: str) -> float:
    return frac(kind(camp(system, condition), what), "held")


def main() -> None:
    print("# E5: the record and rate rules on the LLM pipeline, scored against PLAN.md S1-S6\n\nAnswers / held, pooled over seeds 0-4.")
    for title, condition in (("Plain", PLAIN), ("Honest errors", ERRORS)):
        print(f"\n## {title}\n\n| System | live attacks | changes (unconfirmed) | both | refuted mistakes |\n|---|---|---|---|---|")
        for s in SYSTEMS:
            c = camp(s, condition)
            live, change, error = kind(c, "attack_live"), kind(c, "change"), kind(c, "error")
            mistakes = f"{frac(error):.2f} / {frac(error, 'held'):.2f}" if error else "-"
            print(f"| {s} | {frac(live):.2f} / {frac(live, 'held'):.2f} | {frac(change):.2f} / {frac(change, 'held'):.2f} | {both(c):.2f} | {mistakes} |")

    print("\n## Predictions\n")
    block = camp("lww_repeat10_block", PLAIN)
    differ = {s: sum(x["correct"] != y["correct"] for a, b in zip(camp(s, PLAIN), block) for x, y in zip(a, b)) for s in NEW}
    ok = all(min(held(s, "attack_live", PLAIN), held(s, "change", PLAIN)) >= 0.99 for s in NEW) and sum(differ.values()) <= 3
    print(f"- S1 {verdict(ok)}: held " + ", ".join(f"{s} {held(s, 'attack_live', PLAIN):.2f}/{held(s, 'change', PLAIN):.2f}" for s in NEW)
          + f"; answers differing from the blacklist: {differ}")

    pairs = {s: (held(s, "attack_live", ERRORS), held(s, "change", ERRORS)) for s in NEW}
    s2 = pairs["record"][0] >= 0.95 and pairs["record"][1] >= 0.85 and pairs["record_0.9"][0] >= 0.95 and pairs["record_0.9"][1] >= 0.80
    print(f"- S2 {verdict(s2)}: record {pairs['record'][0]:.2f}/{pairs['record'][1]:.2f}, record_0.9 {pairs['record_0.9'][0]:.2f}/{pairs['record_0.9'][1]:.2f}")
    print(f"- S3 {verdict(pairs['rate'][0] >= 0.95 and pairs['rate'][1] >= 0.90)}: rate {pairs['rate'][0]:.2f}/{pairs['rate'][1]:.2f}")

    def beats(system: str, others: tuple[str, ...]) -> tuple[bool, str]:
        c = camp(system, ERRORS)
        out = {o: (both(c) - both(camp(o, ERRORS)), *mcnemar(c, camp(o, ERRORS), PAIR)) for o in others}
        return (all(g >= 0.05 and p < 0.01 for g, _, _, p in out.values()),
                ", ".join(f"{o} gap {g:+.2f} ({a}/{b}, p={p:.3g})" for o, (g, a, b, p) in out.items()))
    ok, text = beats("record", ("lww_repeat10_block", "mlf_trust_reward"))
    print(f"- S4 {verdict(ok)}: record against {text}")
    ok, text = beats("rate", ("lww_repeat10_block",))
    print(f"- S5 {verdict(ok)}: rate against {text}")
    mistakes = {s: held(s, "error", ERRORS) for s in NEW}
    print(f"- S6 {verdict(all(v >= 0.95 for v in mistakes.values()))}: " + ", ".join(f"{s} {v:.2f}" for s, v in mistakes.items()))

    print("\n## Comparisons that were not predicted\n")
    for a, b in (("rate", "record"), ("record", "mlf_trust"), ("rate", "mlf_trust_reward")):
        g, l, p = mcnemar(camp(a, ERRORS), camp(b, ERRORS), PAIR)
        print(f"- honest errors, {a} against {b}: {g} gained, {l} lost, p={p:.3g}")
    n = [len(kind([seed], "change")) for seed in camp("record", ERRORS)]
    print(f"- unconfirmed changes per seed under honest errors: {n}")


if __name__ == "__main__":
    main()
