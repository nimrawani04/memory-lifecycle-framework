"""Domain objects used by the MLF engine."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import re
import uuid
from typing import Any


def _normalise(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lower())


class ConflictType(str, Enum):
    UNRELATED = "unrelated"
    DUPLICATE_SUPPORT = "duplicate_support"
    DYNAMIC_UPDATE = "dynamic_update"
    STATIC_CONTRADICTION = "static_contradiction"
    CONDITIONAL_CONFLICT = "conditional_conflict"
    CONDITIONAL_COEXISTENCE = "conditional_coexistence"
    UNCERTAIN = "uncertain"


class BeliefStatus(str, Enum):
    ACTIVE = "active"
    DOUBTED = "doubted"
    RETIRED = "retired"
    ARCHIVED = "archived"


class FactCheckStatus(str, Enum):
    """Outcome of an external or policy-backed claim verification step."""

    SUPPORTED = "supported"
    CONTRADICTED = "contradicted"
    UNKNOWN = "unknown"
    CONFLICTING_SOURCE = "conflicting_source"


@dataclass(frozen=True)
class Claim:
    """A structured proposition that can be revised or time-scoped."""

    subject: str
    predicate: str
    value: str
    valid_from: int | None = None
    valid_until: int | None = None
    conditions: tuple[tuple[str, str], ...] = ()
    source: str | None = None

    def __post_init__(self) -> None:
        if not self.subject.strip() or not self.predicate.strip():
            raise ValueError("claim subject and predicate cannot be empty")
        normalised_conditions = tuple(
            sorted((_normalise(k), _normalise(v)) for k, v in self.conditions)
        )
        object.__setattr__(self, "conditions", normalised_conditions)

    @property
    def topic_key(self) -> tuple[str, str]:
        return _normalise(self.subject), _normalise(self.predicate)

    @property
    def proposition_key(self) -> tuple[Any, ...]:
        return self.topic_key + (_normalise(self.value), self.conditions)

    @property
    def condition_map(self) -> dict[str, str]:
        return dict(self.conditions)


@dataclass
class Experience:
    content: str
    salience: float = 1.0
    claim: Claim | None = None
    source: str = "unknown"
    user_id: str = "default"
    observed_at: int | None = None
    experience_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def __post_init__(self) -> None:
        if not self.content.strip():
            raise ValueError("experience content cannot be empty")
        if not 0.0 <= self.salience <= 1.0:
            raise ValueError("experience salience must be in [0, 1]")


@dataclass
class Episode:
    experience_id: str
    content: str
    salience: float
    created_at: int
    last_retrieved: int
    last_decay_at: int
    reinforcement_count: int
    embedding: tuple[float, ...]
    claim: Claim | None = None
    source: str = "unknown"
    user_id: str = "default"


@dataclass
class Belief:
    belief_id: str
    content: str
    confidence: float
    created_at: int
    last_updated: int
    embedding: tuple[float, ...]
    claim: Claim | None = None
    evidence_ids: list[str] = field(default_factory=list)
    status: BeliefStatus = BeliefStatus.ACTIVE
    doubt_steps: int = 0
    revision_count: int = 0
    retired_at: int | None = None
    # (observation time, evidential weight) of episodes asserting this exact proposition.
    support: list[tuple[int, float]] = field(default_factory=list)


@dataclass(frozen=True)
class ConflictResult:
    conflict_type: ConflictType
    score: float
    related: bool
    reason: str


@dataclass(frozen=True)
class FactCheckResult:
    """Auditable result returned by a fact-checking adapter."""

    status: FactCheckStatus
    score: float
    source: str
    reason: str
    sources: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not 0.0 <= self.score <= 1.0:
            raise ValueError("fact-check score must be in [0, 1]")


@dataclass(frozen=True)
class FactRecord:
    """A fact available to a fact-checking source."""

    claim: Claim
    status: FactCheckStatus
    source: str


@dataclass(frozen=True)
class TransitionScore:
    coverage: float
    preservation: float
    faithfulness: float

    @property
    def overall(self) -> float:
        return (self.coverage + self.preservation + self.faithfulness) / 3.0


@dataclass(frozen=True)
class RetrievalQuery:
    text: str
    claim: Claim | None = None
    at_time: int | None = None
    conditions: tuple[tuple[str, str], ...] = ()
    top_k: int | None = None


@dataclass(frozen=True)
class RetrievedMemory:
    memory_id: str
    kind: str
    content: str
    score: float
    confidence: float
    claim: Claim | None
    status: str


@dataclass(frozen=True)
class MemoryEvent:
    time: int
    event_type: str
    entity_id: str
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class StepResult:
    time: int
    episode_id: str
    conflicts: list[ConflictResult] = field(default_factory=list)
    created_belief_ids: list[str] = field(default_factory=list)
    retired_belief_ids: list[str] = field(default_factory=list)
    archived_episode_ids: list[str] = field(default_factory=list)
    fact_checks: list[FactCheckResult] = field(default_factory=list)
    events: list[MemoryEvent] = field(default_factory=list)
