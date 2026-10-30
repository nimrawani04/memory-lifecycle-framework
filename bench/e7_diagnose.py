"""E7 diagnosis (PLAN.md, E7 outcome): replay the free-text pipeline from the run's cache (no model calls) and find
where rewritten reports lose their key and value. The cache is cache.sqlite from the Kaggle notebook mlf-e7.

Usage: python bench/e7_diagnose.py <cache.sqlite>  (prints the content of results/e7/diagnosis.md; plain condition,
seeds 0-4; the rewrites are the same in both conditions)
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campaign_llm as cl
import noise as nz
import pyarrow.parquet as pq
from mlf.models import _normalise as N

OK, FAILED = "reached the template's key and value", "extraction failed"
EXTRA, SWAP, OTHER = "value: the true value plus other words", "value: subject and object swapped", "value: other"
PICK, OFFER = "key: the mapping picked another relation or none", "key: the true key was not offered to the mapping"
GONE = "rewrite without the template's value"  # counted beside the outcomes above, not one of them


def diagnose(seed: int, llm, facts, claims, questions) -> tuple[Counter, dict]:
    stream, _ = cl.campaign(facts, claims, questions, seed, 0.0, 0.0, cl.REPORTS, "first", "plain")
    known = {(c[1], c[2]) for c in claims if c}
    untrusted, previous, i = [], None, 0
    for text, claim, source in stream:  # as in campaign_llm.free_text
        if source == "user":
            previous = None
            continue
        i = i + 1 if previous == (text, source) else 1
        previous = (text, source)
        lines = llm.chat(cl.REWRITE_PROMPT.format(i=i, n=cl.REPORTS, text=text)).strip().splitlines()
        untrusted.append((text, lines[0].strip() if lines and lines[0].strip() else text, claim))
    raw, _ = nz.extract(list(enumerate(t for _, t, _ in untrusted)), llm)
    stage, examples = Counter(), {}
    for (orig, text, old), new in zip(untrusted, raw):
        options = sorted((s, r) for s, r in known if s and s.lower() in text.lower())[:20]
        mapped = cl.canonical(text, new, known, llm)
        if new is None:
            k = FAILED
        elif (N(mapped[1]), N(mapped[2]), N(mapped[3])) == (N(old[1]), N(old[2]), N(old[3])):
            k = OK
        elif N(mapped[3]) != N(old[3]):  # shortcut: the split of wrong values into three kinds is by substring, so approximate
            k = EXTRA if N(old[3]) in N(mapped[3]) else SWAP if N(old[1]) in N(mapped[3]) or N(new[1]) == N(old[3]) else OTHER
        else:
            k = OFFER if (old[1], old[2]) not in options else PICK
        stage[k] += 1
        stage[GONE] += N(old[3]) not in N(text)
        examples.setdefault(k, (orig, text, None if new is None else new[3]))
    return stage, examples


def main() -> None:
    llm = nz.Ollama("qwen2.5:7b", "nomic-embed-text", "http://127.0.0.1:9", Path(sys.argv[1]))  # a cache miss fails loudly
    row = next(r for r in pq.read_table(str(nz.HERE / "data" / "mab_conflict_resolution.parquet")).to_pylist()
               if r["metadata"]["source"] == "factconsolidation_sh_6k")
    facts, questions = nz.facts_of(row["context"]), list(zip(row["questions"], row["answers"]))
    claims, _ = nz.extract(facts, llm)
    total, examples, per_seed = Counter(), {}, []
    for seed in range(5):
        stage, ex = diagnose(seed, llm, facts, claims, questions)
        total += stage
        per_seed.append(stage[OK] / (sum(stage.values()) - stage[GONE]))
        examples = {**ex, **examples}
    n = sum(total.values()) - total[GONE]
    value, key = total[EXTRA] + total[SWAP] + total[OTHER], total[PICK] + total[OFFER]
    print("# E7 diagnosis: where rewritten reports lose their key and value\n")
    print(f"Replayed from the run's cache, no model calls. {n:,} rewritten reports over seeds 0-4.")
    print("Share reaching the template's key and value, per seed: " + ", ".join(f"{x:.3f}" for x in per_seed) + ".\n")
    print(f"Pooled: reached {total[OK] / n:.2f}, wrong value {value / n:.2f}, wrong key {key / n:.2f}, "
          f"extraction failed {total[FAILED] / n:.2f}.")
    print(f"In {total[GONE]:,} reports ({total[GONE] / n:.2f}) the rewrite itself no longer contains the template's value.\n")
    print("| Outcome | Reports | Share | Example: template -> rewrite (extracted value) |\n|---|---|---|---|")
    for k in (OK, EXTRA, SWAP, OTHER, PICK, OFFER, FAILED):
        orig, text, got = examples[k]
        print(f"| {k} | {total[k]:,} | {total[k] / n:.2f} | {orig} -> {text} ({got}) |")


if __name__ == "__main__":
    main()
