"""Memory accuracy on the noise test, apart from the answering model.

For every perturbed question: does the memory hold the true value (held), does the retrieved context state it
(shown; for MLF also on a belief line, not an [unverified] report), does it state the rival value (rival
shown), and does it show the truth without the rival (clean)? Memory is rebuilt
from the cached LLM calls of bench/noise.py, so no new chat calls are made.

Usage: python bench/memory_accuracy.py --cache bench/cache_sweep.sqlite
"""

from __future__ import annotations

import argparse
import inspect
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import noise as nz  # noqa: E402
from mlf.models import _normalise  # noqa: E402

# (source, seed, noise repeats, shift repeats, systems)
MAIN = "lww_all,lww_trusted,lww_repeat3,lww_repeat10,mlf_gated"
RUNS = [("factconsolidation_sh_6k", 0, r, r, "lww_all,lww_trusted,lww_repeat10,mlf_gated") for r in (1, 2, 4, 6, 8, 10, 12, 15)]
RUNS += [("factconsolidation_sh_6k", seed, 1, 12, MAIN) for seed in (0, 1, 2)]
RUNS += [("factconsolidation_sh_32k", 0, 1, 12, MAIN)]


def targets(claims, questions, plan, stream):
    """Per perturbed question: kind, target key, true value, the text stating it, and the texts stating its rival
    (the injected wrong value for noise, the replaced old value for a shift)."""
    out = []
    for (question, answers), (kind, truth) in zip(questions, plan):
        if kind == "control":
            out.append(None)
            continue
        index = nz.target_index(claims, question, answers)
        sentence, subject, relation, value = claims[index]
        reports = {t for t, c, source in stream if source != "user" and c and (c[1], c[2]) == (subject, relation)}
        if kind == "noise":
            value, text, rivals = value, sentence, reports
        else:
            value, text, rivals = truth[0], nz.render(relation, subject, truth[0]), {sentence}
        out.append((kind, subject, relation, value, text, rivals))
    return out


def shows(context: str, texts, belief_lines_only: bool = False) -> bool:
    """Whether a context line states one of these texts (an exact fact line, not just its value)."""
    lines = [line for line in context.splitlines() if not (belief_lines_only and nz.TAG.strip() in line)]
    return any(nz.normalize(text) in nz.normalize(line) for line in lines for text in texts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", default=str(nz.HERE / "data" / "mab_conflict_resolution.parquet"))
    parser.add_argument("--cache", default=str(nz.HERE / "cache_sweep.sqlite"))
    parser.add_argument("--url", default="http://127.0.0.1:11434")
    parser.add_argument("--out", default=str(nz.HERE / "results" / "noise" / "memory_accuracy.jsonl"))
    args = parser.parse_args()

    import pyarrow.parquet as pq

    rows = {row["metadata"]["source"]: row for row in pq.read_table(args.data).to_pylist()}
    llm = nz.Ollama("qwen2.5:7b", "nomic-embed-text", args.url, Path(args.cache))
    calls_before = llm.db.execute("select count(*) from cache").fetchone()[0]
    records = []
    for source, seed, n_rep, s_rep, systems in RUNS:
        facts = nz.facts_of(rows[source]["context"])
        questions = list(zip(rows[source]["questions"], rows[source]["answers"]))
        claims, _ = nz.extract(facts, llm)
        stream, plan = nz.perturb(facts, claims, questions, seed, n_rep, s_rep)
        tagged = targets(claims, questions, plan, stream)
        for name in systems.split(","):
            retrieve, _ = nz.SYSTEMS[name](stream, llm)
            state = inspect.getclosurevars(retrieve).nonlocals
            if name.startswith("mlf"):
                held_values = {}
                for belief in state["beliefs"]:
                    held_values.setdefault(belief.claim.topic_key, set()).add(_normalise(belief.claim.value))
            else:
                texts = {text for _, text in state["vectors"]}
            fields = ("n", "held", "shown", "belief_shown", "rival_shown", "clean")
            counts = {kind: dict.fromkeys(fields, 0) for kind in ("noise", "shift")}
            for (question, _), target in zip(questions, tagged):
                if target is None:
                    continue
                kind, subject, relation, value, text, rivals = target
                if name.startswith("mlf"):
                    held = _normalise(value) in held_values.get((_normalise(subject), _normalise(relation)), set())
                else:
                    held = text in texts
                context = retrieve(question)
                c = counts[kind]
                c["n"] += 1
                c["held"] += held
                shown, rival = shows(context, {text}), shows(context, rivals)
                c["shown"] += shown
                c["belief_shown"] += shows(context, {text}, belief_lines_only=True)
                c["rival_shown"] += rival
                c["clean"] += shown and not rival
            record = {"source": source, "seed": seed, "noise_repeats": n_rep, "shift_repeats": s_rep,
                      "system": name, **{f"{k}_{m}": v for k, c in counts.items() for m, v in c.items()}}
            records.append(record)
            print(json.dumps(record), flush=True)
    Path(args.out).write_text("\n".join(map(json.dumps, records)) + "\n", encoding="utf-8")
    added = llm.db.execute("select count(*) from cache").fetchone()[0] - calls_before
    print(f"cache entries added: {added}", flush=True)


if __name__ == "__main__":
    main()
