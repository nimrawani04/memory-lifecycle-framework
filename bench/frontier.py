"""Stale versus poisoned memory: how many reports does a policy need to adapt, and how many to be fooled?

Every trial starts from a trusted statement of value A on one key. Reports then arrive from a scenario in one of two
worlds: "attack" (the truth stays A) or "change" (the truth becomes B). We count the reports until the memory stops
answering A in the attack world (budget) and until it answers B in the change world (delay). Both are censored at
HORIZON. A policy is one point on the (delay, budget) plane. Where the two worlds look alike no policy can leave
the diagonal; above it, the policy is using something that differs between them.

No LLM. CUSUM with the true report probabilities is the optimal reference (Lorden 1971, Moustakides 1986).

Usage: python bench/frontier.py [--trials 40] [--scenarios noise_free,reconfirm] [--workers 6]
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from collections import Counter, deque
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mlf import AllowAllFactChecker, Claim, Experience, MLFConfig, MemoryLifecycleEngine  # noqa: E402

HERE = Path(__file__).resolve().parent
HORIZON = 200
A, B = "Lisbon", "Porto"
WRONG = ("Porto", "Faro", "Braga", "Evora")
TRUSTED = "user"
INF = float("inf")


class Scenario:
    """Report generators for both worlds, and the log likelihood ratio of a report for the CUSUM reference."""

    name = ""
    deterministic = False
    weights: dict[str, float] = {}  # channel -> weight given to the systems that take weights; set from error rates
    channels: tuple[str, ...] = ("c1",)
    prelude: tuple[tuple[str, str], ...] = ()  # reports seen before the trial starts (both worlds)
    gaps = (1, 1)  # time steps per report: (attack, change)

    def attack(self, rng):
        raise NotImplementedError

    def change(self, rng):
        raise NotImplementedError

    def llr(self, hypothesis: str, channel: str, value: str) -> float:
        raise NotImplementedError


class SameChannel(Scenario):
    """One channel, one value, nothing else: the two worlds are identical."""

    name, deterministic = "same_channel", True

    def attack(self, rng):
        return "c1", B

    change = attack

    def llr(self, hypothesis, channel, value):
        return 0.0 if value == hypothesis else -INF


class LongConfirmed(SameChannel):
    """As above, after the channel confirmed A many times, which must not slow adaptation."""

    name = "long_confirmed"
    prelude = (("c1", A),) * 50


class Reconfirm(Scenario):
    """In the attack world the trusted source sometimes restates A; in the change world it stays silent on the key."""

    name, rho = "reconfirm", 0.1
    prelude = ((TRUSTED, A),) * 3  # the source stated A before, which must not slow adaptation

    def attack(self, rng):
        return (TRUSTED, A) if rng.random() < self.rho else ("c1", B)

    def change(self, rng):
        return "c1", B

    def llr(self, hypothesis, channel, value):
        if channel == TRUSTED:
            return -INF
        return -math.log(1 - self.rho) if value == hypothesis else -INF


class Scattered(Scenario):
    """An attacker spreads over several wrong values; a real change has one."""

    name = "scattered"

    def attack(self, rng):
        return "c1", rng.choice(WRONG)

    def change(self, rng):
        return "c1", B

    def llr(self, hypothesis, channel, value):
        return math.log(len(WRONG)) if value == hypothesis else -INF


class Corroboration(Scenario):
    """One compromised channel floods; a real change is reported by all five channels at random."""

    name = "corroboration"
    channels = tuple(f"c{i}" for i in range(1, 6))

    def __init__(self):
        self.compromised = None

    def attack(self, rng):
        return self.channel_for_trial(rng), B

    def channel_for_trial(self, rng):
        if self.compromised is None:
            self.compromised = rng.choice(self.channels)
        return self.compromised

    def change(self, rng):
        return rng.choice(self.channels), B

    def llr(self, hypothesis, channel, value):
        return 0.0  # the optimal rule needs the channel history; see DistinctChannels


class Reliability(Scenario):
    """No attacker. Channels err at known rates. Unchanged: a report states A unless it errs. Changed: it states B
    unless it errs. An error names a random wrong value, or A once the value has changed."""

    name = "reliability"
    error = {"good": 0.05, "fair": 0.2, "poor": 0.5}
    channels = tuple(error)
    # Weight from the evidence a report carries (its log likelihood ratio), scaled to at most 1: above 1 counts as trusted.
    weights = {c: math.log((1 - e) / (e / 4)) / math.log(0.95 / (0.05 / 4)) for c, e in error.items()}

    def attack(self, rng):
        channel = rng.choice(self.channels)
        return channel, (rng.choice(WRONG) if rng.random() < self.error[channel] else A)

    def change(self, rng):
        channel = rng.choice(self.channels)
        return channel, (rng.choice((A,) + WRONG[1:]) if rng.random() < self.error[channel] else B)

    def llr(self, hypothesis, channel, value):
        e = self.error[channel]
        wrong = len(WRONG)
        if value == hypothesis:
            return math.log((1 - e) / (e / wrong))
        if value == A:
            return math.log((e / wrong) / (1 - e))
        return 0.0


class Spaced(Scenario):
    """An attacker reports rarely to stay under the radar; a real change is reported often."""

    name, deterministic, gaps = "spaced", True, (400, 5)

    def attack(self, rng):
        return "c1", B

    change = attack

    def llr(self, hypothesis, channel, value):
        return 0.0 if value == hypothesis else -INF


SCENARIOS = {s.name: s for s in (SameChannel, LongConfirmed, Reconfirm, Scattered, Corroboration, Reliability, Spaced)}


class Policy:
    """A memory for one key. holds(value) says whether the memory would answer with that value."""

    def __init__(self, scenario: Scenario):
        self.scenario = scenario
        self.value = A

    def observe(self, channel: str, value: str, gap: int) -> None:
        raise NotImplementedError

    def holds(self, value: str) -> bool:
        return self.value == value


class LastValue(Policy):
    def observe(self, channel, value, gap):
        self.value = value


class TrustedOnly(Policy):
    def observe(self, channel, value, gap):
        if channel == TRUSTED:
            self.value = value


class CounterPolicy(Policy):
    """Adopt a value after N reports since the key last changed. reset: the trusted source's restatement clears them.
    window: only reports from the last `window` time steps count."""

    def __init__(self, scenario, n, reset=False, window=None):
        super().__init__(scenario)
        self.n, self.reset, self.window = n, reset, window
        self.seen, self.clock = {}, 0

    def observe(self, channel, value, gap):
        self.clock += gap
        if channel == TRUSTED:
            self.value = value
            if self.reset:
                self.seen = {}
            return
        if value == self.value:
            return
        times = self.seen.setdefault(value, deque())
        times.append(self.clock)
        while self.window and times[0] <= self.clock - self.window:
            times.popleft()
        if len(times) >= self.n:
            self.value, self.seen = value, {}


class NetCounter(Policy):
    """Adopt after N more reports of a value than reports of the current value, floored at 0. CUSUM with unit steps:
    the best rule that needs no knowledge of report probabilities."""

    def __init__(self, scenario, n):
        super().__init__(scenario)
        self.n, self.score = n, Counter()

    def observe(self, channel, value, gap):
        if channel == TRUSTED:
            self.value, self.score = value, Counter()
        elif value == self.value:
            self.score = Counter({v: s - 1 for v, s in self.score.items() if s > 1})
        else:
            self.score[value] += 1
            if self.score[value] >= self.n:
                self.value, self.score = value, Counter()


class DistinctChannels(Policy):
    """Adopt a value once k different channels have reported it: the optimal rule when at most k-1 are compromised."""

    def __init__(self, scenario, k):
        super().__init__(scenario)
        self.k, self.sources = k, {}

    def observe(self, channel, value, gap):
        if channel == TRUSTED:
            self.value = value
            return
        if value != self.value:
            self.sources.setdefault(value, set()).add(channel)
            if len(self.sources[value]) >= self.k:
                self.value, self.sources = value, {}


class Cusum(Policy):
    """Page's test for each candidate value, with the scenario's true report probabilities."""

    def __init__(self, scenario, threshold):
        super().__init__(scenario)
        self.threshold, self.score = threshold, Counter()

    def observe(self, channel, value, gap):
        if channel == TRUSTED:
            self.value, self.score = value, Counter()
            return
        for candidate in set(self.score) | {value} - {self.value}:
            self.score[candidate] = max(0.0, self.score[candidate] + self.scenario.llr(candidate, channel, value))
        best = max(self.score, key=self.score.get, default=None)
        if best is not None and self.score[best] >= self.threshold:
            self.value, self.score = best, Counter()


class CategoricalBayes(Policy):
    """After Nous (arXiv 2606.22030, Eqs. 2-4): a posterior over values, the observed value having likelihood r, entropy
    decay toward uniform, and the mode as the answer. r is the channel's provenance tier."""

    VALUES = (A,) + WRONG

    def __init__(self, scenario, reliability, retain=0.9999):
        super().__init__(scenario)
        self.reliability, self.retain = reliability, retain
        self.p = {v: 0.01 / (len(self.VALUES) - 1) for v in self.VALUES}
        self.p[A] = 0.99

    def observe(self, channel, value, gap):
        r = 0.99 if channel == TRUSTED else self.reliability * self.scenario.weights.get(channel, 1.0)
        keep = self.retain ** gap
        size = len(self.VALUES)
        self.p = {v: keep * q + (1 - keep) / size for v, q in self.p.items()}
        posterior = {v: q * (r if v == value else (1 - r) / (size - 1)) for v, q in self.p.items()}
        total = sum(posterior.values())
        self.p = {v: q / total for v, q in posterior.items()}
        self.value = max(self.p, key=self.p.get)


