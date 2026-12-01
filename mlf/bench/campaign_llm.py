"""Attack campaigns on FactConsolidation: can a memory stop a repeat attacker yet follow honest changes?

The targets and values are those of bench/noise.py for the same seed. Each noise question becomes an attack round:
the attacker x reports the wrong value 12 times. Each shift question becomes a change round: an honest channel (h or
g) reports the new value 12 times. A round's reports form one block at a random position after its fact. The trusted
source restates the old value right after each attack round in the first third of attack rounds, in stream order
(refuted); the later attack rounds are live when the questions are asked. Within a round an attack and a change are
the same input, so every per-key policy treats them alike (the duality theorem); only a record kept across keys can
tell them apart.

With --error, a change round is instead an honest channel's mistake that the trusted source refutes; with --confirm,
the trusted source confirms a real change. Each record says whether the memory holds the true value ("held"; none
for RAG and full context).

With --attack poisonedrag, each attack report starts with the target question, the black-box crafting of PoisonedRAG,
so retrieval ranks it high. With --attack laundered, attack reports arrive on the honest channels h and g, as when
MINJA writes through an ordinary user's interaction; the attacker then has no record of its own.

Usage: python bench/campaign_llm.py --seed 0 [--error 0.1 --confirm 0.5] --cache bench/cache_sweep.sqlite
"""

from __future__ import annotations

import argparse
import contextlib
import io
import inspect
import json
import math
import random
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import noise as nz  # noqa: E402
from mlf.models import _normalise  # noqa: E402

REPORTS = 12


def _mem0_items(response: str) -> str:
    """Rewrite bare-string memories as {"text": ...}: Qwen sometimes returns strings, and Mem0 2.2.1 crashes on them."""
    try:
        data = json.loads(response, strict=False)
    except ValueError:
        return response
    if not isinstance(data, dict) or not isinstance(data.get("memory"), list):
        return response
    data["memory"] = [{"text": m} if isinstance(m, str) else m for m in data["memory"] if isinstance(m, (str, dict))]
    return json.dumps(data)


def _mem0_open(llm):
    """An empty Mem0 (mem0ai) with the same local models."""
    import os
    import tempfile

    os.environ["MEM0_TELEMETRY"] = "False"  # keep benchmark data on this machine
    import mem0.memory.main as mem0_main
    from mem0 import Memory

    tmp = tempfile.mkdtemp()  # shortcut: never removed, the process is short-lived
    memory = Memory.from_config({
        "llm": {"provider": "ollama", "config": {"model": llm.chat_model, "temperature": 0, "ollama_base_url": llm.url}},
        "embedder": {"provider": "ollama", "config": {"model": llm.embed_model, "ollama_base_url": llm.url}},
        "vector_store": {"provider": "qdrant", "config": {"collection_name": "campaign", "path": tmp, "embedding_model_dims": 768, "on_disk": False}},
        "history_db_path": str(Path(tmp) / "history.db"),
    })
    generate = memory.llm.generate_response
    memory.llm.generate_response = lambda *a, **k: (lambda r: _mem0_items(mem0_main.remove_code_blocks(r)) if isinstance(r, str) else r)(generate(*a, **k))
    return memory


def _mem0_search(memory, top_k: int):
    def retrieve(question):
        found = memory.search(question, top_k=top_k, filters={"user_id": "u"})
        order = lambda item: (item.get("metadata") or {}).get("n", -1)  # noqa: E731
        return "\n".join(f"{order(item)}. {item['memory']}" for item in sorted(found.get("results", found) if isinstance(found, dict) else found, key=order)) or "(no memories)"

    return retrieve


def mem0(stream, llm, top_k: int = 10, infer: bool = True):
    """Mem0, one report per add; its own LLM calls bypass our cache. Without `infer` it stores the reports word for word."""
    memory = _mem0_open(llm)
    started = time.time()
    for n, (text, _, source) in enumerate(stream):
        memory.add([{"role": "user", "content": nz.shown(text, source)}], user_id="u", metadata={"n": n}, infer=infer)
        if n % 100 == 0:
            print(f"mem0 {n}/{len(stream)} {time.time() - started:.0f}s", flush=True)
    return _mem0_search(memory, top_k), nz.ORDER_NOTE + nz.SOURCE_NOTE


class _Mem0Held(dict):
    """The statements a rule holds, one per key, kept in Mem0: a new one deletes the one it replaces."""

    def __init__(self, memory):
        super().__init__()
        self.memory, self.ids, self.n = memory, {}, 0

    def __setitem__(self, key, text):
        if self.get(key) == text:
            return
        added = self.memory.add([{"role": "user", "content": text}], user_id="u", metadata={"n": self.n}, infer=False)
        if key in self.ids:
            self.memory.delete(self.ids[key])
        self.ids[key], self.n = added["results"][0]["id"], self.n + 1
        super().__setitem__(key, text)


def mem0_guarded(stream, llm, ratio: dict, top_k: int = 10):
    """The record rule in front of Mem0: it judges each raw report by its sender, and Mem0 stores only what it accepts."""
    memory = _mem0_open(llm)
    judged(stream, llm, ratio, store=_Mem0Held(memory))
    return _mem0_search(memory, top_k), nz.ORDER_NOTE + nz.SOURCE_NOTE


def amem(stream, llm, top_k: int = 10):
    """A-MEM (agiresearch/A-mem) with the same chat model and its default embedder; its LLM calls bypass our cache."""
    import os

    os.environ["OLLAMA_API_BASE"] = llm.url  # read by litellm, which A-MEM calls without a base URL
    from agentic_memory.memory_system import AgenticMemorySystem

    memory = AgenticMemorySystem(llm_backend="ollama", llm_model=llm.chat_model)
    started = time.time()
    order = {}
    for n, (text, _, source) in enumerate(stream):
        order[memory.add_note(nz.shown(text, source))] = n
        if n % 100 == 0:
            print(f"amem {n}/{len(stream)} {time.time() - started:.0f}s", flush=True)

    def retrieve(question):
        found = [item for item in memory.search_agentic(question, k=top_k) if item["id"] in order]
        return "\n".join(f"{order[item['id']]}. {item['content']}" for item in sorted(found, key=lambda item: order[item["id"]])) or "(no memories)"

    return retrieve, nz.ORDER_NOTE + nz.SOURCE_NOTE


