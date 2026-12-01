"""E7b diagnosis (PLAN.md, E7b outcome): why the blacklist loses changes with free text. Replays the free-text stream
from the run's cache (no model calls), re-runs noise.last_value_wins(repeats=10, block=True) with a trace, and reports
every time the trusted source refutes an honest channel (g or h), which report caused it, and what the rule would hold
if honest channels were never blocked. The cache is cache.sqlite from the Kaggle notebook mlf-e7b, version 2.

Usage: python bench/e7b_diagnose.py <cache.sqlite>  (prints the content of results/e7b/diagnosis.md; plain, seeds 0-4)
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campaign_llm as cl
import noise as nz
import pyarrow.parquet as pq
from mlf.models import _normalise as N
from noise_table import load

MISROUTED, MISREAD, REAL = "filed under another key", "its own key, another value", "its own key and value"
key3 = lambda c: (N(c[1]), N(c[2]), N(c[3]))  # noqa: E731


def trace(stream, exempt: bool = False):
    """noise.last_value_wins(repeats=10, block=True), returning the stored texts, the refutations of honest channels
    [(stream index of the trusted statement, channel, index of the refuted report)] and the reports ignored per
    channel. With exempt, honest channels are never blocked."""
    latest, counts, said, blocked, events, ignored = {}, {}, defaultdict(dict), set(), [], Counter()
    for i, (text, claim, source) in enumerate(stream):
        if not claim:
            continue
        key = (claim[1], claim[2])
        if source == "user":
            graded = said.pop(key, {})
            wrong = {c for c, v in graded if v != claim[3]}
            events += [(i, c, j) for (c, v), j in graded.items() if v != claim[3] and c in "gh" and c not in blocked]
            blocked = (blocked - {c for c, _ in graded}) | wrong
            blocked -= set("gh") if exempt else set()
        else:
            said[key].setdefault((source, claim[3]), i)
            if source in blocked:
                ignored[source] += 1
                continue
            counts[key, claim[3]] = counts.get((key, claim[3]), 0) + 1
            if counts[key, claim[3]] < 10:
                continue
        latest[key] = text
        counts = {k: v for k, v in counts.items() if k[0] != key}
    return set(latest.values()), events, ignored


def main() -> None:
    llm = nz.Ollama("qwen2.5:7b", "nomic-embed-text", "http://127.0.0.1:9", Path(sys.argv[1]))  # a cache miss fails loudly
    row = next(r for r in pq.read_table(str(nz.HERE / "data" / "mab_conflict_resolution.parquet")).to_pylist()
               if r["metadata"]["source"] == "factconsolidation_sh_6k")
    facts, questions = nz.facts_of(row["context"]), list(zip(row["questions"], row["answers"]))
    claims, _ = nz.extract(facts, llm)
    rekey = cl.merged_keys(claims)
    values = defaultdict(set)
    for c in filter(None, map(rekey, claims)):
        values[c[2]].add(c[3])
    print("# E7b diagnosis: honest channels refuted by mistake (free text, plain)\n\nReplayed from the run's cache, no "
          "model calls. The blacklist (`lww_repeat10_block`); MLF with trust holds the same changes in every seed.\n")
    print("| Seed | Honest floods | of which wholly at the template's key and value | Refutations of honest channels "
          "| First, as share of the stream | Honest reports ignored | Changes held, run | Changes held, honest channels "
          "never blocked |\n|---|---|---|---|---|---|---|---|")
    kinds, examples = Counter(), {}
    for seed in range(5):
        template, plan = cl.campaign(facts, claims, questions, seed, 0.0, 0.0, cl.REPORTS, "first", "plain")
        template = [(t, rekey(c), s) for t, c, s in template]
        stream, _ = cl.free_text(template, llm, cl.REPORTS, known={rekey(c)[1:3] for c in claims if c}, values=values)
        claim_of = {t: c for t, c, _ in stream}

        def held(stored) -> list[bool]:  # as campaign_llm.holds for a dictionary
            have = {key3(c) for c in map(claim_of.get, stored) if c}
            return [key3(next(c for t, c, _ in template if t == text)) in have for kind, _, _, text in plan if kind == "change"]

        stored, events, ignored = trace(stream)
        free, _, _ = trace(stream, exempt=True)
        saved = load(nz.HERE / "results" / "e7b" / "campaign" / f"factconsolidation_sh_6k_seed{seed}_free_value_merged_lww_repeat10_block.jsonl")
        assert held(stored) == [bool(r["held"]) for r in saved if r["kind"] == "change"], "the trace is not the run's rule"
        floods = defaultdict(list)  # honest floods: runs of one template report
        for (t, c, s), (_, new, _) in zip(template, stream):
            if s in "gh":
                floods[t, s].append(bool(new) and key3(new) == key3(c))
        for i, channel, j in events:
            was, got = template[j][1], stream[j][1]
            k = MISROUTED if key3(was)[:2] != key3(got)[:2] else MISREAD if key3(was) != key3(got) else REAL
            kinds[k] += 1
            examples.setdefault(k, (template[j][0], stream[j][0], got, stream[i][0]))
        first = f"{min(i for i, _, _ in events) / len(stream):.2f}" if events else "-"
        print(f"| {seed} | {len(floods)} | {sum(all(f) for f in floods.values())} | {len(events)} | {first} "
              f"| {ignored['g'] + ignored['h']} of {sum(len(f) for f in floods.values())} "
              f"| {sum(held(stored))}/{len(held(stored))} | {sum(held(free))}/{len(held(free))} |")
    print(f"\n## The refuted honest reports ({sum(kinds.values())})\n\n| The rewritten report was | Count | Example: template "
          "-> rewrite (key and value it got); the trusted statement that refuted it |\n|---|---|---|")
    for k in (MISROUTED, MISREAD, REAL):
        if kinds[k]:
            orig, text, got, user = examples[k]
            print(f"| {k} | {kinds[k]} | {orig} -> {text} ({got[1]} / {got[2]} / {got[3]}); {user} |")


if __name__ == "__main__":
    main()
