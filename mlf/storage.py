"""SQLite persistence for the local MLF engine and dashboard."""

from __future__ import annotations

from dataclasses import asdict
import json
import sqlite3
import threading
from typing import Any, Iterable

from .models import (
    Belief,
    BeliefStatus,
    Claim,
    Episode,
    FactCheckResult,
    FactCheckStatus,
    FactRecord,
    MemoryEvent,
)


def claim_to_dict(claim: Claim | None) -> dict[str, Any] | None:
    if claim is None:
        return None
    return {
        "subject": claim.subject,
        "predicate": claim.predicate,
        "value": claim.value,
        "valid_from": claim.valid_from,
        "valid_until": claim.valid_until,
        "conditions": [list(item) for item in claim.conditions],
        "source": claim.source,
    }


def claim_from_dict(payload: dict[str, Any] | None) -> Claim | None:
    if payload is None:
        return None
    return Claim(
        subject=str(payload["subject"]),
        predicate=str(payload["predicate"]),
        value=str(payload["value"]),
        valid_from=payload.get("valid_from"),
        valid_until=payload.get("valid_until"),
        conditions=tuple(
            (str(item[0]), str(item[1])) for item in payload.get("conditions", [])
        ),
        source=payload.get("source"),
    )


def claim_key(claim: Claim) -> str:
    return json.dumps(claim.proposition_key, separators=(",", ":"), sort_keys=True)


def episode_to_dict(episode: Episode) -> dict[str, Any]:
    return {
        "experience_id": episode.experience_id,
        "content": episode.content,
        "salience": episode.salience,
        "created_at": episode.created_at,
        "last_retrieved": episode.last_retrieved,
        "last_decay_at": episode.last_decay_at,
        "reinforcement_count": episode.reinforcement_count,
        "embedding": list(episode.embedding),
        "claim": claim_to_dict(episode.claim),
        "source": episode.source,
        "user_id": episode.user_id,
    }


def episode_from_dict(payload: dict[str, Any]) -> Episode:
    return Episode(
        experience_id=str(payload["experience_id"]),
        content=str(payload["content"]),
        salience=float(payload["salience"]),
        created_at=int(payload["created_at"]),
        last_retrieved=int(payload["last_retrieved"]),
        last_decay_at=int(payload["last_decay_at"]),
        reinforcement_count=int(payload["reinforcement_count"]),
        embedding=tuple(float(item) for item in payload["embedding"]),
        claim=claim_from_dict(payload.get("claim")),
        source=str(payload.get("source", "unknown")),
        user_id=str(payload.get("user_id", "default")),
    )


def belief_to_dict(belief: Belief) -> dict[str, Any]:
    return {
        "belief_id": belief.belief_id,
        "content": belief.content,
        "confidence": belief.confidence,
        "created_at": belief.created_at,
        "last_updated": belief.last_updated,
        "embedding": list(belief.embedding),
        "claim": claim_to_dict(belief.claim),
        "evidence_ids": list(belief.evidence_ids),
        "status": belief.status.value,
        "doubt_steps": belief.doubt_steps,
        "revision_count": belief.revision_count,
        "retired_at": belief.retired_at,
        "support": [list(item) for item in belief.support],
    }


def belief_from_dict(payload: dict[str, Any]) -> Belief:
    return Belief(
        belief_id=str(payload["belief_id"]),
        content=str(payload["content"]),
        confidence=float(payload["confidence"]),
        created_at=int(payload["created_at"]),
        last_updated=int(payload["last_updated"]),
        embedding=tuple(float(item) for item in payload["embedding"]),
        claim=claim_from_dict(payload.get("claim")),
        evidence_ids=[str(item) for item in payload.get("evidence_ids", [])],
        status=BeliefStatus(str(payload.get("status", BeliefStatus.ACTIVE.value))),
        doubt_steps=int(payload.get("doubt_steps", 0)),
        revision_count=int(payload.get("revision_count", 0)),
        retired_at=payload.get("retired_at"),
        support=[(int(t), float(w)) for t, w in payload.get("support", [])]
        # States saved before source weights recorded bare times with weight 1.
        + [(int(t), 1.0) for t in payload.get("support_times", [])],
    )


def event_to_dict(event: MemoryEvent) -> dict[str, Any]:
    return {
        "time": event.time,
        "event_type": event.event_type,
        "entity_id": event.entity_id,
        "details": event.details,
    }


def event_from_dict(payload: dict[str, Any]) -> MemoryEvent:
    return MemoryEvent(
        time=int(payload["time"]),
        event_type=str(payload["event_type"]),
        entity_id=str(payload["entity_id"]),
        details=dict(payload.get("details", {})),
    )


