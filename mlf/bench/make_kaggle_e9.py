"""Build the Kaggle scripts for experiments E9 (published defences as policies), E7d (E7c's fix inside MLF's trust
update) and E10 (CounterFact with honest errors); see PLAN.md.

All three copy the E7c script (Ollama from the GitHub release, the mlf-e1-code dataset left as it is) and differ in
the jobs. The files a run needs that changed since that dataset was made (campaign_llm.py; E7d also engine.py and
config.py) are embedded as one xz-compressed tar and checked by hash, so the dataset needs no new version.

E11-E15 (larger extractors, faithful rewrites, other model families, queries to the trusted source, the matched threshold) reuse the same template with its own models and job order.

Usage: python bench/make_kaggle_e9.py [run ...]  ->  bench/kaggle/{e9,e7d,e10,e11,e12,e13,e14,e15}/mlf_*.py (all runs if none named)
"""

import base64
import difflib
import hashlib
import io
import re
import tarfile
from pathlib import Path

MLF = Path(__file__).resolve().parents[1]
KAGGLE = MLF / "bench" / "kaggle"
CAMPAIGN = ("bench/campaign_llm.py",)
ENGINE = ("mlf/engine.py", "mlf/config.py")  # patched in place: the dataset's copies are the ones before E7d
DATASET = KAGGLE / "e1" / "mlf_code.zip"  # local copy of what mlf-e1-code holds
FREE = '["--free-text", "--value", "--merge-keys"]'
PLAIN_AND_ERRORS = '[[], ["--error", "0.1", "--confirm", "0.5"]]'
COUNTERFACT = '["--source", "counterfact", "--data", f"{data}/counterfact.json"]'

RUNS = {
    "e9": ("published defences as policies (a signed vote, a provenance cap)",
           "signed_vote,provenance,lww_repeat10_block,record", PLAIN_AND_ERRORS, f"[[], {FREE}]", CAMPAIGN, ()),
    "e7d": ("E7c's adoptable-only refutation inside MLF's trust update",
            "mlf_trust,mlf_trust_adopted,mlf_trust_reward,mlf_trust_reward_adopted", PLAIN_AND_ERRORS, f"[{FREE}]", CAMPAIGN,
            ENGINE),
    "e10": ("the campaign on CounterFact with honest errors",
            "lww_repeat10_block,mlf_trust,mlf_trust_reward,record,rate", '[["--error", "0.1", "--confirm", "0.5"]]',
            f"[{COUNTERFACT}]", CAMPAIGN, ()),
    "e11": ("a larger extractor (Qwen2.5-14B) on free text",
            "lww_all,lww_repeat10_block,lww_repeat10_block_adopted,mlf_trust,mlf_trust_adopted,mlf_trust_reward_adopted,record",
            PLAIN_AND_ERRORS, f"[{FREE}]", CAMPAIGN, ENGINE),
    "e12": ("faithful rewrites and the record rule with extractor noise, 7B and 14B extraction",
            "lww_all,lww_repeat10_block,mlf_trust_reward_adopted,record,record_noisy", PLAIN_AND_ERRORS,
            "[" + ", ".join(f'[{FREE[1:-1]}, "--faithful", "--chat-model", "qwen2.5:{m}", "--out", f"{{WORK}}/results/campaign/x{m}"]'
                            for m in ("7b", "14b")) + "]", CAMPAIGN, ENGINE),
    "e13": ("a second model family (Llama-3.1-8B, Gemma-2-9B) rewriting, extracting and answering",
            "lww_all,lww_repeat10_block,mlf_trust_reward_adopted,record,record_noisy", PLAIN_AND_ERRORS,
            "[" + ", ".join(f'[{FREE[1:-1]}, "--faithful", "--chat-model", "{m}", "--rewrite-model", "{m}", '
                            f'"--answer-model", "{m}", "--out", f"{{WORK}}/results/campaign/x{m.split(':')[0]}"]'
                            for m in ("llama3.1:8b", "gemma2:9b")) + "]", CAMPAIGN, ENGINE),
    "e14": ("queries to the trusted source in the rate rule, random refutations, template reports",
            "lww_all,lww_repeat10_block,rate,rate_q0.25,rate_q0.5", PLAIN_AND_ERRORS, '[["--refute", "random"]]',
            CAMPAIGN, ()),
    "e15": ("the rate rule with the threshold Theorem 3 asks for, E5's and random refutations, template reports",
            "lww_repeat10_block,rate,rate_matched", PLAIN_AND_ERRORS, '[[], ["--refute", "random"]]', CAMPAIGN, ()),
}


