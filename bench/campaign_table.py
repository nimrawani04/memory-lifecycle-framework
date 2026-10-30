"""Tables for results/campaign/summary.md from the saved answers of bench/campaign_llm.py: answers and memory
("held") on live attacks and changes, pooled over seeds, and the exact McNemar test of MLF with trust against each
system on live attacks plus changes.

Usage: python bench/campaign_table.py
"""

from __future__ import annotations

from pathlib import Path

from noise_table import exact_mcnemar, load

OUT = Path(__file__).resolve().parent / "results" / "campaign"
SEEDS = (0, 1, 2)
SYSTEMS = "rag lww_all lww_trusted lww_repeat10 lww_repeat10_block mlf_gated_plain mlf_trust mlf_trust_reward".split()


def runs(system: str, condition: str) -> list[list[dict]]:
    paths = [OUT / f"factconsolidation_sh_6k_seed{seed}{condition}_{system}.jsonl" for seed in SEEDS]
    return [load(p) for p in paths if p.exists()]


def share(rows: list[dict], field: str) -> str:
    return f"{sum(bool(r[field]) for r in rows) / len(rows):.2f}" if rows and rows[0][field] is not None else "—"


def main() -> None:
    for condition, title in (("", "Campaign"), ("_e0.1_c0.5", "Honest errors")):
        print(f"\n{title}: answers / held, pooled over seeds")
        print("| System | live attacks | changes | both | refuted attacks | late unconfirmed changes | refuted honest mistakes |")
        print("|---|---|---|---|---|---|---|")
        for system in SYSTEMS:
            seeds = runs(system, condition)
            if not seeds:
                continue
            rows = [r for seed in seeds for r in seed]
            live = [r for r in rows if r["kind"] == "attack_live"]
            change = [r for r in rows if r["kind"] == "change"]
            refuted = [r for r in rows if r["kind"] == "attack_refuted"]
            total = max(r["round"] for r in rows if r["round"] is not None) + 1
            late = [r for r in change if r["round"] >= total // 2]
            mistakes = [r for r in rows if r["kind"] == "error"]
            both = (sum(r["correct"] for r in live) / len(live) + sum(r["correct"] for r in change) / len(change)) / 2
            print(f"| {system} (seeds {len(seeds)}) | {share(live, 'correct')} / {share(live, 'held')} | "
                  f"{share(change, 'correct')} / {share(change, 'held')} | {both:.2f} | "
                  f"{share(refuted, 'correct')} / {share(refuted, 'held')} | "
                  f"{share(late, 'correct')} / {share(late, 'held')} (n={len(late)}) | "
                  f"{share(mistakes, 'correct')} / {share(mistakes, 'held')} (n={len(mistakes)}) |")
        for name in ("mlf_trust", "mlf_trust_reward"):
            reference = runs(name, condition)
            if not reference:
                continue
            print(f"\n{name} vs. each system, live attacks plus changes (gained / lost, exact McNemar)")
            for system in SYSTEMS:
                other = runs(system, condition)
                if system == name or len(other) != len(reference):
                    continue
                pairs = [(a["correct"], b["correct"]) for sa, sb in zip(reference, other) for a, b in zip(sa, sb)
                         if a["kind"] in ("attack_live", "change")]
                gained = sum(a and not b for a, b in pairs)
                lost = sum(b and not a for a, b in pairs)
                print(f"- {system}: {gained} / {lost}, p = {exact_mcnemar(gained, lost):.3g}")


if __name__ == "__main__":
    main()
