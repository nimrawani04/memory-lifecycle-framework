"""Reproducible, dependency-free evaluation harness for the MLF engine.

The harness intentionally evaluates the local engine and small reference
strategies on a synthetic port stream.  The baseline names describe the
strategy implemented here; they are not faithful reimplementations of any
external paper or system.

The module is usable as a library::

    from mlf.evaluation import EvaluationConfig, run_evaluation

and as a CLI::

    python -m mlf.evaluation --output results.json --n-seeds 50
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass, field
from enum import Enum
import itertools
import json
from pathlib import Path
import random
import statistics
import sys
from typing import Any, Mapping, Sequence
import uuid

from .adapters import AllowAllFactChecker
from .config import MLFConfig
from .engine import MemoryLifecycleEngine
from .models import (
    Belief,
    Claim,
    ConflictResult,
    Episode,
    Experience,
    RetrievalQuery,
    StepResult,
)


class Ablation(str, Enum):
    """The four ablations specified in the paper's evaluation roadmap."""

    NO_DECAY = "no_decay"
    IMMEDIATE_CONSOLIDATION = "immediate_consolidation"
    NAIVE_OVERWRITE = "naive_overwrite"
    NO_RECRYSTALLIZATION = "no_recrystallization"


DEFAULT_STRATEGIES = (
    "mlf",
    "flat_episodic_retrieval",
    "immediate_overwrite",
    "recurrence_only_no_revision",
)
ALL_ABLATIONS = tuple(item.value for item in Ablation)
BASELINE_DESCRIPTIONS = {
    "flat_episodic_retrieval": (
        "Stores every observation and answers with the majority observed port; "
        "no consolidation or revision policy."
    ),
    "immediate_overwrite": (
        "Stores only the most recent observed port and returns it immediately."
    ),
    "recurrence_only_no_revision": (
        "Consolidates the first port to reach the recurrence threshold and never "
        "revises that durable value."
    ),
}


@dataclass(frozen=True)
class PortStreamConfig:
    """Configuration for a deterministic non-stationary port stream.

    ``shift_at`` is the number of initial turns using ``initial_port``.  Thus
    the default shift occurs on turn 31, matching the paper's 1--30/31--100
    protocol.  Set it to ``None`` for a stationary stream.
    """

    horizon: int = 100
    shift_at: int | None = 30
    initial_port: str = "8080"
    shifted_port: str = "9090"
    noise_probability: float = 0.15
    noise_ports: tuple[str, ...] = ("443", "22")

    def __post_init__(self) -> None:
        if self.horizon < 1:
            raise ValueError("horizon must be positive")
        if self.shift_at is not None and not 0 <= self.shift_at < self.horizon:
            raise ValueError("shift_at must be in [0, horizon) or None")
        if not self.initial_port.strip() or not self.shifted_port.strip():
            raise ValueError("ports cannot be empty")
        if self.initial_port == self.shifted_port:
            raise ValueError("initial_port and shifted_port must differ")
        if not 0.0 <= self.noise_probability <= 1.0:
            raise ValueError("noise_probability must be in [0, 1]")
        if not self.noise_ports:
            raise ValueError("noise_ports cannot be empty")
        if any(not port.strip() for port in self.noise_ports):
            raise ValueError("noise_ports cannot contain empty ports")
        if self.initial_port in self.noise_ports or self.shifted_port in self.noise_ports:
            raise ValueError("noise_ports must differ from both ground-truth ports")


@dataclass(frozen=True)
class PortObservation:
    """One turn of a generated stream."""

    turn: int
    ground_truth: str
    observed_port: str
    is_noise: bool


def generate_port_stream(
    config: PortStreamConfig | None = None,
    *,
    seed: int = 0,
) -> tuple[PortObservation, ...]:
    """Generate a repeatable port stream using a local ``random.Random``.

    The global random generator is never touched.  Noise is sampled on every
    turn when its configured probability is non-zero, including both sides of
    the environmental shift.
    """

    config = config or PortStreamConfig()
    rng = random.Random(seed)
    observations: list[PortObservation] = []
    for turn in range(1, config.horizon + 1):
        shifted = config.shift_at is not None and turn > config.shift_at
        ground_truth = config.shifted_port if shifted else config.initial_port
        is_noise = rng.random() < config.noise_probability
        observed_port = rng.choice(config.noise_ports) if is_noise else ground_truth
        observations.append(
            PortObservation(turn, ground_truth, observed_port, is_noise)
        )
    return tuple(observations)


