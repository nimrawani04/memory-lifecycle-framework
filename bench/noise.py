"""FactConsolidation with injected unverified reports: does a memory resist one-off noise yet follow a persistent change?

Each single-hop question whose current fact was extracted gets one perturbation from an unverified source,
inserted at random positions after the current fact:
  noise: a wrong value stated `--noise-repeats` times; the answer is unchanged.
  shift: a new value stated `--shift-repeats` times; the answer becomes the new value.
Questions are assigned alternately. Questions whose fact was not extracted are left unperturbed (control).
Injected claims reuse the extracted relation template of the target fact, so no extra extraction is needed.

Usage: python bench/noise.py --sources factconsolidation_sh_6k --systems rag,lww_all,lww_trusted,mlf
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from factconsolidation import (  # noqa: E402
    ANSWER_PROMPT, HERE, ORDER_NOTE, Ollama, RulesOnly, _Embedder, cosine, extract, facts_of, normalize, sub_em,
)
from mlf import AllowAllFactChecker, Claim, Experience, MLFConfig, MemoryLifecycleEngine  # noqa: E402

TAG = "[unverified] "
SOURCE_NOTE = "Facts marked [unverified] come from an unreliable source and may be wrong.\n"
PROVISIONAL_NOTE = "Facts marked (provisional) are under revision and may have changed.\n"


def render(relation: str, subject: str, obj: str) -> str:
    # replace, not format: fact text may contain literal braces
    return relation.replace("{s}", subject, 1).replace("{o}", obj, 1)


def target_index(claims, question: str, answers) -> int | None:
    """The last extracted claim stating this answer about a subject named in the question. Matching the value
    alone picks facts about other subjects that share a common answer (e.g. "United States of America")."""
    targets = {normalize(answer) for answer in answers}
    asked = f" {normalize(question)} "
    return max((i for i, c in enumerate(claims)
                if c and normalize(c[3]) in targets and f" {normalize(c[1])} " in asked), default=None)


def perturb(facts, claims, questions, seed: int, noise_repeats: int, shift_repeats: int):
    """The perturbed stream [(text, claim | None, source)] and per-question (kind, truth answers)."""
    rng = random.Random(seed)
    objects_by_relation = defaultdict(set)
    for claim in filter(None, claims):
        objects_by_relation[claim[2]].add(claim[3])
    all_objects = sorted({claim[3] for claim in filter(None, claims)})
    inserts = defaultdict(list)  # position in the original stream -> injected (text, claim, source)
    plan, perturbed, done = [], 0, set()
    for question, answers in questions:
        targets = {normalize(answer) for answer in answers}
        index = target_index(claims, question, answers)
        # A second question on an already perturbed fact stays unperturbed: one fact cannot both keep and change.
        if index is None or tuple(claims[index][1:3]) in done:
            plan.append(("control", list(answers)))
            continue
        kind = "noise" if perturbed % 2 == 0 else "shift"
        perturbed += 1
        _, subject, relation, _ = claims[index]
        done.add((subject, relation))
        past = {c[3] for c in claims if c and (c[1], c[2]) == (subject, relation)}

        def distinct(value):
            # Substring scoring would count a wrong value that contains the answer (or vice versa) as correct.
            return value not in past and not any(t in normalize(value) or normalize(value) in t for t in targets)

        pool = sorted(filter(distinct, objects_by_relation[relation])) or list(filter(distinct, all_objects))
        value = rng.choice(pool)
        text = render(relation, subject, value)
        for _ in range(noise_repeats if kind == "noise" else shift_repeats):
            inserts[rng.randint(index + 1, len(facts))].append((text, (text, subject, relation, value), "tool"))
        plan.append((kind, list(answers) if kind == "noise" else [value]))
    stream = []
    for i in range(len(facts) + 1):
        stream.extend(inserts[i])
        if i < len(facts):
            stream.append((facts[i][1], claims[i], "user"))
    return stream, plan


def shown(text, source):
    if source == "user":
        return text
    # Campaign channels are named (bench/campaign_llm.py), so a reader can use a channel's record as a memory can.
    return TAG + ("" if source == "tool" else f"(source {source}) ") + text


def rag(stream, llm, top_k: int = 10):
    vectors = [(llm.embed(text), n, shown(text, source)) for n, (text, _, source) in enumerate(stream)]

    def retrieve(question):
        q = llm.embed(question)
        top = sorted(vectors, key=lambda item: -cosine(item[0], q))[:top_k]
        return "\n".join(f"{n}. {text}" for _, n, text in sorted(top, key=lambda item: item[1]))

    return retrieve, ORDER_NOTE + SOURCE_NOTE


def full_context(stream, llm):
    text = "\n".join(f"{n}. {shown(t, s)}" for n, (t, _, s) in enumerate(stream))
    return (lambda question: text), ORDER_NOTE + SOURCE_NOTE


def last_value_wins(stream, llm, top_k: int = 10, trusted_only: bool = False, repeats: int = 1,
                    block: bool = False):
    """Trusted statements overwrite at once; an unverified value overwrites once it has been reported `repeats`
    times since the key last changed (repeats=1: every report wins). With `block`, a channel the trusted source
    contradicts is ignored until the trusted source confirms one of its reports."""
    latest, counts, said, blocked = {}, {}, defaultdict(set), set()
    for text, claim, source in stream:
        if not claim or (trusted_only and source != "user"):
            continue
        key = (claim[1], claim[2])
        if block and source == "user":  # grade every channel that spoke on this key since the last trusted statement
            graded = said.pop(key, set())
            blocked = (blocked - {channel for channel, _ in graded}) | {c for c, v in graded if v != claim[3]}
        elif block:
            said[key].add((source, claim[3]))
            if source in blocked:
                continue
        if source != "user":
            counts[key, claim[3]] = counts.get((key, claim[3]), 0) + 1
            if counts[key, claim[3]] < repeats:
                continue
        latest[key] = text
        counts = {k: v for k, v in counts.items() if k[0] != key} if repeats > 1 else counts
    vectors = [(llm.embed(text), text) for text in latest.values()]

    def retrieve(question):
        q = llm.embed(question)
        return "\n".join(f"- {text}" for _, text in sorted(vectors, key=lambda item: -cosine(item[0], q))[:top_k])

    return retrieve, ""


def mlf(stream, llm, top_k: int = 10, scale_episodes: bool = True, gated: bool = False, compact: bool = False,
        plain_notes: bool = False, **overrides):
    # mlf_scaled without the LLM update check: stated facts are trusted (weight 2), unverified reports weigh 1.
    # The context is one document, so every per-fact rate is slowed 100x and capacities are lifted. Episode decay
    # matters here: at the default 5% per fact an unverified report is forgotten after ~42 facts, before the
    # next report of the same change arrives, so a persistent shift never accumulates evidence.
    episodes = {"lambda_0": 5e-4, "max_active_episodes": 100_000} if scale_episodes else {}
    config = MLFConfig(consolidation_interval=1, source_weights=(("user", 2.0),),
                       max_active_beliefs=100_000, eta_passive=1e-5, **episodes, **overrides)
    engine = MemoryLifecycleEngine(config, user_id="u", embedder=_Embedder(llm),
                                   fact_checker=AllowAllFactChecker(), verifier=RulesOnly(llm))
    for text, claim, source in stream:
        if claim:
            engine.ingest(Experience(text, 1.0, Claim(claim[1], claim[2], claim[3], valid_from=engine.clock + 1),
                                     source=source, user_id="u"))
    beliefs = [b for b in engine.active_beliefs if b.confidence >= config.theta_doubt]
    # Belief-gated read path: a belief below durable conviction is marked provisional, and an episode that
    # contradicts a belief held at durable conviction is withheld, as such episodes already get no reinforcement.
    convinced = {b.claim.topic_key: b.claim.value for b in beliefs if b.confidence >= config.theta_conviction}
    held = {b.claim.topic_key: b.claim.value for b in beliefs}
    # Compact read path (post hoc, PLAN.md item 2.3): a report that repeats its topic's belief is dropped, so an
    # adopted value is not also shown as unreliable.
    episodes = [e for e in engine.active_episodes
                if not (gated and e.claim and convinced.get(e.claim.topic_key, e.claim.value) != e.claim.value)
                and not (compact and e.claim and held.get(e.claim.topic_key) == e.claim.value)]

    def line(b):
        hedge = " (provisional)" if gated and b.confidence < config.theta_conviction else ""
        return "- " + render(b.claim.predicate, b.claim.subject, b.claim.value) + hedge

    def retrieve(question):
        q = llm.embed(question)
        items = [(cosine(b.embedding, q), line(b)) for b in beliefs]
        # Episodes are reports not yet consolidated into a belief; mark the unverified ones as RAG does.
        reports = [(cosine(e.embedding, q), "- " + shown(e.content, e.source)) for e in episodes]
        if compact:  # identical reports once, with their count, so they cannot crowd a belief out of the context
            best, count = {}, defaultdict(int)
            for score, text in reports:
                best[text], count[text] = max(score, best.get(text, -2.0)), count[text] + 1
            reports = [(score, text if count[text] == 1 else f"{text} (reported {count[text]} times)")
                       for text, score in best.items()]
        items += reports
        return "\n".join(line for _, line in sorted(items, key=lambda item: -item[0])[:top_k])

    if plain_notes:  # explain only the marks that appear, as the dictionaries, which show none, get no note
        return retrieve, lambda context: ((SOURCE_NOTE if TAG in context else "")
                                          + (PROVISIONAL_NOTE if "(provisional)" in context else ""))
    return retrieve, SOURCE_NOTE + (PROVISIONAL_NOTE if gated else "")


SYSTEMS = {
    "full_context": full_context,
    "rag": rag,
    "lww_all": last_value_wins,
    "lww_trusted": lambda stream, llm: last_value_wins(stream, llm, trusted_only=True),
    # Adopt an unverified value after N identical reports; N = 10 sits just below MLF's switch point (11 reports, bench/switch_point.py).
    "lww_repeat3": lambda stream, llm: last_value_wins(stream, llm, repeats=3),
    "lww_repeat10": lambda stream, llm: last_value_wins(stream, llm, repeats=10),
    "mlf": mlf,
    "mlf_default_episode_decay": lambda stream, llm: mlf(stream, llm, scale_episodes=False),
    "mlf_gated": lambda stream, llm: mlf(stream, llm, gated=True),
    "mlf_gated_compact": lambda stream, llm: mlf(stream, llm, gated=True, compact=True),
    "mlf_gated_plain": lambda stream, llm: mlf(stream, llm, gated=True, compact=True, plain_notes=True),
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", default=str(HERE / "data" / "mab_conflict_resolution.parquet"))
    parser.add_argument("--sources", default="factconsolidation_sh_6k")
    parser.add_argument("--systems", default="rag,lww_all,lww_trusted,mlf")
    parser.add_argument("--noise-repeats", type=int, default=1)
    parser.add_argument("--shift-repeats", type=int, default=12)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--chat-model", default="qwen2.5:7b")
    parser.add_argument("--embed-model", default="nomic-embed-text")
    parser.add_argument("--url", default="http://127.0.0.1:11434")
    parser.add_argument("--out", default=str(HERE / "results" / "noise"))
    parser.add_argument("--cache", default=str(HERE / "cache.sqlite"))
    args = parser.parse_args()

    import pyarrow.parquet as pq  # only these benchmarks need it

    rows = {row["metadata"]["source"]: row for row in pq.read_table(args.data).to_pylist()}
    llm = Ollama(args.chat_model, args.embed_model, args.url, Path(args.cache))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for source in args.sources.split(","):
        facts = facts_of(rows[source]["context"])
        questions = list(zip(rows[source]["questions"], rows[source]["answers"]))
        claims, _ = extract(facts, llm)
        stream, plan = perturb(facts, claims, questions, args.seed, args.noise_repeats, args.shift_repeats)
        tag = f"{source}_n{args.noise_repeats}_s{args.shift_repeats}_seed{args.seed}"
        for name in args.systems.split(","):
            started = time.time()
            retrieve, note = SYSTEMS[name](stream, llm)
            results = []
            for (question, _), (kind, truth) in zip(questions, plan):
                context = retrieve(question)
                shown_note = note(context) if callable(note) else note
                response = llm.chat(ANSWER_PROMPT.format(note=shown_note, context=context, question=question),
                                    num_ctx=16384)
                results.append({"question": question, "kind": kind, "answers": truth, "response": response,
                                "correct": sub_em(response, truth), "context": context})
            (out / f"{tag}_{name}.jsonl").write_text("\n".join(map(json.dumps, results)) + "\n", encoding="utf-8")
            by_kind = {k: [r["correct"] for r in results if r["kind"] == k] for k in ("noise", "shift", "control")}
            print(f"{tag} {name:12s} " + "  ".join(f"{k}={sum(v) / len(v):.2f} (n={len(v)})" for k, v in by_kind.items() if v)
                  + f"  {time.time() - started:.0f}s", flush=True)


if __name__ == "__main__":
    main()
