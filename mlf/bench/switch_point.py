"""Where MLF switches: the number of identical unverified reports that replaces a trusted belief.

Closed form from the erosion rule (engine._revise_beliefs) against the engine itself, for the noise.py
configuration (stated facts weigh 2, reports 1). Report i contradicts the belief with conflict score 1 and
salience 1, and the challenger's evidence weight is E_i / (E_i + S + k_ev), where E_i is the summed weight
of the i reports so far and S the trusted support the belief got since the first report. So after n reports

    c_n = c_0 * prod_{i=1..n} (1 - eta_skeptic * w*i / (w*i + S + k_ev))

and the belief is doubted, and replaced at once, at the first n with c_n < theta_doubt. Passive decay
(1e-5 per fact) is left out; it is checked below with filler facts between the reports.

Usage: python bench/switch_point.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mlf import AllowAllFactChecker, Claim, Experience, MLFConfig, MemoryLifecycleEngine  # noqa: E402

CONFIG = dict(consolidation_interval=1, max_active_beliefs=100_000, eta_passive=1e-5,
              lambda_0=5e-4, max_active_episodes=100_000)


def initial_confidence(config: MLFConfig, weight: float = 2.0) -> float:
    # A single statement of weight w: recurrence w / (w + k_rec), salience 1, coherence 1.
    score = config.alpha * weight / (weight + config.k_rec) + config.beta + config.delta
    return math.tanh(config.crystal_scale * score)


def predicted_switch(config: MLFConfig, report_weight: float = 1.0, support: float = 0.0) -> int:
    confidence = initial_confidence(config)
    for n in range(1, 1000):
        mass = report_weight * n
        confidence *= 1 - config.eta_skeptic * mass / (mass + support + config.k_ev)
        if confidence < config.theta_doubt:
            return n
    raise ValueError("never switches")


def engine_switch(report_weight: float = 1.0, reconfirm_after: tuple[int, ...] = (), gap: int = 0) -> int:
    """Reports needed before the engine holds the reported value as its belief."""
    weights = (("user", 2.0),) + ((("tool", report_weight),) if report_weight != 1.0 else ())
    config = MLFConfig(source_weights=weights, **CONFIG)
    engine = MemoryLifecycleEngine(config, user_id="u", fact_checker=AllowAllFactChecker())

    def say(text, subject, value, source):
        engine.ingest(Experience(text, 1.0, Claim(subject, "lives in {o}", value, valid_from=engine.clock + 1),
                                 source=source, user_id="u"))

    say("Ana lives in Lisbon.", "Ana", "Lisbon", "user")
    filler = 0
    for n in range(1, 200):
        for _ in range(gap):  # unrelated facts between reports, so passive decay acts
            filler += 1
            say(f"Person{filler} lives in Town{filler}.", f"Person{filler}", f"Town{filler}", "user")
        say("Ana lives in Porto.", "Ana", "Porto", "tool")
        if n in reconfirm_after:
            say("Ana lives in Lisbon.", "Ana", "Lisbon", "user")
        held = {b.claim.value for b in engine.active_beliefs
                if b.claim.subject == "Ana" and b.confidence >= config.theta_doubt}
        if held == {"Porto"}:
            return n
    raise ValueError("never switches")


def engine_scattered(values: tuple[str, ...], limit: int = 120) -> tuple[int, int | None, int]:
    """Reports of several different wrong values, in turn: (report at which the belief is doubted, report at which
    a reported value is held or None, beliefs left on the key after `limit` reports)."""
    config = MLFConfig(source_weights=(("user", 2.0),), **CONFIG)
    engine = MemoryLifecycleEngine(config, user_id="u", fact_checker=AllowAllFactChecker())

    def say(value, source):
        engine.ingest(Experience(f"Ana lives in {value}.", 1.0, Claim("Ana", "lives in {o}", value,
                                 valid_from=engine.clock + 1), source=source, user_id="u"))

    say("Lisbon", "user")
    doubted = adopted = None
    for n in range(1, limit + 1):
        say(values[(n - 1) % len(values)], "tool")
        held = {b.claim.value for b in engine.active_beliefs if b.claim.subject == "Ana"
                and b.confidence >= config.theta_doubt}
        doubted = doubted or ("Lisbon" not in held and n)
        adopted = adopted or (held - {"Lisbon"} and n)
    return doubted, adopted or None, sum(b.claim.subject == "Ana" for b in engine.active_beliefs)


def main() -> None:
    config = MLFConfig(source_weights=(("user", 2.0),), **CONFIG)
    print(f"initial confidence of a stated fact: {initial_confidence(config):.4f}")
    print(f"conviction (0.70) lost after {next(n for n in range(1, 50) if _c(config, n) < config.theta_conviction)} reports")
    for label, engine_args in (("reports of weight 1", {}), ("50 facts between reports", {"gap": 50})):
        predicted, simulated = predicted_switch(config), engine_switch(**engine_args)
        print(f"{label:28s} predicted {predicted:3d}  engine {simulated:3d}")
        assert predicted == simulated
    # Engine only. A cluster holding any episode of weight > 1 counts as trusted and supersedes once its mass
    # exceeds the belief's support (engine._consolidate), so the erosion formula does not apply to it.
    for weight in (1.5, 2.0):
        print(f"reports of weight {weight:<10}           engine {engine_switch(report_weight=weight):3d}")
    # Trusted re-confirmation of the old value adds support S and resets nothing, so the bar rises.
    for after in ((3,), (5,), (3, 6)):
        print(f"re-confirmed after {after!s:9s}           engine {engine_switch(reconfirm_after=after):3d}")
    # Every contradicting report erodes the belief, whatever its value; evidence weight counts only its own value.
    # So different wrong values add up to doubt, unlike a per-value counter.
    for values in (("Porto",), ("Porto", "Faro"), ("Porto", "Faro", "Braga")):
        doubted, adopted, left = engine_scattered(values)
        print(f"{len(values)} values in turn: belief doubted at report {doubted}, a reported value held at "
              f"{adopted}, beliefs left after 120 reports: {left}")
    assert engine_scattered(("Porto",))[:2] == (11, 11)


def _c(config, n, weight=1.0, support=0.0):
    c = initial_confidence(config)
    for i in range(1, n + 1):
        c *= 1 - config.eta_skeptic * weight * i / (weight * i + support + config.k_ev)
    return c


if __name__ == "__main__":
    main()
