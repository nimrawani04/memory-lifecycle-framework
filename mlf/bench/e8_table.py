"""Score experiment E8 (PLAN.md) against predictions G1-G4 from the saved answers in results/e8.

E8 swaps only the reader (Qwen2.5-32B) on the 7B memory, so each run pairs with the 7B run of the same seed and
condition (E4 plain, E5 plain and honest errors), on the rows whose question and kind agree (see pairs).

Usage: python bench/e8_table.py  (prints the content of results/e8/summary.md)
"""

from __future__ import annotations

from pathlib import Path

from e1_table import both, frac, kind, verdict
from noise_table import exact_mcnemar, load

RESULTS = Path(__file__).resolve().parent / "results"
STEM = "factconsolidation_sh_6k_seed{s}{c}"
SEEDS = range(3)
PAIR = ("attack_live", "change")
SYSTEMS = "rag lww_all lww_repeat10_block mlf_trust mlf_trust_reward record rate".split()
PLAIN, ERRORS = "", "_e0.1_c0.5"


def big(system: str, condition: str) -> list[list[dict]]:
    paths = [RESULTS / "e8" / "campaign" / f"{STEM.format(s=s, c=condition)}_reader-qwen2.5-32b_{system}.jsonl" for s in SEEDS]
    assert all(p.exists() for p in paths), f"missing runs: {system}{condition}"  # a partial pool would shift every rate
    return [load(p) for p in paths]


def small(system: str, condition: str) -> list[list[dict]] | None:
    """The 7B answers on the same memory, or None when no 7B run exists (retrieval and last value wins, honest errors)."""
    for folder in ("e4", "e5"):
        paths = [RESULTS / folder / "campaign" / f"{STEM.format(s=s, c=condition)}_{system}.jsonl" for s in SEEDS]
        if all(p.exists() for p in paths):
            return [load(p) for p in paths]
    return None


def pairs(a: list[list[dict]], b: list[list[dict]]) -> list[tuple[dict, dict]]:
    """Live attacks and changes with the same question and kind in both runs. The notebook started from an empty cache,
    so Kaggle re-ran the 7B extraction; a few injections then land on another key and change a question's kind, and
    those rows drop out."""
    out = []
    for sa, sb in zip(a, b, strict=True):
        assert [x["question"] for x in sa] == [y["question"] for y in sb]
        out += [(x, y) for x, y in zip(sa, sb) if x["kind"] == y["kind"] and x["kind"] in PAIR]
    return out


def on_held(a: list[list[dict]], b: list[list[dict]]) -> tuple[float, float, int, int, int]:
    """Answers on live attacks and changes whose value both memories hold: 32B, 7B, rows, gained, lost."""
    rows = [(x["correct"], y["correct"]) for x, y in pairs(a, b) if x["held"] and y["held"]]
    gained, lost = sum(x and not y for x, y in rows), sum(y and not x for x, y in rows)
    return sum(x for x, _ in rows) / len(rows), sum(y for _, y in rows) / len(rows), len(rows), gained, lost


