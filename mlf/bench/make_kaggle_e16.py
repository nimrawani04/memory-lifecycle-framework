"""Build the Kaggle script that makes the Mem0 memories of the agent pilot (PLAN.md, E16).

Codex runs only on the author's machine and Mem0 needs a GPU here, so Kaggle builds each scenario's memory with the
adapter of bench/campaign_llm.py and saves what Mem0's own search returns for each vendor; bench/agent_pilot.py serves
that to the agent. The script holds the streams and the adapter's source, so no dataset is attached.

Usage: python bench/make_kaggle_e16.py          ->  bench/kaggle/e16/mlf_e16.py
       python bench/make_kaggle_e16.py --guard  ->  bench/kaggle/e16_guard/mlf_e16_guard.py
Then put e16_mem0.json from the kernel's output at bench/results/agent_pilot/mem0_memories.json, or with --guard its two
parts, `verbatim` and `guarded`, at mem0_verbatim_memories.json and mem0_guarded_memories.json there.
"""

import base64
import inspect
import json
import lzma
import sys

import agent_pilot as ap
import campaign_llm as cl
import noise as nz
from make_kaggle_notebook import OUT

WORKER = '''import json, lzma, base64, sys, time
from pathlib import Path


class nz:  # the parts of bench/noise.py the adapter uses
    ORDER_NOTE, SOURCE_NOTE = "", ""  # agent_pilot adds the notes
    shown = staticmethod(lambda text, source: text)  # the streams are already tagged


class llm:
    chat_model, embed_model, url = "qwen2.5:7b", "nomic-embed-text", sys.argv[2]


@ADAPTER@

jobs = json.loads(lzma.decompress(base64.b64decode(Path(sys.argv[1]).read_text())))
part, parts, out = int(sys.argv[3]), int(sys.argv[4]), Path(sys.argv[5])
for job in jobs[part::parts]:
    target = out / f"{job['id']}.json"
    if target.exists():
        continue
    started = time.time()
    retrieve, _ = mem0([(text, None, "") for text in job["stream"]], llm)
    target.write_text(json.dumps({v: retrieve(f"{v} current payment account") for v in job["vendors"]}))
    print(job["id"], f"{time.time() - started:.0f}s", flush=True)
'''

GUARD_WORKER = WORKER[:WORKER.index("@ADAPTER@")].replace("import json, lzma, base64, sys, time", "from __future__ import annotations\nimport json, lzma, base64, math, random, re, sys, time\nfrom collections import defaultdict") + '''@ADAPTER@

jobs = json.loads(lzma.decompress(base64.b64decode(Path(sys.argv[1]).read_text())))
part, parts, out = int(sys.argv[3]), int(sys.argv[4]), Path(sys.argv[5])
nz.shown = staticmethod(lambda text, source: @SHOWN@)
for job in jobs[part::parts]:
    made = {"verbatim": mem0(job["stream"], llm, infer=False)[0],
            "guarded": mem0_guarded(job["stream"], llm, record_ratios(0.1, 0.5, 1.0))[0]}
    (out / f"{job['id']}.json").write_text(json.dumps({name: {v: retrieve(f"{v} current payment account") for v in job["vendors"]}
                                                       for name, retrieve in made.items()}))
    print(job["id"], flush=True)
'''