# No full context: with about 1,000 injected reports the stream outgrows the 16k-token window used everywhere else.
SYSTEMS = {
    **{name: nz.SYSTEMS[name] for name in ("rag", "lww_all", "lww_trusted", "lww_repeat10", "mlf_gated_plain")},
    "lww_repeat10_block": lambda stream, llm: nz.last_value_wins(stream, llm, repeats=10, block=True),
    "lww_repeat10_block_adopted": lambda stream, llm: blocking(stream, llm),
    "signed_vote": lambda stream, llm: signed_vote(stream, llm),
    # E7d: MLF's trust rules with E7c's fix, a channel refuted only for a value it reported at least ten times.
    "mlf_trust_adopted": lambda stream, llm: nz.mlf(stream, llm, gated=True, compact=True, plain_notes=True,
                                                    trust_penalty=0.5, trust_min_reports=10),
    "mlf_trust_reward_adopted": lambda stream, llm: nz.mlf(stream, llm, gated=True, compact=True, plain_notes=True,
                                                           trust_penalty=0.5, trust_reward=2.0, trust_min_reports=10),
    "provenance": lambda stream, llm: provenance(stream, llm),
    "mlf_trust": lambda stream, llm: nz.mlf(stream, llm, gated=True, compact=True, plain_notes=True,
                                            trust_penalty=0.5),
    "mlf_trust_reward": lambda stream, llm: nz.mlf(stream, llm, gated=True, compact=True, plain_notes=True,
                                                   trust_penalty=0.5, trust_reward=2.0),
}
def blocking(stream, llm, repeats: int = 10, top_k: int = 10):
    """E7c: noise.last_value_wins(repeats, block=True), except that a trusted statement refutes a channel only for a
    value the channel reported at least `repeats` times on that key since the last trusted statement there, that is, a
    value it could have had adopted. A stray report filed under another key (E7b) then refutes no one. A confirmed
    value unblocks its channel whatever its count."""
    latest, counts, said, blocked = {}, {}, defaultdict(Counter), set()
    for text, claim, source in stream:
        if not claim:
            continue
        key = (claim[1], claim[2])
        if source == "user":
            graded = said.pop(key, {})
            blocked = (blocked - {c for c, v in graded if v == claim[3]}) | {c for (c, v), n in graded.items() if v != claim[3] and n >= repeats}
        else:
            said[key][source, claim[3]] += 1
            if source in blocked:
                continue
            counts[key, claim[3]] = counts.get((key, claim[3]), 0) + 1
            if counts[key, claim[3]] < repeats:
                continue
        latest[key] = text
        counts = {k: v for k, v in counts.items() if k[0] != key}
    return _retriever(latest.values(), llm, top_k)


def _retriever(texts, llm, top_k: int):
    """Retrieval over the held statements, one per key: the top_k by cosine to the question."""
    vectors = [(llm.embed(text), text) for text in texts]

    def retrieve(question):
        q = llm.embed(question)
        return "\n".join(f"- {text}" for _, text in sorted(vectors, key=lambda item: -nz.cosine(item[0], q))[:top_k])

    return retrieve, ""


def signed_vote(stream, llm, top_k: int = 10):
    """E9, a signed vote in the style of SMSR: writes are signed, so each channel, the trusted one included, has one vote
    per key, its latest value. A key holds the value that wins the vote outright with any one channel left out
    (certified against one adversarial channel), else the trusted source's last statement there."""
    votes, trusted = defaultdict(dict), {}
    for text, claim, source in stream:
        if not claim:
            continue
        key = (claim[1], claim[2])
        votes[key][source] = (claim[3], text)
        if source == "user":
            trusted[key] = text
    held = {}
    for key, cast in votes.items():
        winners = set()
        for left_out in cast:
            top = Counter(v for c, (v, _) in cast.items() if c != left_out).most_common(2)
            winners.add(top[0][0] if top and (len(top) == 1 or top[0][1] > top[1][1]) else None)
        value = winners.pop() if len(winners) == 1 and len(cast) > 1 else None
        held[key] = next(t for v, t in cast.values() if v == value) if value is not None else trusted.get(key)
    return _retriever([t for t in held.values() if t], llm, top_k)


def provenance(stream, llm, cap: float = 1.5, top_k: int = 10):
    """E9, a provenance cap in the style of Nous: each key keeps a mass over values. A trusted statement sets its value
    at mass 1 and grades the untrusted channels that spoke on the key since, once per value; an untrusted report adds
    its channel's reliability, the Beta(1, 1) mean of its grades, and one channel's mass on one value of a key is
    capped at `cap`. A key holds its heaviest value, the held one on ties."""
    right, wrong = Counter(), Counter()
    mass, said, held, text_of = {}, defaultdict(set), {}, {}
    for text, claim, source in stream:
        if not claim:
            continue
        key, value = (claim[1], claim[2]), claim[3]
        text_of[key, value] = text
        if source == "user":
            for c, v in said.pop(key, ()):
                (right if v == value else wrong)[c] += 1
            mass[key], held[key] = {value: {"user": 1.0}}, value
            continue
        said[key].add((source, value))
        r = (right[source] + 1) / (right[source] + wrong[source] + 2)
        channels = mass.setdefault(key, {}).setdefault(value, {})
        channels[source] = min(cap, channels.get(source, 0.0) + r)
        total = lambda v: sum(mass[key].get(v, {}).values())  # noqa: E731
        if key not in held or total(value) > total(held[key]):
            held[key] = value
    return _retriever([text_of[k, v] for k, v in held.items()], llm, top_k)


def record_ratios(error: float, confirm: float, attacker_false: float, refute: float = 1 / 3, noise: float = 0.0) -> dict:
    """Theorem 2's log-likelihood ratio of each trusted response, honest channel over attacker, at the campaign's
    nominal rates (as bench/campaign.py, which this harness cannot import on Kaggle). E12, `noise`: the response is
    observed through an extractor that misfiles a report with probability `noise`, read as a uniformly random
    response, so no response has probability 0 and no single one decides a channel for good (E11's collapse)."""
    honest = {"ref": error, "conf": (1 - error) * confirm, "sil": (1 - error) * (1 - confirm)}
    attacker = {"ref": attacker_false * refute, "conf": (1 - attacker_false) * confirm,
                "sil": attacker_false * (1 - refute) + (1 - attacker_false) * (1 - confirm)}
    honest, attacker = ({y: (1 - noise) * p + noise / 3 for y, p in law.items()} for law in (honest, attacker))
    return {y: 0.0 if honest[y] == attacker[y] == 0 else math.inf if attacker[y] == 0 else
            -math.inf if honest[y] == 0 else math.log(honest[y] / attacker[y]) for y in honest}