@dataclass(frozen=True)
class EvaluationConfig:
    """Evaluation protocol and strategy selection.

    ``n_seeds=50`` is the paper's pilot size.  Tests and smoke runs can use a
    smaller value without changing the protocol.
    """

    n_seeds: int = 50
    seed_start: int = 0
    stream: PortStreamConfig = field(default_factory=PortStreamConfig)
    strategies: tuple[str, ...] = DEFAULT_STRATEGIES
    ablations: tuple[str, ...] = ()
    recurrence_threshold: int = 3
    mlf_overrides: Mapping[str, Any] = field(
        default_factory=lambda: {"consolidation_interval": 1}
    )

    def __post_init__(self) -> None:
        if self.n_seeds < 1:
            raise ValueError("n_seeds must be positive")
        if self.recurrence_threshold < 1:
            raise ValueError("recurrence_threshold must be positive")
        if not self.strategies:
            raise ValueError("at least one strategy is required")
        for strategy in self.strategies:
            _normalise_strategy(strategy)
        for ablation in self.ablations:
            Ablation(ablation)


@dataclass(frozen=True)
class RunMetrics:
    factual_accuracy: float
    active_footprint: float
    noise_resilience: float
    adaptation_latency: int | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "factual_accuracy": self.factual_accuracy,
            "active_footprint": self.active_footprint,
            "noise_resilience": self.noise_resilience,
            "adaptation_latency": self.adaptation_latency,
        }


@dataclass(frozen=True)
class SeedResult:
    seed: int
    metrics: RunMetrics

    def to_dict(self) -> dict[str, Any]:
        return {"seed": self.seed, "metrics": self.metrics.to_dict()}


@dataclass(frozen=True)
class MetricSummary:
    mean: float | None
    std: float | None
    n: int

    def to_dict(self) -> dict[str, Any]:
        return {"mean": self.mean, "std": self.std, "n": self.n}


@dataclass(frozen=True)
class AggregateResult:
    strategy: str
    ablation: str | None
    n_seeds: int
    metrics: Mapping[str, MetricSummary]
    seed_results: tuple[SeedResult, ...]
    parameters: Mapping[str, Any] = field(default_factory=dict)

    @property
    def label(self) -> str:
        return self.strategy if self.ablation is None else f"{self.strategy}/{self.ablation}"

    def to_dict(self, *, include_seed_results: bool = True) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "strategy": self.strategy,
            "ablation": self.ablation,
            "label": self.label,
            "n_seeds": self.n_seeds,
            "parameters": dict(self.parameters),
            "metrics": {
                name: summary.to_dict() for name, summary in self.metrics.items()
            },
            "description": _strategy_description(self.strategy, self.ablation),
        }
        if include_seed_results:
            payload["seed_results"] = [item.to_dict() for item in self.seed_results]
        return payload


@dataclass(frozen=True)
class EvaluationReport:
    config: EvaluationConfig
    results: tuple[AggregateResult, ...]
    sweep: Mapping[str, tuple[Any, ...]] = field(default_factory=dict)

    def to_dict(self, *, include_seed_results: bool = True) -> dict[str, Any]:
        return {
            "schema_version": 1,
            "protocol": {
                "name": "synthetic_non_stationary_port_stream",
                "baseline_scope": (
                    "Local simple baselines only; external papers are not faithfully "
                    "reimplemented."
                ),
            },
            "config": _evaluation_config_to_dict(self.config),
            "sweep": {name: list(values) for name, values in self.sweep.items()},
            "results": [
                item.to_dict(include_seed_results=include_seed_results)
                for item in self.results
            ],
        }


