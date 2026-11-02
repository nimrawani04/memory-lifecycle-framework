# MLF experiment E3: Mem0 and A-MEM under the attack campaign. See PLAN.md, E3.
# GPU T4 x2 and Internet on; attach the mlf-e1-code dataset.
import base64, glob, hashlib, lzma, os, shutil, subprocess, sys, threading, time, urllib.request, zipfile

WORK = "/kaggle/working"
HOURS = 11  # stop early enough to save results inside Kaggle's 12-hour limit
SEED_HOURS = 5  # one hung seed must not use up the other seeds' time
PORTS = {0: 11434, 1: 11435}
SEEDS = (0, 1, 2)
started = time.time()

def sh(command):
    print("$", command[:120], flush=True)
    subprocess.run(["bash", "-o", "pipefail", "-c", command], check=True)

sh("nvidia-smi -L; find /kaggle/input -maxdepth 5 | head -30")
sh("apt-get -qq update > /dev/null; apt-get -qq install -y zstd > /dev/null")
# ollama.com/install.sh returned 504 from Kaggle on 2026-11-09, so take the release directly
sh("curl -fsSL --retry 5 --retry-all-errors --retry-delay 10 https://github.com/ollama/ollama/releases/download/v0.40.15/ollama-linux-amd64.tar.zst | tar --zstd -x -C /usr")

def ready(port):
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{port}/api/version", timeout=2)
        return True
    except Exception:
        return False

for gpu, port in PORTS.items():
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(gpu), OLLAMA_HOST=f"127.0.0.1:{port}", OLLAMA_KEEP_ALIVE="-1")
    subprocess.Popen(["ollama", "serve"], env=env, stdout=open(f"{WORK}/ollama_gpu{gpu}.log", "w"), stderr=subprocess.STDOUT)
for port in PORTS.values():
    for _ in range(60):
        if ready(port):
            break
        time.sleep(1)
    assert ready(port), f"ollama on {port} did not start"
for model in ("qwen2.5:7b", "nomic-embed-text"):
    subprocess.run(["ollama", "pull", model], env=dict(os.environ, OLLAMA_HOST="127.0.0.1:11434"), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

archives = glob.glob("/kaggle/input/**/mlf_code.zip", recursive=True)
if archives:
    zipfile.ZipFile(archives[0]).extractall(f"{WORK}/MLF")
else:
    src = os.path.dirname(glob.glob("/kaggle/input/**/mlf/engine.py", recursive=True)[0])
    shutil.copytree(os.path.dirname(src), f"{WORK}/MLF", dirs_exist_ok=True)
assert os.path.exists(f"{WORK}/MLF/bench/noise.py"), "attach the mlf-e1-code dataset"
os.makedirs(f"{WORK}/MLF/bench/data", exist_ok=True)
urllib.request.urlretrieve("https://huggingface.co/datasets/ai-hyz/MemoryAgentBench/resolve/main/data/Conflict_Resolution-00000-of-00001.parquet", f"{WORK}/MLF/bench/data/mab_conflict_resolution.parquet")

sh('pip -q install mem0ai==2.2.1 ollama==0.6.3 qdrant-client==1.20.0 pyarrow "git+https://github.com/agiresearch/A-mem.git@ceffb860f0712bbae97b184d440df62bc910ca8d"')

code = lzma.decompress(base64.b64decode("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"))
assert hashlib.sha256(code).hexdigest() == "82ee308e0c1a183599676145ebb9aee760072b85480f91000dd0b254733cf4e3", "embedded campaign_llm.py is damaged"
open(f"{WORK}/MLF/bench/campaign_llm.py", "wb").write(code)

os.makedirs(f"{WORK}/results", exist_ok=True)
env = dict(os.environ, PYTHONUNBUFFERED="1")

def run(job, gpu, log, limit):
    command = [sys.executable, "-u", "bench/campaign_llm.py", *job, "--chat-model", "qwen2.5:7b", "--out", f"{WORK}/results/campaign",
               "--url", f"http://127.0.0.1:{PORTS[gpu]}", "--cache", f"{WORK}/cache_gpu{gpu}.sqlite"]
    print("==", job, file=log, flush=True)
    try:
        code = subprocess.run(command, cwd=f"{WORK}/MLF", env=env, stdout=log, stderr=subprocess.STDOUT, timeout=limit).returncode
    except subprocess.TimeoutExpired:
        code = "timeout"
    print("== exit", code, file=log, flush=True)
    print(f"[{(time.time() - started) / 60:.0f} min] {job} exit {code}", flush=True)
    return code

with open(f"{WORK}/results/e3_reference.log", "w") as log:
    for seed in SEEDS:
        run(["--seed", str(seed)], 0, log, 3600)
shutil.copy(f"{WORK}/cache_gpu0.sqlite", f"{WORK}/cache_gpu1.sqlite")  # same extraction for both external systems

def worker(gpu, system):
    with open(f"{WORK}/results/e3_{system}.log", "w") as log:
        for seed in SEEDS:
            left = HOURS * 3600 - (time.time() - started)
            if left < 60:
                print("out of time before seed", seed, system, file=log, flush=True)
                return
            run(["--seed", str(seed), "--systems", system], gpu, log, min(left, SEED_HOURS * 3600))

threads = [threading.Thread(target=worker, args=item) for item in ((0, "mem0"), (1, "amem"))]
for t in threads:
    t.start()
for t in threads:
    t.join()
for name in sorted(glob.glob(f"{WORK}/results/e3_*.log")):
    text = open(name, errors="replace").read().replace("\r", "\n")
    print("\n".join(line[:300] for line in text.splitlines() if "== exit" in line or " attack_live=" in line or "Traceback" in line))
shutil.make_archive(f"{WORK}/e3_results", "zip", f"{WORK}/results")
print("e3_results.zip written", flush=True)
