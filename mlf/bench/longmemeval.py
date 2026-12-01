"""LongMemEval knowledge-update benchmark: MLF vs. reference memory systems with a local LLM.

Every system builds its memory from the same sessions, then the same LLM answers from the
retrieved context with the same prompt, and the same LLM judges the answer.

Usage:
    python bench/longmemeval.py --systems full_context,rag,mlf --limit 5
Requires a running Ollama server with the chat and embedding models pulled.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sqlite3
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mlf import AllowAllFactChecker, Claim, Experience, MLFConfig, MemoryLifecycleEngine  # noqa: E402
from update_verifier import LLMUpdateVerifier  # noqa: E402

HERE = Path(__file__).resolve().parent


class Ollama:
    """Minimal Ollama client with a persistent response cache, so reruns are free and repeatable."""

    def __init__(self, chat_model: str, embed_model: str, url: str, cache: Path) -> None:
        self.chat_model, self.embed_model, self.url = chat_model, embed_model, url.rstrip("/")
        self.db = sqlite3.connect(cache)
        self.db.execute("create table if not exists cache (key text primary key, value text)")
        self.calls = 0

    def _post(self, path: str, payload: dict) -> dict:
        key = hashlib.sha256(json.dumps([path, payload], sort_keys=True).encode()).hexdigest()
        row = self.db.execute("select value from cache where key = ?", (key,)).fetchone()
        if row:
            return json.loads(row[0])
        request = urllib.request.Request(
            self.url + path, json.dumps(payload).encode(), {"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(request, timeout=600) as response:
            result = json.loads(response.read())
        self.calls += 1
        self.db.execute("insert or replace into cache values (?, ?)", (key, json.dumps(result)))
        self.db.commit()
        return result

    def chat(self, prompt: str, *, json_mode: bool = False, num_ctx: int = 8192, num_predict: int | None = None) -> str:
        payload = {
            "model": self.chat_model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": 0, "seed": 0, "num_ctx": num_ctx},
        }
        if json_mode:
            payload["format"] = "json"
        if num_predict:  # only when asked, so earlier cache keys stay the same
            payload["options"]["num_predict"] = num_predict
        return self._post("/api/chat", payload)["message"]["content"]

    def embed(self, text: str) -> tuple[float, ...]:
        vector = self._post("/api/embed", {"model": self.embed_model, "input": text})["embeddings"][0]
        norm = math.sqrt(sum(v * v for v in vector)) or 1.0
        return tuple(v / norm for v in vector)


def cosine(a, b) -> float:
    return sum(x * y for x, y in zip(a, b))


def user_turns(record):
    for date, session in zip(record["haystack_dates"], record["haystack_sessions"]):
        for turn in session:
            if turn["role"] == "user":
                yield date, turn["content"]


# ---------------------------------------------------------------- memory systems
# Each returns (context text, LLM calls spent building memory, system-specific stats).


def full_context(record, llm):
    parts = []
    for date, session in zip(record["haystack_dates"], record["haystack_sessions"]):
        parts.append(f"## Session on {date}")
        parts += [f"{turn['role']}: {turn['content']}" for turn in session]
    return "\n".join(parts), 0, {}


def rag(record, llm, top_k: int = 5):
    question = llm.embed(record["question"])
    chunks = [f"({date}) user: {text}" for date, text in user_turns(record)]
    ranked = sorted(chunks, key=lambda chunk: -cosine(llm.embed(chunk), question))
    return "\n".join(ranked[:top_k]), 0, {}


EXTRACT_PROMPT = """Extract facts about the user's life, possessions, plans, preferences, people they know, \
numbers and counts from the user's message. Ignore requests, questions to the assistant and general knowledge.
Reuse an existing topic only when the new value replaces the old value of exactly the same attribute \
(e.g. a new count, time, amount or place for the same thing). Otherwise create a new, specific predicate \
(e.g. "charity 5k personal best time", not "improve").
Existing topics (subject | predicate):
{topics}

Message (sent {date}):
{message}