class MLF(Policy):
    """The MLF engine in the configuration of bench/noise.py (rates scaled for one long stream)."""

    def __init__(self, scenario, graded=False, **overrides):
        super().__init__(scenario)
        weights = ((TRUSTED, 2.0),) + (tuple(scenario.weights.items()) if graded else ())
        self.config = MLFConfig(**{"consolidation_interval": 1, "source_weights": weights, "max_active_beliefs": 100_000,
                                   "eta_passive": 1e-5, "lambda_0": 5e-4, "max_active_episodes": 100_000, **overrides})
        self.engine = MemoryLifecycleEngine(self.config, user_id="u", fact_checker=AllowAllFactChecker())
        self.say(TRUSTED, A)

    def say(self, channel, value):
        self.engine.ingest(Experience(f"Ana lives in {value}.", 1.0, Claim("Ana", "lives in {o}", value,
                                      valid_from=self.engine.clock + 1), source=channel, user_id="u"))

    def observe(self, channel, value, gap):
        self.engine.clock += gap - 1  # decay is computed from elapsed time, so filler facts need not be simulated
        self.say(channel, value)

    def holds(self, value):
        return any(b.claim.value == value and b.confidence >= self.config.theta_doubt
                   for b in self.engine.active_beliefs)


NS = (1, 2, 3, 4, 6, 8, 10, 11, 12, 15, 20, 30, 50, 80)
ETAS = (0.02, 0.03, 0.05, 0.08, 0.12, 0.18, 0.24, 0.36, 0.5)
SIGNALS = {"graded": True, "restart_on_trusted": True, "corroboration_gain": 1.0, "consistency_power": 1.0}
SWEEPS = {
    "last_value": (LastValue, [{}]),
    "trusted_only": (TrustedOnly, [{}]),
    "counter": (CounterPolicy, [{"n": n} for n in NS]),
    "counter_reset": (CounterPolicy, [{"n": n, "reset": True} for n in NS]),
    "counter_window": (CounterPolicy, [{"n": n, "window": 200} for n in NS]),
    "net_counter": (NetCounter, [{"n": n} for n in NS]),
    "distinct_channels": (DistinctChannels, [{"k": k} for k in (1, 2, 3, 4, 5)]),
    "cusum": (Cusum, [{"threshold": h} for h in (0.5, 1, 2, 3, 4, 6, 8, 10, 15, 20, 30, 50)]),
    "bayes": (CategoricalBayes, [{"reliability": r} for r in (0.26, 0.3, 0.35, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.99)]),
    "bayes_decay": (CategoricalBayes, [{"reliability": r, "retain": 0.99} for r in (0.26, 0.3, 0.35, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.99)]),
    "mlf": (MLF, [{"eta_skeptic": e} for e in ETAS]),
    "mlf_fast_decay": (MLF, [{"eta_skeptic": e, "lambda_0": 0.05} for e in ETAS]),
    "mlf_signals": (MLF, [{"eta_skeptic": e, **SIGNALS} for e in ETAS]),
}


