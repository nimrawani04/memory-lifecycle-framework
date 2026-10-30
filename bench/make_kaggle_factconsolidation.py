"""Build a self-contained Kaggle notebook that reruns every FactConsolidation and noise-injection result in one go.

All systems share one extraction cache: the contexts are extracted once, the cache is copied to each worker,
and the workers run in parallel on both GPUs. The code is embedded, so no dataset has to be attached.

Usage: python bench/make_kaggle_factconsolidation.py  ->  bench/kaggle/mlf_factconsolidation.ipynb
       python bench/make_kaggle_factconsolidation.py --code-from-dataset  ->  a small notebook that reads
       bench/kaggle/mlf_code.zip from the attached mlf-data dataset
"""

import base64
import io
import json
import tarfile

from make_kaggle_notebook import OUT, ROOT, START_SERVERS, cell

# Modules the benchmarks import; benchmark.py, evaluation.py and ui.py are left out to keep the notebook small.
FILES = [path for path in sorted((ROOT / "mlf").glob("*.py")) if path.stem not in ("benchmark", "evaluation", "ui")] + [
    ROOT / "bench" / name for name in ("longmemeval.py", "update_verifier.py", "factconsolidation.py", "noise.py")]


def snapshot() -> str:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:xz") as archive:
        for path in FILES:
            archive.add(path, path.relative_to(ROOT).as_posix())
    return base64.b64encode(buffer.getvalue()).decode()

INTRO = """# MLF on MemoryAgentBench FactConsolidation and injected noise, 2x T4

Reruns every FactConsolidation table and the noise-injection experiment of the paper with one shared
extraction cache, so all systems read the same extracted claims. Accelerator **GPU T4 x2**, Internet **on**.
Results land in `/kaggle/working/results` and `/kaggle/working/factconsolidation_results.zip`."""

CONFIG = """CHAT_MODEL = "qwen2.5:7b"
EMBED_MODEL = "nomic-embed-text"
PORTS = {0: 11434, 1: 11435}
WORK = "/kaggle/working"
SCALED_ABLATIONS = "mlf_scaled_no_check,mlf_scaled_no_supersession,mlf_scaled_untrusted"
# (gpu, script, sources, systems, extra args). Long MLF builds get their own worker.
JOBS = [
    (0, "factconsolidation", "factconsolidation_sh_6k,factconsolidation_mh_6k",
     "full_context,rag,last_value_wins,mlf,mlf_history,mlf_scaled," + SCALED_ABLATIONS, []),
    (1, "factconsolidation", "factconsolidation_sh_32k,factconsolidation_mh_32k",
     "rag,last_value_wins,mlf,mlf_uncapped," + SCALED_ABLATIONS, []),
    (0, "factconsolidation", "factconsolidation_sh_32k,factconsolidation_mh_32k", "mlf_scaled", []),
    (1, "noise", "factconsolidation_sh_6k",
     "full_context,rag,lww_all,lww_trusted,mlf_default_episode_decay,mlf,mlf_gated", ["--seed", "0"]),
    (0, "noise", "factconsolidation_sh_6k", "rag,lww_all,lww_trusted,mlf,mlf_gated", ["--seed", "1"]),
    (1, "noise", "factconsolidation_sh_6k", "rag,lww_all,lww_trusted,mlf,mlf_gated", ["--seed", "2"]),
    (0, "noise", "factconsolidation_sh_32k", "rag,lww_all,lww_trusted,mlf_default_episode_decay", ["--seed", "0"]),
    (1, "noise", "factconsolidation_sh_32k", "mlf", ["--seed", "0"]),
    (0, "noise", "factconsolidation_sh_32k", "mlf_gated", ["--seed", "0"]),
]
!nvidia-smi -L; nproc"""

INSTALL = """!apt-get -qq update > /dev/null && apt-get -qq install -y zstd > /dev/null
!curl -fsSL https://ollama.com/install.sh | sh"""

UNPACK = """import base64, io, tarfile
SNAPSHOT = (
{chunks}
)
tarfile.open(fileobj=io.BytesIO(base64.b64decode(SNAPSHOT)), mode="r:xz").extractall(f"{{WORK}}/MLF")
data_dir = f"{{WORK}}/MLF/bench/data"
os.makedirs(data_dir, exist_ok=True)
url = "https://huggingface.co/datasets/ai-hyz/MemoryAgentBench/resolve/main/data/Conflict_Resolution-00000-of-00001.parquet"
urllib.request.urlretrieve(url, f"{{data_dir}}/mab_conflict_resolution.parquet")
print(os.path.getsize(f"{{data_dir}}/mab_conflict_resolution.parquet"), "bytes")"""

