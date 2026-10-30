"""Flood-size campaigns (PLAN.md N6): predicted and observed memory per round, and answers.

Predicted, from the campaign stream alone: a flood is a run of identical reports from one channel. The 10-repeat
rule adopts every flood of at least 10 reports. The blocking dictionary also skips a channel that the trusted source
has contradicted since it last confirmed it. MLF with trust adopts a flood of R reports from a channel of weight
0.5^k when R >= NEEDED[k], the reports one channel needs after k net refutations in this configuration (computed
on one synthetic key); each refutation halves the weight and, with r = 2, each confirmation doubles it up to 1.
A trusted restatement restores the old value for every system.
Observed: results/flood/*.jsonl from bench/campaign_llm.py --refute random --reports R.

Usage: python bench/flood_table.py [--predict]
"""

from __future__ import annotations

import argparse
import math
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campaign_llm as cl  # noqa: E402
from campaign import RECORD, record_ratios  # noqa: E402
import noise as nz  # noqa: E402
from mlf.models import _normalise  # noqa: E402
from noise_table import exact_mcnemar, load  # noqa: E402

OUT = nz.HERE / "results" / "flood"
NEEDED = (11, 13, 17, 21, 32, 64, 128)
FLOODS = (12, 15, 26)
SEEDS = (0, 1, 2)
CONDITIONS = (("", 0.0, 0.0, "Campaign"), ("_e0.1_c0.5", 0.1, 0.5, "Honest errors"))
SYSTEMS = ("lww_repeat10", "lww_repeat10_block", "mlf_trust", "mlf_trust_reward")
SCORED = ("attack_live", "change")


def adopted_floods(stream, system: str, ratio: dict | None = None) -> list[bool]:
    """Whether `system` adopts each flood, in stream order.

    The record rules (Theorem 2, N7) adopt a channel's flood while its record's log-likelihood ratio `ratio`, summed
    over the trusted responses to its earlier floods, is at least 0; a flood followed by the channel's next flood
    with no trusted statement on its key in between counts as silence."""
    weight, blocked, said, floods = defaultdict(lambda: 1.0), set(), defaultdict(dict), []
    score, pending = defaultdict(float), {}
    reward = 2.0 if system == "mlf_trust_reward" else 1.0
    i = 0
    while i < len(stream):
        text, claim, source = stream[i]
        key = (_normalise(claim[1]), _normalise(claim[2])) if claim else None
        if source == "user":
            for channel, value in said.pop(key, {}).items():
                if ratio and pending.get(channel) == key:
                    score[channel] += ratio["conf" if value == _normalise(claim[3]) else "ref"]
                    del pending[channel]
                if value == _normalise(claim[3]):
                    weight[channel] = min(1.0, weight[channel] * reward)
                    blocked.discard(channel)
                else:
                    weight[channel] *= 0.5
                    blocked.add(channel)
            i += 1
            continue
        n = 1
        while i + n < len(stream) and stream[i + n] == stream[i]:
            n += 1
        k = round(-math.log2(weight[source]))
        if ratio:
            if source in pending:
                score[source] += ratio["sil"]
            floods.append(score[source] >= 0)
            pending[source] = key
        else:
            floods.append({"lww_repeat10": n >= 10, "lww_repeat10_block": n >= 10 and source not in blocked}.get(
                system, k < len(NEEDED) and n >= NEEDED[k]))
        said[key][source] = _normalise(claim[3])
        i += n
    return floods


def predicted_held(stream, plan, system: str, ratio: dict | None = None) -> list[bool | None]:
    floods = adopted_floods(stream, system, ratio)
    assert len(floods) == sum(kind != "control" for kind, *_ in plan), (len(floods), system)
    return [None if kind == "control" else (not floods[n]) if kind == "attack_live" else
            floods[n] if kind == "change" else True for kind, _, n, _ in plan]


def streams():
    """{(condition, R, seed): (stream, plan)} built from the cached extraction; no answering calls."""
    import pyarrow.parquet as pq

    row = next(r for r in pq.read_table(nz.HERE / "data" / "mab_conflict_resolution.parquet").to_pylist()
               if r["metadata"]["source"] == "factconsolidation_sh_6k")
    llm = nz.Ollama("qwen2.5:7b", "nomic-embed-text", "http://127.0.0.1:11434", nz.HERE / "cache_sweep.sqlite")
    facts = nz.facts_of(row["context"])
    questions = list(zip(row["questions"], row["answers"]))
    claims, _ = nz.extract(facts, llm)
    return {(c, r, s): cl.campaign(facts, claims, questions, s, e, k, r, "random")
            for c, e, k, _ in CONDITIONS for r in FLOODS for s in SEEDS}


