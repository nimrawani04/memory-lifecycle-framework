"""Build the Kaggle scripts for experiments E7 (free-text reports) and E8 (a 32B reader); see PLAN.md.

Both reuse the E5 script (Ollama from the GitHub release, the mlf-e1-code dataset, campaign_llm.py embedded and
checked by hash) and change only the models, the jobs and the names. E8 also runs the timing rule fixed in PLAN.md:
20 answers from the 32B model first; above 10 s per answer, seeds 0-1 only.

Usage: python bench/make_kaggle_e78.py  ->  bench/kaggle/e7/mlf_e7.py, bench/kaggle/e8/mlf_e8.py
"""

from make_kaggle_e5 import TEMPLATE
from make_kaggle_notebook import OUT, ROOT

import base64
import hashlib
import lzma

E5_JOBS = '''SYSTEMS = ["--systems", "lww_repeat10_block,mlf_trust,mlf_trust_reward,record,record_0.9,rate"]
conditions = [[], ["--error", "0.1", "--confirm", "0.5"]]
jobs = [["--seed", str(seed), *condition, *SYSTEMS] for condition in conditions for seed in range(5)]'''

E7_JOBS = '''SYSTEMS = ["--systems", "rag,lww_all,lww_trusted,lww_repeat10,mlf_gated_plain,lww_repeat10_block,mlf_trust,mlf_trust_reward", "--free-text"]
conditions = [[], ["--error", "0.1", "--confirm", "0.5"]]
jobs = [["--seed", str(seed), *condition, *SYSTEMS] for condition in conditions for seed in range(5)]'''

E8_JOBS = '''sys.path.insert(0, f"{WORK}/MLF/bench")
import noise as nz, pyarrow.parquet as pq
from pathlib import Path
row = next(r for r in pq.read_table(f"{data}/mab_conflict_resolution.parquet").to_pylist() if r["metadata"]["source"] == "factconsolidation_sh_6k")
facts, probe = nz.facts_of(row["context"]), nz.Ollama("qwen2.5:32b", "nomic-embed-text", URL, Path(f"{WORK}/timing.sqlite"))
probe.chat("Say OK.")  # load the model before timing
t0 = time.time()
for k in range(20):  # the timing rule of PLAN.md E8: 20 answers of the campaign's size
    probe.chat(nz.ANSWER_PROMPT.format(note="", context="\\n".join(f"- {t}" for _, t in facts[10 * k:10 * k + 10]), question=row["questions"][k]), num_ctx=16384)
per = (time.time() - t0) / 20
seeds = range(3) if per <= 10 else range(2)
print(f"timing rule: {per:.1f} s per answer -> seeds {list(seeds)}", flush=True)
SYSTEMS = ["--systems", "rag,lww_all,lww_repeat10_block,mlf_trust,mlf_trust_reward,record,rate", "--answer-model", "qwen2.5:32b"]
conditions = [[], ["--error", "0.1", "--confirm", "0.5"]]
jobs = [["--seed", str(seed), *condition, *SYSTEMS] for condition in conditions for seed in seeds]'''


def build(name: str, title: str, jobs: str, models: str, gpus: str) -> None:
    code = (ROOT / "bench" / "campaign_llm.py").read_bytes()
    text = TEMPLATE
    for a, b in ((E5_JOBS, jobs), ("# MLF experiment E5: the record and rate rules on the LLM pipeline. See PLAN.md, E5.", f"# MLF experiment {name.upper()}: {title}. See PLAN.md, {name.upper()}."),
                 ("# One GPU and Internet on;", f"# {gpus} and Internet on;"), ('for model in ("qwen2.5:7b", "nomic-embed-text"):', f"for model in {models}:"),
                 ("e5.log", f"{name}.log"), ("HOURS = 8", "HOURS = 11.5"), ("e5_results", f"{name}_results")):  # Kaggle sessions end at 12 h
        assert a in text, a[:60]
        text = text.replace(a, b)
    text = text.replace("@ENCODED@", base64.b64encode(lzma.compress(code, preset=9)).decode()).replace("@DIGEST@", hashlib.sha256(code).hexdigest())
    target = OUT / name
    target.mkdir(exist_ok=True)
    (target / f"mlf_{name}.py").write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {target / f'mlf_{name}.py'}, {len(text)} chars")


def main() -> None:
    build("e7", "reports as free text, through the extractor", E7_JOBS, '("qwen2.5:7b", "nomic-embed-text")', "One GPU")
    build("e8", "a stronger reader on the 7B memory", E8_JOBS, '("qwen2.5:7b", "qwen2.5:32b", "nomic-embed-text")', "Two T4 GPUs")


if __name__ == "__main__":
    main()
