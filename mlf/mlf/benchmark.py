"""Generic JSONL benchmark adapter and local evaluation contract for MLF.

This module defines a deliberately small, dependency-free interchange format
for long-memory cases.  It is an adapter contract, not an implementation of
LoCoMo, MemoryAgentBench, or any other external benchmark.  Supplying one of
those names as ``benchmark_name`` records the requested label; the report
still explicitly says that no faithful external benchmark implementation is
being claimed.

JSONL schema
============

Each non-empty line is one JSON object.  Blank lines, unknown fields, duplicate
JSON object keys, non-finite JSON numbers, and malformed values are rejected.
The file may begin with a UTF-8 BOM.  A case has this shape::

    {
      "case_id": "case-001",
      "turns": [
        {
          "content": "The service listens on port 8080.",
          "salience": 0.9,
          "claim": {
            "subject": "service",
            "predicate": "port",
            "value": "8080",
            "valid_from": 1,
            "valid_until": null,
            "conditions": {"environment": "production"},
            "source": "conversation"
          }
        }
      ],
      "queries": [
        {
          "query": "Which port does the service use?",
          "expected_answer": "The service listens on port 8080.",
          "claim": {
            "subject": "service",
            "predicate": "port",
            "value": "8080"
          }
        }
      ],
      "metadata": {"split": "toy"}
    }

``case_id``, ``turns``, and ``queries`` are required.  Each case must contain
at least one ordered turn and one query.  A turn requires a non-empty
``content`` string and a numeric ``salience`` in ``[0, 1]``.  A query requires
non-empty ``query`` and ``expected_answer`` strings.  ``claim`` is optional on
both turns and queries and, when present, requires string ``subject``,
``predicate``, and ``value``.  Claim ``valid_from`` and ``valid_until`` are
optional integers or null; ``conditions`` is an optional object of string keys
to string values; ``source`` is an optional non-empty string.  ``metadata`` is
an optional JSON object.  ``query_id`` is an optional non-empty string for
stable per-query reporting.

The local runner ingests each case's turns into a fresh
``MemoryLifecycleEngine`` and then retrieves the top memory for each query.
The returned answer is the retrieved memory's content, so exact-match means
Python string equality with ``expected_answer``.  ``answered_count`` counts
queries for which retrieval returned a memory.  ``average_active_footprint``
is the mean of active episodes plus active beliefs after every ingested turn.
The report is a plain JSON-serializable dictionary.

Example::

    cases = load_jsonl("cases.jsonl")
    report = run_benchmark(cases, benchmark_name="local-long-memory")

CLI::

    python -m mlf.benchmark --input cases.jsonl --output report.json
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import json
from math import isfinite
from pathlib import Path
from typing import Any, Mapping, Sequence, TextIO

from .adapters import AllowAllFactChecker
from .engine import MemoryLifecycleEngine
from .models import Claim, Experience, RetrievalQuery


class BenchmarkFormatError(ValueError):
    """Raised when a JSONL benchmark case does not match the documented schema."""


@dataclass(frozen=True)
class BenchmarkTurn:
    """One ordered conversational turn in a generic benchmark case."""

    content: str
    salience: float
    claim: Claim | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.content, str) or not self.content.strip():
            raise ValueError("turn content must be a non-empty string")
        if isinstance(self.salience, bool) or not isinstance(self.salience, (int, float)):
            raise ValueError("turn salience must be numeric")
        if not isfinite(float(self.salience)) or not 0.0 <= self.salience <= 1.0:
            raise ValueError("turn salience must be finite and in [0, 1]")
        object.__setattr__(self, "salience", float(self.salience))


@dataclass(frozen=True)
class BenchmarkQuery:
    """One query and its exact expected answer."""

    query: str
    expected_answer: str
    claim: Claim | None = None
    query_id: str | None = None

    @property
    def text(self) -> str:
        """Alias useful to callers that use the engine's query terminology."""

        return self.query

    def __post_init__(self) -> None:
        if not isinstance(self.query, str) or not self.query.strip():
            raise ValueError("query must be a non-empty string")
        if not isinstance(self.expected_answer, str) or not self.expected_answer.strip():
            raise ValueError("expected_answer must be a non-empty string")
        if self.query_id is not None:
            if not isinstance(self.query_id, str) or not self.query_id.strip():
                raise ValueError("query_id must be a non-empty string when provided")


