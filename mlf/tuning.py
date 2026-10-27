"""Stability-guarded hyperparameter calibration for :class:`MLFConfig`."""

from __future__ import annotations

from dataclasses import dataclass, fields, replace
import itertools
import math
from numbers import Number
from types import MappingProxyType
from typing import Any, Callable, Iterable, Mapping

from .config import MLFConfig


_MLF_FIELD_NAMES = tuple(item.name for item in fields(MLFConfig))


@dataclass(frozen=True)
class StabilityGuard:
    """Enforce the strict margin required for stable crystallization.

    ``epsilon`` reserves a positive margin below the paper's coupling
    boundary.  ``check`` is the non-raising form and ``validate`` raises a
    descriptive exception for an invalid configuration.
    """

    epsilon: float = 1e-9

    def __post_init__(self) -> None:
        if isinstance(self.epsilon, bool) or not isinstance(self.epsilon, Number):
            raise TypeError("epsilon must be a finite positive number")
        try:
            epsilon = float(self.epsilon)
        except (TypeError, ValueError, OverflowError) as exc:
            raise TypeError("epsilon must be a finite positive number") from exc
        if not math.isfinite(epsilon) or epsilon <= 0.0:
            raise ValueError("epsilon must be finite and greater than zero")
        object.__setattr__(self, "epsilon", epsilon)

    def check(self, config: MLFConfig) -> bool:
        """Return whether ``config`` satisfies the guarded stability margin."""

        try:
            self.validate(config)
        except (TypeError, ValueError):
            return False
        return True

    def validate(self, config: MLFConfig) -> None:
        """Raise if ``config`` does not satisfy the strict guarded margin."""

        if not isinstance(config, MLFConfig):
            raise TypeError("config must be an MLFConfig")

        try:
            theta_doubt = float(config.theta_doubt)
            coupling_limit = float(config.coupling_limit)
            epsilon = float(self.epsilon)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("stability parameters must be finite numbers") from exc

        if not all(
            math.isfinite(value)
            for value in (theta_doubt, coupling_limit, epsilon)
        ):
            raise ValueError("stability parameters must be finite numbers")

        guarded_limit = coupling_limit - epsilon
        if not theta_doubt < guarded_limit:
            raise ValueError(
                "stability margin violated: theta_doubt must be strictly less "
                "than theta_faithful * tanh(crystal_scale * theta_crystal) - epsilon"
            )


@dataclass(frozen=True)
class CalibrationCandidate:
    """An auditable calibration candidate and its evaluation outcome."""

    parameter_tuple: tuple[Any, ...]
    parameters: Mapping[str, Any]
    config: MLFConfig | None
    score: float | None
    reason: str

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-safe representation of this candidate record."""

        return {
            "parameter_tuple": _json_safe(self.parameter_tuple),
            "parameters": _json_safe(dict(self.parameters)),
            "config": _config_to_dict(self.config),
            "score": _json_safe(self.score),
            "reason": self.reason,
        }


@dataclass(frozen=True)
class CalibrationResult:
    """All calibration outcomes and the highest-scoring safe candidate.

    Ties are resolved by choosing the lexicographically smallest parameter
    tuple in MLFConfig field order.  A result with no accepted candidates has
    ``best_config`` and ``best_score`` set to ``None``.
    """

    best_config: MLFConfig | None
    best_score: float | None
    best_parameter_tuple: tuple[Any, ...] | None
    parameter_names: tuple[str, ...]
    accepted: tuple[CalibrationCandidate, ...]
    rejected: tuple[CalibrationCandidate, ...]

    @property
    def best(self) -> MLFConfig | None:
        """Alias for the selected configuration."""

        return self.best_config

    @property
    def accepted_candidates(self) -> tuple[CalibrationCandidate, ...]:
        """Return accepted candidate records."""

        return self.accepted

    @property
    def rejected_candidates(self) -> tuple[CalibrationCandidate, ...]:
        """Return rejected candidate records."""

        return self.rejected

    @property
    def best_candidate(self) -> CalibrationCandidate | None:
        """Return the selected candidate record, if one was accepted."""

        if self.best_parameter_tuple is None:
            return None
        return next(
            candidate
            for candidate in self.accepted
            if candidate.parameter_tuple == self.best_parameter_tuple
        )

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-safe representation of the calibration run."""

        return calibration_result_to_dict(self)


