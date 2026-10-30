"""Build the Kaggle notebook for experiment E2 (PLAN.md): the campaign with attacks in the style of the literature.

One GPU and one cache, so every condition reads the same extraction. The code comes from the attached mlf-e1-code
dataset; only bench/campaign_llm.py is newer, so it is embedded and checked by hash.

Usage: python bench/make_kaggle_e2.py  ->  bench/kaggle/e2/mlf_e2.ipynb
"""

import base64
import hashlib
import json
import lzma

from make_kaggle_e1 import INSTALL, UNPACK_FROM_INPUT
from make_kaggle_notebook import OUT, ROOT, START_SERVERS, cell

CONFIG = """CHAT_MODEL = "qwen2.5:7b"
EMBED_MODEL = "nomic-embed-text"
PORTS = {0: 11434}
WORK = "/kaggle/working"
HOURS = 11  # stop early enough to save results inside Kaggle's 12-hour limit
!nvidia-smi -L; find /kaggle/input -maxdepth 5 | head -30"""

PATCH = """import base64, hashlib, lzma
code = lzma.decompress(base64.b64decode("{encoded}"))
assert hashlib.sha256(code).hexdigest() == "{digest}", "embedded campaign_llm.py is damaged"
open(f"{{WORK}}/MLF/bench/campaign_llm.py", "wb").write(code)
print("campaign_llm.py updated")"""

RUN = """import shutil, sys
started = time.time()
base = ["--chat-model", CHAT_MODEL, "--out", f"{WORK}/results/campaign", "--url", "http://127.0.0.1:11434", "--cache", f"{WORK}/cache.sqlite"]
FEW = ["--systems", "lww_repeat10,lww_repeat10_block,mlf_trust,mlf_trust_reward"]
jobs = [["--seed", str(s), *extra] for s in range(3) for extra in
        ([], ["--attack", "poisonedrag"], ["--attack", "laundered"], ["--attack", "laundered", "--confirm", "0.5", *FEW])]
log = open(f"{WORK}/e2.log", "w")
failed = []
for n, job in enumerate(jobs):
    for attempt in range(3):  # a hung Ollama request ends a job; the cache keeps finished calls
        if time.time() - started > HOURS * 3600:
            raise SystemExit("out of time")
        print("==", job, "attempt", attempt, file=log, flush=True)
        code = subprocess.run([sys.executable, "-u", "bench/campaign_llm.py", *job, *base], cwd=f"{WORK}/MLF", stdout=log, stderr=subprocess.STDOUT).returncode
        print("== exit", code, file=log, flush=True)
        if code == 0:
            break
    failed += [job] if code else []
    print(f"[{(time.time() - started) / 60:.0f} min] job {n + 1}/{len(jobs)} exit {code}", job, flush=True)
log.close()
text = open(f"{WORK}/e2.log", errors="replace").read().replace("\\r", "\\n")
print("\\n".join(line for line in text.splitlines() if "held" in line or "== exit" in line))
print("failed jobs:", failed)
shutil.copy(f"{WORK}/e2.log", f"{WORK}/results/e2.log")
shutil.make_archive(f"{WORK}/e2_results", "zip", f"{WORK}/results")
print("e2_results.zip written")"""


def main() -> None:
    code = (ROOT / "bench" / "campaign_llm.py").read_bytes()
    patch = PATCH.format(encoded=base64.b64encode(lzma.compress(code, preset=9)).decode(), digest=hashlib.sha256(code).hexdigest())
    cells = [cell("markdown", "# MLF experiment E2: attacks from the literature\n\nGPU, Internet on. See PLAN.md, E2."),
             *[cell("code", source) for source in (CONFIG, INSTALL, START_SERVERS, UNPACK_FROM_INPUT, patch, RUN)]]
    notebook = {"cells": cells, "nbformat": 4, "nbformat_minor": 5,
                "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                             "language_info": {"name": "python"}}}
    target = OUT / "e2"
    target.mkdir(exist_ok=True)
    (target / "mlf_e2.ipynb").write_text(json.dumps(notebook, indent=1), encoding="utf-8")
    print(f"wrote {target / 'mlf_e2.ipynb'}")


if __name__ == "__main__":
    main()
