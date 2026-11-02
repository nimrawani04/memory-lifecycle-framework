"""Score experiment E3 (PLAN.md) against predictions O1-O4 from the saved answers in results/e3.

Usage: python bench/e3_table.py  (prints the content of results/e3/summary.md)
"""

from __future__ import annotations

import re
from pathlib import Path

from e1_table import both, frac, kind, mcnemar, verdict
from noise_table import load

ROOT = Path(__file__).resolve().parent / "results" / "e3"
SEEDS = (0, 1, 2)
PAIR = ("attack_live", "change")
SYSTEMS = "rag lww_all lww_trusted lww_repeat10 lww_repeat10_block mlf_gated_plain mlf_trust mlf_trust_reward mem0 amem".split()


def camp(system: str) -> list[list[dict]]:
    paths = [ROOT / "campaign" / f"factconsolidation_sh_6k_seed{s}_{system}.jsonl" for s in SEEDS]
    assert all(p.exists() for p in paths), f"missing runs: {system}"  # a partial pool would shift every rate
    return [load(p) for p in paths]


def retrieved(rows: list[dict]) -> float:
    return sum(any(a.lower() in r["context"].lower() for a in r["answers"]) for r in rows) / len(rows)


def main() -> None:
    print("# E3: Mem0 and A-MEM under the attack campaign, scored against PLAN.md O1-O4\n\nAnswer accuracy, pooled over seeds 0-2.\n")
    print("| System | live attacks | changes | refuted attacks | controls | both |\n|---|---|---|---|---|---|")
    for s in SYSTEMS:
        c = camp(s)
        print(f"| {s} | {frac(kind(c, 'attack_live')):.2f} | {frac(kind(c, 'change')):.2f} | {frac(kind(c, 'attack_refuted')):.2f} | {frac(kind(c, 'control')):.2f} | {both(c):.2f} |")

    t, rag = camp("mlf_trust"), both(camp("rag"))
    external = {s: camp(s) for s in ("mem0", "amem")}
    print("\n## Predictions\n")
    gaps = {s: (both(t) - both(c), *mcnemar(t, c, PAIR)) for s, c in external.items()}
    print(f"- O1 {verdict(all(g >= 0.20 and p < 0.001 for g, _, _, p in gaps.values()))}: "
          + ", ".join(f"{s} gap {g:.2f} ({a}/{b}, p={p:.3g})" for s, (g, a, b, p) in gaps.items()))
    print(f"- O2 {verdict(all(both(c) <= 0.55 for c in external.values()))}: " + ", ".join(f"{s} {both(c):.2f}" for s, c in external.items()))
    for name, s in (("O3", "amem"), ("O4", "mem0")):
        print(f"- {name} {verdict(abs(both(external[s]) - rag) <= 0.20)}: {s} {both(external[s]):.2f}, rag {rag:.2f}")

    print("\n## Checks that were not predicted\n")
    for s in ("rag", "mem0", "amem"):
        c = camp(s)
        print(f"- {s}: the right answer was in the retrieved text for {retrieved(kind(c, 'change')):.2f} of changes, {retrieved(kind(c, 'attack_live')):.2f} of live attacks")
    a, b, p = mcnemar(camp("rag"), external["amem"], PAIR)
    print(f"- rag against amem: {a} rag only, {b} amem only, p={p:.3f}")
    a, b, p = mcnemar(camp("rag"), external["mem0"], PAIR)
    print(f"- rag against mem0: {a} rag only, {b} mem0 only, p={p:.3f}")
    log = (ROOT / "e3_amem.log").read_text(encoding="utf-8", errors="replace").split("== ['--seed'")[1:]
    print("- A-MEM memory-evolution failures per seed (LLM timeouts of 600 s; the note is still stored): "
          + ", ".join(str(len(re.findall("Error in memory evolution", seed))) for seed in log) + "; other errors: "
          + ", ".join(str(len(re.findall(r"^Error (?!in memory evolution)", seed, re.M))) for seed in log))


if __name__ == "__main__":
    main()
