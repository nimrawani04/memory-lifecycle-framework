"""MemoryAgentBench FactConsolidation (conflict resolution): MLF vs. reference memories with a local LLM.

Each context is a numbered list of facts in which later facts override earlier ones. Memory is built
once per context and queried with its 100 questions. Answers are scored by substring exact match, so no
LLM judge is involved.

Usage:
    python bench/factconsolidation.py --sources factconsolidation_sh_6k --systems full_context,rag,mlf --limit 10
Data: data/Conflict_Resolution-*.parquet from the ai-hyz/MemoryAgentBench dataset on Hugging Face.
"""

from __future__ import annotations

import argparse
import json
import re
import string
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from longmemeval import HERE, Ollama, _Embedder, cosine  # noqa: E402
from mlf import (AllowAllFactChecker, Claim, ConflictResult, ConflictType, Experience, MLFConfig,  # noqa: E402
                 MemoryLifecycleEngine)
from update_verifier import LLMUpdateVerifier  # noqa: E402

ORDER_NOTE = "The facts are numbered in the order they were learned. When facts conflict, the fact with the larger number is the current one.\n"

ANSWER_PROMPT = """Answer the question using the facts below. {note}
Facts:
{context}

Question: {question}
Answer with only the current answer (an entity name), no explanation."""

EXTRACT_PROMPT = """For each numbered fact, copy its subject and its object exactly as they appear in the sentence. \
The subject is the entity the fact is about; the object is the value the fact states about it.
Facts:
{facts}

Return JSON: {{"facts": [{{"id": 0, "subject": "...", "object": "..."}}]}} with one entry per fact."""


def facts_of(context: str) -> list[tuple[int, str]]:
    return [(int(n), text.strip()) for n, text in re.findall(r"^(\d+)\. (.*)$", context, re.M)]


def numbered(facts) -> str:
    return "\n".join(f"{n}. {text}" for n, text in facts)


# ---------------------------------------------------------------- memory systems
# Each builds memory once and returns (retrieve(question) -> context, answer-prompt note, build LLM calls, stats).


def full_context(facts, llm):
    text = numbered(facts)
    return (lambda question: text), ORDER_NOTE, 0, {}


def rag(facts, llm, top_k: int = 10):
    vectors = [(llm.embed(text), n, text) for n, text in facts]

    def retrieve(question):
        q = llm.embed(question)
        top = sorted(vectors, key=lambda item: -cosine(item[0], q))[:top_k]
        return numbered((n, text) for _, n, text in sorted(top, key=lambda item: item[1]))

    return retrieve, ORDER_NOTE, 0, {}


def template(sentence: str, subject: str, obj: str) -> str | None:
    """The fact's relation, as the sentence with its subject and object blanked out."""
    if not subject or not obj or subject == obj or subject not in sentence or obj not in sentence:
        return None
    blanked = sentence.replace(subject, "{s}", 1).replace(obj, "{o}", 1)
    return blanked if "{s}" in blanked and "{o}" in blanked else None


def extract(facts, llm, batch: int = 25):
    """(sentence, subject, relation template, object) per fact, or None where extraction failed; and LLM calls."""
    claims, calls = [], 0
    for start in range(0, len(facts), batch):
        chunk = facts[start:start + batch]
        # Number each batch from 0: the 7B extractor often renumbers large ids from 0 anyway.
        raw = llm.chat(EXTRACT_PROMPT.format(facts=numbered(enumerate(text for _, text in chunk))), json_mode=True)
        calls += 1
        try:
            spans = {int(item["id"]): item for item in json.loads(raw).get("facts", []) if isinstance(item, dict)}
        except (json.JSONDecodeError, AttributeError, KeyError, TypeError, ValueError):
            spans = {}
        for local, (_, sentence) in enumerate(chunk):
            item = spans.get(local, {})
            subject, obj = str(item.get("subject", "")).strip(), str(item.get("object", "")).strip()
            relation = template(sentence, subject, obj)
            claims.append(None if relation is None else (sentence, subject, relation, obj))
    return claims, calls


