"""Structured local evidence providers and safe fact-check composition."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import sqlite3
from typing import Any, Iterable, Protocol, Sequence
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .models import (
    Belief,
    Claim,
    FactCheckResult,
    FactCheckStatus,
    FactRecord,
    Episode,
)


@dataclass(frozen=True)
class EvidenceRecord:
    claim: Claim
    status: FactCheckStatus
    source: str
    score: float = 1.0
    location: str = ""


class EvidenceLoadError(ValueError):
    """Raised when a provider cannot build a complete evidence snapshot."""


class EvidenceProvider(Protocol):
    def refresh(self) -> list[EvidenceRecord]: ...

    def records(self) -> list[EvidenceRecord]: ...


class EvidenceBundle:
    """Atomically refresh and expose multiple external evidence providers."""

    def __init__(self, providers: Sequence[EvidenceProvider]) -> None:
        self.providers = list(providers)
        self._records: list[EvidenceRecord] = []
        self.last_errors: list[str] = []

    def refresh(self) -> list[EvidenceRecord]:
        loaded: list[EvidenceRecord] = []
        try:
            for provider in self.providers:
                loaded.extend(provider.refresh())
        except Exception as error:
            self.last_errors = [str(error)]
            raise EvidenceLoadError(str(error)) from error
        self._records = loaded
        self.last_errors = []
        return list(self._records)

    def records(self) -> list[EvidenceRecord]:
        return list(self._records)

    def locations(self) -> list[str]:
        return [str(getattr(provider, "location", type(provider).__name__)) for provider in self.providers]


class DirectoryEvidenceProvider:
    """Load structured evidence from deterministic JSON and JSONL files.

    Accepted record shape:

    {
      "subject": "server",
      "predicate": "port",
      "value": "8080",
      "status": "supported",
      "source": "operations-db",
      "score": 1.0,
      "valid_from": 0,
      "valid_until": 10,
      "conditions": {"environment": "production"}
    }

    JSON files may contain one object or a list of objects. JSONL files contain
    one object per non-empty line. A failed refresh never replaces the last
    valid snapshot.
    """

    def __init__(self, directory: str | Path) -> None:
        self.directory = Path(directory)
        self.location = self.directory
        self._records: list[EvidenceRecord] = []
        self.last_errors: list[str] = []

    def refresh(self) -> list[EvidenceRecord]:
        if not self.directory.exists():
            self._records = []
            self.last_errors = []
            return []
        if not self.directory.is_dir():
            raise EvidenceLoadError(f"evidence path is not a directory: {self.directory}")

        records: list[EvidenceRecord] = []
        errors: list[str] = []
        files = sorted(
            path
            for path in self.directory.rglob("*")
            if path.is_file() and path.suffix.lower() in {".json", ".jsonl"}
        )
        for path in files:
            try:
                if path.suffix.lower() == ".jsonl":
                    with path.open("r", encoding="utf-8-sig") as handle:
                        for line_number, line in enumerate(handle, start=1):
                            if not line.strip():
                                continue
                            try:
                                payload = json.loads(line)
                                records.append(
                                    self._parse_record(payload, path, line_number)
                                )
                            except (TypeError, ValueError, json.JSONDecodeError) as error:
                                raise EvidenceLoadError(
                                    f"{path}:{line_number}: {error}"
                                ) from error
                else:
                    with path.open("r", encoding="utf-8-sig") as handle:
                        payload = json.load(handle)
                    values = payload if isinstance(payload, list) else [payload]
                    for index, item in enumerate(values, start=1):
                        records.append(self._parse_record(item, path, index))
            except (OSError, json.JSONDecodeError, EvidenceLoadError) as error:
                errors.append(str(error))

        if errors:
            self.last_errors = errors
            raise EvidenceLoadError("; ".join(errors))
        self._records = records
        self.last_errors = []
        return list(self._records)

    def records(self) -> list[EvidenceRecord]:
        return list(self._records)

    @staticmethod
    def _parse_record(payload: Any, path: Path, line_number: int) -> EvidenceRecord:
        if not isinstance(payload, dict):
            raise EvidenceLoadError("record must be a JSON object")
        claim_payload = payload.get("claim", payload)
        if not isinstance(claim_payload, dict):
            raise EvidenceLoadError("claim must be a JSON object")
        try:
            subject = str(claim_payload["subject"]).strip()
            predicate = str(claim_payload["predicate"]).strip()
            value = str(claim_payload["value"]).strip()
        except KeyError as error:
            raise EvidenceLoadError(f"missing claim field: {error.args[0]}") from error
        if not subject or not predicate or not value:
            raise EvidenceLoadError("subject, predicate, and value cannot be empty")

        raw_status = payload.get("status", claim_payload.get("status", "supported"))
        try:
            status = FactCheckStatus(str(raw_status).lower())
        except ValueError as error:
            raise EvidenceLoadError(f"invalid status: {raw_status}") from error
        if status == FactCheckStatus.CONFLICTING_SOURCE:
            raise EvidenceLoadError("individual evidence records cannot be conflicting_source")

        raw_conditions = payload.get("conditions", claim_payload.get("conditions", {}))
        if isinstance(raw_conditions, dict):
            conditions = tuple((str(key), str(value)) for key, value in raw_conditions.items())
        elif isinstance(raw_conditions, list):
            conditions = tuple((str(item[0]), str(item[1])) for item in raw_conditions)
        else:
            raise EvidenceLoadError("conditions must be an object or pair list")

        score = float(payload.get("score", 1.0))
        if not 0.0 <= score <= 1.0:
            raise EvidenceLoadError("score must be in [0, 1]")
        source = str(payload.get("source") or f"file:{path.name}:{line_number}")
        claim = Claim(
            subject=subject,
            predicate=predicate,
            value=value,
            valid_from=_optional_int(payload.get("valid_from", claim_payload.get("valid_from"))),
            valid_until=_optional_int(payload.get("valid_until", claim_payload.get("valid_until"))),
            conditions=conditions,
            source=source,
        )
        if (
            claim.valid_from is not None
            and claim.valid_until is not None
            and claim.valid_from >= claim.valid_until
        ):
            raise EvidenceLoadError("valid_from must be earlier than valid_until")
        return EvidenceRecord(claim, status, source, score, f"{path}:{line_number}")


class HttpEvidenceProvider:
    """Read one JSON or JSONL evidence snapshot from an HTTP endpoint."""

    def __init__(self, url: str, timeout: float = 10.0) -> None:
        self.url = url
        self.location = url
        self.timeout = timeout
        self._records: list[EvidenceRecord] = []
        self.last_errors: list[str] = []

    def refresh(self) -> list[EvidenceRecord]:
        request = Request(self.url, headers={"Accept": "application/json, application/jsonl"})
        try:
            with urlopen(request, timeout=self.timeout) as response:
                body = response.read().decode("utf-8-sig")
        except (HTTPError, URLError, OSError) as error:
            self.last_errors = [f"{self.url}: {error}"]
            raise EvidenceLoadError(self.last_errors[0]) from error
        try:
            records = _parse_text_snapshot(body, self.url)
        except EvidenceLoadError as error:
            self.last_errors = [str(error)]
            raise
        self._records = records
        self.last_errors = []
        return list(self._records)

    def records(self) -> list[EvidenceRecord]:
        return list(self._records)


class SQLiteEvidenceProvider:
    """Read a fixed evidence table from a read-only SQLite database.

    Expected columns: subject, predicate, value, status, source, score,
    valid_from, valid_until, conditions_json. The last five columns may be
    omitted and receive safe defaults.
    """

    def __init__(self, path: str | Path, table: str = "facts") -> None:
        self.path = Path(path)
        self.table = table
        self.location = self.path
        self._records: list[EvidenceRecord] = []
        self.last_errors: list[str] = []

    def refresh(self) -> list[EvidenceRecord]:
        if not self.path.exists():
            error = f"evidence database does not exist: {self.path}"
            self.last_errors = [error]
            raise EvidenceLoadError(error)
        connection: sqlite3.Connection | None = None
        try:
            connection = sqlite3.connect(f"file:{self.path.resolve()}?mode=ro", uri=True)
            connection.row_factory = sqlite3.Row
            rows = connection.execute(f"SELECT * FROM {self._safe_identifier(self.table)}").fetchall()
            records: list[EvidenceRecord] = []
            for index, row in enumerate(rows, start=1):
                payload = dict(row)
                conditions = payload.get("conditions_json") or payload.get("conditions") or {}
                if isinstance(conditions, str):
                    conditions = json.loads(conditions)
                payload["conditions"] = conditions
                payload.setdefault("source", f"sqlite:{self.path.name}:{index}")
                payload.setdefault("score", 1.0)
                records.append(DirectoryEvidenceProvider._parse_record(payload, self.path, index))
        except (sqlite3.Error, OSError, TypeError, ValueError, json.JSONDecodeError) as error:
            self.last_errors = [f"{self.path}: {error}"]
            raise EvidenceLoadError(self.last_errors[0]) from error
        finally:
            if connection is not None:
                connection.close()
        self._records = records
        self.last_errors = []
        return list(self._records)

    def records(self) -> list[EvidenceRecord]:
        return list(self._records)

    @staticmethod
    def _safe_identifier(value: str) -> str:
        if not value.replace("_", "").isalnum():
            raise EvidenceLoadError(f"invalid SQLite table name: {value}")
        return '"' + value.replace('"', '""') + '"'


class EvidenceFactChecker:
    """Fact checker over a single loaded evidence provider."""

    def __init__(self, provider: EvidenceProvider) -> None:
        self.provider = provider

    def refresh(self) -> list[EvidenceRecord]:
        return self.provider.refresh()

    def records(self) -> list[FactRecord]:
        return [
            FactRecord(record.claim, record.status, record.source)
            for record in self.provider.records()
        ]

    def check(
        self,
        claim: Claim,
        evidence: Sequence[Episode],
        active_beliefs: Sequence[Belief],
    ) -> FactCheckResult:
        return _evaluate_records(claim, self.provider.records())


class CompositeFactChecker:
    """Combine manual and external sources without hiding source conflicts."""

    def __init__(self, *checkers: Any) -> None:
        self.checkers = list(checkers)

    def add(self, claim: Claim, status: FactCheckStatus | str, source: str) -> FactRecord:
        for checker in self.checkers:
            if hasattr(checker, "add"):
                return checker.add(claim, status, source)
        raise TypeError("no writable fact checker configured")

    def records(self) -> list[FactRecord]:
        records: list[FactRecord] = []
        for checker in self.checkers:
            if hasattr(checker, "records"):
                records.extend(checker.records())
        return records

    def refresh(self) -> list[EvidenceRecord]:
        loaded: list[EvidenceRecord] = []
        for checker in self.checkers:
            if hasattr(checker, "refresh"):
                loaded.extend(checker.refresh())
        return loaded

    def check(
        self,
        claim: Claim,
        evidence: Sequence[Episode],
        active_beliefs: Sequence[Belief],
    ) -> FactCheckResult:
        results = [checker.check(claim, evidence, active_beliefs) for checker in self.checkers]
        matches = [result for result in results if result.status != FactCheckStatus.UNKNOWN]
        if not matches:
            return FactCheckResult(
                FactCheckStatus.UNKNOWN,
                0.0,
                "composite-fact-checker",
                "no configured evidence source matched the claim",
                (),
            )
        sources = tuple(sorted({source for result in matches for source in (result.sources or (result.source,))}))
        statuses = {result.status for result in matches}
        score = min(result.score for result in matches)
        if FactCheckStatus.CONFLICTING_SOURCE in statuses or len(statuses) > 1:
            return FactCheckResult(
                FactCheckStatus.CONFLICTING_SOURCE,
                score,
                ", ".join(sources),
                "configured evidence sources disagree",
                sources,
            )
        status = next(iter(statuses))
        return FactCheckResult(
            status,
            score,
            ", ".join(sources),
            "all matching configured evidence sources agree",
            sources,
        )


def _evaluate_records(claim: Claim, records: Iterable[EvidenceRecord]) -> FactCheckResult:
    exact: list[EvidenceRecord] = []
    for record in records:
        if record.claim.proposition_key == claim.proposition_key:
            exact.append(record)

    # Evidence must match the complete proposition. A related claim with the
    # same subject/predicate may be a different value, time scope, or condition
    # and must not accidentally verify the requested claim.
    matches = exact
    if not matches:
        return FactCheckResult(
            FactCheckStatus.UNKNOWN,
            0.0,
            "evidence-provider",
            "no evidence record matched the claim",
            (),
        )
    statuses = {record.status for record in matches}
    sources = tuple(sorted({record.source for record in matches}))
    score = min(record.score for record in matches)
    if statuses == {FactCheckStatus.UNKNOWN}:
        return FactCheckResult(
            FactCheckStatus.UNKNOWN,
            0.0,
            ", ".join(sources),
            "matching evidence is unresolved",
            sources,
        )
    if FactCheckStatus.UNKNOWN in statuses or len(statuses) > 1:
        return FactCheckResult(
            FactCheckStatus.CONFLICTING_SOURCE,
            score,
            ", ".join(sources),
            "evidence records disagree or include an unresolved record",
            sources,
        )
    status = next(iter(statuses))
    return FactCheckResult(
        status,
        score,
        ", ".join(sources),
        "matching evidence record found",
        sources,
    )


def _parse_text_snapshot(text: str, location: str) -> list[EvidenceRecord]:
    """Parse an HTTP response as a JSON object/array or JSONL payload."""

    try:
        payload = json.loads(text)
        values = payload if isinstance(payload, list) else [payload]
        return [
            DirectoryEvidenceProvider._parse_record(
                item, Path(location), index
            )
            for index, item in enumerate(values, start=1)
        ]
    except json.JSONDecodeError:
        records: list[EvidenceRecord] = []
        for line_number, line in enumerate(text.splitlines(), start=1):
            if not line.strip():
                continue
            try:
                records.append(
                    DirectoryEvidenceProvider._parse_record(
                        json.loads(line), Path(location), line_number
                    )
                )
            except (TypeError, ValueError, json.JSONDecodeError) as error:
                raise EvidenceLoadError(
                    f"{location}:{line_number}: {error}"
                ) from error
        return records


def _optional_int(value: Any) -> int | None:
    if value is None or str(value).strip() == "":
        return None
    return int(value)
