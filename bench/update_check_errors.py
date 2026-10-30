"""Every verdict of the LLM update check on FactConsolidation, rebuilt from the cached calls of mlf_scaled.

Writes one line per check (attribute, old value, later value, replaces) to
results/factconsolidation/update_checks_<source>.jsonl. Every update in this benchmark is genuine, so each
"replaces": false is a wrong rejection unless the extraction paired two different attributes.

Usage: python bench/update_check_errors.py --cache bench/cache_kaggle.sqlite
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import factconsolidation as fc  # noqa: E402
from mlf import ConflictType  # noqa: E402
from update_verifier import LLMUpdateVerifier, attribute  # noqa: E402


class LoggingVerifier(LLMUpdateVerifier):
    log: list[dict] = []

    def verify(self, new_claim, old_claim):
        calls = self.calls
        result = super().verify(new_claim, old_claim)
        if self.calls > calls:  # the LLM was asked
            self.log.append({"attribute": attribute(old_claim), "old": old_claim.value, "new": new_claim.value,
                             "replaces": result.conflict_type == ConflictType.DYNAMIC_UPDATE})
        return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", default=str(fc.HERE / "data" / "mab_conflict_resolution.parquet"))
    parser.add_argument("--sources", default="factconsolidation_sh_6k,factconsolidation_sh_32k")
    parser.add_argument("--cache", default=str(fc.HERE / "cache_kaggle.sqlite"))
    parser.add_argument("--url", default="http://127.0.0.1:11434")
    args = parser.parse_args()

    import pyarrow.parquet as pq

    rows = {row["metadata"]["source"]: row for row in pq.read_table(args.data).to_pylist()}
    llm = fc.Ollama("qwen2.5:7b", "nomic-embed-text", args.url, Path(args.cache))
    out = fc.HERE / "results" / "factconsolidation"
    for source in args.sources.split(","):
        LoggingVerifier.log = []
        _, _, _, stats = fc.mlf(fc.facts_of(rows[source]["context"]), llm, **fc.SCALED, verifier_class=LoggingVerifier)
        log = LoggingVerifier.log
        (out / f"update_checks_{source}.jsonl").write_text("\n".join(map(json.dumps, log)) + "\n", encoding="utf-8")
        print(source, "checks", len(log), "rejected", sum(not item["replaces"] for item in log), json.dumps(stats), flush=True)


if __name__ == "__main__":
    main()
