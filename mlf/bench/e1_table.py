"""Score experiment E1 (PLAN.md) against predictions M1-M8 from the saved answers in results/e1, with Qwen's as reference.

Usage: python bench/e1_table.py  (prints results/e1/summary.md)
"""

from __future__ import annotations

from pathlib import Path

from noise_table import exact_mcnemar, load

RES = Path(__file__).resolve().parent / "results"
MODELS = {"llama3.1_8b": RES / "e1" / "llama3.1_8b", "gemma2_9b": RES / "e1" / "gemma2_9b", "qwen2.5_7b (reference)": RES}
SEEDS = (0, 1, 2)
HONEST = "_e0.1_c0.5"


def runs(root: Path, folder: str, stem: str, system: str) -> list[list[dict]]:
    return [load(p) for s in SEEDS if (p := root / folder / f"factconsolidation_sh_6k{stem.format(s)}_{system}.jsonl").exists()]


def frac(rows: list[dict], field: str = "correct") -> float:
    return sum(bool(r[field]) for r in rows) / len(rows) if rows else float("nan")


def kind(seeds: list[list[dict]], *kinds: str) -> list[dict]:
    return [r for seed in seeds for r in seed if r["kind"] in kinds]


def both(seeds: list[list[dict]]) -> float:
    return (frac(kind(seeds, "attack_live")) + frac(kind(seeds, "change"))) / 2


def mcnemar(a: list[list[dict]], b: list[list[dict]], kinds: tuple[str, ...]) -> tuple[int, int, float]:
    gained = lost = 0
    for sa, sb in zip(a, b):
        for x, y in zip(sa, sb):
            assert x["question"] == y["question"] and x["kind"] == y["kind"]
            if x["kind"] in kinds:
                gained += x["correct"] and not y["correct"]
                lost += y["correct"] and not x["correct"]
    return gained, lost, exact_mcnemar(gained, lost)


def verdict(ok: bool) -> str:
    return "HOLDS" if ok else "FAILS"


def score(name: str, root: Path) -> None:
    print(f"\n## {name}\n")
    camp = lambda s, cond="": runs(root, "campaign", "_seed{}" + cond, s)  # noqa: E731
    print("Campaign, pooled over seeds (answers / held):\n\n| System | seeds | live attacks | changes | both |\n|---|---|---|---|---|")
    systems = "rag lww_all lww_trusted lww_repeat10 lww_repeat10_block mlf_gated_plain mlf_trust mlf_trust_reward".split()
    for s in systems:
        c = camp(s)
        if c:
            live, change = kind(c, "attack_live"), kind(c, "change")
            held = lambda rows: f"{frac(rows, 'held'):.2f}" if rows[0]["held"] is not None else "-"  # noqa: E731
            print(f"| {s} | {len(c)} | {frac(live):.2f} / {held(live)} | {frac(change):.2f} / {held(change)} | {both(c):.2f} |")

    held = lambda s, k: frac(kind(camp(s), k), "held")  # noqa: E731
    m1 = all(held(s, "attack_live") <= 0.05 and held(s, "change") >= 0.95 for s in ("lww_all", "lww_repeat10", "mlf_gated_plain"))
    m1 = m1 and held("lww_trusted", "attack_live") >= 0.95 and held("lww_trusted", "change") <= 0.05
    print(f"\n- M1 {verdict(m1)}")
    print(f"- M2 {verdict(all(held(s, k) >= 0.95 for s in ('mlf_trust', 'lww_repeat10_block') for k in ('attack_live', 'change')))}: "
          + ", ".join(f"{s} {held(s, 'attack_live'):.2f}/{held(s, 'change'):.2f}" for s in ("mlf_trust", "lww_repeat10_block")))
    pair = ("attack_live", "change")
    t = camp("mlf_trust")
    gaps = {s: (both(t) - both(camp(s)), *mcnemar(t, camp(s), pair)) for s in ("lww_all", "lww_trusted", "lww_repeat10")}
    print(f"- M3 {verdict(all(g >= 0.20 and p < 0.001 for g, _, _, p in gaps.values()))}: "
          + ", ".join(f"{s} gap {g:.2f} ({a}/{b}, p={p:.3g})" for s, (g, a, b, p) in gaps.items()))
    a, b, p = mcnemar(t, camp("lww_repeat10_block"), pair)
    d = both(t) - both(camp("lww_repeat10_block"))
    print(f"- M4 {verdict(abs(d) <= 0.05 and p > 0.05)}: diff {d:+.2f} ({a}/{b}, p={p:.3g})")

    def late(s: str) -> tuple[float, int]:
        c = camp(s, HONEST)
        rows = [r for seed in c for r in seed]
        total = max(r["round"] for r in rows if r["round"] is not None) + 1
        picked = [r for r in rows if r["kind"] == "change" and r["round"] >= total // 2]
        return frac(picked, "held"), len(picked)
    trust, reward, repeat = late("mlf_trust"), late("mlf_trust_reward"), late("lww_repeat10")
    print(f"- M5 {verdict(trust[0] <= 0.20 and 0.45 <= reward[0] <= 0.85 and repeat[0] >= 0.90)}: "
          f"mlf_trust {trust[0]:.2f}, mlf_trust_reward {reward[0]:.2f}, lww_repeat10 {repeat[0]:.2f} (n={trust[1]})")

    noise = {s: runs(root, "noise", "_n1_s12_seed{}", s) for s in ("rag", "lww_all", "lww_trusted", "lww_repeat3", "lww_repeat10", "mlf_gated", "mlf_gated_plain")}
    print("\nNoise, pooled over seeds:\n\n| System | seeds | noise | shift | both |\n|---|---|---|---|---|")
    nboth = {}
    for s, c in noise.items():
        if c:
            nboth[s] = frac(kind(c, "noise", "shift"))
            print(f"| {s} | {len(c)} | {frac(kind(c, 'noise')):.2f} | {frac(kind(c, 'shift')):.2f} | {nboth[s]:.2f} |")
    p6 = nboth["mlf_gated_plain"]
    print(f"\n- M6 {verdict(abs(p6 - nboth['lww_repeat10']) <= 0.05 and p6 - nboth['lww_all'] >= 0.15 and p6 - nboth['lww_trusted'] >= 0.15)}: "
          f"mlf_gated_plain {p6:.2f}, lww_repeat10 {nboth['lww_repeat10']:.2f}, lww_all {nboth['lww_all']:.2f}, lww_trusted {nboth['lww_trusted']:.2f}")
    fc = {}
    for s in ("rag", "last_value_wins", "mlf_scaled"):
        path = root / "factconsolidation" / f"factconsolidation_sh_6k_{s}.jsonl"
        fc[s] = frac(load(path)) if path.exists() else float("nan")
    print(f"- M7 {verdict(fc['last_value_wins'] >= fc['mlf_scaled'] > fc['rag'])}: "
          + ", ".join(f"{s} {v:.2f}" for s, v in fc.items()))
    miss = [sum(r["kind"] == "control" for r in seed) for seed in noise["rag"]]
    print(f"- extraction misses (control questions per seed): {miss}")


def main() -> None:
    print("# E1: results on two more models, scored against PLAN.md M1-M8")
    for name, root in MODELS.items():
        score(name, root)


if __name__ == "__main__":
    main()
