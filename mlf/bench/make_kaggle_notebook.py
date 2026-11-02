"""Build a self-contained Kaggle notebook for the LongMemEval knowledge-update benchmark.

The notebook embeds a snapshot of the mlf package and bench/longmemeval.py, so it needs no
repository access and pins exactly the code under test. Rerun this script after changing either.

Usage: python bench/make_kaggle_notebook.py --kaggle-user <your-kaggle-username>
Then upload bench/kaggle/mlf_longmemeval.ipynb, or: kaggle kernels push -p bench/kaggle
"""

import argparse
import base64
import io
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "bench" / "kaggle"


def snapshot() -> str:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted((ROOT / "mlf").glob("*.py")) + [ROOT / "bench" / "longmemeval.py", ROOT / "bench" / "update_verifier.py"]:
            archive.write(path, path.relative_to(ROOT).as_posix())
    return base64.b64encode(buffer.getvalue()).decode()


def cell(kind: str, source: str) -> dict:
    lines = source.strip("\n").splitlines(keepends=True)
    base = {"cell_type": kind, "metadata": {}, "source": lines}
    return base if kind == "markdown" else {**base, "execution_count": None, "outputs": []}


INTRO = """# MLF on LongMemEval (knowledge-update), 2x T4

Runs the 78 knowledge-update questions of LongMemEval (oracle split) for five memory systems,
answered and judged by the same local LLM through Ollama:

| System | Memory |
|---|---|
| `full_context` | both sessions in the prompt (control) |
| `rag` | top-5 user turns by embedding similarity |
| `mem0` | Mem0 (mem0ai), one user turn per add |
| `mlf` | MLF, default config: facts must recur to become beliefs |
| `mlf_trusted` | MLF with the user's own statements as a trusted source (weight 2) |

**Settings:** Accelerator **GPU T4 x2**, Internet **on**. One Ollama server runs per GPU and the
systems are split across them. Results land in `/kaggle/working/results` and
`/kaggle/working/longmemeval_results.zip`.

Code snapshot: `{commit}`."""

CONFIG = """CHAT_MODEL = "qwen2.5:7b"        # same model as the local run; "qwen2.5:14b" also fits a T4
EMBED_MODEL = "nomic-embed-text"
LIMIT = None                      # e.g. 3 for a quick end-to-end check
GPU_SYSTEMS = {0: "mlf,mlf_trusted", 1: "full_context,rag,mem0"}
PORTS = {0: 11434, 1: 11435}
WORK = "/kaggle/working"
!nvidia-smi -L"""

INSTALL_OLLAMA = """!apt-get -qq update > /dev/null && apt-get -qq install -y zstd > /dev/null
!curl -fsSL https://ollama.com/install.sh | sh
!pip -q install mem0ai ollama"""

START_SERVERS = """import os, subprocess, time, urllib.request

def ready(port):
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{port}/api/version", timeout=2)
        return True
    except Exception:
        return False

servers = {}
for gpu, port in PORTS.items():
    if ready(port):
        continue
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(gpu), OLLAMA_HOST=f"127.0.0.1:{port}", OLLAMA_KEEP_ALIVE="-1")
    log = open(f"{WORK}/ollama_gpu{gpu}.log", "w")
    servers[gpu] = subprocess.Popen(["ollama", "serve"], env=env, stdout=log, stderr=subprocess.STDOUT)
for port in PORTS.values():
    for _ in range(60):
        if ready(port):
            break
        time.sleep(1)
    print(port, "ready" if ready(port) else "NOT READY - see ollama_gpu*.log")

# Both servers share ~/.ollama, so one pull serves both GPUs.
for model in (CHAT_MODEL, EMBED_MODEL):
    subprocess.run(["ollama", "pull", model], env=dict(os.environ, OLLAMA_HOST=f"127.0.0.1:{PORTS[0]}"), check=True)"""

UNPACK = """import base64, io, zipfile
SNAPSHOT = (
{chunks}
)
zipfile.ZipFile(io.BytesIO(base64.b64decode(SNAPSHOT))).extractall(f"{{WORK}}/MLF")
print(sorted(zipfile.ZipFile(io.BytesIO(base64.b64decode(SNAPSHOT))).namelist()))"""

# Used with --code-from-dataset: the code zip is attached as a Kaggle dataset instead of embedded.
UNPACK_FROM_INPUT = """import glob, zipfile
archives = glob.glob("/kaggle/input/**/mlf_code.zip", recursive=True)
if archives:
    zipfile.ZipFile(archives[0]).extractall(f"{WORK}/MLF")
else:  # Kaggle unpacks uploaded zips, so the files may already be extracted
    src = os.path.dirname(glob.glob("/kaggle/input/**/mlf/engine.py", recursive=True)[0])
    shutil.copytree(os.path.dirname(src), f"{WORK}/MLF", dirs_exist_ok=True)
print(sorted(glob.glob(f"{WORK}/MLF/**/*.py", recursive=True)))"""

DATA = """data_dir = f"{WORK}/MLF/bench/data"
os.makedirs(data_dir, exist_ok=True)
url = "https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned/resolve/main/longmemeval_oracle.json"
urllib.request.urlretrieve(url, f"{data_dir}/longmemeval_oracle.json")
print(os.path.getsize(f"{data_dir}/longmemeval_oracle.json"), "bytes")"""

