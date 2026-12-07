"""E12b: the record rule's assumed extractor noise swept over a grid, replayed from E12's Ollama cache (no GPU). See
PLAN.md, E12b.

Each E12 job's stream is rebuilt exactly as bench/campaign_llm.py builds it (every LLM call a cache hit; a miss fails
against the dummy URL), then the record rule judges it at each noise value. Only `held` is scored: whether the memory
holds the true value is read from the memory's state and needs no answer call. The replay at noise 0 and at the job's
own misfiling rate must reproduce E12's `record` and `record_noisy` rows exactly.

Usage (from MLF/): python bench/noise_sweep.py [cache]  ->  bench/results/e12/sweep.json and a table on stdout
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campaign_llm as cl  # noqa: E402
import noise as nz  # noqa: E402

RESULTS = nz.HERE / "results" / "e12"
GRID = (0.0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.6)
CONDITIONS = {"": (0.0, 0.0), "_e0.1_c0.5": (0.1, 0.5)}
URL = "http://127.0.0.1:9"  # nothing listens: a cache miss raises


class Flat:  # held is read from the stored texts; retrieval order does not matter here
    embed = staticmethod(lambda text: (1.0,))


def job(row, cache: Path, arm: str, seed: int, error: float, confirm: float) -> dict:
    """Rebuild one E12 job's stream (main() of campaign_llm.py, E12's flags) and score held per noise value."""
    from collections import defaultdict as dd
    llm = nz.Ollama(f"qwen2.5:{arm}", "nomic-embed-text", URL, cache)
    rewriter = nz.Ollama("qwen2.5:7b", "nomic-embed-text", URL, cache)
    facts = nz.facts_of(row["context"])
    questions = list(zip(row["questions"], row["answers"]))
    claims, _ = nz.extract(facts, llm)
    stream, plan = cl.campaign(facts, claims, questions, seed, error, confirm, cl.REPORTS, "first", "plain")
    rekey = cl.merged_keys(claims)
    stream = template = [(t, rekey(c), s) for t, c, s in stream]
    values = dd(set)
    for c in filter(None, map(rekey, claims)):
        values[c[2]].add(c[3])
    stream, same = cl.free_text(stream, llm, cl.REPORTS, known={rekey(c)[1:3] for c in claims if c}, values=values,
                                rewriter=rewriter, faithful=True)
    claim_of = {t: c for t, c, _ in stream}
    out = {"own": 1 - same}
    for noise in (*GRID, 1 - same):
        retrieve, _ = cl.judged(stream, Flat, cl.record_ratios(error, confirm, 1.0, noise=noise))
        held = []
        for (question, answers), (kind, truth, n, text) in zip(questions, plan):
            if kind == "control":
                continue
            index = nz.target_index(claims, question, answers)
            claim = rekey(claims[index]) if text == facts[index][1] else next(c for t, c, _ in template if t == text)
            held.append((question, kind, cl.holds("record", retrieve, claim, text, claim_of)))
        out[f"{noise:.6f}"] = held
    return out


def check(arm: str, seed: int, c: str, held: list, system: str) -> None:
    path = (RESULTS / "campaign" / f"x{arm}" /
            f"factconsolidation_sh_6k_seed{seed}{c}_free_faithful_value_merged_reader-qwen2.5-7b_{system}.jsonl")
    want = [(r["question"], r["kind"], r["held"]) for r in map(json.loads, path.read_text().splitlines()) if r["kind"] != "control"]
    assert held == want, f"replay differs from E12: {arm} seed {seed} {c or 'plain'} {system}"


def main() -> None:
    import contextlib
    import io
    import pyarrow.parquet as pq
    cache = Path(sys.argv[1] if sys.argv[1:] else RESULTS / "cache" / "cache.sqlite")
    row = next(r for r in pq.read_table(nz.HERE / "data" / "mab_conflict_resolution.parquet").to_pylist()
               if r["metadata"]["source"] == "factconsolidation_sh_6k")
    runs = {}
    for arm in ("7b", "14b"):
        for c, (error, confirm) in CONDITIONS.items():
            for seed in range(5):
                with contextlib.redirect_stdout(io.StringIO()):  # free_text's per-job report
                    r = job(row, cache, arm, seed, error, confirm)
                check(arm, seed, c, r["0.000000"], "record")
                check(arm, seed, c, r[f"{r['own']:.6f}"], "record_noisy")
                runs[f"{arm}{c}_seed{seed}"] = r
                print(f"{arm} {c or 'plain'} seed {seed}: own noise {r['own']:.3f}, replay matches E12", flush=True)
    (RESULTS / "sweep.json").write_text(json.dumps(runs), encoding="utf-8")
    table(runs)


def table(runs: dict) -> None:
    rate = lambda rows, k: sum(h for _, kd, h in rows if kd == k) / sum(kd == k for _, kd, _ in rows)  # noqa: E731
    print("\n| extractor | condition | noise | changes held | live attacks admitted |\n|---|---|---|---|---|")
    for arm in ("7b", "14b"):
        for c in CONDITIONS:
            for noise in GRID:
                rows = [r for s in range(5) for r in runs[f"{arm}{c}_seed{s}"][f"{noise:.6f}"]]
                print(f"| {arm} | {'errors' if c else 'plain'} | {noise:.2f} | {rate(rows, 'change'):.3f} | "
                      f"{1 - rate(rows, 'attack_live'):.3f} |")


if __name__ == "__main__":
    main()