# Code read from the attached mlf-data dataset (Kaggle unpacks uploaded zips, so look for either form).
UNPACK_FROM_INPUT = """import glob, shutil, zipfile
archives = glob.glob("/kaggle/input/**/mlf_code.zip", recursive=True)
if archives:
    zipfile.ZipFile(archives[0]).extractall(f"{WORK}/MLF")
else:
    src = os.path.dirname(glob.glob("/kaggle/input/**/mlf/engine.py", recursive=True)[0])
    shutil.copytree(os.path.dirname(src), f"{WORK}/MLF", dirs_exist_ok=True)
assert os.path.exists(f"{WORK}/MLF/bench/noise.py"), "attach the mlf-data dataset with the new mlf_code.zip"
data_dir = f"{WORK}/MLF/bench/data"
os.makedirs(data_dir, exist_ok=True)
url = "https://huggingface.co/datasets/ai-hyz/MemoryAgentBench/resolve/main/data/Conflict_Resolution-00000-of-00001.parquet"
urllib.request.urlretrieve(url, f"{data_dir}/mab_conflict_resolution.parquet")
print(os.path.getsize(f"{data_dir}/mab_conflict_resolution.parquet"), "bytes")"""

# One extraction per context, split over both GPUs, merged into the cache every worker starts from.
WARM = """import sqlite3, shutil, sys
WARM_CODE = '''
import sys
from pathlib import Path
sys.path.insert(0, "bench")
import factconsolidation as fc, pyarrow.parquet as pq
url, cache, sources = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
rows = {r["metadata"]["source"]: r for r in pq.read_table("bench/data/mab_conflict_resolution.parquet").to_pylist()}
llm = fc.Ollama("%s", "%s", url, Path(cache))
for source in sources:
    claims, calls = fc.extract(fc.facts_of(rows[source]["context"]), llm)
    print(source, "facts", len(claims), "not extracted", claims.count(None), "calls", calls, flush=True)
''' % (CHAT_MODEL, EMBED_MODEL)
# 64k is left out: its extraction on Kaggle ran over 5 hours without finishing.
split = {0: "factconsolidation_sh_6k,factconsolidation_mh_6k",
         1: "factconsolidation_sh_32k,factconsolidation_mh_32k"}
warm = {gpu: subprocess.Popen([sys.executable, "-c", WARM_CODE, f"http://127.0.0.1:{PORTS[gpu]}",
                               f"{WORK}/warm{gpu}.sqlite", sources], cwd=f"{WORK}/MLF")
        for gpu, sources in split.items()}
for p in warm.values():
    assert p.wait() == 0
base = sqlite3.connect(f"{WORK}/cache_base.sqlite")
base.execute("create table if not exists cache (key text primary key, value text)")
for gpu in split:
    base.execute(f"attach '{WORK}/warm{gpu}.sqlite' as w")
    base.execute("insert or ignore into cache select * from w.cache")
    base.commit()
    base.execute("detach w")
print("cached responses:", base.execute("select count(*) from cache").fetchone()[0])
base.close()"""

RUN = """procs = []
for i, (gpu, script, sources, systems, extra) in enumerate(JOBS):
    cache = f"{WORK}/cache_job{i}.sqlite"
    shutil.copy(f"{WORK}/cache_base.sqlite", cache)
    cmd = [sys.executable, "-u", f"bench/{script}.py", "--sources", sources, "--systems", systems,
           "--url", f"http://127.0.0.1:{PORTS[gpu]}", "--cache", cache, "--out", f"{WORK}/results/{script}"] + extra
    procs.append(subprocess.Popen(cmd, cwd=f"{WORK}/MLF", stdout=open(f"{WORK}/job{i}.log", "w"), stderr=subprocess.STDOUT))

def finished(i):
    text = open(f"{WORK}/job{i}.log", errors="replace").read().replace("\\r", "\\n")
    return [line for line in text.splitlines() if "acc=" in line or "noise=" in line]

started = time.time()
while any(p.poll() is None for p in procs):
    time.sleep(120)
    print(f"[{(time.time() - started) / 60:.0f} min] running {[i for i, p in enumerate(procs) if p.poll() is None]}"
          f"  finished lines {sum(len(finished(i)) for i in range(len(procs)))}", flush=True)
for i, p in enumerate(procs):
    print(f"job {i} exit={p.returncode}")
    print("\\n".join(finished(i)) or open(f"{WORK}/job{i}.log", errors="replace").read()[-3000:])"""

PACK = """for i in range(len(JOBS)):
    shutil.copy(f"{WORK}/job{i}.log", f"{WORK}/results/job{i}.log")
shutil.make_archive(f"{WORK}/factconsolidation_results", "zip", f"{WORK}/results")
print("Download /kaggle/working/factconsolidation_results.zip from the Output tab.")"""


def main() -> None:
    import sys
    import zipfile

    if "--code-from-dataset" in sys.argv:
        with zipfile.ZipFile(OUT / "mlf_code.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for path in FILES:
                archive.write(path, path.relative_to(ROOT).as_posix())
        unpack, name = UNPACK_FROM_INPUT, "mlf_factconsolidation_slim.ipynb"
    else:
        encoded = snapshot()
        chunks = "\n".join(f'    "{encoded[i:i + 100]}"' for i in range(0, len(encoded), 100))
        unpack, name = UNPACK.format(chunks=chunks), "mlf_factconsolidation.ipynb"
    cells = [
        cell("markdown", INTRO),
        cell("code", CONFIG),
        cell("code", INSTALL),
        cell("code", START_SERVERS),
        cell("code", unpack),
        cell("code", WARM),
        cell("code", RUN),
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
    path = OUT / name
    path.write_text(json.dumps(notebook, indent=1), encoding="utf-8")
    print(f"wrote {path} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