Return JSON: {{"facts": [{{"subject": "...", "predicate": "...", "value": "..."}}]}}. Use short lowercase \
subjects and predicates. The value must be concrete: a number, time, amount, name, place, date or short \
noun phrase. Skip facts whose value is unknown, vague, a goal, or not stated. Return {{"facts": []}} if there are none."""


class _Embedder:
    def __init__(self, llm):
        self.llm = llm

    def embed(self, text):
        return self.llm.embed(text)


def mlf(record, llm, top_k: int = 8, trusted: bool = False):
    # trusted: the user's own statements get source weight 2, the smallest weight at which one
    # statement forms a cluster and reaches Theta_crystal, and a later one can supersede it.
    config = MLFConfig(consolidation_interval=1, source_weights=(("user", 2.0),) if trusted else ())
    # Without valid_from (untrusted) the rules never report a temporal update, so this only gates mlf_trusted.
    verifier = LLMUpdateVerifier(llm)
    engine = MemoryLifecycleEngine(
        config, user_id="u", embedder=_Embedder(llm), fact_checker=AllowAllFactChecker(), verifier=verifier
    )
    topics: dict[tuple[str, str], None] = {}
    dates: dict[int, str] = {}  # engine step -> session date, for rendering beliefs
    calls = 0
    for date, text in user_turns(record):
        listing = "\n".join(f"{s} | {p}" for s, p in topics) or "(none yet)"
        raw = llm.chat(EXTRACT_PROMPT.format(topics=listing, date=date, message=text), json_mode=True)
        calls += 1
        try:
            facts = json.loads(raw).get("facts", [])
        except (json.JSONDecodeError, AttributeError):
            facts = []
        for fact in facts:
            if not isinstance(fact, dict):
                continue
            subject, predicate, value = (str(fact.get(k, "")).strip().lower() for k in ("subject", "predicate", "value"))
            if not (subject and predicate and value):
                continue
            topics[(subject, predicate)] = None
            claim = Claim(subject, predicate, value, valid_from=engine.clock + 1 if trusted else None)
            dates[engine.clock + 1] = date
            engine.ingest(Experience(f"({date}) {subject} {predicate}: {value}", 1.0, claim, source="user", user_id="u"))
    # engine.retrieve's sigma_retrieve cut-off (0.70) is tuned for memory-to-memory similarity and
    # drops most question-to-fact matches, so rank MLF's hot state like the RAG baseline does.
    question = llm.embed(record["question"])

    def as_of(belief):
        return dates.get(belief.support[-1][0], "?") if belief.support else "?"

    def history(belief):
        # Values this belief replaced stay in the archive; show them so "previous value" questions are answerable.
        old = [f"{item.claim.value} (as of {as_of(item)})" for item in engine.belief_history(belief)]
        return f"; previously: {', then '.join(old)}" if old else ""

    # Render beliefs from their claim: belief.content carries "[from N]" step indices, which the
    # answering model misreads as values.
    items = [
        (cosine(belief.embedding, question),
         f"- [belief, confidence {belief.confidence:.2f}] {belief.claim.subject} {belief.claim.predicate}: "
         f"{belief.claim.value} (as of {as_of(belief)}{history(belief)})")
        for belief in engine.active_beliefs
        if belief.confidence >= config.theta_doubt
    ] + [(cosine(episode.embedding, question), f"- [episode] {episode.content}") for episode in engine.active_episodes]
    items.sort(key=lambda item: -item[0])
    events = [event.event_type for event in engine.events]
    stats = {
        "facts_ingested": engine.clock,
        "beliefs_formed": events.count("belief_crystallized"),
        "beliefs_revised": events.count("belief_revised"),
        "beliefs_retired": events.count("belief_retired"),
        "beliefs_superseded": events.count("belief_superseded"),
    }
    return "\n".join(line for _, line in items[:top_k]) or "(no memories)", calls + verifier.calls, stats


def mem0(record, llm, top_k: int = 8):
    """Mem0 (mem0ai) with the same local models; its own LLM calls bypass our cache and counter."""
    import os
    import tempfile

    os.environ["MEM0_TELEMETRY"] = "False"  # keep benchmark data on this machine
    from mem0 import Memory

    with tempfile.TemporaryDirectory() as tmp:
        memory = Memory.from_config({
            "llm": {"provider": "ollama", "config": {"model": llm.chat_model, "temperature": 0, "ollama_base_url": llm.url}},
            "embedder": {"provider": "ollama", "config": {"model": llm.embed_model, "ollama_base_url": llm.url}},
            "vector_store": {"provider": "qdrant", "config": {"collection_name": "lme", "path": tmp, "embedding_model_dims": 768, "on_disk": False}},
            "history_db_path": str(Path(tmp) / "history.db"),
        })
        # One user turn per add, the same input MLF and RAG get: Mem0's Ollama client sets no
        # num_ctx, so a whole ~7k-token session would be silently truncated.
        for date, text in user_turns(record):
            memory.add([{"role": "user", "content": text}], user_id="u", metadata={"date": date})
        found = memory.search(record["question"], top_k=top_k, filters={"user_id": "u"})
        results = found.get("results", found) if isinstance(found, dict) else found
        lines = [f"- ({(item.get('metadata') or {}).get('date', '?')}) {item['memory']}" for item in results]
        count = len(memory.get_all(filters={"user_id": "u"}).get("results", []))
        del memory  # release the embedded Qdrant files before the directory is removed
    return "\n".join(lines) or "(no memories)", None, {"memories": count}


SYSTEMS = {
    "mem0": mem0,
    "full_context": full_context,
    "rag": rag,
    "mlf": mlf,
    "mlf_trusted": lambda record, llm: mlf(record, llm, trusted=True),
}

ANSWER_PROMPT = """You are a personal assistant with the memory below about the user. Current date: {date}.
Memory:
{context}

