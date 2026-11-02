"""Phase-wise accuracy and evidence-rule ablations on the pilot stream (Appendix, Table phase_breakdown).

Usage: python bench/phase_breakdown.py  (writes results/pilot/phase_breakdown.txt, about 1 minute)
"""

import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mlf import AllowAllFactChecker, MemoryLifecycleEngine, MLFConfig  # noqa: E402
from mlf.evaluation import (EvaluationConfig, PortStreamConfig, _adaptation_latency, _EngineRunner,  # noqa: E402
                            _run_trace, generate_port_stream)

OUT = Path(__file__).resolve().parent / "results" / "pilot" / "phase_breakdown.txt"
STRATEGIES = ("mlf", "immediate_overwrite", "flat_episodic_retrieval", "recurrence_only_no_revision")
PHASES = {"pre-shift 1-30": range(0, 30), "transition 31-41": range(30, 41), "post 42-100": range(41, 100),
          "all 1-100": range(0, 100)}
SEEDS = range(50)
SHIFT = 30


class NoSupportEngine(MemoryLifecycleEngine):
    """Evidence weight without support in the denominator. Support also gates trusted supersession (none here)."""
    def _support_since(self, belief, start):
        return 0.0


VARIANTS = {"mlf": (MemoryLifecycleEngine, {}), "no dominance gate": (MemoryLifecycleEngine, {"rho_dominance": 0.0}),
            "no support counting": (NoSupportEngine, {}),
            "neither (no gate, no support)": (NoSupportEngine, {"rho_dominance": 0.0})}


def ms(xs: list[float]) -> str:
    return f"{statistics.mean(xs):.3f} +- {statistics.pstdev(xs):.3f}"


def run(stream_cfg: PortStreamConfig, strategy: str, variant: str = "mlf", seed_offset: int = 0):
    """Per seed: (stream, predictions, turns at which a 443 belief / an 8080 belief is active)."""
    config = EvaluationConfig(stream=stream_cfg, strategies=(strategy,))
    for seed in SEEDS:
        stream = generate_port_stream(stream_cfg, seed=seed + seed_offset)
        if strategy != "mlf":
            yield stream, _run_trace(config, strategy=strategy, ablation=None, stream=stream)[0], [], []
            continue
        engine_type, overrides = VARIANTS[variant]
        runner = _EngineRunner(engine_type(MLFConfig(consolidation_interval=1, **overrides), user_id="evaluation",
                                           fact_checker=AllowAllFactChecker()))
        preds, held, held8080 = [], [], []
        for obs in stream:
            preds.append(runner.step(obs)[0])
            values = {b.claim.value for b in runner.engine.active_beliefs if b.claim}
            held += [obs.turn] * ("443" in values)
            held8080 += [obs.turn] * ("8080" in values)
        yield stream, preds, held, held8080


def accuracy(stream, preds, idx) -> float:
    return sum(preds[i] == stream[i].ground_truth for i in idx) / len(idx)


def noise_resilience(stream_cfg: PortStreamConfig, variant: str) -> list[float]:
    stationary = PortStreamConfig(horizon=stream_cfg.horizon, shift_at=None,
                                  noise_probability=stream_cfg.noise_probability, noise_ports=stream_cfg.noise_ports)
    out = []
    for stream, preds, _, _ in run(stationary, "mlf", variant, seed_offset=1_000_003):  # the harness's noise seeds
        noise = [i for i, o in enumerate(stream) if o.is_noise]
        out.append(sum(preds[i] == stream[i].ground_truth for i in noise) / len(noise) if noise else 1.0)
    return out


def clean_latency(variant: str) -> str:
    clean = PortStreamConfig(noise_probability=0.0)
    lat = {_adaptation_latency(s, q, SHIFT) for s, q, *_ in run(clean, "mlf", variant)}
    return ", ".join(map(str, sorted(lat, key=lambda x: (x is None, x))))


def adopted_after_shift(held: list[int]) -> bool:
    """443 becomes a belief after the shift (not one carried over from before it)."""
    return any(t > SHIFT and t - 1 not in held for t in held)


def main() -> None:
    lines = []
    scattered = PortStreamConfig()
    consistent = PortStreamConfig(noise_probability=0.30, noise_ports=("443",))

    lines.append("Phase-wise factual accuracy, scattered noise 15% (50 seeds, mean +- population std)")
    for strategy in STRATEGIES:
        runs = list(run(scattered, strategy))
        lines.append(f"  {strategy}: " + "; ".join(f"{p} {ms([accuracy(s, q, idx) for s, q, *_ in runs])}"
                                                  for p, idx in PHASES.items()))
        if strategy == "mlf":
            wrong = [i + 1 for s, q, *_ in runs for i in PHASES["post 42-100"] if q[i] != s[i].ground_truth]
            lines.append(f"    post-transition wrong answers: {len(wrong)}, turns {min(wrong)}-{max(wrong)}, "
                         f"in 42-43: {sum(t <= 43 for t in wrong)}; "
                         f"seeds answering 8080 at turn 42: {sum(q[41] == '8080' for _, q, *_ in runs)}")

    for name, cfg in (("scattered 15%", scattered), ("consistent 30% (443)", consistent)):
        lines.append(f"\nEvidence-rule ablations, {name}")
        for variant in VARIANTS:
            runs = list(run(cfg, "mlf", variant))
            early = [bool(h) and min(h) <= SHIFT for *_, h, _ in runs]
            late = [adopted_after_shift(h) for *_, h, _ in runs]
            doubted = sum(bool(h8) and any(t not in h8 for t in range(min(h8), SHIFT + 1)) for *_, h8 in runs)
            lines.append(
                f"  {variant}: accuracy {ms([accuracy(s, q, range(100)) for s, q, *_ in runs])}, "
                f"noise resilience {ms(noise_resilience(cfg, variant))}, clean latency {clean_latency(variant)}; "
                f"443 a belief in {sum(a or b for a, b in zip(early, late))} seeds ({sum(early)} by the shift, "
                f"{sum(late)} adopted after it, {sum(a and b for a, b in zip(early, late))} both); "
                f"8080 belief lost before the shift in {doubted} seeds; answer wrong on "
                f"{statistics.mean(1 - accuracy(s, q, range(SHIFT, 100)) for s, q, *_ in runs):.3f} of post-shift turns")
        if cfg is consistent:
            for strategy in STRATEGIES[1:]:
                runs = list(run(cfg, strategy))
                lines.append(f"  {strategy}: accuracy {ms([accuracy(s, q, range(100)) for s, q, *_ in runs])}")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
