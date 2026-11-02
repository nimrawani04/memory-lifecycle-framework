"""Build the Kaggle script for experiment E3 (PLAN.md): Mem0 and A-MEM under the attack campaign.

Two GPUs: the reference systems first, which also fill the extraction cache, then Mem0 on one GPU and A-MEM on the other.
The code comes from the attached mlf-e1-code dataset; only bench/campaign_llm.py is newer, so it is embedded and checked by hash.

Usage: python bench/make_kaggle_e3.py  ->  bench/kaggle/e3/mlf_e3.py
"""

import base64
import hashlib
import lzma

from make_kaggle_notebook import OUT, ROOT

TEMPLATE = r'''# MLF experiment E3: Mem0 and A-MEM under the attack campaign. See PLAN.md, E3.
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

code = lzma.decompress(base64.b64decode("@ENCODED@"))
assert hashlib.sha256(code).hexdigest() == "@DIGEST@", "embedded campaign_llm.py is damaged"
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
'''


def main() -> None:
    code = (ROOT / "bench" / "campaign_llm.py").read_bytes()
    text = TEMPLATE.replace("@ENCODED@", base64.b64encode(lzma.compress(code, preset=9)).decode()).replace("@DIGEST@", hashlib.sha256(code).hexdigest())
    target = OUT / "e3"
    target.mkdir(exist_ok=True)
    (target / "mlf_e3.py").write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {target / 'mlf_e3.py'}, {len(text)} chars")


if __name__ == "__main__":
    main()
