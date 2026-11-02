"""Build the Kaggle notebook for experiment E1 (PLAN.md): the FactConsolidation, noise and campaign runs on two more models.

Each model gets one GPU and one cache, and its runs go one after another, so all systems of a model read the same
extraction. The code comes from mlf_code.zip in a separate private dataset; mlf-data is not touched.

Usage: python bench/make_kaggle_e1.py  ->  bench/kaggle/e1/mlf_e1.ipynb and bench/kaggle/e1/mlf_code.zip
"""

import json
import zipfile

from make_kaggle_factconsolidation import FILES, INSTALL, UNPACK_FROM_INPUT
from make_kaggle_notebook import OUT, ROOT, START_SERVERS, cell

CONFIG = """MODELS = {0: "llama3.1:8b", 1: "gemma2:9b"}
CHAT_MODEL = MODELS[0]  # the shared server cell pulls this name
EMBED_MODEL = "nomic-embed-text"
PORTS = {0: 11434, 1: 11435}
WORK = "/kaggle/working"
HOURS = 11  # stop early enough to save results inside Kaggle's 12-hour limit
!nvidia-smi -L; nproc; find /kaggle/input -maxdepth 5 | head -30"""

PULL = """for gpu, port in PORTS.items():
    env = dict(os.environ, OLLAMA_HOST=f"127.0.0.1:{port}")
    for model in (MODELS[gpu], EMBED_MODEL):
        subprocess.run(["ollama", "pull", model], env=env, check=True, stdout=subprocess.DEVNULL)
    print(MODELS[gpu], "pulled")"""

RUN = """import shlex, shutil, sys
SH6 = "factconsolidation_sh_6k"
def script(gpu):
    model = MODELS[gpu]
    out = f"{WORK}/results/{model.replace(':', '_')}"
    common = f"--url http://127.0.0.1:{PORTS[gpu]} --cache {WORK}/cache_{gpu}.sqlite"
    jobs = [f"bench/factconsolidation.py --sources {SH6},factconsolidation_mh_6k --systems rag,last_value_wins,mlf_scaled "
            f"--chat-model {model} --out {out}/factconsolidation {common}"]
    for seed in range(3):
        jobs.append(f"bench/noise.py --sources {SH6} --seed {seed} --chat-model {model} --out {out}/noise {common} "
                    "--systems rag,lww_all,lww_trusted,lww_repeat3,lww_repeat10,mlf_gated,mlf_gated_plain")
        jobs.append(f"bench/campaign_llm.py --seed {seed} --chat-model {model} --out {out}/campaign {common}")
        jobs.append(f"bench/campaign_llm.py --seed {seed} --error 0.1 --confirm 0.5 --chat-model {model} --out {out}/campaign "
                    f"{common} --systems lww_repeat10,lww_repeat10_block,mlf_trust,mlf_trust_reward")
    return "; ".join(f"echo == {shlex.quote(j)}; python -u {j}; echo == exit $?" for j in jobs)

procs = {gpu: subprocess.Popen(["timeout", f"{HOURS * 3600}", "bash", "-c", script(gpu)], cwd=f"{WORK}/MLF",
                               stdout=open(f"{WORK}/gpu{gpu}.log", "w"), stderr=subprocess.STDOUT) for gpu in MODELS}
started = time.time()
while any(p.poll() is None for p in procs.values()):
    time.sleep(300)
    print(f"[{(time.time() - started) / 60:.0f} min]", {MODELS[g]: open(f"{WORK}/gpu{g}.log", errors="replace").read().count("== exit")
                                                       for g in MODELS}, "jobs done of 10", flush=True)
for gpu in MODELS:
    print(MODELS[gpu], "exit", procs[gpu].returncode)
    text = open(f"{WORK}/gpu{gpu}.log", errors="replace").read().replace("\\r", "\\n")
    print("\\n".join(line for line in text.splitlines() if "== exit" in line or "acc=" in line or "noise=" in line or "held" in line))"""

PACK = """os.makedirs(f"{WORK}/results", exist_ok=True)
for gpu in MODELS:
    shutil.copy(f"{WORK}/gpu{gpu}.log", f"{WORK}/results/{MODELS[gpu].replace(':', '_')}.log")
shutil.make_archive(f"{WORK}/e1_results", "zip", f"{WORK}/results")
print("e1_results.zip written")"""


def main() -> None:
    target = OUT / "e1"
    target.mkdir(exist_ok=True)
    with zipfile.ZipFile(target / "mlf_code.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for path in [*FILES, ROOT / "bench" / "campaign_llm.py"]:
            archive.write(path, path.relative_to(ROOT).as_posix())
    cells = [cell("markdown", "# MLF experiment E1: two more models\n\nGPU T4 x2, Internet on. See PLAN.md, E1."),
             *[cell("code", source) for source in (CONFIG, INSTALL, START_SERVERS, PULL, UNPACK_FROM_INPUT, RUN, PACK)]]
    notebook = {"cells": cells, "nbformat": 4, "nbformat_minor": 5,
                "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                             "language_info": {"name": "python"}}}
    path = target / "mlf_e1.ipynb"
    path.write_text(json.dumps(notebook, indent=1), encoding="utf-8")
    print(f"wrote {path} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
