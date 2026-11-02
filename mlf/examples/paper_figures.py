"""Regenerate the paper's trace and degradation figures from the current engine.

Usage: python examples/paper_figures.py <output-dir>
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from mlf.evaluation import EvaluationConfig, _make_engine_runner, generate_port_stream  # noqa: E402

COLORS = {"8080": "tab:blue", "9090": "tab:orange", "443": "tab:gray", "22": "tab:green"}


def lifecycle_trace(out: Path, seed: int = 0) -> None:
    """Pilot stream (15% scattered noise, shift at turn 31), default engine."""
    cfg = EvaluationConfig(mlf_overrides={"consolidation_interval": 1})
    stream = generate_port_stream(cfg.stream, seed=seed)
    runner = _make_engine_runner(cfg, None)
    engine = runner.engine
    events, ingest = [], engine.ingest

    def logged(experience):  # keep the crystallizations, retirements and doubting revisions the text cites
        result = ingest(experience)
        events.extend(f"turn {e.time} {e.event_type} {e.details}" for e in result.events
                      if e.event_type in ("belief_crystallized", "belief_retired")
                      or (e.event_type == "belief_revised" and e.details["after"] < engine.config.theta_doubt))
        return result

    engine.ingest = logged
    turns, salience, confidence = [], {}, {}
    for obs in stream:
        runner.step(obs)
        turns.append(obs.turn)
        for store in (salience, confidence):
            for series in store.values():
                series.append(None)
        for episode in engine.active_episodes:
            series = salience.setdefault(episode.claim.value, [None] * len(turns))
            series[-1] = (series[-1] or 0.0) + episode.salience
        for belief in engine.active_beliefs:
            series = confidence.setdefault(belief.claim.value, [None] * len(turns))
            series[-1] = belief.confidence

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(7, 5), sharex=True)
    for value, series in sorted(salience.items()):
        top.plot(turns, series, ".-", ms=3, lw=1, color=COLORS.get(value), label=f"port {value}")
    top.set_ylabel("Episodic salience\n(sum per value)")
    top.legend(fontsize=8, ncol=2, loc="upper left")
    for value, series in sorted(confidence.items()):
        bottom.plot(turns, series, lw=2, color=COLORS.get(value), label=f"belief: port {value}")
    bottom.axhline(engine.config.theta_doubt, ls="--", color="k", lw=1, label=r"$\theta_{doubt}$")
    bottom.axhline(engine.config.coupling_limit, ls=":", color="k", lw=1, label="coupling limit")
    for ax in (top, bottom):
        ax.axvline(31, color="red", lw=0.8, alpha=0.6)
    bottom.set_ylim(0, 1)
    bottom.set_ylabel(r"Belief confidence $\Omega$")
    bottom.set_xlabel("Turn (truth shifts 8080 → 9090 at turn 31)")
    bottom.legend(fontsize=8, loc="lower left")
    fig.tight_layout()
    fig.savefig(out / "simulation_run.png", dpi=200)
    plt.close(fig)
    (out / "simulation_run_events.txt").write_text("\n".join(events) + "\n", encoding="utf-8")


def degradation_comparison(out: Path) -> None:
    """Eq. (revision) with w_ev = 1 vs. Eq. (linear_degradation), maximal contradictions."""
    eta, omega0, doubt, horizon = 0.12, 0.964, 0.35, 70
    hits = set(range(10, 16)) | set(range(40, horizon))  # six-step noise burst, then a real shift
    linear, multiplicative = [omega0], [omega0]
    for t in range(1, horizon):
        x = 1.0 if t in hits else 0.0
        linear.append(max(0.0, linear[-1] - eta * x))
        multiplicative.append(multiplicative[-1] * (1.0 - eta * x))

    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.plot(multiplicative, lw=2, label="Multiplicative (Eq. revision, $w_{ev}=1$)")
    ax.plot(linear, lw=2, ls="--", label="Linear step-wise")
    ax.axhline(doubt, color="k", ls=":", lw=1, label=r"$\theta_{doubt}$")
    ax.axvspan(9.5, 15.5, color="gray", alpha=0.2, label="noise burst")
    ax.axvspan(39.5, horizon, color="red", alpha=0.08, label="sustained contradiction")
    ax.set_xlabel("Step")
    ax.set_ylabel(r"Confidence $\Omega$")
    ax.set_ylim(0, 1)
    ax.legend(fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(out / "linear-vs-exponential-comparison.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    lifecycle_trace(target)
    degradation_comparison(target)