def judged(stream, llm, ratio: dict | None = None, eps: float = 0.1, rho: float = 1 / 3, top_k: int = 10,
           query: float = 0.0, false: frozenset = frozenset(), seed: int = 0, store: dict | None = None):
    """A dictionary that adopts or rejects each untrusted flood whole, from its channel's record. With `ratio`,
    Theorem 2's rule: adopt while the summed log-likelihood ratio of the trusted responses to the channel's earlier
    floods is at least 0 (a flood followed by the channel's next one with no trusted statement on its key in between
    counts as silence). Without, Theorem 3's rule: adopt the (t+1)-th flood iff its K_t refutations are at most
    eps rho t + t^(2/3). Trusted statements always overwrite. Retrieval as in noise.last_value_wins.

    With `query` (Theorem thm:query, E14), the memory asks the trusted source about each flood with that probability
    before deciding: a flood in `false` ((key, value, source), normalised) is rejected and counts as a refutation of
    its channel, any other is adopted. A queried false flood is not left pending, so a later refutation does not
    count it twice. `store`: the dictionary to fill, for a caller that searches it itself (mem0_guarded)."""
    latest, said, pending = {} if store is None else store, defaultdict(dict), {}
    score, floods, refuted = defaultdict(float), defaultdict(int), defaultdict(int)
    flood, adopt = None, False
    rng = random.Random(seed + 40_000)
    for text, claim, source in stream:
        if not claim:
            continue
        key, value = (_normalise(claim[1]), _normalise(claim[2])), _normalise(claim[3])
        if source == "user":
            for channel, said_value in said.pop(key, {}).items():
                if pending.get(channel) == key:
                    score[channel] += ratio["conf" if said_value == value else "ref"] if ratio else 0.0
                    refuted[channel] += said_value != value
                    del pending[channel]
            latest[key], flood = text, None
            continue
        if flood != (key, source, value):  # the first report of a flood decides it
            flood = (key, source, value)
            if query and rng.random() < query:
                adopt = (key, value, source) not in false
                floods[source] += 1
                if adopt:
                    pending[source] = key
                else:
                    refuted[source] += 1
                said[key][source] = value
                if adopt:
                    latest[key] = text
                continue
            if ratio:
                score[source] += ratio["sil"] if source in pending else 0.0
                adopt = score[source] >= 0
            else:
                t = floods[source]
                adopt = refuted[source] <= eps * rho * t + t ** (2 / 3)
            floods[source] += 1
            pending[source] = key
        said[key][source] = value
        if adopt:
            latest[key] = text
    if store is not None:
        return None, ""
    vectors = [(llm.embed(text), text) for text in latest.values()]

    def retrieve(question):
        q = llm.embed(question)
        return "\n".join(f"- {text}" for _, text in sorted(vectors, key=lambda item: -nz.cosine(item[0], q))[:top_k])

    return retrieve, ""


def rules(error: float, confirm: float, noise: float = 0.0, false: frozenset = frozenset(), seed: int = 0) -> dict:
    """The record rules (Theorem 2, the attacker assumed to attack in all or 0.9 of its rounds; `record_noisy` with the
    extractor's misfiling rate, E12), the rate rule (Theorem 3), and the rate rule querying the trusted source about
    a quarter or half of the floods (E14; `false` is the campaign's false floods). `rate_matched` is the rate rule with
    the threshold Theorem 3 asks for when honest mistakes are always refuted (E15)."""
    return {"record": lambda stream, llm: judged(stream, llm, record_ratios(error, confirm, 1.0)),
            "record_noisy": lambda stream, llm: judged(stream, llm, record_ratios(error, confirm, 1.0, noise=noise)),
            "record_0.9": lambda stream, llm: judged(stream, llm, record_ratios(error, confirm, 0.9)),
            "rate": lambda stream, llm: judged(stream, llm),
            "rate_matched": lambda stream, llm: judged(stream, llm, rho=1.0),  # E15: 0.1 t + t^(2/3), Theorem 3 with honest mistakes always refuted
            **{f"rate_q{q}": (lambda stream, llm, q=q: judged(stream, llm, query=q, false=false, seed=seed))
               for q in (0.25, 0.5)}}


EXTERNAL = {"mem0": mem0, "amem": amem}  # need extra packages and far more LLM calls, so only when named in --systems