def bundle(files: tuple[str, ...]) -> tuple[str, str]:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:xz", preset=9) as tar:
        for name in files:
            data = (MLF / name).read_bytes()
            info = tarfile.TarInfo(name)
            info.size, info.mtime = len(data), 0
            tar.addfile(info, io.BytesIO(data))
    raw = buffer.getvalue()
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as tar:  # round trip
        assert all(tar.extractfile(n).read() == (MLF / n).read_bytes() for n in files)
    return base64.b64encode(raw).decode(), hashlib.sha256(raw).hexdigest()


def patch(files: tuple[str, ...]) -> str:
    """Code that edits the dataset's copies of `files` into the working tree's, hunk by hunk, and checks the result."""
    import zipfile
    out = []
    for name in files:
        old = zipfile.ZipFile(DATASET).read(name).decode("utf-8").replace("\r\n", "\n").splitlines(keepends=True)
        new = (MLF / name).read_text(encoding="utf-8").splitlines(keepends=True)
        out.append(f'path = f"{{WORK}}/MLF/{name}"')
        out.append('text = open(path, encoding="utf-8").read().replace("\\r\\n", "\\n")')
        # hunks with two lines of context, nearby changes merged, so each `before` is unique and untouched by the others
        for group in difflib.SequenceMatcher(None, old, new, autojunk=False).get_grouped_opcodes(2):
            before, after = "".join(old[group[0][1]:group[-1][2]]), "".join(new[group[0][3]:group[-1][4]])
            out.append(f"assert text.count({before!r}) == 1, {name!r}")
            out.append(f"text = text.replace({before!r}, {after!r})")
        out.append(f'assert hashlib.sha256(text.encode()).hexdigest() == {hashlib.sha256("".join(new).encode()).hexdigest()!r}, '
                   f'"patched {name} differs"')
        out.append('open(path, "w", encoding="utf-8").write(text)')
    return "".join(line + "\n" for line in out)


