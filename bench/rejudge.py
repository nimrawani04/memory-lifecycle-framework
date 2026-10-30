"""Re-score saved LongMemEval results with a different judge model, without rerunning any system.

Usage: python bench/rejudge.py --judge-model qwen2.5:32b --out bench/results/rejudged bench/results/kaggle/*.jsonl
Each output row keeps the original verdict as "correct_original" and replaces "correct".
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from longmemeval import HERE, Ollama, judge  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("results", nargs="+")
    parser.add_argument("--judge-model", required=True)
    parser.add_argument("--url", default="http://127.0.0.1:11434")
    parser.add_argument("--out", default=str(HERE / "results" / "rejudged"))
    parser.add_argument("--cache", default=str(HERE / "cache_judge.sqlite"))
    args = parser.parse_args()

    llm = Ollama(args.judge_model, "nomic-embed-text", args.url, Path(args.cache))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for path in map(Path, args.results):
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
        for row in rows:
            row["correct_original"] = row["correct"]
            # judge() only reads the question and answer fields of the record.
            row["correct"] = judge(llm, row, row["response"])
        (out / f"{path.parent.name}_{path.name}").write_text("\n".join(map(json.dumps, rows)) + "\n", encoding="utf-8")
        n = len(rows)
        flips = sum(r["correct"] != r["correct_original"] for r in rows)
        print(f"{path.parent.name}/{path.stem:13s} original={sum(r['correct_original'] for r in rows) / n:.3f}"
              f"  rejudged={sum(r['correct'] for r in rows) / n:.3f}  flips={flips}")


if __name__ == "__main__":
    main()
