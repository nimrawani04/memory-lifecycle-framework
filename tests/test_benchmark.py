import json
from pathlib import Path
import tempfile
import unittest

from mlf.benchmark import (
    BenchmarkFormatError,
    main,
    load_jsonl,
    run_benchmark,
)


def _case_payload() -> dict[str, object]:
    return {
        "case_id": "case-1",
        "turns": [
            {
                "content": "The service listens on port 8080.",
                "salience": 0.9,
                "claim": {
                    "subject": "service",
                    "predicate": "port",
                    "value": "8080",
                    "valid_from": 1,
                    "conditions": {"environment": "production"},
                },
            }
        ],
        "queries": [
            {
                "query_id": "q-1",
                "query": "The service listens on port 8080.",
                "expected_answer": "The service listens on port 8080.",
                "claim": {
                    "subject": "service",
                    "predicate": "port",
                    "value": "8080",
                    "conditions": {"environment": "production"},
                },
            }
        ],
        "metadata": {"split": "fixture"},
    }


class BenchmarkAdapterTests(unittest.TestCase):
    def test_load_jsonl_accepts_utf8_bom_and_builds_structured_dataclasses(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cases.jsonl"
            path.write_text(
                "\ufeff" + json.dumps(_case_payload()) + "\n",
                encoding="utf-8",
            )

            cases = load_jsonl(path)

        self.assertEqual(len(cases), 1)
        case = cases[0]
        self.assertEqual(case.case_id, "case-1")
        self.assertEqual(case.turns[0].claim.value, "8080")
        self.assertEqual(case.turns[0].claim.condition_map, {"environment": "production"})
        self.assertEqual(case.queries[0].query_id, "q-1")
        self.assertEqual(case.metadata, {"split": "fixture"})

    def test_load_jsonl_rejects_unknown_fields_with_source_and_line(self):
        payload = _case_payload()
        payload["unexpected"] = True
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.jsonl"
            path.write_text(json.dumps(payload) + "\n", encoding="utf-8")

            with self.assertRaisesRegex(
                BenchmarkFormatError,
                r"invalid\.jsonl: line 1: .*unknown field\(s\): unexpected",
            ):
                load_jsonl(path)

    def test_load_jsonl_rejects_duplicate_case_ids_and_blank_lines(self):
        payload = json.dumps(_case_payload())
        with tempfile.TemporaryDirectory() as directory:
            duplicate_path = Path(directory) / "duplicate.jsonl"
            duplicate_path.write_text(payload + "\n" + payload + "\n", encoding="utf-8")
            with self.assertRaisesRegex(BenchmarkFormatError, r"line 2: duplicate case_id"):
                load_jsonl(duplicate_path)

            blank_path = Path(directory) / "blank.jsonl"
            blank_path.write_text(payload + "\n\n", encoding="utf-8")
            with self.assertRaisesRegex(BenchmarkFormatError, r"line 2: blank lines"):
                load_jsonl(blank_path)

    def test_run_benchmark_returns_serializable_exact_match_report(self):
        case = load_jsonl_from_payload(_case_payload())

        report = run_benchmark(
            case,
            benchmark_name="local-fixture",
            metadata={"source": "unit-test"},
        )

        self.assertEqual(report["benchmark_name"], "local-fixture")
        self.assertEqual(report["case_count"], 1)
        self.assertEqual(report["query_count"], 1)
        self.assertEqual(report["answered_count"], 1)
        self.assertEqual(report["exact_match_accuracy"], 1.0)
        self.assertEqual(report["average_active_footprint"], 1.0)
        self.assertEqual(
            report["protocol"]["fact_checker"]["name"], "AllowAllFactChecker"
        )
        self.assertFalse(report["protocol"]["faithful_external_benchmark_implementation"])
        self.assertEqual(json.loads(json.dumps(report))["cases"][0]["case_id"], "case-1")

    def test_cli_writes_json_report_and_benchmark_label(self):
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "cases.jsonl"
            output_path = Path(directory) / "report.json"
            input_path.write_text(json.dumps(_case_payload()) + "\n", encoding="utf-8")

            exit_code = main(
                [
                    "--input",
                    str(input_path),
                    "--output",
                    str(output_path),
                    "--benchmark-name",
                    "generic-fixture",
                ]
            )

            report = json.loads(output_path.read_text(encoding="utf-8"))

        self.assertEqual(exit_code, 0)
        self.assertEqual(report["benchmark_name"], "generic-fixture")
        self.assertEqual(report["exact_match_count"], 1)


def load_jsonl_from_payload(payload: dict[str, object]):
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", suffix=".jsonl", delete=False
    ) as handle:
        handle.write(json.dumps(payload) + "\n")
        path = Path(handle.name)
    try:
        return load_jsonl(path)
    finally:
        path.unlink()


if __name__ == "__main__":
    unittest.main()