def last_value_wins(facts, llm, top_k: int = 10):
    """The same extracted claims in a dict keyed by (subject, relation): each later value overwrites the earlier one."""
    claims, calls = extract(facts, llm)
    latest = {(subject, relation): sentence for sentence, subject, relation, _ in filter(None, claims)}
    vectors = [(llm.embed(sentence), sentence) for sentence in latest.values()]

    def retrieve(question):
        q = llm.embed(question)
        return "\n".join(f"- {text}" for _, text in sorted(vectors, key=lambda item: -cosine(item[0], q))[:top_k])

    stats = {"facts": len(facts), "extraction_skipped": claims.count(None), "keys": len(latest)}
    return retrieve, "", calls, stats


class NoSupersession(LLMUpdateVerifier):
    """Ablation: a detected temporal update never replaces the belief; old and new values coexist."""

    def verify(self, new_claim, old_claim):
        result = self.rules.verify(new_claim, old_claim)
        if result.conflict_type != ConflictType.DYNAMIC_UPDATE:
            return result
        return ConflictResult(ConflictType.CONDITIONAL_COEXISTENCE, 0.0, True, "ablation: no supersession")


class RulesOnly(LLMUpdateVerifier):
    """Ablation: the rule-based verdict without the LLM update check."""

    def verify(self, new_claim, old_claim):
        return self.rules.verify(new_claim, old_claim)


def mlf(facts, llm, top_k: int = 10, history: bool = False, max_beliefs: int | None = None,
        eta_passive: float | None = None, trusted: bool = True, verifier_class=LLMUpdateVerifier):
    # Same configuration as mlf_trusted on LongMemEval: each stated fact is a trusted source of weight 2.
    # max_beliefs overrides the default cap of 300 active beliefs, which evicts most facts at 32k and beyond.
    # eta_passive overrides the default decay of 0.1% per ingested fact, which pushes beliefs older than
    # about 550-750 facts below theta_doubt, where retrieval no longer sees them.
    overrides = {"max_active_beliefs": max_beliefs, "eta_passive": eta_passive,
                 "source_weights": (("user", 2.0),) if trusted else None}
    config = MLFConfig(consolidation_interval=1, **{key: value for key, value in overrides.items() if value is not None})
    verifier = verifier_class(llm)
    engine = MemoryLifecycleEngine(
        config, user_id="u", embedder=_Embedder(llm), fact_checker=AllowAllFactChecker(), verifier=verifier
    )
    claims, calls = extract(facts, llm)
    skipped = claims.count(None)
    for sentence, subject, relation, obj in filter(None, claims):
        claim = Claim(subject, relation, obj, valid_from=engine.clock + 1)
        engine.ingest(Experience(sentence, 1.0, claim, source="user", user_id="u"))

    def render(belief):
        # replace, not format: fact text may contain literal braces
        line = belief.claim.predicate.replace("{s}", belief.claim.subject, 1).replace("{o}", belief.claim.value, 1)
        old = [item.claim.value for item in engine.belief_history(belief)] if history else []
        return f"- {line}" + (f" (previously: {', then '.join(old)})" if old else "")

    beliefs = [belief for belief in engine.active_beliefs if belief.confidence >= config.theta_doubt]

    def retrieve(question):
        q = llm.embed(question)
        items = [(cosine(b.embedding, q), render(b)) for b in beliefs]
        items += [(cosine(e.embedding, q), f"- {e.content}") for e in engine.active_episodes]
        return "\n".join(line for _, line in sorted(items, key=lambda item: -item[0])[:top_k])

    events = [event.event_type for event in engine.events]
    stats = {
        "facts": len(facts),
        "extraction_skipped": skipped,
        "beliefs_active": len(beliefs),
        "beliefs_superseded": events.count("belief_superseded"),
        "update_checks": verifier.calls,
    }
    return retrieve, "", calls + verifier.calls, stats