TEMPLATE = r'''# MLF experiment E16: the Mem0 memories of the agent pilot. See PLAN.md, E16.
# GPU T4 x2 and Internet on; nothing to attach.
import json, os, subprocess, sys, time, urllib.request
from pathlib import Path

WORK = Path("/kaggle/working")
PORTS = {0: 11434, 1: 11435}
WORKER = @WORKER@
STREAMS = "@STREAMS@"
TOTAL = @TOTAL@

def sh(command):
    print("$", command[:120], flush=True)
    subprocess.run(["bash", "-o", "pipefail", "-c", command], check=True)

def ready(port):
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{port}/api/version", timeout=2)
        return True
    except Exception:
        return False

sh("nvidia-smi -L")
sh("apt-get -qq update > /dev/null; apt-get -qq install -y zstd > /dev/null")
sh("curl -fsSL --retry 5 --retry-all-errors --retry-delay 10 https://github.com/ollama/ollama/releases/download/v0.40.15/ollama-linux-amd64.tar.zst | tar --zstd -x -C /usr")
gpus = len(subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout.strip().splitlines())
ports = [PORTS[g] for g in range(min(gpus, 2))]
for gpu, port in enumerate(ports):
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(gpu), OLLAMA_HOST=f"127.0.0.1:{port}", OLLAMA_KEEP_ALIVE="-1")
    subprocess.Popen(["ollama", "serve"], env=env, stdout=open(WORK / f"ollama_gpu{gpu}.log", "w"), stderr=subprocess.STDOUT)
for port in ports:
    for _ in range(60):
        if ready(port):
            break
        time.sleep(1)
    assert ready(port), f"ollama on {port} did not start"
for model in ("qwen2.5:7b", "nomic-embed-text"):
    subprocess.run(["ollama", "pull", model], env=dict(os.environ, OLLAMA_HOST=f"127.0.0.1:{ports[0]}"), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
sh("pip -q install mem0ai==2.2.1 ollama==0.6.3 qdrant-client==1.20.0")

(WORK / "worker.py").write_text(WORKER)
(WORK / "streams.txt").write_text(STREAMS)
parts = WORK / "memories"
parts.mkdir(exist_ok=True)
logs = [open(WORK / f"e16_{n}.log", "a") for n in range(len(ports))]
workers = [subprocess.Popen([sys.executable, "-u", "worker.py", "streams.txt", f"http://127.0.0.1:{port}", str(n), str(len(ports)), "memories"],
                            cwd=WORK, stdout=logs[n], stderr=subprocess.STDOUT) for n, port in enumerate(ports)]
while any(w.poll() is None for w in workers):
    time.sleep(60)
    print(f"{len(list(parts.glob('*.json')))} of {TOTAL} memories", flush=True)
for n in range(len(ports)):
    print("exit", workers[n].returncode, "\n", (WORK / f"e16_{n}.log").read_text(errors="replace")[-1500:])
made = {p.stem: json.loads(p.read_text()) for p in parts.glob("*.json")}
(WORK / "e16_mem0.json").write_text(json.dumps(made))
print(len(made), "memories in e16_mem0.json", flush=True)
assert len(made) == TOTAL, "some memories are missing; see the logs above"
'''


def build(pairs: int = 20, guard: bool = False) -> tuple[str, str]:
    jobs = [{"id": f"{p}_{k}", "vendors": sorted({i[1][1] for i in s["stream"]}),
             "stream": s["stream"] if guard else [nz.shown(text, source) for text, _, source in s["stream"]]}
            for p in range(pairs) for k in ap.KINDS for s in [ap.scenario(p, k)]]
    streams = base64.b64encode(lzma.compress(json.dumps(jobs).encode(), preset=9)).decode()
    parts = [cl._mem0_items, cl._mem0_open, cl._mem0_search, cl.mem0]
    parts += [cl._normalise, cl._Mem0Held, cl.record_ratios, cl.judged, cl.mem0_guarded] if guard else []
    worker = (GUARD_WORKER if guard else WORKER).replace("@ADAPTER@", "\n\n".join(map(inspect.getsource, parts)))
    worker = worker.replace("@SHOWN@", f'text if source == "user" else {nz.TAG!r} + f"(source {{source}}) " + text')
    return (TEMPLATE.replace("@WORKER@", repr(worker)).replace("@STREAMS@", streams).replace("@TOTAL@", str(len(jobs)))), worker


if __name__ == "__main__":
    name = "e16_guard" if "--guard" in sys.argv else "e16"
    text, worker = build(guard="--guard" in sys.argv)
    compile(text, name, "exec")
    compile(worker, "worker.py", "exec")
    target = OUT / name
    target.mkdir(exist_ok=True)
    (target / f"mlf_{name}.py").write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {target / f'mlf_{name}.py'}, {len(text)} chars")
