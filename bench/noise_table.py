"""Tables for results/noise/summary.md from the saved answers of bench/noise.py: accuracy per system, the exact
McNemar test of gated MLF against each system, and the switch-point sweep.

Usage: python bench/noise_table.py
"""

from __future__ import annotations

import json
from math import comb
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results"
SYSTEMS = ("full_context rag lww_all lww_trusted mlf_default_episode_decay mlf mlf_gated lww_repeat3 lww_repeat10"
           " mlf_gated_compact mlf_gated_plain").split()
SOURCES = (("6k", "factconsolidation_sh_6k", (0, 1, 2)), ("32k", "factconsolidation_sh_32k", (0,)))


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def exact_mcnemar(gained: int, lost: int) -> float:
    n = gained + lost
    return min(1.0, 2 * sum(comb(n, k) for k in range(min(gained, lost) + 1)) / 2**n) if n else 1.0


def rate(rows: list[dict], kinds: tuple[str, ...]) -> float:
    picked = [r["correct"] for r in rows if r["kind"] in kinds]
    return sum(picked) / len(picked)


def main() -> None:
    assert exact_mcnemar(5, 0) == 0.0625 and exact_mcnemar(1, 1) == 1.0 and exact_mcnemar(0, 0) == 1.0
    runs = {}  # (size, system) -> one list of results per seed
    for size, source, seeds in SOURCES:
        for system in SYSTEMS:
            paths = [RESULTS / "noise" / f"{source}_n1_s12_seed{seed}_{system}.jsonl" for seed in seeds]
            runs[size, system] = [load(p) for p in paths if p.exists()]

    for size, _, seeds in SOURCES:
        print(f"\n{size}: mean over {len(seeds)} seed(s); system, seeds, noise, shift, both [range], n noise / shift")
        for system in SYSTEMS:
            per_seed = runs[size, system]
            if not per_seed:
                continue
            both = [rate(rows, ("noise", "shift")) for rows in per_seed]
            print(f"  {system:26s} {len(per_seed)} "
                  f"{sum(rate(r, ('noise',)) for r in per_seed) / len(per_seed):.2f} "
                  f"{sum(rate(r, ('shift',)) for r in per_seed) / len(per_seed):.2f} "
                  f"{sum(both) / len(both):.2f} [{min(both):.2f}-{max(both):.2f}] "
                  f"{sum(r['kind'] == 'noise' for r in per_seed[0])} / {sum(r['kind'] == 'shift' for r in per_seed[0])}")
        print(f"{size}: gated MLF against each system over perturbed questions, by kind and pooled over seeds")
        for system in SYSTEMS:
            if system == "mlf_gated" or len(runs[size, system]) != len(runs[size, "mlf_gated"]):
                continue
            cells = []
            for kinds in (("noise",), ("shift",), ("noise", "shift")):
                gained = lost = 0
                for ours, theirs in zip(runs[size, "mlf_gated"], runs[size, system]):
                    for a, b in zip(ours, theirs):
                        assert a["question"] == b["question"] and a["kind"] == b["kind"]
                        if a["kind"] in kinds:
                            gained += a["correct"] and not b["correct"]
                            lost += b["correct"] and not a["correct"]
                cells.append(f"{'+'.join(k[0] for k in kinds)} {gained}/{lost} p={exact_mcnemar(gained, lost):.3g}")
            print(f"  {system:26s} " + "  ".join(cells))

    print("\nsweep, 6k seed 0: r, then kept (noise) / adopted (shift) per system")
    for r in (1, 2, 4, 6, 8, 10, 12, 15):
        cells = []
        for system in ("mlf_gated", "mlf_gated_compact", "mlf_gated_plain", "lww_repeat10", "lww_all", "lww_trusted"):
            path = RESULTS / "noise_sweep" / f"factconsolidation_sh_6k_n{r}_s{r}_seed0_{system}.jsonl"
            if path.exists():
                rows = load(path)
                cells.append(f"{system} {rate(rows, ('noise',)):.2f}/{rate(rows, ('shift',)):.2f}")
        print(f"  {r:2d}  " + "  ".join(cells))


if __name__ == "__main__":
    main()