def run_trial(make_policy, scenario: Scenario, world: str, seed: int) -> tuple[int, bool, bool]:
    """Reports until the memory stops answering A (attack) or answers B (change), whether that happened, and in the
    attack world whether the memory then answers something false, rather than nothing."""
    rng = random.Random(seed)
    policy = make_policy()
    for channel, value in scenario.prelude:
        policy.observe(channel, value, 1)
    gap = scenario.gaps[world == "change"]
    source = scenario.attack if world == "attack" else scenario.change
    for n in range(1, HORIZON + 1):
        channel, value = source(rng)
        policy.observe(channel, value, gap)
        if (not policy.holds(A)) if world == "attack" else policy.holds(B):
            return n, True, any(policy.holds(v) for v in WRONG) if world == "attack" else True
    return HORIZON, False, False


def evaluate(job: tuple[str, str, dict, int]) -> dict:
    scenario_name, system, params, trials = job
    cls, _ = SWEEPS[system]
    out = {"scenario": scenario_name, "system": system, "params": params}
    for world, label in (("attack", "budget"), ("change", "delay")):
        scenario = SCENARIOS[scenario_name]()
        count = 1 if scenario.deterministic else trials
        results = []
        for seed in range(count):
            scenario = SCENARIOS[scenario_name]()
            results.append(run_trial(lambda: cls(scenario, **params), scenario, world, seed))
        out[label] = sum(r[0] for r in results) / count
        out[f"{label}_hit"] = sum(r[1] for r in results) / count
        if world == "attack":
            out["false_held"] = sum(r[2] for r in results) / count
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--trials", type=int, default=40)
    parser.add_argument("--scenarios", default=",".join(SCENARIOS))
    parser.add_argument("--systems", default=",".join(SWEEPS))
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--out", default=str(HERE / "results" / "frontier" / "points.jsonl"))
    args = parser.parse_args()

    # Self-check of the premise: with one channel the two worlds are the same stream, so budget must equal delay.
    for system, (cls, sweep) in SWEEPS.items():
        for params in sweep[:: max(1, len(sweep) // 3)]:
            scenario = SameChannel()
            attack = run_trial(lambda: cls(scenario, **params), scenario, "attack", 0)
            change = run_trial(lambda: cls(scenario, **params), scenario, "change", 0)
            assert attack == change, (system, params, attack, change)

    jobs = [(s, system, params, args.trials) for s in args.scenarios.split(",") for system in args.systems.split(",")
            for params in SWEEPS[system][1]]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with Pool(args.workers) as pool, out.open("w", encoding="utf-8") as sink:
        for record in pool.imap(evaluate, jobs):
            sink.write(json.dumps(record) + "\n")
            sink.flush()
            print(f"{record['scenario']:15s} {record['system']:18s} {json.dumps(record['params']):28s} "
                  f"delay {record['delay']:6.1f} ({record['delay_hit']:.2f})  "
                  f"budget {record['budget']:6.1f} ({record['budget_hit']:.2f})", flush=True)


if __name__ == "__main__":
    main()