RUN = """import sys
procs = {}
for gpu, systems in GPU_SYSTEMS.items():
    cmd = [sys.executable, "bench/longmemeval.py", "--systems", systems,
           "--url", f"http://127.0.0.1:{PORTS[gpu]}", "--cache", f"{WORK}/cache_gpu{gpu}.sqlite",
           "--chat-model", CHAT_MODEL, "--embed-model", EMBED_MODEL, "--out", f"{WORK}/results"]
    if LIMIT:
        cmd += ["--limit", str(LIMIT)]
    procs[gpu] = subprocess.Popen(cmd, cwd=f"{WORK}/MLF", stdout=open(f"{WORK}/run_gpu{gpu}.log", "w"), stderr=subprocess.STDOUT)

def last_status(gpu):
    text = open(f"{WORK}/run_gpu{gpu}.log", errors="replace").read()
    finished = [line for line in text.replace("\\r", "\\n").splitlines() if "acc=" in line]
    current = text.replace("\\r", "\\n").strip().splitlines()[-1:] or [""]
    return finished, current[0]

started = time.time()
while any(p.poll() is None for p in procs.values()):
    time.sleep(60)
    print(f"[{(time.time() - started) / 60:.0f} min]", " | ".join(f"GPU{g}: {last_status(g)[1][-60:]}" for g in procs))
for gpu, p in procs.items():
    finished, _ = last_status(gpu)
    print(f"GPU{gpu} exit={p.returncode}")
    print("\\n".join(finished) or open(f"{WORK}/run_gpu{gpu}.log", errors="replace").read()[-3000:])"""

SUMMARY = """import glob, json, math
import pandas as pd

rows = []
for path in sorted(glob.glob(f"{WORK}/results/*.jsonl")):
    records = [json.loads(line) for line in open(path)]
    n = len(records)
    acc = sum(r["correct"] for r in records) / n
    row = {"system": os.path.basename(path)[:-6], "n": n, "accuracy": round(acc, 3),
           "std_err": round(math.sqrt(acc * (1 - acc) / n), 3),
           "context_tokens": round(sum(r["context_chars"] for r in records) / n / 4)}
    for key in ("facts_ingested", "beliefs_formed", "beliefs_superseded", "beliefs_retired", "memories"):
        values = [r["stats"].get(key) for r in records if key in r.get("stats", {})]
        if values:
            row[key] = round(sum(values) / len(values), 2)
    rows.append(row)
summary = pd.DataFrame(rows).sort_values("accuracy", ascending=False)
summary.to_csv(f"{WORK}/results/summary.csv", index=False)
summary"""

PACK = """import shutil
shutil.make_archive(f"{WORK}/longmemeval_results", "zip", f"{WORK}/results")
print("Download /kaggle/working/longmemeval_results.zip from the Output tab.")"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--kaggle-user", default="YOUR_KAGGLE_USERNAME")
    parser.add_argument("--commit", default="working tree")
    parser.add_argument("--code-from-dataset", action="store_true",
                        help="read the code from an attached dataset holding mlf_code.zip (small notebook)")
    args = parser.parse_args()

    encoded = snapshot()
    if args.code_from_dataset:
        (OUT / "mlf_code.zip").write_bytes(base64.b64decode(encoded))
        unpack = "import shutil\n" + UNPACK_FROM_INPUT
    else:
        chunks = "\n".join(f'    "{encoded[i:i + 100]}"' for i in range(0, len(encoded), 100))
        unpack = UNPACK.format(chunks=chunks)
    cells = [
        cell("markdown", INTRO.format(commit=args.commit)),
        cell("markdown", "## 1. Configuration"),
        cell("code", CONFIG),
        cell("markdown", "## 2. Install Ollama and Mem0, start one server per GPU, pull models"),
        cell("code", INSTALL_OLLAMA),
        cell("code", START_SERVERS),
        cell("markdown", "## 3. Unpack the code snapshot and download LongMemEval"),
        cell("code", unpack),
        cell("code", DATA),
        cell("markdown", "## 4. Run both GPUs in parallel (progress prints every minute)"),
        cell("code", RUN),
        cell("markdown", "## 5. Results"),
        cell("code", SUMMARY),
        cell("code", PACK),
    ]
    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
            "kaggle": {"accelerator": "nvidiaTeslaT4", "isInternetEnabled": True, "isGpuEnabled": True},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    name = "mlf_longmemeval_slim.ipynb" if args.code_from_dataset else "mlf_longmemeval.ipynb"
    (OUT / name).write_text(json.dumps(notebook, indent=1), encoding="utf-8")
    metadata = {
        "id": f"{args.kaggle_user}/mlf-longmemeval",
        "title": "MLF LongMemEval",
        "code_file": "mlf_longmemeval.ipynb",
        "language": "python",
        "kernel_type": "notebook",
        "is_private": "true",
        "enable_gpu": "true",
        "enable_internet": "true",
        "machine_shape": "NvidiaTeslaT4",
        "dataset_sources": [],
        "competition_sources": [],
        "kernel_sources": [],
        "model_sources": [],
    }
    (OUT / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"wrote {OUT / name}")


if __name__ == "__main__":
    main()