def calibrate(
    base_config: MLFConfig,
    parameter_grid: Mapping[str, Iterable[Any]],
    scorer: Callable[[MLFConfig], Number],
    guard: StabilityGuard | None = None,
) -> CalibrationResult:
    """Evaluate a deterministic Cartesian product of safe MLF configurations.

    Grid names are ordered according to ``MLFConfig`` field declaration order,
    rather than mapping insertion order.  Constructor, guard, scorer, and
    non-finite-score failures reject an individual candidate and are retained
    in the returned result.  Invalid grid structure and a non-callable scorer
    are input errors and raise before candidate evaluation begins.
    """

    if not isinstance(base_config, MLFConfig):
        raise TypeError("base_config must be an MLFConfig")
    if not callable(scorer):
        raise TypeError("scorer must be callable")

    names, values_by_name = _validate_parameter_grid(parameter_grid)
    effective_guard = StabilityGuard() if guard is None else guard
    if not isinstance(effective_guard, StabilityGuard):
        raise TypeError("guard must be a StabilityGuard or None")

    accepted: list[CalibrationCandidate] = []
    rejected: list[CalibrationCandidate] = []
    best_record: CalibrationCandidate | None = None

    value_product = itertools.product(*(values_by_name[name] for name in names))
    for parameter_tuple in value_product:
        parameters = MappingProxyType(dict(zip(names, parameter_tuple)))
        try:
            candidate = replace(base_config, **dict(parameters))
        except Exception as exc:
            rejected.append(
                _rejected_candidate(
                    parameter_tuple,
                    parameters,
                    f"constructor failed: {_exception_detail(exc)}",
                )
            )
            continue

        try:
            effective_guard.validate(candidate)
        except Exception as exc:
            rejected.append(
                _rejected_candidate(
                    parameter_tuple,
                    parameters,
                    f"guard failed: {_exception_detail(exc)}",
                )
            )
            continue

        try:
            raw_score = scorer(candidate)
            score = _finite_score(raw_score)
        except Exception as exc:
            rejected.append(
                _rejected_candidate(
                    parameter_tuple,
                    parameters,
                    f"scorer failed: {_exception_detail(exc)}",
                )
            )
            continue

        record = CalibrationCandidate(
            parameter_tuple=parameter_tuple,
            parameters=parameters,
            config=candidate,
            score=score,
            reason="accepted",
        )
        accepted.append(record)
        if best_record is None or _is_better(record, best_record):
            best_record = record

    return CalibrationResult(
        best_config=None if best_record is None else best_record.config,
        best_score=None if best_record is None else best_record.score,
        best_parameter_tuple=(
            None if best_record is None else best_record.parameter_tuple
        ),
        parameter_names=names,
        accepted=tuple(accepted),
        rejected=tuple(rejected),
    )


def calibration_result_to_dict(result: CalibrationResult) -> dict[str, Any]:
    """Serialize a calibration result into a JSON-safe dictionary."""

    if not isinstance(result, CalibrationResult):
        raise TypeError("result must be a CalibrationResult")
    return {
        "best_config": _config_to_dict(result.best_config),
        "best_score": _json_safe(result.best_score),
        "best_parameter_tuple": _json_safe(result.best_parameter_tuple),
        "parameter_names": list(result.parameter_names),
        "accepted": [candidate.to_dict() for candidate in result.accepted],
        "rejected": [candidate.to_dict() for candidate in result.rejected],
    }


def _validate_parameter_grid(
    parameter_grid: Mapping[str, Iterable[Any]],
) -> tuple[tuple[str, ...], dict[str, tuple[Any, ...]]]:
    if not isinstance(parameter_grid, Mapping):
        raise TypeError("parameter_grid must be a mapping")

    allowed_names = set(_MLF_FIELD_NAMES)
    unknown_names = [name for name in parameter_grid if name not in allowed_names]
    if unknown_names:
        raise ValueError(f"unknown MLFConfig field(s): {unknown_names!r}")

    names = tuple(name for name in _MLF_FIELD_NAMES if name in parameter_grid)
    values_by_name: dict[str, tuple[Any, ...]] = {}
    for name in names:
        values = parameter_grid[name]
        if isinstance(values, (str, bytes, Mapping)):
            raise TypeError(f"grid values for {name} must be an iterable of values")
        try:
            materialized = tuple(values)
        except TypeError as exc:
            raise TypeError(
                f"grid values for {name} must be an iterable of values"
            ) from exc
        if not materialized:
            raise ValueError(f"grid field {name} must have at least one value")
        values_by_name[name] = materialized

    return names, values_by_name


def _rejected_candidate(
    parameter_tuple: tuple[Any, ...],
    parameters: Mapping[str, Any],
    reason: str,
) -> CalibrationCandidate:
    return CalibrationCandidate(
        parameter_tuple=parameter_tuple,
        parameters=parameters,
        config=None,
        score=None,
        reason=reason,
    )


def _finite_score(value: Number) -> float:
    if isinstance(value, bool) or not isinstance(value, Number):
        raise TypeError("score must be a real numeric value")
    try:
        score = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise TypeError("score must be a real numeric value") from exc
    if not math.isfinite(score):
        raise ValueError("score must be finite")
    return score


def _is_better(candidate: CalibrationCandidate, current: CalibrationCandidate) -> bool:
    assert candidate.score is not None
    assert current.score is not None
    if candidate.score != current.score:
        return candidate.score > current.score
    return _parameter_sort_key(candidate.parameter_tuple) < _parameter_sort_key(
        current.parameter_tuple
    )


def _parameter_sort_key(parameter_tuple: tuple[Any, ...]) -> tuple[Any, ...]:
    return tuple(_value_sort_key(value) for value in parameter_tuple)


def _value_sort_key(value: Any) -> tuple[Any, ...]:
    if isinstance(value, bool):
        return (0, int(value))
    if isinstance(value, Number):
        try:
            number = float(value)
        except (TypeError, ValueError, OverflowError):
            return (4, type(value).__module__, type(value).__qualname__, repr(value))
        if math.isnan(number):
            return (1, 1, "nan")
        return (1, 0, number)
    if value is None:
        return (2, "none")
    if isinstance(value, str):
        return (3, value)
    return (4, type(value).__module__, type(value).__qualname__, repr(value))


def _exception_detail(exc: Exception) -> str:
    detail = str(exc).strip()
    return detail or exc.__class__.__name__


def _config_to_dict(config: MLFConfig | None) -> dict[str, Any] | None:
    if config is None:
        return None
    return {
        name: _json_safe(getattr(config, name))
        for name in _MLF_FIELD_NAMES
    }


def _json_safe(value: Any) -> Any:
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else str(value)
    if isinstance(value, Mapping):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_json_safe(item) for item in value]
    return repr(value)
