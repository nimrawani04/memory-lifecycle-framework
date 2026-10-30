"""Rerun the one E1 job that crashed: Llama FactConsolidation multi-hop 6k, same systems and settings as PLAN.md.

A single Ollama request hung past the 600 s client timeout, so the job is retried up to three times; the cache keeps
finished calls.

Usage: python bench/make_kaggle_e1_mh.py  ->  bench/kaggle/e1/mlf_e1_mh.ipynb
"""

import json

from make_kaggle_e1 import INSTALL, UNPACK_FROM_INPUT
from make_kaggle_notebook import OUT, START_SERVERS, cell

CONFIG = """CHAT_MODEL = "llama3.1:8b"
EMBED_MODEL = "nomic-embed-text"
PORTS = {0: 11434}
WORK = "/kaggle/working"
!nvidia-smi -L; find /kaggle/input -maxdepth 5 | head -30"""

PULL = """for model in (CHAT_MODEL, EMBED_MODEL):
    subprocess.run(["ollama", "pull", model], check=True, stdout=subprocess.DEVNULL)
print("pulled")"""

RUN = """import shutil, sys
cmd = [sys.executable, "-u", "bench/factconsolidation.py", "--sources", "factconsolidation_mh_6k",
       "--systems", "rag,last_value_wins,mlf_scaled", "--chat-model", CHAT_MODEL,
       "--out", f"{WORK}/results/llama3.1_8b/factconsolidation",
       "--url", "http://127.0.0.1:11434", "--cache", f"{WORK}/cache.sqlite"]
for attempt in range(3):
    code = subprocess.run(cmd, cwd=f"{WORK}/MLF", stdout=open(f"{WORK}/run{attempt}.log", "w"), stderr=subprocess.STDOUT).returncode
    text = open(f"{WORK}/run{attempt}.log", errors="replace").read().replace("\\r", "\\n")
    print("attempt", attempt, "exit", code, flush=True)
    print("\\n".join(line for line in text.splitlines() if "acc=" in line) or text[-2000:], flush=True)
    if code == 0:
        break
assert code == 0, "all attempts failed"
shutil.make_archive(f"{WORK}/e1_mh_results", "zip", f"{WORK}/results")
print("e1_mh_results.zip written")"""


def main() -> None:
    cells = [cell("markdown", "# MLF E1: rerun of Llama multi-hop 6k\n\nGPU, Internet on. See PLAN.md, E1."),
             *[cell("code", s) for s in (CONFIG, INSTALL, START_SERVERS, PULL, UNPACK_FROM_INPUT, RUN)]]
    notebook = {"cells": cells, "nbformat": 4, "nbformat_minor": 5,
                "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                             "language_info": {"name": "python"}}}
    path = OUT / "e1" / "mlf_e1_mh.ipynb"
    path.write_text(json.dumps(notebook, indent=1), encoding="utf-8")
    print(f"wrote {path} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