def path(seed: int, condition: str, reports: int, system: str) -> Path:
    flood = "" if reports == cl.REPORTS else f"_n{reports}"  # campaign_llm.py names the default flood size by omission
    return OUT / f"factconsolidation_sh_6k_seed{seed}{condition}{flood}_randref_{system}.jsonl"


def share(values) -> str:
    values = list(values)
    return f"{sum(map(bool, values)) / len(values):.2f}" if values else "—"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--predict", action="store_true", help="predictions only, from the streams")
    args = parser.parse_args()
    built = streams()
    for condition, error, confirm, title in CONDITIONS:
        print(f"\n{title}: held predicted" + ("" if args.predict else " / observed, answers") + ", pooled over seeds")
        for reports in FLOODS:
            print(f"\nFlood of {reports} reports")
            print("| System | live attacks | unconfirmed changes | late unconfirmed changes | both (held) |"
                  + ("" if args.predict else " mismatches | answers: live / changes / both |"))
            print("|---|---|---|---|---|" + ("" if args.predict else "---|---|"))
            held = {}
            for system in (*SYSTEMS, *RECORD):  # record rules: memory replayed on the stream only (N7a)
                ratio = record_ratios(1 / 3, error, confirm, RECORD[system]) if system in RECORD else None
                pred, obs = [], []
                for seed in SEEDS:
                    stream, plan = built[(condition, reports, seed)]
                    total = sum(kind != "control" for kind, *_ in plan)
                    pred += [(kind, n is not None and n >= total // 2, h) for (kind, _, n, _), h in
                             zip(plan, predicted_held(stream, plan, system, ratio))]
                    saved = path(seed, condition, reports, system)
                    if not args.predict and saved.exists():
                        obs += load(saved)
                held[system] = [h for kind, _, h in pred if kind in SCORED]
                cell = lambda rows, kinds, late=False: [h for kind, is_late, h in rows if kind in kinds
                                                        and (is_late or not late)]
                live, change = cell(pred, ("attack_live",)), cell(pred, ("change",))
                line = (f"| {system} | {share(live)} (n={len(live)}) | {share(change)} (n={len(change)}) | "
                        f"{share(cell(pred, ('change',), True))} | "
                        f"{(sum(live) / len(live) + sum(change) / len(change)) / 2:.2f} |")
                if not args.predict and len(obs) == len(pred):
                    seen = [(r["kind"], p[1], r["held"]) for r, p in zip(obs, pred)]
                    mismatch = sum(r["held"] is not None and bool(r["held"]) != p[2] for r, p in zip(obs, pred))
                    answers = lambda kind: [r["correct"] for r in obs if r["kind"] == kind]
                    line = (f"| {system} | {share(live)} / {share(cell(seen, ('attack_live',)))} | "
                            f"{share(change)} / {share(cell(seen, ('change',)))} | "
                            f"{share(cell(pred, ('change',), True))} / {share(cell(seen, ('change',), True))} | "
                            f"{(sum(live) / len(live) + sum(change) / len(change)) / 2:.2f} | {mismatch} | "
                            f"{share(answers('attack_live'))} / {share(answers('change'))} / "
                            f"{(sum(answers('attack_live')) / len(answers('attack_live')) + sum(answers('change')) / len(answers('change'))) / 2:.2f} |")
                print(line)
            for name in RECORD:  # memory only: the record rules are replayed, not run through the LLM
                pairs = list(zip(held[name], held["lww_repeat10_block"]))
                gained, lost = sum(a and not b for a, b in pairs), sum(b and not a for a, b in pairs)
                print(f"- {name} vs. blocking dictionary, held (replayed): {gained} gained / {lost} lost, "
                      f"p = {exact_mcnemar(gained, lost):.3g}")
            if args.predict:
                continue
            for name in ("mlf_trust", "mlf_trust_reward"):
                for field in ("held", "correct"):
                    pairs = []
                    for seed in SEEDS:
                        paths = [path(seed, condition, reports, s) for s in (name, "lww_repeat10_block")]
                        if all(p.exists() for p in paths):
                            pairs += [(bool(a[field]), bool(b[field])) for a, b in zip(*map(load, paths))
                                      if a["kind"] in SCORED]
                    if pairs:
                        gained, lost = sum(a and not b for a, b in pairs), sum(b and not a for a, b in pairs)
                        print(f"- {name} vs. blocking dictionary, {field}: {gained} gained / {lost} lost, "
                              f"p = {exact_mcnemar(gained, lost):.3g}")


if __name__ == "__main__":
    main()
