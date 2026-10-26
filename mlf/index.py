"""Pluggable vector-index interfaces and a deterministic exact implementation."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable, Protocol


@dataclass(frozen=True)
class VectorMatch:
    """An immutable vector-index result."""

    id: str
    score: float

    @property
    def item_id(self) -> str:
        """Compatibility alias for callers that use item terminology."""

        return self.id


class VectorIndex(Protocol):
    """Minimal interface required by the memory lifecycle engine."""

    def upsert(self, item_id: str, vector: Iterable[float]) -> None:
        """Insert or replace the vector stored under ``item_id``."""

    def remove(self, item_id: str) -> None:
        """Remove ``item_id`` when present."""

    def search(
        self,
        vector: Iterable[float],
        top_k: int,
        min_score: float | None = None,
    ) -> list[VectorMatch]:
        """Return up to ``top_k`` nearest vectors in deterministic order."""


class ExactVectorIndex:
    """Dependency-free exact cosine-similarity vector index."""

    def __init__(self) -> None:
        self._vectors: dict[str, tuple[float, ...]] = {}
        self._dimension: int | None = None

    def upsert(self, item_id: str, vector: Iterable[float]) -> None:
        self._validate_id(item_id)
        values = self._normalise(vector)
        self._check_dimension(values)
        self._vectors[item_id] = values

    def remove(self, item_id: str) -> None:
        self._validate_id(item_id)
        self._vectors.pop(item_id, None)

    def search(
        self,
        vector: Iterable[float],
        top_k: int,
        min_score: float | None = None,
    ) -> list[VectorMatch]:
        self._validate_top_k(top_k)
        if min_score is not None:
            self._validate_number(min_score, "min_score")
        query = self._normalise(vector)
        self._check_dimension(query, establish=False)

        matches = [
            VectorMatch(item_id, self._cosine(query, candidate))
            for item_id, candidate in self._vectors.items()
        ]
        if min_score is not None:
            matches = [match for match in matches if match.score >= min_score]
        matches.sort(key=lambda match: (-match.score, match.id))
        return matches[:top_k]

    @staticmethod
    def _validate_id(item_id: str) -> None:
        if not isinstance(item_id, str) or not item_id:
            raise ValueError("item_id must be a non-empty string")

    @staticmethod
    def _validate_top_k(top_k: int) -> None:
        if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k <= 0:
            raise ValueError("top_k must be a positive integer")

    @staticmethod
    def _validate_number(value: object, name: str) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be a finite number")
        try:
            numeric = float(value)
        except (OverflowError, ValueError) as error:
            raise ValueError(f"{name} must be a finite number") from error
        if not math.isfinite(numeric):
            raise ValueError(f"{name} must be a finite number")
        return numeric

    @classmethod
    def _normalise(cls, vector: Iterable[float]) -> tuple[float, ...]:
        try:
            raw_values = tuple(vector)
        except TypeError as error:
            raise TypeError("vector must be an iterable of finite numbers") from error
        if not raw_values:
            raise ValueError("vector must be non-empty")

        values = tuple(cls._validate_number(value, "vector value") for value in raw_values)
        scale = max(abs(value) for value in values)
        if scale == 0.0:
            raise ValueError("vector must have non-zero length")
        norm = math.sqrt(math.fsum((value / scale) ** 2 for value in values))
        if not math.isfinite(norm) or norm == 0.0:
            raise ValueError("vector must have non-zero length")
        return tuple((value / scale) / norm for value in values)

    def _check_dimension(
        self, vector: tuple[float, ...], *, establish: bool = True
    ) -> None:
        dimension = len(vector)
        if self._dimension is None:
            if establish:
                self._dimension = dimension
        elif dimension != self._dimension:
            raise ValueError(
                f"vector dimension {dimension} does not match index dimension {self._dimension}"
            )

    @staticmethod
    def _cosine(left: tuple[float, ...], right: tuple[float, ...]) -> float:
        score = math.fsum(a * b for a, b in zip(left, right))
        return max(-1.0, min(1.0, score))
