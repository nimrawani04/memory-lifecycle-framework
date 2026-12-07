"""Build the Kaggle script for E20 (PLAN.md): Qwen3.6 35B-A3B as the office assistant, split over two T4s by Ollama.

Usage: python bench/make_kaggle_e20.py  ->  bench/kaggle/e20/mlf_e20.py (kernel-metadata.json is beside it)
A session ends before all 600 days are done if the model is slow: attach the kernel's own output as input and run it
again, and it goes on. Then put the .jsonl file at bench/results/agent_audit/ and run agent_audit.py --agent ollama
--model qwen3.6:35b --table.
"""

import base64
import json
import lzma

from make_kaggle_notebook import OUT, ROOT

FILES = ("agent_audit.py", "ask_less.py")
TEMPLATE = r'''# MLF experiment E20: an agent that follows the audit rule. See PLAN.md, E20.
# GPU T4 x2 and Internet on; nothing to attach (to go on after a session, attach this kernel's own output).
import base64, glob, json, lzma, os, shutil, subprocess, sys, time, urllib.request
from pathlib import Path

WORK, URL, HOURS = Path("/kaggle/working"), "http://127.0.0.1:11434", 11.3
MODELS = ("qwen3.6:35b", "gemma4:26b-a4b-it-q4_K_M")  # the second takes over if the first does not fit on the GPUs
started = time.time()
for name, text in json.loads(lzma.decompress(base64.b64decode("@FILES@"))).items():
    (WORK / name).write_text(text, encoding="utf-8")
subprocess.run([sys.executable, "agent_audit.py", "--check"], cwd=WORK, check=True)

def sh(command):
    print("$", command[:120], flush=True)
    subprocess.run(["bash", "-o", "pipefail", "-c", command], check=True)

def post(path, body=None):
    data = json.dumps(body).encode() if body else None
    with urllib.request.urlopen(urllib.request.Request(URL + path, data, {"Content-Type": "application/json"}), timeout=1800) as r:
        return json.load(r)

sh("nvidia-smi -L")
gpus = len(subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout.strip().splitlines())
assert gpus == 2, "choose GPU T4 x2"
sh("apt-get -qq update > /dev/null; apt-get -qq install -y zstd > /dev/null")
sh("curl -fsSL --retry 5 --retry-all-errors --retry-delay 10 https://github.com/ollama/ollama/releases/download/v0.40.15/ollama-linux-amd64.tar.zst | tar --zstd -x -C /usr")
subprocess.Popen(["ollama", "serve"], env=dict(os.environ, OLLAMA_KEEP_ALIVE="-1", OLLAMA_NUM_PARALLEL="1"),
                 stdout=open(WORK / "ollama.log", "w"), stderr=subprocess.STDOUT)
for _ in range(60):
    try:
        post("/api/version")
        break
    except Exception:
        time.sleep(1)
for model in MODELS:
    subprocess.run(["ollama", "pull", model], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        post("/api/chat", {"model": model, "messages": [{"role": "user", "content": "Say OK."}], "think": False, "stream": False,
                           "options": {"num_ctx": 16384, "temperature": 0}})
        loaded = post("/api/ps")["models"][0]
        fits = loaded["size_vram"] >= loaded["size"]
        print(model, f"{loaded['size_vram'] / 1e9:.1f} of {loaded['size'] / 1e9:.1f} GB on the GPUs", flush=True)
    except Exception as error:
        fits = False
        print(model, "did not load:", error, flush=True)
    if fits:
        break
    subprocess.run(["ollama", "rm", model])
assert fits, "neither model fits on the GPUs"
sh("ollama ps; nvidia-smi --query-gpu=memory.used,memory.total --format=csv")
for old in glob.glob("/kaggle/input/**/*.jsonl", recursive=True):
    shutil.copy(old, WORK)
    print("going on from", old, flush=True)
subprocess.run([sys.executable, "-u", "agent_audit.py", "--agent", "ollama", "--model", model, "--url", URL, "--out", str(WORK),
                "--hours", f"{HOURS - (time.time() - started) / 3600:.2f}"], cwd=WORK, check=True)
'''


if __name__ == "__main__":
    files = {name: (ROOT / "bench" / name).read_text(encoding="utf-8") for name in FILES}
    text = TEMPLATE.replace("@FILES@", base64.b64encode(lzma.compress(json.dumps(files).encode(), preset=9)).decode())
    compile(text, "mlf_e20.py", "exec")
    target = OUT / "e20"
    target.mkdir(exist_ok=True)
    (target / "mlf_e20.py").write_text(text, encoding="utf-8", newline="\n")
    meta = json.loads((OUT / "e16" / "kernel-metadata.json").read_text(encoding="utf-8"))
    meta.update(id=meta["id"].split("/")[0] + "/mlf-e20-agent-audit", title="MLF E20 Agent Audit", code_file="mlf_e20.py")
    (target / "kernel-metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {target / 'mlf_e20.py'}, {len(text)} chars")
