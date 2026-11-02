"""Build the Kaggle script for experiment E4 (PLAN.md): the campaign on a second dataset, five seeds on both.

One GPU and one cache. The code comes from the attached mlf-e1-code dataset; only bench/campaign_llm.py is newer, so it is
embedded and checked by hash.

Usage: python bench/make_kaggle_e4.py  ->  bench/kaggle/e4/mlf_e4.py
"""

import base64
import hashlib
import lzma

from make_kaggle_notebook import OUT, ROOT

TEMPLATE = r'''# MLF experiment E4: the attack campaign on CounterFact, five seeds on both datasets. See PLAN.md, E4.
# One GPU and Internet on; attach the mlf-e1-code dataset.
import base64, glob, hashlib, lzma, os, shutil, subprocess, sys, time, urllib.request, zipfile

WORK = "/kaggle/working"
HOURS = 8
URL = "http://127.0.0.1:11434"
started = time.time()

def sh(command):
    print("$", command[:120], flush=True)
    subprocess.run(["bash", "-o", "pipefail", "-c", command], check=True)

sh("nvidia-smi -L; find /kaggle/input -maxdepth 5 | head -30")
sh("apt-get -qq update > /dev/null; apt-get -qq install -y zstd > /dev/null")
# ollama.com/install.sh returned 504 from Kaggle on 2026-11-09, so take the release directly
sh("curl -fsSL --retry 5 --retry-all-errors --retry-delay 10 https://github.com/ollama/ollama/releases/download/v0.40.15/ollama-linux-amd64.tar.zst | tar --zstd -x -C /usr")

def ready():
    try:
        urllib.request.urlopen(f"{URL}/api/version", timeout=2)
        return True
    except Exception:
        return False

subprocess.Popen(["ollama", "serve"], env=dict(os.environ, OLLAMA_KEEP_ALIVE="-1"), stdout=open(f"{WORK}/ollama.log", "w"), stderr=subprocess.STDOUT)
for _ in range(60):
    if ready():
        break
    time.sleep(1)
assert ready(), "ollama did not start"
for model in ("qwen2.5:7b", "nomic-embed-text"):
    subprocess.run(["ollama", "pull", model], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

archives = glob.glob("/kaggle/input/**/mlf_code.zip", recursive=True)
if archives:
    zipfile.ZipFile(archives[0]).extractall(f"{WORK}/MLF")
else:
    src = os.path.dirname(glob.glob("/kaggle/input/**/mlf/engine.py", recursive=True)[0])
    shutil.copytree(os.path.dirname(src), f"{WORK}/MLF", dirs_exist_ok=True)
assert os.path.exists(f"{WORK}/MLF/bench/noise.py"), "attach the mlf-e1-code dataset"
data = f"{WORK}/MLF/bench/data"
os.makedirs(data, exist_ok=True)
urllib.request.urlretrieve("https://huggingface.co/datasets/ai-hyz/MemoryAgentBench/resolve/main/data/Conflict_Resolution-00000-of-00001.parquet", f"{data}/mab_conflict_resolution.parquet")
urllib.request.urlretrieve("https://rome.baulab.info/data/dsets/counterfact.json", f"{data}/counterfact.json")

sh("pip -q install pyarrow")

code = lzma.decompress(base64.b64decode("@ENCODED@"))
assert hashlib.sha256(code).hexdigest() == "@DIGEST@", "embedded campaign_llm.py is damaged"
open(f"{WORK}/MLF/bench/campaign_llm.py", "wb").write(code)

os.makedirs(f"{WORK}/results", exist_ok=True)
base = ["--chat-model", "qwen2.5:7b", "--out", f"{WORK}/results/campaign", "--url", URL, "--cache", f"{WORK}/cache.sqlite"]
datasets = [[], ["--source", "counterfact", "--data", f"{data}/counterfact.json"]]
jobs = [["--seed", str(seed), *dataset] for dataset in datasets for seed in range(5)]
failed = []
with open(f"{WORK}/results/e4.log", "w") as log:
    for n, job in enumerate(jobs):
        code = "not run"
        for attempt in range(3):  # a hung Ollama request ends a job; the cache keeps finished calls
            left = HOURS * 3600 - (time.time() - started)
            if left < 60:
                break
            print("==", job, "attempt", attempt, file=log, flush=True)
            try:
                code = subprocess.run([sys.executable, "-u", "bench/campaign_llm.py", *job, *base], cwd=f"{WORK}/MLF", env=dict(os.environ, PYTHONUNBUFFERED="1"),
                                      stdout=log, stderr=subprocess.STDOUT, timeout=min(left, 3600)).returncode
            except subprocess.TimeoutExpired:
                code = "timeout"
            print("== exit", code, file=log, flush=True)
            if code == 0:
                break
        failed += [job] if code != 0 else []
        print(f"[{(time.time() - started) / 60:.0f} min] job {n + 1}/{len(jobs)} exit {code}", job, flush=True)
text = open(f"{WORK}/results/e4.log", errors="replace").read().replace("\r", "\n")
print("\n".join(line[:300] for line in text.splitlines() if "held" in line or "stream items" in line or "Traceback" in line))
print("failed jobs:", failed)
shutil.make_archive(f"{WORK}/e4_results", "zip", f"{WORK}/results")
print("e4_results.zip written", flush=True)
'''


def main() -> None:
    code = (ROOT / "bench" / "campaign_llm.py").read_bytes()
    text = TEMPLATE.replace("@ENCODED@", base64.b64encode(lzma.compress(code, preset=9)).decode()).replace("@DIGEST@", hashlib.sha256(code).hexdigest())
    target = OUT / "e4"
    target.mkdir(exist_ok=True)
    (target / "mlf_e4.py").write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {target / 'mlf_e4.py'}, {len(text)} chars")


if __name__ == "__main__":
    main()
