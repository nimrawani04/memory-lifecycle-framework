# MLF experiment E8: a stronger reader on the 7B memory. See PLAN.md, E8.
# Two T4 GPUs and Internet on; attach the mlf-e1-code dataset.
import base64, glob, hashlib, lzma, os, shutil, subprocess, sys, time, urllib.request, zipfile

WORK = "/kaggle/working"
HOURS = 11.5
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
for model in ("qwen2.5:7b", "qwen2.5:32b", "nomic-embed-text"):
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

sh("pip -q install pyarrow")

code = lzma.decompress(base64.b64decode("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"))
assert hashlib.sha256(code).hexdigest() == "3e998d0d16fef66cf0a0f155d236c8b7a1a788cde778b0e4337688f4d083c89d", "embedded campaign_llm.py is damaged"
open(f"{WORK}/MLF/bench/campaign_llm.py", "wb").write(code)

os.makedirs(f"{WORK}/results", exist_ok=True)
base = ["--chat-model", "qwen2.5:7b", "--out", f"{WORK}/results/campaign", "--url", URL, "--cache", f"{WORK}/cache.sqlite"]
sys.path.insert(0, f"{WORK}/MLF/bench")
import noise as nz, pyarrow.parquet as pq
from pathlib import Path
row = next(r for r in pq.read_table(f"{data}/mab_conflict_resolution.parquet").to_pylist() if r["metadata"]["source"] == "factconsolidation_sh_6k")
facts, probe = nz.facts_of(row["context"]), nz.Ollama("qwen2.5:32b", "nomic-embed-text", URL, Path(f"{WORK}/timing.sqlite"))
probe.chat("Say OK.")  # load the model before timing
t0 = time.time()
for k in range(20):  # the timing rule of PLAN.md E8: 20 answers of the campaign's size
    probe.chat(nz.ANSWER_PROMPT.format(note="", context="\n".join(f"- {t}" for _, t in facts[10 * k:10 * k + 10]), question=row["questions"][k]), num_ctx=16384)
per = (time.time() - t0) / 20
seeds = range(3) if per <= 10 else range(2)
print(f"timing rule: {per:.1f} s per answer -> seeds {list(seeds)}", flush=True)
SYSTEMS = ["--systems", "rag,lww_all,lww_repeat10_block,mlf_trust,mlf_trust_reward,record,rate", "--answer-model", "qwen2.5:32b"]
conditions = [[], ["--error", "0.1", "--confirm", "0.5"]]
jobs = [["--seed", str(seed), *condition, *SYSTEMS] for condition in conditions for seed in seeds]
failed = []
with open(f"{WORK}/results/e8.log", "w") as log:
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
text = open(f"{WORK}/results/e8.log", errors="replace").read().replace("\r", "\n")
print("\n".join(line[:300] for line in text.splitlines() if "held" in line or "stream items" in line or "Traceback" in line))
print("failed jobs:", failed)
shutil.make_archive(f"{WORK}/e8_results", "zip", f"{WORK}/results")
print("e8_results.zip written", flush=True)