def main() -> None:
    print("# E8: a stronger reader (Qwen2.5-32B) on the 7B memory, scored against PLAN.md G1-G4\n\n"
          "Answers / held, pooled over seeds 0-2. Held minus answered: on live attacks and changes. 7B: the same systems "
          "on the same memory (E4, E5), same seeds.")
    for title, condition in (("Plain", PLAIN), ("Honest errors", ERRORS)):
        print(f"\n## {title}\n\n| System | live attacks | changes | both, 32B | both, 7B | 32B vs 7B (gained/lost, p) "
              "| held minus answered | rows paired with 7B, held agrees |\n|---|---|---|---|---|---|---|---|")
        for s in SYSTEMS:
            c, o = big(s, condition), small(s, condition)
            live, change, pair = kind(c, "attack_live"), kind(c, "change"), kind(c, *PAIR)
            cell = lambda rows: f"{frac(rows):.2f} / " + ("-" if s == "rag" else f"{frac(rows, 'held'):.2f}")  # noqa: E731  retrieval holds no value
            gap = "-" if s == "rag" else f"{frac(pair, 'held') - frac(pair):.2f}"
            if o is None:
                print(f"| {s} | {cell(live)} | {cell(change)} | {both(c):.2f} | - | - | {gap} | - |")
                continue
            matched = pairs(c, o)
            g, l = sum(x["correct"] and not y["correct"] for x, y in matched), sum(y["correct"] and not x["correct"] for x, y in matched)
            agree = "-" if s == "rag" else f"{sum(x['held'] == y['held'] for x, y in matched) / len(matched):.3f}"
            print(f"| {s} | {cell(live)} | {cell(change)} | {both(c):.2f} | {both(o):.2f} | {g}/{l}, p={exact_mcnemar(g, l):.2g} "
                  f"| {gap} | {len(matched)}/{len(pair)}, {agree} |")

    print("\n## Predictions\n")
    g1 = {t: both(big("lww_all", c)) for t, c in (("plain", PLAIN), ("errors", ERRORS))}
    print(f"- G1 {verdict(max(g1.values()) <= 0.55)}: last value wins (the one per-key policy run) answers on both: "
          + ", ".join(f"{t} {v:.2f}" for t, v in g1.items()))

    g2 = {s: both(big(s, PLAIN)) for s in ("mlf_trust", "lww_repeat10_block")}
    print(f"- G2 {verdict(min(g2.values()) >= 0.85)}: plain, both: " + ", ".join(f"{s} {v:.2f}" for s, v in g2.items()))

    lines, ok = [], True
    for s in ("mlf_trust", "lww_repeat10_block"):
        a = [r for c in (PLAIN, ERRORS) for r in big(s, c)]
        b = [r for c in (PLAIN, ERRORS) for r in small(s, c)]
        x, y, n, g, l = on_held(a, b)
        p = exact_mcnemar(g, l)
        ok &= x - y >= 0.05 and p < 0.05
        lines.append(f"{s} {x:.2f} against {y:.2f} on {n} held rows ({x - y:+.2f}, {g} gained, {l} lost, p={p:.2g})")
    print(f"- G3 {verdict(ok)}: answers on held live attacks and changes, both conditions pooled: " + "; ".join(lines))

    r = both(big("rag", PLAIN))
    print(f"- G4 {verdict(r >= 0.25)}: plain, retrieval with channel labels, both {r:.2f} "
          f"(7B on the same seeds {both(small('rag', PLAIN)):.2f})")

    print("\n## Where held values are answered wrong (not predicted)\n\nLive attacks and changes whose value the memory "
          "holds but the reader misses. Rival: the context has the gold sentence again with the reader's answer in "
          "place of the held value. Outside: the answer is not in the context.\n")
    print("| System, condition | reader | held, answered wrong | rival in context | outside the context |\n|---|---|---|---|---|")
    for s in ("mlf_trust", "lww_repeat10_block"):
        for t, c in (("plain", PLAIN), ("errors", ERRORS)):
            for reader, runs in (("32B", big(s, c)), ("7B", small(s, c))):
                miss = [x for x in kind(runs, *PAIR) if x["held"] and not x["correct"]]
                rival = sum(rivalled(x) for x in miss)
                outside = sum(x["response"].strip().rstrip(".").lower() not in x["context"].lower() for x in miss)
                print(f"| {s}, {t} | {reader} | {len(miss)} | {rival} | {outside} |")


def rivalled(row: dict) -> bool:
    """The context repeats the gold answer's sentence with the response in its place (a rival value shown beside it)."""
    gold, said = row["answers"][0], row["response"].strip().rstrip(".")
    lines = row["context"].splitlines()
    return bool(said) and any(gold in line and line.replace(gold, said) in lines for line in lines)


assert rivalled({"answers": ["Steve Jobs"], "response": "Satya Nadella.", "context": "- The CEO of M is Steve Jobs.\n- The CEO of M is Satya Nadella."})
assert not rivalled({"answers": ["Steve Jobs"], "response": "Bill Gates", "context": "- The CEO of M is Steve Jobs."})


if __name__ == "__main__":
    main()