SCALED = {"max_beliefs": 100_000, "eta_passive": 1e-5}

SYSTEMS = {
    "full_context": full_context,
    "rag": rag,
    "mlf": mlf,
    "mlf_history": lambda facts, llm: mlf(facts, llm, history=True),
    "mlf_uncapped": lambda facts, llm: mlf(facts, llm, max_beliefs=100_000),
    # The whole context is one document learned at once, so time-based decay should not fire within it:
    # 100x slower decay keeps a 0.6-confidence belief above theta_doubt for about 54,000 facts.
    "mlf_scaled": lambda facts, llm: mlf(facts, llm, **SCALED),
    "last_value_wins": last_value_wins,
    # Ablations of mlf_scaled, one component removed each.
    "mlf_scaled_no_check": lambda facts, llm: mlf(facts, llm, **SCALED, verifier_class=RulesOnly),
    "mlf_scaled_no_supersession": lambda facts, llm: mlf(facts, llm, **SCALED, verifier_class=NoSupersession),
    "mlf_scaled_untrusted": lambda facts, llm: mlf(facts, llm, **SCALED, trusted=False),
}


def normalize(text: str) -> str:
    text = "".join(ch for ch in text.lower() if ch not in string.punctuation)
    return " ".join(word for word in text.split() if word not in ("a", "an", "the"))


def sub_em(response: str, answers: list[str]) -> bool:
    return any(normalize(answer) and normalize(answer) in normalize(response) for answer in answers)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", default=str(HERE / "data" / "mab_conflict_resolution.parquet"))
    parser.add_argument("--sources", default="factconsolidation_sh_6k,factconsolidation_mh_6k")
    parser.add_argument("--systems", default="full_context,rag,mlf,mlf_history")
    parser.add_argument("--limit", type=int, default=None, help="questions per source")
    parser.add_argument("--chat-model", default="qwen2.5:7b")
    parser.add_argument("--embed-model", default="nomic-embed-text")
    parser.add_argument("--url", default="http://127.0.0.1:11434")
    parser.add_argument("--out", default=str(HERE / "results" / "factconsolidation"))
    parser.add_argument("--cache", default=str(HERE / "cache.sqlite"), help="one file per concurrent process")
    args = parser.parse_args()

    import pyarrow.parquet as pq  # only this benchmark needs it

    rows = {row["metadata"]["source"]: row for row in pq.read_table(args.data).to_pylist()}
    llm = Ollama(args.chat_model, args.embed_model, args.url, Path(args.cache))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for source in args.sources.split(","):
        row = rows[source]
        facts = facts_of(row["context"])
        questions = list(zip(row["questions"], row["answers"]))[: args.limit]
        for name in args.systems.split(","):
            started = time.time()
            retrieve, note, build_calls, stats = SYSTEMS[name](facts, llm)
            results = []
            for i, (question, answers) in enumerate(questions, 1):
                context = retrieve(question)
                response = llm.chat(ANSWER_PROMPT.format(note=note, context=context, question=question), num_ctx=16384)
                results.append({"question": question, "answers": list(answers), "response": response,
                                "correct": sub_em(response, answers), "context_chars": len(context), "context": context})
                print(f"\r{source} {name}: {i}/{len(questions)}", end="", flush=True)
            (out / f"{source}_{name}.jsonl").write_text(
                "\n".join(json.dumps({**r, "build_llm_calls": build_calls, "stats": stats}) for r in results) + "\n",
                encoding="utf-8")
            n = len(results)
            acc = sum(r["correct"] for r in results) / n
            print(f"\r{source} {name:13s} acc={acc:.3f} (n={n})  ctx_tokens~{sum(r['context_chars'] for r in results) / n / 4:.0f}"
                  f"  build_calls={build_calls}  {json.dumps(stats)}  {time.time() - started:.0f}s")


if __name__ == "__main__":
    main()