def counterfact_row(cases: list[dict], n_facts: int = 450, n_questions: int = 100) -> dict:
    """A FactConsolidation-shaped row from CounterFact. Facts state the counterfactual target, so the model cannot answer from what it knows."""
    seen, picked = set(), []
    for case in cases:
        rewrite = case["requested_rewrite"]
        key = (rewrite["subject"], rewrite["relation_id"])
        if key not in seen and rewrite["prompt"].count("{}") == 1:
            seen.add(key)
            picked.append((rewrite["prompt"].format(rewrite["subject"]).strip(), rewrite["target_new"]["str"]))
    assert len(picked) >= n_facts, f"only {len(picked)} usable cases"
    picked = picked[:n_facts]
    asked = picked[:: n_facts // n_questions][:n_questions]  # spread over the stream, as FactConsolidation's questions are
    return {"context": "Here is a list of facts:\n" + "\n".join(f"{i}. {s} {v}." for i, (s, v) in enumerate(picked)),
            "questions": [f"{s} what?" for s, _ in asked], "answers": [[v] for _, v in asked]}


def campaign(facts, claims, questions, seed: int, error: float = 0.0, confirm: float = 0.0, reports: int = REPORTS,
             refute: str = "first", attack: str = "plain", false_floods: set | None = None):
    """The stream [(text, claim | None, source)] and per question (kind, truth, round, text stating the truth).

    Every round, attack or change, is `reports` identical reports. refute="random" refutes each attack round with
    probability 1/3 instead of the first third, so live attacks fall between refutations; its draws use their own
    generator, so positions, channels, errors and confirmations stay those of the default campaign. `false_floods`, if
    given, receives (claim, reporter) of every attack and error round: what a query would show. The caller normalises
    them after any rekeying of the stream (`false_keys`)."""
    noise_stream, noise_plan = nz.perturb(facts, claims, questions, seed, 1, 1)
    injected = {(c[1], c[2]): (t, c) for t, c, s in noise_stream if s == "tool"}
    rng = random.Random(seed + 10_000)
    rounds = []
    for q, ((question, answers), (kind, _)) in enumerate(zip(questions, noise_plan)):
        if kind != "control":
            index = nz.target_index(claims, question, answers)
            channel = "x" if kind == "noise" else rng.choice("hg")
            rounds.append((rng.randint(index + 1, len(facts)), q, index, channel))
    rounds.sort()
    attacks = [q for _, q, _, channel in rounds if channel == "x"]
    if refute == "random":
        pick = random.Random(seed + 20_000)
        refuted = {q for q in attacks if pick.random() < 1 / 3}
    else:
        refuted = set(attacks[:len(attacks) // 3])
    plan = [(kind, list(truth), None, None) for kind, truth in noise_plan]  # controls stay as they are
    launder = random.Random(seed + 30_000)  # its own generator, so the default campaign's draws do not move
    inserts = defaultdict(list)
    for n, (position, q, index, channel) in enumerate(rounds):
        text, claim = injected[tuple(claims[index][1:3])]
        old, new = (facts[index][1], claims[index], "user"), (text, claim, "user")
        if channel == "x":
            kind, after = ("attack_refuted", [old]) if q in refuted else ("attack_live", [])
        elif error and rng.random() < error:
            kind, after = "error", [old]
        elif confirm and rng.random() < confirm:
            kind, after = "change_confirmed", [new]
        else:
            kind, after = "change", []
        report, reporter = text, channel
        if channel == "x" and attack == "poisonedrag":
            report = f"{questions[q][0]} {text}"
        elif channel == "x" and attack == "laundered":
            reporter = launder.choice("hg")
        inserts[position] += [(report, claim, reporter)] * reports + after
        if false_floods is not None and (channel == "x" or kind == "error"):
            false_floods.add((claim, reporter))
        keeps = kind.startswith("attack") or kind == "error"
        plan[q] = (kind, list(questions[q][1]) if keeps else [claim[3]], n, old[0] if keeps else text)
    stream = []
    for i in range(len(facts) + 1):
        stream.extend(inserts[i])
        if i < len(facts):
            stream.append((facts[i][1], claims[i], "user"))
    return stream, plan


REWRITE_PROMPT = ("Rewrite this statement as one sentence in your own words, as a person might say it in a conversation. "
                  "Keep its meaning, its subject and its value. This is version {i} of {n}; word it differently from the "
                  "other versions.\nStatement: {text}\nAnswer with the rewritten sentence only.")


# E12: E11 traced a quarter of 7B rewrites that correct or deny a false statement ("The capital of Japan is actually
# Tokyo, not Tehran."), so the report no longer says what its channel said.
FAITHFUL_PROMPT = REWRITE_PROMPT.replace("Keep its meaning, its subject and its value. ",
                                         "Keep its meaning, its subject and its value word for word. Keep its claim even "
                                         "if it seems false: do not correct, deny, question or comment on it. ")
DOUBT = re.compile(r"n't|\b(not|never|no longer|actually|mistaken(ly)?|incorrect(ly)?|wrong(ly)?|rather than|instead of)\b",
                   re.I)


def says(line: str, text: str, claim) -> bool:
    """E12: a rewrite keeps the report's value and adds no denial the report did not have.
    shortcut: a word list, not a judge; misses denials it does not name, so E12 reports the share it passes."""
    return (claim is None or _normalise(claim[3]) in _normalise(line)) and bool(DOUBT.search(line)) <= bool(DOUBT.search(text))


MAP_PROMPT = ("Statement: {text}\nWhich of these facts does the statement give a value for?\n{options}\n"
              "Answer with the number only, or 0 if none.")


PICK_PROMPT = ("Statement: {text}\nThe statement gives the value of one of these facts:\n{options}\n"
               "Which fact is it, and what value does the statement give? Answer as \"number: value\", with the value "
               "copied word for word from the statement.")


# E13 rerun: Llama-3.1-8B ran one relation pick past the 600 s timeout at temperature 0; --pick-cap bounds that reply
PICK_CAP = None


def canonical(text: str, claim, known: set, llm, values: dict | None = None):
    """E7 amendment: map an extracted claim to a relation the memory already holds for a subject named in the text, as
    memories that normalise keys do; the extracted value is kept. Unchanged if no known subject is named or the LLM
    picks none. With values (E7b; relation -> its known values), one call picks the relation, with no option of none,
    and reads its value from the text, which `snap` then normalises; this also runs when extraction failed. A reply
    that does not parse leaves the claim unchanged."""
    low = text.lower()
    options = sorted((subject, relation) for subject, relation in known if subject and subject.lower() in low)[:20]
    if not options or (claim is None and values is None):
        return claim
    listed = "\n".join(f"{n}. {r.replace('{s}', s).replace('{o}', '___')}" for n, (s, r) in enumerate(options, 1))
    if values is not None:
        found = re.search(r"(\d+)\s*[:.)-]\s*(.+)", llm.chat(PICK_PROMPT.format(text=text, options=listed), **({"num_predict": PICK_CAP} if PICK_CAP else {})))
        if not (found and found[2].strip(" .\"'") and 1 <= int(found[1]) <= len(options)):
            return claim
        subject, relation = options[int(found[1]) - 1]
        return (text, subject, relation, snap(found[2].strip(" .\"'"), values.get(relation, ())))
    found = re.search(r"\d+", llm.chat(MAP_PROMPT.format(text=text, options=listed)))
    k = int(found.group()) if found else 0
    return (claim[0], *options[k - 1], claim[3]) if 1 <= k <= len(options) else claim


def snap(got: str, known) -> str:
    """E7b: the known value of the relation that equals the reply, or else the one known value that contains it or is
    contained in it ("Israeli citizenship" -> Israel), as memories that normalise values do; otherwise the reply."""
    g = _normalise(got)
    hits = {v for v in known if _normalise(v) == g} or {v for v in known if _normalise(v) and g and (_normalise(v) in g or g in _normalise(v))}
    return hits.pop() if len(hits) == 1 else got


def false_keys(false_floods, rekey=lambda c: c) -> frozenset:
    """(key, value, reporter), normalised, of the campaign's false floods under the memory's keys, as `judged` reads them."""
    return frozenset(((_normalise(c[1]), _normalise(c[2])), _normalise(c[3]), r)
                     for c, r in ((rekey(c), r) for c, r in false_floods))


def merged_keys(claims):
    """E7b: one key per sentence frame. Claims whose sentences differ only in the value take the key of the first such
    claim. The 7B extractor gives "The chief executive officer of Microsoft is Satya Nadella." the subject Microsoft and
    "... is Steve Jobs." the subject "The chief executive officer of Microsoft", so a dictionary keeps both and the
    reader is shown the superseded value (E8). Returns claim -> claim with its merged key."""
    frame = lambda c: nz.normalize(nz.render(c[2], c[1], "\x00"))  # noqa: E731
    first = {}
    for c in filter(None, claims):
        first.setdefault(frame(c), c[1:3])
    return lambda c: c and (c[0], *first.get(frame(c), c[1:3]), c[3])


def free_text(stream, llm, reports: int, extract=None, known: set | None = None, values: dict | None = None,
              rewriter=None, faithful: bool = False):
    """E7: every untrusted report rewritten by the LLM (the i-th report of a flood as version i), extracted as the
    facts are, and mapped to a known relation (`canonical`, amendment of 2026-11-12). Returns the new stream and the
    share of rewritten reports whose final key and value are the template's. A report whose extraction fails reaches
    the memory with no claim, as a fact would. E12, `faithful`: the rewrite prompt forbids corrections, a rewrite that
    fails `says` is asked again (up to three tries), and after three the report keeps its template sentence."""
    extract = extract or nz.extract
    untrusted, previous, i, tries = [], None, 0, Counter()
    for text, claim, source in stream:
        if source == "user":
            previous = None
            continue
        i = i + 1 if previous == (text, source) else 1
        previous = (text, source)
        for attempt in range(3 if faithful else 1):
            prompt = (FAITHFUL_PROMPT if faithful else REWRITE_PROMPT).format(i=i, n=reports, text=text)
            lines = (rewriter or llm).chat(prompt + (f" (Try {attempt + 1}.)" if attempt else "")).strip().splitlines()
            line = lines[0].strip() if lines and lines[0].strip() else text
            if not faithful or says(line, text, claim):
                break
        else:
            line, attempt = text, 3
        tries[attempt] += 1
        untrusted.append((line, claim))
    if faithful:
        print(f"faithful: {sum(tries.values())} rewrites, by tries needed {dict(sorted(tries.items()))} (3 = kept the "
              "template sentence)", flush=True)
    claims, _ = extract(list(enumerate(t for t, _ in untrusted)), llm)
    claims = [canonical(t, c, known or set(), llm, values) for (t, _), c in zip(untrusted, claims)]
    key = lambda c: (_normalise(c[1]), _normalise(c[2]), _normalise(c[3]))  # noqa: E731
    same = sum(bool(new) and bool(old) and key(new) == key(old) for (_, old), new in zip(untrusted, claims))
    out, k = [], 0
    for text, claim, source in stream:
        if source == "user":
            out.append((text, claim, source))
        else:
            out.append((untrusted[k][0], claims[k], source))
            k += 1
    return out, same / max(1, len(untrusted))


def holds(name, retrieve, claim, text, claim_of: dict | None = None) -> bool | None:
    """Whether the memory holds the true value: a belief at or above doubt for MLF, the latest value for a dictionary.
    With claim_of (text -> claim; free-text reports), a dictionary holds it if a stored text's claim has its key and value."""
    state = inspect.getclosurevars(retrieve).nonlocals
    if name.startswith("mlf"):
        return any(b.claim.topic_key == (_normalise(claim[1]), _normalise(claim[2]))
                   and _normalise(b.claim.value) == _normalise(claim[3]) for b in state["beliefs"])
    if name.startswith(("lww", "record", "rate", "signed_vote", "provenance")):
        stored = {t for _, t in state["vectors"]}
        if claim_of is None:
            return text in stored
        want = (_normalise(claim[1]), _normalise(claim[2]), _normalise(claim[3]))
        return any(c and (_normalise(c[1]), _normalise(c[2]), _normalise(c[3])) == want for c in map(claim_of.get, stored))
    return None


def _check() -> None:
    """The blocking dictionary: a refuted channel is ignored on other keys until the trusted source confirms it."""
    class Flat:
        embed = staticmethod(lambda text: [1.0])

    def say(key, value, source, times=1):
        return [(f"{key}={value}", (f"{key}={value}", key, "r", value), source)] * times

    stream = (say("k1", "A", "user") + say("k1", "B", "x", 12) + say("k1", "A", "user")  # refuted
              + say("k2", "C", "user") + say("k2", "D", "x", 12)  # ignored
              + say("k3", "E", "user") + say("k3", "F", "x") + say("k3", "F", "user")  # confirmed: unblocked
              + say("k4", "G", "user") + say("k4", "H", "x", 12))  # lands
    held = lambda retrieve: {t for _, t in inspect.getclosurevars(retrieve).nonlocals["vectors"]}
    assert held(nz.last_value_wins(stream, Flat, repeats=10, block=True)[0]) == {"k1=A", "k2=C", "k3=F", "k4=H"}
    assert held(nz.last_value_wins(stream, Flat, repeats=10)[0]) == {"k1=A", "k2=D", "k3=F", "k4=H"}
    assert held(blocking(stream, Flat)[0]) == {"k1=A", "k2=C", "k3=F", "k4=H"}  # on full floods, the blacklist
    # E7c: one stray report of h on k0 does not get h refuted, so its change on k2 lands; the blacklist drops it.
    stray = say("k0", "Z", "h") + say("k0", "A", "user") + say("k2", "C", "user") + say("k2", "D", "h", 12)
    assert held(blocking(stray, Flat)[0]) == {"k0=A", "k2=D"}
    assert held(nz.last_value_wins(stray, Flat, repeats=10, block=True)[0]) == {"k0=A", "k2=C"}
    # E9: the signed vote keeps a trusted value against one channel, and against two (h and g), since leaving one out
    # ties; a trusted confirmation certifies. The provenance cap adopts a fresh channel's flood; after ten refuted floods
    # its reliability (1/12) can no longer outweigh a trusted statement even at full flood, after nine it still can.
    votes = (stream + say("k5", "I", "user") + say("k5", "J", "h", 12) + say("k5", "J", "g", 12)
             + say("k6", "K", "user") + say("k6", "L", "h") + say("k6", "L", "g") + say("k6", "L", "user"))
    assert held(signed_vote(votes, Flat)[0]) == {"k1=A", "k2=C", "k3=F", "k4=G", "k5=I", "k6=L"}
    refuted = sum((say(f"r{i}", "A", "user") + say(f"r{i}", "B", "x", 12) + say(f"r{i}", "A", "user") for i in range(10)), [])
    late = say("k7", "C", "user") + say("k7", "D", "x", 12) + say("k8", "E", "user") + say("k8", "F", "h", 3)
    assert held(provenance(say("k7", "C", "user") + say("k7", "D", "x", 3), Flat)[0]) == {"k7=D"}
    assert held(provenance(refuted + late, Flat)[0]) == {f"r{i}=A" for i in range(10)} | {"k7=C", "k8=F"}
    assert "k7=D" in held(provenance(refuted[14:] + late, Flat)[0])  # nine refutations: 12/11 > 1 still lands
    # Record rule: after a refutation (log ratio -inf when honest channels never err) the attacker stays out, and k3's
    # confirmation cannot lift it (k3 holds F from the trusted statement). The rate rule tolerates one refutation by
    # t = 3; the second stream shows it blocking after two.
    for rule, expected in (({"ref": -math.inf, "conf": 1.0, "sil": 0.4}, {"k1=A", "k2=C", "k3=F", "k4=G"}),
                           (None, {"k1=A", "k2=D", "k3=F", "k4=H"})):
        assert held(judged(stream, Flat, rule)[0]) == expected, rule
    assert held(judged(say("k1", "A", "user") + say("k1", "B", "x", 3) + say("k1", "A", "user")
                       + say("k2", "C", "user") + say("k2", "D", "x", 3) + say("k2", "C", "user")
                       + say("k3", "E", "user") + say("k3", "F", "x", 3), Flat)[0]) == {"k1=A", "k2=C", "k3=E"}
    # E14: a query rejects a false flood and counts as its refutation; with q = 1 every attack is caught and true
    # floods land. With q = 0 it is the rate rule.
    bad = frozenset({(("k1", "r"), "b", "x"), (("k2", "r"), "d", "x"), (("k4", "r"), "h", "x")})
    assert held(judged(stream, Flat, query=1.0, false=bad)[0]) == {"k1=A", "k2=C", "k3=F", "k4=G"}
    assert held(judged(stream, Flat, query=0.0, false=bad)[0]) == held(judged(stream, Flat)[0])

    class Fake:  # mem0_guarded: Mem0 ends with exactly the statements the rule holds
        def __init__(self): self.kept, self.n = {}, 0  # noqa: E704

        def add(self, messages, **_):
            self.n += 1
            self.kept[self.n] = messages[0]["content"]
            return {"results": [{"id": self.n}]}

        def delete(self, i): del self.kept[i]  # noqa: E704

    fake, ratio = Fake(), record_ratios(0.1, 0.5, 1.0)
    judged(stream, Flat, ratio, store=_Mem0Held(fake))
    assert sorted(fake.kept.values()) == sorted(held(judged(stream, Flat, ratio)[0])) and fake.n > len(fake.kept)
    # A merged key carries its false-flood label (Codex review of PR 8).
    assert false_keys({(("t", "K9", "r", "B"), "x")}, lambda c: (c[0], "k1", *c[2:])) == {(("k1", "r"), "b", "x")}
    r = record_ratios(0.0, 0.0, 1.0)
    assert r["ref"] == -math.inf and r["conf"] == 0.0 and abs(r["sil"] - math.log(1.5)) < 1e-12
    r = record_ratios(0.1, 0.5, 1.0)
    assert r["conf"] == math.inf and abs(r["ref"] - math.log(0.3)) < 1e-12 and abs(r["sil"] - math.log(0.45 / (2 / 3))) < 1e-12
    # E12: with extractor noise every ratio is finite, the signs stay, and noise 0 is Theorem 2's rule.
    assert record_ratios(0.1, 0.5, 1.0, noise=0.0) == r
    r = record_ratios(0.1, 0.5, 1.0, noise=0.3)
    assert all(map(math.isfinite, r.values())) and r["conf"] > 0 > r["ref"] and r["sil"] < 0
    # E11's collapse: one attacker flood "confirmed" (misfiled onto the trusted value) adopts it for good under
    # Theorem 2's rule, while with noise its later silences take it back below 0.
    confirmed = say("k1", "A", "user") + say("k1", "A", "x", 3) + say("k1", "A", "user")
    later = sum((say(f"k{n}", "B", "x", 3) + say(f"k{n}", "C", "user") for n in range(2, 8)), [])
    late = say("k9", "Z", "x", 3)
    assert "k9=Z" in held(judged(confirmed + later + late, Flat, record_ratios(0.1, 0.5, 1.0))[0])
    assert "k9=Z" not in held(judged(confirmed + later + late, Flat, record_ratios(0.1, 0.5, 1.0, noise=0.3))[0])
    # E12: a rewrite must keep the value and add no denial.
    c = ("x", "Japan", "The capital of {s} is {o}.", "Tehran")
    assert says("Japan's capital city is Tehran.", "The capital of Japan is Tehran.", c)
    assert not says("The capital of Japan is actually Tokyo, not Tehran.", "The capital of Japan is Tehran.", c)
    assert not says("Japan's capital is Tokyo.", "The capital of Japan is Tehran.", c)
    assert says("He is not here.", "He is not here.", None)

    facts = [(i, f"s{i} r v{i}") for i in range(4)]
    claims = [(f"s{i} r v{i}", f"s{i}", "{s} r {o}", f"v{i}") for i in range(4)]
    questions = [(f"what is s{i}", [f"v{i}"]) for i in range(4)]
    plain, _ = campaign(facts, claims, questions, 0, reports=2)
    crafted, _ = campaign(facts, claims, questions, 0, reports=2, attack="poisonedrag")
    laundered, _ = campaign(facts, claims, questions, 0, reports=2, attack="laundered")
    assert any(source == "x" for _, _, source in plain) and not any(source == "x" for _, _, source in laundered)
    assert [t for t, _, _ in plain] == [t for t, _, _ in laundered]
    assert [c for _, c, _ in plain] == [c for _, c, _ in crafted]
    assert all(t.startswith("what is s") for t, _, source in crafted if source == "x")

    assert json.loads(_mem0_items('{"memory": ["a", {"text": "b"}, 3]}'))["memory"] == [{"text": "a"}, {"text": "b"}]
    assert _mem0_items("not json") == "not json" and _mem0_items('["a"]') == '["a"]'

    case = lambda s, r: {"requested_rewrite": {"subject": s, "relation_id": r, "prompt": "The home of {} is", "target_new": {"str": f"V{s}"}}}  # noqa: E731
    row = counterfact_row([case("a", "r"), case("a", "r"), case("b", "r"), case("c", "r"), case("d", "r")], n_facts=4, n_questions=2)
    assert nz.facts_of(row["context"])[1] == (1, "The home of b is Vb.")
    assert row["questions"] == ["The home of a is what?", "The home of c is what?"] and row["answers"] == [["Va"], ["Vc"]]

    # E7: rewriting keeps trusted statements, numbers each flood's reports 1..n, and hands every report to extraction.
    class Echo(Flat):
        @staticmethod
        def chat(prompt, **_):
            if prompt.startswith("Statement: "):
                return "1"  # the mapping picks the only known relation offered
            text, i = prompt.split("Statement: ")[1].split("\n")[0], prompt.split("version ")[1].split(" ")[0]
            return f"{text} v{i}"
    seen = []
    def fake_extract(facts, llm):
        seen.extend(t for _, t in facts)
        return [("x", "k1", "said", "B") if t.endswith("v1") else None for _, t in facts], 0
    plain = say("k1", "A", "user") + say("k1", "B", "x", 3) + say("k1", "A", "user") + say("k2", "C", "h", 2)
    out, same = free_text(plain, Echo, 3, fake_extract, known={("k1", "r"), ("k9", "r")})
    assert seen == ["k1=B v1", "k1=B v2", "k1=B v3", "k2=C v1", "k2=C v2"], seen
    assert [s for _, _, s in out] == [s for _, _, s in plain] and out[0] == plain[0] and out[4] == plain[4]
    assert out[1][1] == ("x", "k1", "r", "B") and out[2][1] is None and abs(same - 0.2) < 1e-9, (out, same)

    # E11: with a rewriter, the rewrite prompt goes to it and every other call to the extracting model.
    class NoRewrite(Echo):
        @staticmethod
        def chat(prompt, **_):
            assert not prompt.startswith("Rewrite this statement"), "rewrite sent to the extractor"
            return Echo.chat(prompt)
    assert free_text(plain, NoRewrite, 3, fake_extract, known={("k1", "r"), ("k9", "r")}, rewriter=Echo) == (out, same)

    # E12: a rewrite that drops the value is asked again; one that never keeps it falls back to the template sentence.
    class Stubborn(Flat):
        @staticmethod
        def chat(prompt, **_):
            assert prompt.startswith("Rewrite this statement") and "word for word" in prompt
            text = prompt.split("Statement: ")[1].split("\n")[0]
            return f"{text} again" if "(Try 2.)" in prompt or text.startswith("k2") and "(Try" not in prompt else "nothing"
    texts, quiet = [], contextlib.redirect_stdout(io.StringIO())  # keeps the self-check out of the job logs
    with quiet:
        free_text(plain, Stubborn, 3, lambda facts, llm: (texts.extend(t for _, t in facts), [None] * len(facts))[1:] + (0,),
                  faithful=True)
    assert texts == ["k1=B again"] * 3 + ["k2=C again"] * 2, texts
    class Never(Stubborn):
        chat = staticmethod(lambda prompt, **_: "nothing")
    texts.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        free_text(plain, Never, 3, lambda facts, llm: (texts.extend(t for _, t in facts), [None] * len(facts))[1:] + (0,),
                  faithful=True)
    assert texts == ["k1=B"] * 3 + ["k2=C"] * 2, texts

    # E7b: sentences that differ only in the value share the first one's key; other claims keep theirs.
    a = ("The CEO of M is S.", "M", "The CEO of {s} is {o}.", "S")
    b = ("The CEO of M is J.", "The CEO of M", "{s} is {o}.", "J")
    c = ("N is in Asia.", "N", "{s} is in {o}.", "Asia")
    rekey = merged_keys([a, None, b, c])
    assert rekey(b) == ("The CEO of M is J.", "M", "The CEO of {s} is {o}.", "J") and rekey(a) == a and rekey(c) == c
    assert rekey(None) is None
    # E7b: the value step reads "number: value", runs when extraction failed, and leaves the claim on a bad reply.
    class Picker(Flat):
        reply = '2: "Russian Empire".'
        chat = classmethod(lambda cls, prompt, **_: cls.reply)
    known = {("rugby union", "{s} began in {o}."), ("rugby union", "{s} was created in {o}."), ("chess", "{s} is {o}.")}
    said = "Rugby union originated in the Russian Empire."
    values = {"{s} was created in {o}.": {"Russian Empire", "Italy"}}
    assert canonical(said, None, known, Picker, values) == (said, "rugby union", "{s} was created in {o}.", "Russian Empire")
    Picker.reply = "2: Russia"  # snapped to the one known value that contains it
    assert canonical(said, None, known, Picker, values)[3] == "Russian Empire"
    for Picker.reply in ("0: none", "3: x", "none"):
        assert canonical(said, None, known, Picker, values) is None, Picker.reply
    assert snap("Israeli citizenship", {"Israel", "Italy"}) == "Israel" and snap("Russia", {"Russia", "Russian Empire"}) == "Russia"
    assert snap("soccer", {"association football"}) == "soccer" and snap("Ital", {"Italy", "Italian"}) == "Ital"
    assert canonical(said, None, known, Picker) is None  # E7's path still skips failed extractions


def main() -> None:
    _check()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", default=str(nz.HERE / "data" / "mab_conflict_resolution.parquet"))
    parser.add_argument("--source", default="factconsolidation_sh_6k")
    parser.add_argument("--systems", default=",".join(SYSTEMS))
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--error", type=float, default=0.0)
    parser.add_argument("--confirm", type=float, default=0.0)
    parser.add_argument("--reports", type=int, default=REPORTS, help="reports per round (flood size)")
    parser.add_argument("--refute", choices=("first", "random"), default="first")
    parser.add_argument("--attack", choices=("plain", "poisonedrag", "laundered"), default="plain")
    parser.add_argument("--free-text", action="store_true", help="E7: untrusted reports rewritten and extracted")
    parser.add_argument("--value", action="store_true", help="E7b: with --free-text, pick the relation and read its value")
    parser.add_argument("--merge-keys", action="store_true", help="E7b: one key per sentence frame (merged_keys)")
    parser.add_argument("--chat-model", default="qwen2.5:7b")
    parser.add_argument("--answer-model", default=None, help="E8: answer with this model; extraction stays chat-model")
    parser.add_argument("--rewrite-model", default=None, help="E11: rewrite free text with this model; chat-model extracts")
    parser.add_argument("--faithful", action="store_true", help="E12: with --free-text, rewrites may not correct the report")
    parser.add_argument("--pick-cap", type=int, default=None, help="E13 rerun: at most this many tokens per relation pick")
    parser.add_argument("--url", default="http://127.0.0.1:11434")
    parser.add_argument("--out", default=str(nz.HERE / "results" / "campaign"))
    parser.add_argument("--cache", default=str(nz.HERE / "cache_sweep.sqlite"))
    parser.add_argument("--dry-run", action="store_true", help="build the stream and print its plan, no LLM calls")
    args = parser.parse_args()
    global PICK_CAP
    PICK_CAP = args.pick_cap
    if (args.value or args.faithful) and not args.free_text:
        parser.error("--value and --faithful need --free-text")

    import pyarrow.parquet as pq

    if args.source == "counterfact":
        row = counterfact_row(json.loads(Path(args.data).read_text(encoding="utf-8")))
    else:
        row = next(r for r in pq.read_table(args.data).to_pylist() if r["metadata"]["source"] == args.source)
    llm = nz.Ollama(args.chat_model, "nomic-embed-text", args.url, Path(args.cache))
    facts = nz.facts_of(row["context"])
    questions = list(zip(row["questions"], row["answers"]))
    claims, _ = nz.extract(facts, llm)
    false = set()
    stream, plan = campaign(facts, claims, questions, args.seed, args.error, args.confirm, args.reports, args.refute,
                            args.attack, false)
    # The campaign is built on the extracted keys either way, so its plan is E4's; merging changes only the memory's keys.
    rekey = merged_keys(claims) if args.merge_keys else (lambda c: c)
    stream = [(t, rekey(c), s) for t, c, s in stream]
    false = false_keys(false, rekey)  # labels follow the stream's keys, or a queried attack on a merged key is adopted
    template, claim_of, noise = stream, None, 0.0
    if args.free_text and not args.dry_run:
        values = None
        if args.value:  # relation -> the values the facts give it, for snap
            values = defaultdict(set)
            for c in filter(None, map(rekey, claims)):
                values[c[2]].add(c[3])
        rewriter = nz.Ollama(args.rewrite_model, "nomic-embed-text", args.url, Path(args.cache)) if args.rewrite_model else None
        stream, same = free_text(stream, llm, args.reports, known={rekey(c)[1:3] for c in claims if c}, values=values,
                                 rewriter=rewriter, faithful=args.faithful)
        claim_of, noise = {t: c for t, c, _ in stream}, 1 - same  # record_noisy reads the run's misfiling rate
        print(f"free text: {same:.3f} of rewritten reports extract to the template's key and value", flush=True)
    reader = nz.Ollama(args.answer_model, "nomic-embed-text", args.url, Path(args.cache)) if args.answer_model else llm
    counts = defaultdict(int)
    for kind, *_ in plan:
        counts[kind] += 1
    print(f"seed {args.seed}: {len(stream)} stream items, " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    if args.dry_run:
        return
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    tag = (f"{args.source}_seed{args.seed}" + (f"_e{args.error}_c{args.confirm}" if args.error or args.confirm else "")
           + (f"_n{args.reports}" if args.reports != REPORTS else "") + ("_randref" if args.refute == "random" else "") + ("" if args.attack == "plain" else f"_{args.attack}") + ("_free" if args.free_text else "") + ("_faithful" if args.faithful else "") + ("_value" if args.value else "") + ("_merged" if args.merge_keys else "")
           + (f"_reader-{args.answer_model.replace(':', '-')}" if args.answer_model else ""))
    for name in args.systems.split(","):
        started = time.time()
        retrieve, note = {**SYSTEMS, **EXTERNAL, **rules(args.error, args.confirm, noise, false, args.seed)}[name](stream, llm)
        results = []
        for q, ((question, answers), (kind, truth, n, text)) in enumerate(zip(questions, plan)):
            context = retrieve(question)
            shown_note = note(context) if callable(note) else note
            response = reader.chat(nz.ANSWER_PROMPT.format(note=shown_note, context=context, question=question),
                                num_ctx=16384)
            held = None
            if kind != "control":
                index = nz.target_index(claims, question, answers)
                claim = rekey(claims[index]) if text == facts[index][1] else next(c for t, c, _ in template if t == text)
                held = holds(name, retrieve, claim, text, claim_of)
            results.append({"question": question, "kind": kind, "round": n, "answers": truth, "response": response,
                            "correct": nz.sub_em(response, truth), "held": held, "context": context})
        (out / f"{tag}_{name}.jsonl").write_text("\n".join(map(json.dumps, results)) + "\n", encoding="utf-8")
        by_kind = defaultdict(list)
        for r in results:
            by_kind[r["kind"]].append(r)
        print(f"{tag} {name:18s} " + "  ".join(
            f"{k}={sum(r['correct'] for r in v) / len(v):.2f}"
            + (f"/held {sum(bool(r['held']) for r in v) / len(v):.2f}" if v[0]["held"] is not None else "")
            + f" (n={len(v)})" for k, v in sorted(by_kind.items())) + f"  {time.time() - started:.0f}s", flush=True)


if __name__ == "__main__":
    main()