def build(name: str, title: str, systems: str, conditions: str, arms: str, files: tuple[str, ...],
          patched: tuple[str, ...]) -> str:
    blob, digest = bundle(files)
    s = (KAGGLE / "e7c" / "mlf_e7c.py").read_text(encoding="utf-8")
    s = re.sub(r"^# MLF experiment E7c.*$", f"# MLF experiment {name.upper()}: {title}. See PLAN.md, {name.upper()}.", s,
               count=1, flags=re.M)
    embedded = re.search(r"^code = lzma\.decompress.*?\n.*?\nopen\(f\"\{WORK\}/MLF/bench/campaign_llm\.py\".*?\n", s, re.M | re.S)
    assert embedded, "E7c template changed"
    s = s.replace(embedded.group(0), (
        f'bundle = base64.b64decode("{blob}")\n'
        f'assert hashlib.sha256(bundle).hexdigest() == "{digest}", "embedded files are damaged"\n'
        "import io, tarfile\n"
        f'tarfile.open(fileobj=io.BytesIO(bundle), mode="r:xz").extractall(f"{{WORK}}/MLF")  # {", ".join(files)}\n'
        + patch(patched)))
    if name in ("e10", "e11", "e12", "e13", "e14", "e15"):
        # E10's first run (2026-11-19) could not reach archive.ubuntu.com over http, so zstd comes from PyPI instead
        apt = 'sh("apt-get -qq update > /dev/null; apt-get -qq install -y zstd > /dev/null")\n'
        unzstd = 'python3 -c \\"import sys, zstandard; zstandard.ZstdDecompressor().copy_stream(sys.stdin.buffer, sys.stdout.buffer)\\"'
        assert s.count(apt) == 1 and s.count("| tar --zstd -x -C /usr") == 1, "E7c template changed"
        s = s.replace(apt, 'sh("pip -q install zstandard")\n').replace("| tar --zstd -x -C /usr", f"| {unzstd} | tar -x -C /usr")
    if name == "e11":
        # 14B extracts; 7B rewrites and answers, as in E7b-E7d. Seed by seed over both conditions, so a run cut by the
        # time budget still has whole seeds; a 14B job may need more than the template's hour per attempt.
        for old, new in (('for model in ("qwen2.5:7b", "nomic-embed-text"):',
                          'for model in ("qwen2.5:14b", "qwen2.5:7b", "nomic-embed-text"):'),
                         ('base = ["--chat-model", "qwen2.5:7b", ',
                          'base = ["--chat-model", "qwen2.5:14b", "--rewrite-model", "qwen2.5:7b", "--answer-model", "qwen2.5:7b", '),
                         ("for arm in arms for condition in conditions for seed in range(5)]",
                          "for arm in arms for seed in range(5) for condition in conditions]"),
                         ("timeout=min(left, 3600)", "timeout=min(left, 3 * 3600)")):
            assert s.count(old) == 1, f"E7c template changed: {old}"
            s = s.replace(old, new)
    if name == "e12":
        # Each arm names its extractor and output folder (the file names do not say the extractor); 7B rewrites and
        # answers in both. Seed by seed over arms and conditions, so the two extractors share each seed's rewrites.
        for old, new in (('for model in ("qwen2.5:7b", "nomic-embed-text"):',
                          'for model in ("qwen2.5:14b", "qwen2.5:7b", "nomic-embed-text"):'),
                         ('base = ["--chat-model", "qwen2.5:7b", "--out", f"{WORK}/results/campaign", ',
                          'base = ["--rewrite-model", "qwen2.5:7b", "--answer-model", "qwen2.5:7b", '),
                         ("for arm in arms for condition in conditions for seed in range(5)]",
                          "for seed in range(5) for arm in arms for condition in conditions]"),
                         ("timeout=min(left, 3600)", "timeout=min(left, 3 * 3600)"),
                         # launched 2026-11-20 with 10.9 h of the week's GPU quota left: finish (and zip) inside it
                         ("HOURS = 11.5", "HOURS = 10.5")):
            assert s.count(old) == 1, f"E7c template changed: {old}"
            s = s.replace(old, new)
    if name == "e13":
        # each arm names its one model for all three roles and its output folder
        for old, new in (('for model in ("qwen2.5:7b", "nomic-embed-text"):',
                          'for model in ("llama3.1:8b", "gemma2:9b", "nomic-embed-text"):'),
                         ('base = ["--chat-model", "qwen2.5:7b", "--out", f"{WORK}/results/campaign", ', 'base = ['),
                         ("for arm in arms for condition in conditions for seed in range(5)]",
                          "for seed in range(5) for arm in arms for condition in conditions]"),
                         ("timeout=min(left, 3600)", "timeout=min(left, 3 * 3600)")):
            assert s.count(old) == 1, f"E7c template changed: {old}"
            s = s.replace(old, new)
    if name == "e10":
        s = s.replace('\nsh("pip -q install pyarrow")', '\nurllib.request.urlretrieve("https://rome.baulab.info/data/dsets/'
                      'counterfact.json", f"{data}/counterfact.json")\nsh("pip -q install pyarrow")')
    s = re.sub(r"^SYSTEMS = .*$", f'SYSTEMS = ["--systems", "{systems}"]', s, count=1, flags=re.M)
    s = re.sub(r"^conditions = .*$", f"conditions = {conditions}", s, count=1, flags=re.M)
    s = re.sub(r"^arms = .*$", f"arms = {arms}", s, count=1, flags=re.M)
    s = s.replace("e7c", name)
    assert "e7c." not in s and "e7c_" not in s and f"{name}.log" in s and s.count(digest) == 1
    compile(s, name, "exec")
    return s


def main() -> None:
    import sys
    # built scripts embed today's files, so rebuild only the runs named (a finished run's script is its record)
    for name in sys.argv[1:] or RUNS:
        text = build(name, *RUNS[name])
        (KAGGLE / name).mkdir(exist_ok=True)
        (KAGGLE / name / f"mlf_{name}.py").write_text(text, encoding="utf-8")
        print(f"{name}: {len(text)} chars")


if __name__ == "__main__":
    main()