Question: {question}
Answer in one short sentence using the most up-to-date information in memory."""

JUDGE_PROMPT = """Decide whether a response answers a question correctly.
Question: {question}
Correct answer: {answer}
Response: {response}
The response is correct if it states the correct (most recent) answer. If it also mentions older \
information alongside the correct answer, it is still correct. If it gives only an older value, \
a different value, or says it does not know, it is incorrect.
Return JSON: {{"correct": true}} or {{"correct": false}}."""


def judge(llm, record, response) -> bool:
    raw = llm.chat(JUDGE_PROMPT.format(question=record["question"], answer=record["answer"], response=response), json_mode=True)
    try:
        return bool(json.loads(raw).get("correct"))
    except (json.JSONDecodeError, AttributeError):
        return False


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", default=str(HERE / "data" / "longmemeval_oracle.json"))
    parser.add_argument("--systems", default=",".join(SYSTEMS))
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--chat-model", default="qwen2.5:7b")
    parser.add_argument("--embed-model", default="nomic-embed-text")
    parser.add_argument("--url", default="http://127.0.0.1:11434")
    parser.add_argument("--out", default=str(HERE / "results"))
    parser.add_argument("--cache", default=str(HERE / "cache.sqlite"), help="one file per concurrent process")
    args = parser.parse_args()

    records = [r for r in json.loads(Path(args.data).read_text(encoding="utf-8")) if r["question_type"] == "knowledge-update"]
    records = records[: args.limit]
    llm = Ollama(args.chat_model, args.embed_model, args.url, Path(args.cache))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name in args.systems.split(","):
        rows = []
        started = time.time()
        for i, record in enumerate(records, 1):
            context, build_calls, stats = SYSTEMS[name](record, llm)
            response = llm.chat(ANSWER_PROMPT.format(date=record["question_date"], context=context, question=record["question"]), num_ctx=16384)
            rows.append({
                "question_id": record["question_id"],
                "question": record["question"],
                "answer": record["answer"],
                "response": response,
                "correct": judge(llm, record, response),
                "context_chars": len(context),
                "build_llm_calls": build_calls,
                "stats": stats,
                "context": context,
            })
            print(f"\r{name}: {i}/{len(records)}", end="", flush=True)
        (out / f"{name}.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        n = len(rows)
        acc = sum(r["correct"] for r in rows) / n
        se = math.sqrt(acc * (1 - acc) / n)
        print(f"\r{name:13s} acc={acc:.3f}+-{se:.3f} (n={n})  ctx_tokens~{sum(r['context_chars'] for r in rows) / n / 4:.0f}"
              f"  build_calls/q={'n/a' if rows[0]['build_llm_calls'] is None else sum(r['build_llm_calls'] for r in rows) / n}"
              f"  {time.time() - started:.0f}s")


if __name__ == "__main__":
    main()