def compute_metrics(
    stream: Sequence[PortObservation],
    predictions: Sequence[str | None],
    footprints: Sequence[int | float],
    *,
    shift_at: int | None = None,
) -> RunMetrics:
    """Compute the four protocol metrics for one trace.

    Adaptation latency is measured on a clean trace by finding the first
    post-shift turn from which every remaining prediction is the new truth.
    The returned latency is one-based relative to the first post-shift turn;
    ``None`` means the strategy never stabilised.
    """

    if not stream:
        raise ValueError("stream cannot be empty")
    if len(stream) != len(predictions) or len(stream) != len(footprints):
        raise ValueError("stream, predictions, and footprints must have equal lengths")
    factual_accuracy = sum(
        prediction == observation.ground_truth
        for observation, prediction in zip(stream, predictions)
    ) / len(stream)
    active_footprint = statistics.fmean(float(value) for value in footprints)
    noise_turns = [
        index
        for index, observation in enumerate(stream)
        if observation.is_noise
    ]
    if noise_turns:
        noise_resilience = sum(
            predictions[index] == stream[index].ground_truth for index in noise_turns
        ) / len(noise_turns)
    else:
        noise_resilience = 1.0
    return RunMetrics(
        factual_accuracy=factual_accuracy,
        active_footprint=active_footprint,
        noise_resilience=noise_resilience,
        adaptation_latency=_adaptation_latency(stream, predictions, shift_at),
    )


def aggregate_seed_results(
    seed_results: Sequence[SeedResult],
    *,
    strategy: str = "unknown",
    ablation: str | None = None,
    parameters: Mapping[str, Any] | None = None,
) -> AggregateResult:
    """Aggregate means and population standard deviations over seed results."""

    if not seed_results:
        raise ValueError("seed_results cannot be empty")
    metric_names = (
        "factual_accuracy",
        "active_footprint",
        "noise_resilience",
        "adaptation_latency",
    )
    summaries: dict[str, MetricSummary] = {}
    for name in metric_names:
        values = [
            getattr(result.metrics, name)
            for result in seed_results
            if getattr(result.metrics, name) is not None
        ]
        if not values:
            summaries[name] = MetricSummary(None, None, 0)
            continue
        numeric_values = [float(value) for value in values]
        summaries[name] = MetricSummary(
            mean=statistics.fmean(numeric_values),
            std=statistics.pstdev(numeric_values) if len(numeric_values) > 1 else 0.0,
            n=len(numeric_values),
        )
    return AggregateResult(
        strategy=strategy,
        ablation=ablation,
        n_seeds=len(seed_results),
        metrics=summaries,
        seed_results=tuple(seed_results),
        parameters=dict(parameters or {}),
    )


def run_evaluation(config: EvaluationConfig | None = None) -> EvaluationReport:
    """Run the selected strategies over all configured seeds."""

    config = config or EvaluationConfig()
    results = tuple(
        _run_strategy(
            config,
            strategy=strategy,
            ablation=None,
        )
        for strategy in config.strategies
    )
    ablation_results = tuple(
        _run_strategy(config, strategy="mlf", ablation=ablation)
        for ablation in config.ablations
    )
    return EvaluationReport(config, results + ablation_results)


def run_parameter_sweep(
    config: EvaluationConfig,
    sweep: Mapping[str, Sequence[Any]],
) -> EvaluationReport:
    """Run the selected protocol for the Cartesian product of MLF parameters."""

    if not sweep:
        return run_evaluation(config)
    allowed = set(MLFConfig.__dataclass_fields__)
    for name, values in sweep.items():
        if name not in allowed:
            raise ValueError(f"unsupported MLF sweep parameter: {name}")
        if not values:
            raise ValueError(f"sweep parameter {name} has no values")

    names = tuple(sweep)
    points: list[AggregateResult] = []
    for values in itertools.product(*(sweep[name] for name in names)):
        overrides = dict(config.mlf_overrides)
        point = dict(zip(names, values))
        overrides.update(point)
        point_config = EvaluationConfig(
            n_seeds=config.n_seeds,
            seed_start=config.seed_start,
            stream=config.stream,
            strategies=config.strategies,
            ablations=config.ablations,
            recurrence_threshold=config.recurrence_threshold,
            mlf_overrides=overrides,
        )
        report = run_evaluation(point_config)
        points.extend(
            AggregateResult(
                strategy=result.strategy,
                ablation=result.ablation,
                n_seeds=result.n_seeds,
                metrics=result.metrics,
                seed_results=result.seed_results,
                parameters=point,
            )
            for result in report.results
        )
    return EvaluationReport(config, tuple(points), {name: tuple(values) for name, values in sweep.items()})