class SQLiteStore:
    """Thread-safe SQLite repository scoped to one MLF user."""

    def __init__(self, path: str = "mlf.sqlite3", user_id: str = "dashboard-user") -> None:
        self.path = path
        self.user_id = user_id
        self._lock = threading.RLock()
        self.connection = sqlite3.connect(
            path,
            check_same_thread=False,
            timeout=10.0,
        )
        self.connection.row_factory = sqlite3.Row
        with self._lock:
            self.connection.execute("PRAGMA busy_timeout = 10000")
            if path != ":memory:":
                self.connection.execute("PRAGMA journal_mode = WAL")
            self.connection.execute("PRAGMA foreign_keys = ON")
            self._initialize()

    def _initialize(self) -> None:
        self.connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS state_meta (
                user_id TEXT PRIMARY KEY,
                logical_clock INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS facts (
                user_id TEXT NOT NULL,
                claim_key TEXT NOT NULL,
                claim_json TEXT NOT NULL,
                status TEXT NOT NULL,
                source TEXT NOT NULL,
                updated_at INTEGER NOT NULL,
                PRIMARY KEY (user_id, claim_key)
            );
            CREATE TABLE IF NOT EXISTS episodes (
                user_id TEXT NOT NULL,
                episode_id TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                PRIMARY KEY (user_id, episode_id)
            );
            CREATE TABLE IF NOT EXISTS beliefs (
                user_id TEXT NOT NULL,
                belief_id TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                PRIMARY KEY (user_id, belief_id)
            );
            CREATE TABLE IF NOT EXISTS archive_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                payload_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS audit_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                payload_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS user_messages (
                user_id TEXT NOT NULL,
                message_id TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                PRIMARY KEY (user_id, message_id)
            );
            """
        )
        self.connection.execute(
            "INSERT OR IGNORE INTO state_meta(user_id, logical_clock) VALUES (?, 0)",
            (self.user_id,),
        )
        self.connection.commit()

    def load_engine_state(self) -> dict[str, Any]:
        with self._lock:
            meta = self.connection.execute(
                "SELECT logical_clock FROM state_meta WHERE user_id = ?",
                (self.user_id,),
            ).fetchone()
            episodes = [
                episode_from_dict(json.loads(row["payload_json"]))
                for row in self.connection.execute(
                    "SELECT payload_json FROM episodes WHERE user_id = ? ORDER BY episode_id",
                    (self.user_id,),
                )
            ]
            beliefs = [
                belief_from_dict(json.loads(row["payload_json"]))
                for row in self.connection.execute(
                    "SELECT payload_json FROM beliefs WHERE user_id = ? ORDER BY belief_id",
                    (self.user_id,),
                )
            ]
            archive = [
                json.loads(row["payload_json"])
                for row in self.connection.execute(
                    "SELECT payload_json FROM archive_records WHERE user_id = ? ORDER BY id",
                    (self.user_id,),
                )
            ]
            events = [
                event_from_dict(json.loads(row["payload_json"]))
                for row in self.connection.execute(
                    "SELECT payload_json FROM audit_events WHERE user_id = ? ORDER BY id",
                    (self.user_id,),
                )
            ]
            return {
                "clock": int(meta["logical_clock"] if meta else 0),
                "episodes": episodes,
                "beliefs": beliefs,
                "archive": archive,
                "events": events,
            }

    def persist_engine(
        self,
        *,
        clock: int,
        episodes: Iterable[Episode],
        beliefs: Iterable[Belief],
        archive: Iterable[dict[str, Any]],
        events: Iterable[MemoryEvent],
    ) -> None:
        archive_payload = [self._json_safe_archive(item) for item in archive]
        with self._lock:
            with self.connection:
                self.connection.execute(
                    "INSERT INTO state_meta(user_id, logical_clock) VALUES (?, ?) "
                    "ON CONFLICT(user_id) DO UPDATE SET logical_clock = excluded.logical_clock",
                    (self.user_id, clock),
                )
                self.connection.execute("DELETE FROM episodes WHERE user_id = ?", (self.user_id,))
                self.connection.executemany(
                    "INSERT INTO episodes(user_id, episode_id, payload_json) VALUES (?, ?, ?)",
                    [
                        (self.user_id, item.experience_id, json.dumps(episode_to_dict(item)))
                        for item in episodes
                    ],
                )
                self.connection.execute("DELETE FROM beliefs WHERE user_id = ?", (self.user_id,))
                self.connection.executemany(
                    "INSERT INTO beliefs(user_id, belief_id, payload_json) VALUES (?, ?, ?)",
                    [
                        (self.user_id, item.belief_id, json.dumps(belief_to_dict(item)))
                        for item in beliefs
                    ],
                )
                self.connection.execute("DELETE FROM archive_records WHERE user_id = ?", (self.user_id,))
                self.connection.executemany(
                    "INSERT INTO archive_records(user_id, payload_json) VALUES (?, ?)",
                    [(self.user_id, json.dumps(item)) for item in archive_payload],
                )
                self.connection.execute("DELETE FROM audit_events WHERE user_id = ?", (self.user_id,))
                self.connection.executemany(
                    "INSERT INTO audit_events(user_id, payload_json) VALUES (?, ?)",
                    [(self.user_id, json.dumps(event_to_dict(item))) for item in events],
                )

    def add_fact(self, record: FactRecord) -> None:
        with self._lock, self.connection:
            self.connection.execute(
                "INSERT INTO facts(user_id, claim_key, claim_json, status, source, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?) "
                "ON CONFLICT(user_id, claim_key) DO UPDATE SET "
                "claim_json=excluded.claim_json, status=excluded.status, "
                "source=excluded.source, updated_at=excluded.updated_at",
                (
                    self.user_id,
                    claim_key(record.claim),
                    json.dumps(claim_to_dict(record.claim)),
                    record.status.value,
                    record.source,
                    0,
                ),
            )

    def load_facts(self) -> list[FactRecord]:
        with self._lock:
            return [
                FactRecord(
                    claim=claim_from_dict(json.loads(row["claim_json"])),
                    status=FactCheckStatus(row["status"]),
                    source=row["source"],
                )
                for row in self.connection.execute(
                    "SELECT claim_json, status, source FROM facts WHERE user_id = ? ORDER BY updated_at, claim_key",
                    (self.user_id,),
                )
            ]

    def load_messages(self) -> list[dict[str, Any]]:
        with self._lock:
            return [
                json.loads(row["payload_json"])
                for row in self.connection.execute(
                    "SELECT payload_json FROM user_messages WHERE user_id = ? ORDER BY rowid",
                    (self.user_id,),
                )
            ]

    def save_messages(self, messages: Iterable[dict[str, Any]]) -> None:
        with self._lock, self.connection:
            self.connection.execute("DELETE FROM user_messages WHERE user_id = ?", (self.user_id,))
            self.connection.executemany(
                "INSERT INTO user_messages(user_id, message_id, payload_json) VALUES (?, ?, ?)",
                [
                    (self.user_id, str(item["message_id"]), json.dumps(item))
                    for item in messages
                ],
            )

    def clear_user(self) -> None:
        with self._lock, self.connection:
            for table in (
                "facts",
                "episodes",
                "beliefs",
                "archive_records",
                "audit_events",
                "user_messages",
            ):
                self.connection.execute(f"DELETE FROM {table} WHERE user_id = ?", (self.user_id,))
            self.connection.execute(
                "INSERT INTO state_meta(user_id, logical_clock) VALUES (?, 0) "
                "ON CONFLICT(user_id) DO UPDATE SET logical_clock = 0",
                (self.user_id,),
            )

    def close(self) -> None:
        with self._lock:
            self.connection.close()

    @staticmethod
    def _json_safe_archive(item: dict[str, Any]) -> dict[str, Any]:
        output: dict[str, Any] = {}
        for key, value in item.items():
            if isinstance(value, Belief):
                output[key] = {"__type__": "belief", "value": belief_to_dict(value)}
            elif isinstance(value, Claim):
                output[key] = {"__type__": "claim", "value": claim_to_dict(value)}
            else:
                output[key] = value
        return output


class SQLiteFactChecker:
    """Persistent fact registry and fact checker backed by SQLiteStore."""

    def __init__(self, store: SQLiteStore) -> None:
        self.store = store

    def add(
        self,
        claim: Claim,
        status: FactCheckStatus | str,
        source: str | None = None,
    ) -> FactRecord:
        status = FactCheckStatus(status)
        if status == FactCheckStatus.UNKNOWN:
            raise ValueError("SQLiteFactChecker stores only supported or contradicted facts")
        record = FactRecord(claim, status, source or "sqlite-fact-registry")
        self.store.add_fact(record)
        return record

    def records(self) -> list[FactRecord]:
        return self.store.load_facts()

    def check(self, claim: Claim, evidence: Any, active_beliefs: Any) -> FactCheckResult:
        for record in self.records():
            if record.claim.proposition_key != claim.proposition_key:
                continue
            if record.status == FactCheckStatus.SUPPORTED:
                return FactCheckResult(
                    FactCheckStatus.SUPPORTED,
                    1.0,
                    record.source,
                    "claim is present in the persistent trusted fact registry",
                    (record.source,),
                )
            if record.status == FactCheckStatus.CONTRADICTED:
                return FactCheckResult(
                    FactCheckStatus.CONTRADICTED,
                    1.0,
                    record.source,
                    "claim is present in the persistent contradicted fact registry",
                    (record.source,),
                )
        return FactCheckResult(
            FactCheckStatus.UNKNOWN,
            0.0,
            "sqlite-fact-registry",
            "claim is not yet present in the persistent fact registry",
            (),
        )
