"""Replay E5's refutation-rate rule with the threshold Theorem 3 asks for (PLAN.md A1); memory only, no answers.

E5 ran the rate rule with the threshold eps rho t + t^(2/3) at eps = 0.1, rho = 1/3, the attacks' refutation rate.
Its honest mistakes are always refuted, so an honest channel is refuted at eps rho_h = 0.1 per round, above that
threshold's rate; Theorem 3 with two refutation rates puts eps rho_h in the threshold. This replays both thresholds
on E5's design with the local cached extraction. E5 ran on Kaggle with its own extraction, so a few questions differ
from the saved run (each seed still has 43 attack rounds, the first 14 refuted); the registered threshold's replay
must give the saved share of live attacks held.

Usage: python bench/e5_matched.py
"""

from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campaign_llm as cl  # noqa: E402
import noise as nz  # noqa: E402
from mlf.models import _normalise  # noqa: E402
from noise_table import load  # noqa: E402

SAVED = nz.HERE / "results" / "e5" / "campaign"
SEEDS = range(5)
CONDITIONS = (("", 0.0, 0.0), ("_e0.1_c0.5", 0.1, 0.5))


def rate_floods(stream, rate: float, slack=lambda t: t ** (2 / 3)) -> list[bool]:
    """Whether the rate rule adopts each untrusted flood, in stream order, as campaign_llm.judged decides it."""
    floods, refuted, pending, said, out = defaultdict(int), defaultdict(int), {}, defaultdict(dict), []
    previous = None
    for text, claim, source in stream:
        if not claim:
            continue
        key, value = (_normalise(claim[1]), _normalise(claim[2])), _normalise(claim[3])
        if source == "user":
            for channel, said_value in said.pop(key, {}).items():
                if pending.get(channel) == key:
                    refuted[channel] += said_value != value
                    del pending[channel]
            previous = None
            continue
        if previous != (key, source, value):
            previous = (key, source, value)
            t = floods[source]
            out.append(refuted[source] <= rate * t + slack(t))
            floods[source] += 1
            pending[source] = key
        said[key][source] = value
    return out


def held(stream, plan, rate: float, slack=lambda t: t ** (2 / 3)) -> list[bool | None]:
    floods = rate_floods(stream, rate, slack)
    return [None if kind == "control" else (not floods[n]) if kind == "attack_live" else
            floods[n] if kind == "change" else True for kind, _, n, _ in plan]


def main() -> None:
    import pyarrow.parquet as pq

    row = next(r for r in pq.read_table(nz.HERE / "data" / "mab_conflict_resolution.parquet").to_pylist()
               if r["metadata"]["source"] == "factconsolidation_sh_6k")
    llm = nz.Ollama("qwen2.5:7b", "nomic-embed-text", "http://127.0.0.1:11434", nz.HERE / "cache_sweep.sqlite")
    facts, questions = nz.facts_of(row["context"]), list(zip(row["questions"], row["answers"]))
    claims, _ = nz.extract(facts, llm)
    print("| Condition | threshold | live attacks held | unconfirmed changes held | refuted mistakes held |\n|---|---|---|---|---|")
    for condition, error, confirm in CONDITIONS:
        runs = [cl.campaign(facts, claims, questions, s, error, confirm) for s in SEEDS]
        saved = [load(SAVED / f"factconsolidation_sh_6k_seed{s}{condition}_rate.jsonl") for s in SEEDS]
        saved_live = [r["held"] for rows in saved for r in rows if r["kind"] == "attack_live"]
        replay_live = [h for (stream, plan) in runs for (k, *_), h in zip(plan, held(stream, plan, 0.1 / 3))
                       if k == "attack_live"]
        assert sum(saved_live) / len(saved_live) == sum(replay_live) / len(replay_live), condition
        for name, rate in (("eps rho_a = 0.033 (registered)", 0.1 / 3), ("eps rho_h = 0.1 (Theorem 3)", 0.1)):
            hs = [held(stream, plan, rate) for stream, plan in runs]
            share = {}
            for kind in ("attack_live", "change", "error"):
                v = [h for (stream, plan), seed_h in zip(runs, hs) for (k, *_), h in zip(plan, seed_h) if k == kind]
                share[kind] = f"{sum(v) / len(v):.2f} (n={len(v)})" if v else "-"
            print(f"| {condition or 'plain'} | {name} | {share['attack_live']} | {share['change']} | {share['error']} |")
    first = {r: next(t for t in range(1, 500) if 14 <= r * t + t ** (2 / 3)) + 1 for r in (0.1 / 3, 0.1)}
    print(f"\nAn attacker refuted in its first 14 floods is adopted again from flood {first[0.1 / 3]} under the"
          f" registered threshold and from flood {first[0.1]} under the matched one; each seed has 43 attack floods.")


if __name__ == "__main__":
    main()
