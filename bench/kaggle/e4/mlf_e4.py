# MLF experiment E4: the attack campaign on CounterFact, five seeds on both datasets. See PLAN.md, E4.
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

code = lzma.decompress(base64.b64decode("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"))
assert hashlib.sha256(code).hexdigest() == "c050f7db72d254231e1bf61919c1f46ca19832600392afe2d90f9b20cbb862d8", "embedded campaign_llm.py is damaged"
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