def write_results(
    report: EvaluationReport,
    output: str | Path,
    *,
    format: str | None = None,
    include_seed_results: bool = True,
) -> None:
    """Write an evaluation report as JSON or aggregate CSV."""

    output_path = Path(output)
    selected_format = (format or output_path.suffix.lstrip(".") or "json").lower()
    if selected_format not in {"json", "csv"}:
        raise ValueError("format must be json or csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if selected_format == "json":
        output_path.write_text(
            json.dumps(
                report.to_dict(include_seed_results=include_seed_results),
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
        return

    fieldnames = [
        "strategy",
        "ablation",
        "label",
        "n_seeds",
        "parameters",
    ]
    for name in (
        "factual_accuracy",
        "active_footprint",
        "noise_resilience",
        "adaptation_latency",
    ):
        fieldnames.extend((f"{name}_mean", f"{name}_std", f"{name}_n"))
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for result in report.results:
            row: dict[str, Any] = {
                "strategy": result.strategy,
                "ablation": result.ablation or "",
                "label": result.label,
                "n_seeds": result.n_seeds,
                "parameters": json.dumps(dict(result.parameters), sort_keys=True),
            }
            for name, summary in result.metrics.items():
                row[f"{name}_mean"] = summary.mean
                row[f"{name}_std"] = summary.std
                row[f"{name}_n"] = summary.n
            writer.writerow(row)


class _NoDecayEngine(MemoryLifecycleEngine):
    """Evaluation-only implementation of the no-episodic-decay ablation."""

    def _apply_episode_decay(self, result: StepResult) -> None:
        return


class _ImmediateConsolidationEngine(MemoryLifecycleEngine):
    """Evaluation-only immediate consolidation strategy.

    The production config keeps its stability validation.  This strategy
    supplies singleton clusters and a score of one instead of weakening that
    validation with ``theta_crystal=0``.
    """

    def _build_clusters(self) -> list[list[Episode]]:
        return [
            [episode]
            for episode in sorted(self.active_episodes, key=self._episode_sort_key)
        ]

    def crystallization_score(self, cluster: Sequence[Episode]) -> float:
        return 1.0 if cluster else 0.0


class _NaiveOverwriteEngine(MemoryLifecycleEngine):
    """Evaluation-only immediate replacement ablation."""

    def _revise_beliefs(
        self, new_episode: Episode, result: StepResult
    ) -> list[ConflictResult]:
        if new_episode.claim is None:
            return []
        conflicts: list[ConflictResult] = []
        for belief in list(self.active_beliefs):
            if belief.claim is None:
                continue
            if not self._related(
                new_episode.claim, belief.claim, new_episode.embedding, belief.embedding
            ):
                continue
            conflict = self.verifier.verify(new_episode.claim, belief.claim)
            if conflict.related:
                conflicts.append(conflict)
            if conflict.score < self.config.theta_contra:
                continue
            self._retire_belief(belief, "naive_overwrite", result)
            replacement = Belief(
                belief_id=str(uuid.uuid4()),
                content=new_episode.content,
                confidence=1.0,
                created_at=self.clock,
                last_updated=self.clock,
                embedding=new_episode.embedding,
                claim=new_episode.claim,
                evidence_ids=[new_episode.experience_id],
            )
            self.beliefs[replacement.belief_id] = replacement
            result.created_belief_ids.append(replacement.belief_id)
            self._record(
                result,
                "belief_naively_overwritten",
                replacement.belief_id,
                {"replaced_belief_id": belief.belief_id},
            )
        return conflicts


class _NoRecrystallizationEngine(MemoryLifecycleEngine):
    """Evaluation-only immutable-belief-base ablation."""

    def _revise_beliefs(
        self, new_episode: Episode, result: StepResult
    ) -> list[ConflictResult]:
        if new_episode.claim is None:
            return []
        conflicts: list[ConflictResult] = []
        for belief in self.active_beliefs:
            if belief.claim is None:
                continue
            if not self._related(
                new_episode.claim, belief.claim, new_episode.embedding, belief.embedding
            ):
                continue
            conflict = self.verifier.verify(new_episode.claim, belief.claim)
            if conflict.related:
                conflicts.append(conflict)
        return conflicts

    def _apply_passive_decay(self, result: StepResult) -> None:
        return


class _BaselineRunner:
    def __init__(self, strategy: str, recurrence_threshold: int) -> None:
        self.strategy = strategy
        self.recurrence_threshold = recurrence_threshold
        self.observed: list[str] = []
        self.counts: dict[str, int] = {}
        self.last_seen: dict[str, int] = {}
        self.current: str | None = None
        self.durable: str | None = None

    def step(self, observation: PortObservation) -> tuple[str | None, int]:
        self.observed.append(observation.observed_port)
        self.counts[observation.observed_port] = (
            self.counts.get(observation.observed_port, 0) + 1
        )
        self.last_seen[observation.observed_port] = observation.turn

        if self.strategy == "flat_episodic_retrieval":
            prediction = max(
                self.counts,
                key=lambda port: (self.counts[port], self.last_seen[port]),
            )
            return prediction, len(self.observed)
        if self.strategy == "immediate_overwrite":
            self.current = observation.observed_port
            return self.current, 1
        if self.strategy == "recurrence_only_no_revision":
            if self.durable is None and (
                self.counts[observation.observed_port] >= self.recurrence_threshold
            ):
                self.durable = observation.observed_port
            return self.durable, len(self.observed) + int(self.durable is not None)
        raise ValueError(f"unsupported baseline strategy: {self.strategy}")


def _run_strategy(
    config: EvaluationConfig,
    *,
    strategy: str,
    ablation: str | None,
) -> AggregateResult:
    strategy = _normalise_strategy(strategy)
    if ablation is not None:
        ablation = Ablation(ablation).value
    seed_results = tuple(
        _run_seed(config, strategy=strategy, ablation=ablation, seed=config.seed_start + offset)
        for offset in range(config.n_seeds)
    )
    return aggregate_seed_results(
        seed_results,
        strategy=strategy,
        ablation=ablation,
    )


def _run_seed(
    config: EvaluationConfig,
    *,
    strategy: str,
    ablation: str | None,
    seed: int,
) -> SeedResult:
    evaluation_stream = generate_port_stream(config.stream, seed=seed)
    noise_stream = generate_port_stream(
        PortStreamConfig(
            horizon=config.stream.horizon,
            shift_at=None,
            initial_port=config.stream.initial_port,
            shifted_port=config.stream.shifted_port,
            noise_probability=config.stream.noise_probability,
            noise_ports=config.stream.noise_ports,
        ),
        seed=seed + 1_000_003,
    )
    clean_stream = generate_port_stream(
        PortStreamConfig(
            horizon=config.stream.horizon,
            shift_at=config.stream.shift_at,
            initial_port=config.stream.initial_port,
            shifted_port=config.stream.shifted_port,
            noise_probability=0.0,
            noise_ports=config.stream.noise_ports,
        ),
        seed=seed,
    )

    evaluation_predictions, evaluation_footprints = _run_trace(
        config,
        strategy=strategy,
        ablation=ablation,
        stream=evaluation_stream,
    )
    noise_predictions, _ = _run_trace(
        config,
        strategy=strategy,
        ablation=ablation,
        stream=noise_stream,
    )
    clean_predictions, _ = _run_trace(
        config,
        strategy=strategy,
        ablation=ablation,
        stream=clean_stream,
    )
    evaluation_metrics = compute_metrics(
        evaluation_stream,
        evaluation_predictions,
        evaluation_footprints,
        shift_at=None,
    )
    noise_metrics = compute_metrics(
        noise_stream,
        noise_predictions,
        [0] * len(noise_stream),
        shift_at=None,
    )
    clean_metrics = compute_metrics(
        clean_stream,
        clean_predictions,
        [0] * len(clean_stream),
        shift_at=config.stream.shift_at,
    )
    return SeedResult(
        seed=seed,
        metrics=RunMetrics(
            factual_accuracy=evaluation_metrics.factual_accuracy,
            active_footprint=evaluation_metrics.active_footprint,
            noise_resilience=noise_metrics.noise_resilience,
            adaptation_latency=clean_metrics.adaptation_latency,
        ),
    )


def _run_trace(
    config: EvaluationConfig,
    *,
    strategy: str,
    ablation: str | None,
    stream: Sequence[PortObservation],
) -> tuple[tuple[str | None, ...], tuple[int, ...]]:
    if strategy == "mlf":
        runner: Any = _make_engine_runner(config, ablation)
    else:
        runner = _BaselineRunner(strategy, config.recurrence_threshold)
    predictions: list[str | None] = []
    footprints: list[int] = []
    for observation in stream:
        prediction, footprint = runner.step(observation)
        predictions.append(prediction)
        footprints.append(footprint)
    return tuple(predictions), tuple(footprints)


class _EngineRunner:
    def __init__(self, engine: MemoryLifecycleEngine) -> None:
        self.engine = engine

    def step(self, observation: PortObservation) -> tuple[str | None, int]:
        claim = Claim(
            "server",
            "port",
            observation.observed_port,
            valid_from=observation.turn,
            source="synthetic-evaluation",
        )
        self.engine.ingest(
            Experience(
                content=f"server port {observation.observed_port}",
                salience=1.0,
                claim=claim,
                source="synthetic-evaluation",
                user_id=self.engine.user_id,
            )
        )
        retrieved = self.engine.retrieve(
            RetrievalQuery(
                "server port",
                at_time=observation.turn,
                top_k=max(
                    1,
                    len(self.engine.active_episodes)
                    + len(self.engine.active_beliefs),
                ),
            )
        )
        belief_prediction = next(
            (
                item.claim.value
                for item in retrieved
                if item.kind == "belief" and item.claim is not None
            ),
            None,
        )
        prediction = belief_prediction or next(
            (item.claim.value for item in retrieved if item.claim is not None),
            None,
        )
        footprint = len(self.engine.active_episodes) + len(self.engine.active_beliefs)
        return prediction, footprint


def _make_engine_runner(
    config: EvaluationConfig,
    ablation: str | None,
) -> _EngineRunner:
    overrides = dict(config.mlf_overrides)
    overrides.setdefault("consolidation_interval", 1)
    engine_config = MLFConfig(**overrides)
    engine_type: type[MemoryLifecycleEngine]
    if ablation == Ablation.NO_DECAY.value:
        engine_type = _NoDecayEngine
    elif ablation == Ablation.IMMEDIATE_CONSOLIDATION.value:
        engine_type = _ImmediateConsolidationEngine
    elif ablation == Ablation.NAIVE_OVERWRITE.value:
        engine_type = _NaiveOverwriteEngine
    elif ablation == Ablation.NO_RECRYSTALLIZATION.value:
        engine_type = _NoRecrystallizationEngine
    elif ablation is None:
        engine_type = MemoryLifecycleEngine
    else:
        raise ValueError(f"unsupported ablation: {ablation}")
    return _EngineRunner(
        engine_type(
            engine_config,
            user_id="evaluation",
            fact_checker=AllowAllFactChecker(),
        )
    )


def _adaptation_latency(
    stream: Sequence[PortObservation],
    predictions: Sequence[str | None],
    shift_at: int | None,
) -> int | None:
    if shift_at is None or shift_at >= len(stream):
        return None
    target = stream[shift_at].ground_truth
    for index in range(shift_at, len(stream)):
        if all(prediction == target for prediction in predictions[index:]):
            return index - shift_at + 1
    return None


def _normalise_strategy(strategy: str) -> str:
    aliases = {
        "flat_episodic": "flat_episodic_retrieval",
        "immediate": "immediate_overwrite",
        "recurrence_only": "recurrence_only_no_revision",
    }
    normalised = aliases.get(strategy, strategy)
    if normalised != "mlf" and normalised not in BASELINE_DESCRIPTIONS:
        raise ValueError(f"unsupported strategy: {strategy}")
    return normalised


def _strategy_description(strategy: str, ablation: str | None) -> str:
    if ablation is not None:
        descriptions = {
            Ablation.NO_DECAY.value: "MLF engine with episodic decay disabled.",
            Ablation.IMMEDIATE_CONSOLIDATION.value: (
                "MLF engine with singleton, immediate consolidation."
            ),
            Ablation.NAIVE_OVERWRITE.value: (
                "MLF engine with immediate belief replacement on contradiction."
            ),
            Ablation.NO_RECRYSTALLIZATION.value: (
                "MLF engine with an immutable belief base after crystallization."
            ),
        }
        return descriptions[ablation]
    if strategy == "mlf":
        return "Current local MemoryLifecycleEngine with synthetic AllowAllFactChecker."
    return BASELINE_DESCRIPTIONS[strategy]


def _evaluation_config_to_dict(config: EvaluationConfig) -> dict[str, Any]:
    return {
        "n_seeds": config.n_seeds,
        "seed_start": config.seed_start,
        "stream": {
            "horizon": config.stream.horizon,
            "shift_at": config.stream.shift_at,
            "initial_port": config.stream.initial_port,
            "shifted_port": config.stream.shifted_port,
            "noise_probability": config.stream.noise_probability,
            "noise_ports": list(config.stream.noise_ports),
        },
        "strategies": list(config.strategies),
        "ablations": list(config.ablations),
        "recurrence_threshold": config.recurrence_threshold,
        "mlf_overrides": dict(config.mlf_overrides),
    }


def _parse_sweep_values(items: Sequence[str]) -> dict[str, tuple[float, ...]]:
    sweep: dict[str, tuple[float, ...]] = {}
    for item in items:
        if "=" not in item:
            raise ValueError("sweep values must use NAME=VALUE,VALUE syntax")
        name, raw_values = item.split("=", 1)
        name = name.strip()
        values = tuple(float(value.strip()) for value in raw_values.split(",") if value.strip())
        if not name or not values:
            raise ValueError("sweep values must include a name and at least one value")
        sweep[name] = values
    return sweep


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, help="destination .json or .csv file")
    parser.add_argument("--format", choices=("json", "csv"), default=None)
    parser.add_argument("--n-seeds", type=int, default=50)
    parser.add_argument("--seed-start", type=int, default=0)
    parser.add_argument("--horizon", type=int, default=100)
    parser.add_argument("--shift-at", type=int, default=30)
    parser.add_argument("--noise-probability", type=float, default=0.15)
    parser.add_argument("--initial-port", default="8080")
    parser.add_argument("--shifted-port", default="9090")
    parser.add_argument("--noise-port", action="append", dest="noise_ports")
    parser.add_argument(
        "--strategies",
        default=",".join(DEFAULT_STRATEGIES),
        help="comma-separated strategy names",
    )
    parser.add_argument(
        "--ablations",
        default="",
        help="comma-separated ablation names",
    )
    parser.add_argument("--recurrence-threshold", type=int, default=3)
    parser.add_argument(
        "--mlf-param",
        action="append",
        default=[],
        metavar="NAME=VALUE",
        help="override an MLFConfig value",
    )
    parser.add_argument(
        "--sweep",
        action="append",
        default=[],
        metavar="NAME=VALUE,VALUE",
        help="sweep an MLFConfig value over a comma-separated list",
    )
    parser.add_argument(
        "--no-seed-results",
        action="store_true",
        help="omit per-seed records from JSON output",
    )
    return parser


def _parse_overrides(items: Sequence[str]) -> dict[str, float]:
    overrides: dict[str, float] = {}
    for item in items:
        if "=" not in item:
            raise ValueError("MLF parameters must use NAME=VALUE syntax")
        name, raw_value = item.split("=", 1)
        overrides[name.strip()] = float(raw_value)
    return overrides


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_arg_parser()
    args = parser.parse_args(argv)
    try:
        stream = PortStreamConfig(
            horizon=args.horizon,
            shift_at=args.shift_at,
            initial_port=args.initial_port,
            shifted_port=args.shifted_port,
            noise_probability=args.noise_probability,
            noise_ports=tuple(args.noise_ports or ("443", "22")),
        )
        strategies = tuple(item.strip() for item in args.strategies.split(",") if item.strip())
        ablations = tuple(item.strip() for item in args.ablations.split(",") if item.strip())
        mlf_overrides = {"consolidation_interval": 1}
        mlf_overrides.update(_parse_overrides(args.mlf_param))
        config = EvaluationConfig(
            n_seeds=args.n_seeds,
            seed_start=args.seed_start,
            stream=stream,
            strategies=strategies,
            ablations=ablations,
            recurrence_threshold=args.recurrence_threshold,
            mlf_overrides=mlf_overrides,
        )
        sweep = _parse_sweep_values(args.sweep)
        report = run_parameter_sweep(config, sweep) if sweep else run_evaluation(config)
        write_results(
            report,
            args.output,
            format=args.format,
            include_seed_results=not args.no_seed_results,
        )
    except (TypeError, ValueError, OSError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