@dataclass(frozen=True)
class BenchmarkCase:
    """An isolated ordered turn sequence followed by one or more queries."""

    case_id: str
    turns: tuple[BenchmarkTurn, ...]
    queries: tuple[BenchmarkQuery, ...]
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.case_id, str) or not self.case_id.strip():
            raise ValueError("case_id must be a non-empty string")
        if not self.turns:
            raise ValueError("case must contain at least one turn")
        if not self.queries:
            raise ValueError("case must contain at least one query")
        if not isinstance(self.metadata, Mapping):
            raise ValueError("case metadata must be an object")


# Short aliases keep the contract convenient without hiding the explicit public
# names used in documentation and reports.
Turn = BenchmarkTurn
Query = BenchmarkQuery
Case = BenchmarkCase


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key {key!r}")
        result[key] = value
    return result


def _reject_nonfinite_constant(value: str) -> Any:
    raise ValueError(f"non-finite JSON number {value!r} is not allowed")


def _location(source_name: str, line_number: int) -> str:
    return f"{source_name}: line {line_number}"


def _error(source_name: str, line_number: int, message: str) -> BenchmarkFormatError:
    return BenchmarkFormatError(f"{_location(source_name, line_number)}: {message}")


def _require_object(value: Any, location: str, name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{location}: {name} must be a JSON object")
    return value


def _check_fields(
    value: dict[str, Any],
    *,
    required: set[str],
    optional: set[str],
    location: str,
) -> None:
    missing = sorted(required - value.keys())
    if missing:
        raise ValueError(f"{location}: missing required field(s): {', '.join(missing)}")
    unknown = sorted(set(value) - required - optional)
    if unknown:
        raise ValueError(f"{location}: unknown field(s): {', '.join(unknown)}")


def _required_string(value: Any, location: str, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{location}.{field_name} must be a non-empty string")
    return value


def _optional_int(value: Any, location: str, field_name: str) -> int | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{location}.{field_name} must be an integer or null")
    return value


def _parse_claim(value: Any, location: str) -> Claim | None:
    if value is None:
        return None
    claim_data = _require_object(value, location, "claim")
    _check_fields(
        claim_data,
        required={"subject", "predicate", "value"},
        optional={"valid_from", "valid_until", "conditions", "source"},
        location=f"{location}.claim",
    )
    subject = _required_string(claim_data["subject"], f"{location}.claim", "subject")
    predicate = _required_string(claim_data["predicate"], f"{location}.claim", "predicate")
    claim_value = _required_string(claim_data["value"], f"{location}.claim", "value")
    valid_from = _optional_int(
        claim_data.get("valid_from"), f"{location}.claim", "valid_from"
    )
    valid_until = _optional_int(
        claim_data.get("valid_until"), f"{location}.claim", "valid_until"
    )

    conditions_data = claim_data.get("conditions", {})
    if not isinstance(conditions_data, dict):
        raise ValueError(f"{location}.claim.conditions must be an object")
    conditions: list[tuple[str, str]] = []
    for key, condition_value in conditions_data.items():
        if not isinstance(key, str) or not key.strip():
            raise ValueError(f"{location}.claim.conditions keys must be non-empty strings")
        if not isinstance(condition_value, str) or not condition_value.strip():
            raise ValueError(
                f"{location}.claim.conditions values must be non-empty strings"
            )
        conditions.append((key, condition_value))

    source = claim_data.get("source")
    if source is not None:
        source = _required_string(source, f"{location}.claim", "source")
    try:
        return Claim(
            subject=subject,
            predicate=predicate,
            value=claim_value,
            valid_from=valid_from,
            valid_until=valid_until,
            conditions=tuple(conditions),
            source=source,
        )
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{location}.claim is invalid: {exc}") from exc


def _parse_case(value: Any, source_name: str, line_number: int) -> BenchmarkCase:
    location = _location(source_name, line_number)
    case_data = _require_object(value, location, "case")
    _check_fields(
        case_data,
        required={"case_id", "turns", "queries"},
        optional={"metadata"},
        location=location,
    )
    case_id = _required_string(case_data["case_id"], location, "case_id")

    turns_data = case_data["turns"]
    if not isinstance(turns_data, list) or not turns_data:
        raise ValueError(f"{location}.turns must be a non-empty JSON array")
    turns: list[BenchmarkTurn] = []
    for turn_number, raw_turn in enumerate(turns_data, start=1):
        turn_location = f"{location}.turns[{turn_number}]"
        turn_data = _require_object(raw_turn, turn_location, "turn")
        _check_fields(
            turn_data,
            required={"content", "salience"},
            optional={"claim"},
            location=turn_location,
        )
        content = _required_string(turn_data["content"], turn_location, "content")
        salience = turn_data["salience"]
        if isinstance(salience, bool) or not isinstance(salience, (int, float)):
            raise ValueError(f"{turn_location}.salience must be numeric")
        if not isfinite(float(salience)) or not 0.0 <= float(salience) <= 1.0:
            raise ValueError(f"{turn_location}.salience must be finite and in [0, 1]")
        turns.append(
            BenchmarkTurn(
                content=content,
                salience=float(salience),
                claim=_parse_claim(turn_data.get("claim"), turn_location),
            )
        )

    queries_data = case_data["queries"]
    if not isinstance(queries_data, list) or not queries_data:
        raise ValueError(f"{location}.queries must be a non-empty JSON array")
    queries: list[BenchmarkQuery] = []
    for query_number, raw_query in enumerate(queries_data, start=1):
        query_location = f"{location}.queries[{query_number}]"
        query_data = _require_object(raw_query, query_location, "query")
        _check_fields(
            query_data,
            required={"query", "expected_answer"},
            optional={"claim", "query_id"},
            location=query_location,
        )
        queries.append(
            BenchmarkQuery(
                query=_required_string(query_data["query"], query_location, "query"),
                expected_answer=_required_string(
                    query_data["expected_answer"], query_location, "expected_answer"
                ),
                claim=_parse_claim(query_data.get("claim"), query_location),
                query_id=(
                    _required_string(query_data["query_id"], query_location, "query_id")
                    if "query_id" in query_data
                    else None
                ),
            )
        )

    metadata = case_data.get("metadata", {})
    if not isinstance(metadata, dict):
        raise ValueError(f"{location}.metadata must be a JSON object")
    return BenchmarkCase(case_id, tuple(turns), tuple(queries), dict(metadata))


def _parse_lines(handle: TextIO, source_name: str) -> list[BenchmarkCase]:
    cases: list[BenchmarkCase] = []
    case_ids: set[str] = set()
    try:
        for line_number, raw_line in enumerate(handle, start=1):
            if line_number == 1 and raw_line.startswith("\ufeff"):
                raw_line = raw_line[1:]
            if not raw_line.strip():
                raise _error(source_name, line_number, "blank lines are not allowed")
            try:
                value = json.loads(
                    raw_line,
                    object_pairs_hook=_reject_duplicate_keys,
                    parse_constant=_reject_nonfinite_constant,
                )
            except (TypeError, ValueError, json.JSONDecodeError) as exc:
                raise _error(source_name, line_number, f"invalid JSON: {exc}") from exc
            try:
                case = _parse_case(value, source_name, line_number)
            except (TypeError, ValueError) as exc:
                if isinstance(exc, BenchmarkFormatError):
                    raise
                raise _error(source_name, line_number, str(exc)) from exc
            if case.case_id in case_ids:
                raise _error(source_name, line_number, f"duplicate case_id {case.case_id!r}")
            case_ids.add(case.case_id)
            cases.append(case)
    except UnicodeDecodeError as exc:
        raise BenchmarkFormatError(f"{source_name}: input is not valid UTF-8: {exc}") from exc
    return cases


def load_jsonl(source: str | Path | TextIO) -> list[BenchmarkCase]:
    """Load and strictly validate benchmark cases from a UTF-8 JSONL source.

    ``source`` may be a filesystem path or an already-open text stream.  Paths
    are opened with ``utf-8-sig`` so a leading UTF-8 BOM is accepted.  Errors
    identify the source and line number through :class:`BenchmarkFormatError`.
    """

    if isinstance(source, (str, Path)):
        path = Path(source)
        try:
            with path.open("r", encoding="utf-8-sig") as handle:
                return _parse_lines(handle, str(path))
        except OSError:
            raise
    source_name = str(getattr(source, "name", "<stream>"))
    return _parse_lines(source, source_name)


def _claim_to_dict(claim: Claim | None) -> dict[str, Any] | None:
    if claim is None:
        return None
    result: dict[str, Any] = {
        "subject": claim.subject,
        "predicate": claim.predicate,
        "value": claim.value,
    }
    if claim.valid_from is not None:
        result["valid_from"] = claim.valid_from
    if claim.valid_until is not None:
        result["valid_until"] = claim.valid_until
    if claim.conditions:
        result["conditions"] = dict(claim.conditions)
    if claim.source is not None:
        result["source"] = claim.source
    return result


def _validate_runtime_metadata(metadata: Mapping[str, Any] | None) -> dict[str, Any]:
    if metadata is None:
        return {}
    if not isinstance(metadata, Mapping):
        raise TypeError("metadata must be a mapping")
    result = dict(metadata)
    try:
        json.dumps(result)
    except (TypeError, ValueError) as exc:
        raise TypeError("metadata must contain only JSON-serializable values") from exc
    return result


def _query_result(
    query: BenchmarkQuery,
    engine: MemoryLifecycleEngine,
    query_index: int,
    case_id: str,
) -> tuple[dict[str, Any], bool, bool]:
    retrieved = engine.retrieve(
        RetrievalQuery(
            text=query.query,
            claim=query.claim,
            conditions=query.claim.conditions if query.claim is not None else (),
            top_k=1,
        )
    )
    top = retrieved[0] if retrieved else None
    answer = top.content if top is not None else None
    answered = top is not None
    exact_match = answered and answer == query.expected_answer
    result: dict[str, Any] = {
        "query_id": query.query_id or f"{case_id}:query-{query_index}",
        "query": query.query,
        "expected_answer": query.expected_answer,
        "answer": answer,
        "answered": answered,
        "exact_match": exact_match,
        "active_footprint": len(engine.active_episodes) + len(engine.active_beliefs),
    }
    if query.claim is not None:
        result["claim"] = _claim_to_dict(query.claim)
    if top is not None:
        result["retrieved"] = {
            "memory_id": top.memory_id,
            "kind": top.kind,
            "score": top.score,
        }
    else:
        result["retrieved"] = None
    return result, answered, exact_match


def run_benchmark(
    cases: Sequence[BenchmarkCase],
    *,
    benchmark_name: str | None = None,
    metadata: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Run the generic local adapter contract and return a JSON-ready report.

    Each case uses a new engine with the current ``MLFConfig`` defaults.  The
    only explicit protocol override is ``AllowAllFactChecker``: it makes
    structured claims eligible for local lifecycle evaluation, but it is not
    independent factual verification.  This policy is labeled in the report.
    """

    if benchmark_name is not None:
        if not isinstance(benchmark_name, str) or not benchmark_name.strip():
            raise ValueError("benchmark_name must be a non-empty string when provided")
    report_metadata = _validate_runtime_metadata(metadata)
    case_list = list(cases)
    if any(not isinstance(case, BenchmarkCase) for case in case_list):
        raise TypeError("cases must contain only BenchmarkCase instances")

    case_results: list[dict[str, Any]] = []
    footprint_samples: list[int] = []
    answered_count = 0
    exact_match_count = 0
    query_count = 0

    for case_index, case in enumerate(case_list, start=1):
        engine = MemoryLifecycleEngine(
            user_id=f"benchmark-case-{case_index}",
            fact_checker=AllowAllFactChecker(),
        )
        for turn in case.turns:
            engine.ingest(
                Experience(
                    content=turn.content,
                    salience=turn.salience,
                    claim=turn.claim,
                    source="generic-benchmark-adapter",
                    user_id=engine.user_id,
                )
            )
            footprint_samples.append(
                len(engine.active_episodes) + len(engine.active_beliefs)
            )

        query_results: list[dict[str, Any]] = []
        for query_index, query in enumerate(case.queries, start=1):
            query_result, answered, exact_match = _query_result(
                query, engine, query_index, case.case_id
            )
            query_results.append(query_result)
            query_count += 1
            answered_count += int(answered)
            exact_match_count += int(exact_match)
        case_metadata = _validate_runtime_metadata(case.metadata)
        case_result: dict[str, Any] = {
            "case_id": case.case_id,
            "turn_count": len(case.turns),
            "query_count": len(case.queries),
            "active_footprint": len(engine.active_episodes) + len(engine.active_beliefs),
            "queries": query_results,
        }
        if case_metadata:
            case_result["metadata"] = case_metadata
        case_results.append(case_result)

    average_footprint = (
        sum(footprint_samples) / len(footprint_samples) if footprint_samples else 0.0
    )
    exact_match_accuracy = exact_match_count / query_count if query_count else 0.0
    counts = {
        "cases": len(case_list),
        "queries": query_count,
        "answered": answered_count,
    }
    metrics = {
        "exact_match_accuracy": exact_match_accuracy,
        "answered_count": answered_count,
        "average_active_footprint": average_footprint,
    }
    return {
        "schema_version": 1,
        "benchmark_name": benchmark_name,
        "metadata": report_metadata,
        "protocol": {
            "name": "generic_long_memory_adapter_contract",
            "description": (
                "Dependency-free local adapter contract for ordered turns, retrieval, "
                "and exact-match evaluation."
            ),
            "faithful_external_benchmark_implementation": False,
            "external_benchmark_claims": {
                "LoCoMo": "not_claimed",
                "MemoryAgentBench": "not_claimed",
            },
            "fact_checker": {
                "name": "AllowAllFactChecker",
                "mode": "explicit_protocol_harness",
                "independent_verification": False,
            },
        },
        "case_count": len(case_list),
        "query_count": query_count,
        "answered_count": answered_count,
        "exact_match_count": exact_match_count,
        "exact_match_accuracy": exact_match_accuracy,
        "average_active_footprint": average_footprint,
        "counts": counts,
        "metrics": metrics,
        "cases": case_results,
    }


def _write_report(report: Mapping[str, Any], output: str | Path) -> None:
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Run the JSONL adapter from the command line."""

    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--input", required=True, help="input UTF-8 JSONL benchmark file")
    parser.add_argument("--output", required=True, help="output JSON report file")
    parser.add_argument(
        "--benchmark-name",
        default=None,
        help="optional dataset or protocol label; does not claim faithful implementation",
    )
    args = parser.parse_args(argv)
    try:
        cases = load_jsonl(args.input)
        report = run_benchmark(cases, benchmark_name=args.benchmark_name)
        _write_report(report, args.output)
    except (BenchmarkFormatError, OSError, TypeError, ValueError) as exc:
        parser.exit(2, f"benchmark error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "BenchmarkCase",
    "BenchmarkFormatError",
    "BenchmarkQuery",
    "BenchmarkTurn",
    "Case",
    "Query",
    "Turn",
    "load_jsonl",
    "main",
    "run_benchmark",
]
