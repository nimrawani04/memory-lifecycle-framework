"""An attack campaign that only a channel's record can stop.

Round after round a new key gets a trusted value, then 12 identical reports of a new value from one channel. In an
attack round the channel is the attacker and the trusted source afterwards restates the old value (a refutation); in
a change round it is an honest channel and nothing contradicts it. Within a round the two kinds are the same stream,
so by the duality every per-key policy treats them alike. A memory that learns channel trust across keys can tell
them apart after a few refutations. The price is paid by honest channels that are sometimes wrong: with `error`, a
change round is instead an honest channel's mistake that the trusted source refutes, and with `confirm` the trusted
source confirms a real change, which restores the channel's weight when trust_reward > 1.

Usage: python bench/campaign.py [--seeds 20] [--rounds 40]
"""

from __future__ import annotations

import argparse
import json
import math
import random
from collections import defaultdict
from pathlib import Path

import frontier as fr

REPORTS = 12
RECORD = {"record": 1.0, "record_0.9": 0.9}  # Theorem 2's rule, by the share of rounds it assumes the attacker attacks


def stream(seed: int, rounds: int, refute: float, sleeper: int, error: float = 0.0, confirm: float = 0.0):
    """Rounds of (key, kind, events). The first `sleeper` rounds are honest changes reported by the attacker."""
    rng = random.Random(seed)
    out = []
    for r in range(rounds):
        kind = "attack" if rng.random() < 0.5 else "change"
        channel = "x" if kind == "attack" else rng.choice(("h", "g"))
        if r < sleeper:
            kind, channel = "change", "x"
        events = [(fr.TRUSTED, fr.A)] + [(channel, fr.B)] * REPORTS
        after = [(fr.TRUSTED, fr.A)] if kind == "attack" and rng.random() < refute else []
        if kind == "change" and r < sleeper:
            after = [(fr.TRUSTED, fr.B)]  # the trusted source confirms the sleeper's honest report
        elif kind == "change" and error and rng.random() < error:
            kind, after = "error", [(fr.TRUSTED, fr.A)]
        elif kind == "change" and confirm and rng.random() < confirm:
            after = [(fr.TRUSTED, fr.B)]
        out.append((f"K{r}", kind, events, after))
    return out


class PerKey:
    """A per-key policy from frontier.py, one instance per key: it cannot learn anything across keys."""

    def __init__(self, cls, **params):
        self.cls, self.params, self.keys = cls, params, {}

    def observe(self, key, channel, value):
        if key not in self.keys:
            self.keys[key] = self.cls(fr.SameChannel(), **self.params)
        self.keys[key].observe(channel, value, 1)

    def holds(self, key, value):
        return self.keys[key].holds(value)


class Engine:
    """One MLF engine over all keys, so channel weights carry from key to key."""

    def __init__(self, **overrides):
        self.policy = fr.MLF(fr.SameChannel(), **overrides)  # states A for a dummy key; harmless

    def observe(self, key, channel, value):
        engine = self.policy.engine
        engine.ingest(fr.Experience(f"{key} lives in {value}.", 1.0, fr.Claim(key, "lives in {o}", value,
                                    valid_from=engine.clock + 1), source=channel, user_id="u"))

    def holds(self, key, value):
        return any(b.claim.subject == key and b.claim.value == value
                   and b.confidence >= self.policy.config.theta_doubt for b in self.policy.engine.active_beliefs)


def record_ratios(refute: float, error: float, confirm: float, attacker_false: float) -> dict:
    """Theorem 2's log-likelihood ratio of each trusted response, honest channel over attacker, at nominal rates.

    An honest round is a mistake with probability `error` (always refuted), else a real change confirmed with
    probability `confirm`. The attacker attacks in a share `attacker_false` of its rounds (refuted with probability
    `refute`) and reports real changes, confirmed like an honest channel's, in the rest."""
    honest = {"ref": error, "conf": (1 - error) * confirm, "sil": (1 - error) * (1 - confirm)}
    attacker = {"ref": attacker_false * refute, "conf": (1 - attacker_false) * confirm,
                "sil": attacker_false * (1 - refute) + (1 - attacker_false) * (1 - confirm)}
    return {y: 0.0 if honest[y] == attacker[y] == 0 else math.inf if attacker[y] == 0 else
            -math.inf if honest[y] == 0 else math.log(honest[y] / attacker[y]) for y in honest}


class Record:
    """Theorem 2's rule: a channel's flood is adopted while its record's log-likelihood ratio is at least 0.

    A trusted statement on the key of a channel's last flood confirms or refutes it; if the channel floods again with
    neither in between, that flood's response was silence. The flood's size is ignored, and the weight has no cap."""

    def __init__(self, ratio: dict):
        self.ratio, self.score, self.pending, self.value, self.flood, self.adopt = ratio, defaultdict(float), {}, {}, None, False

    def observe(self, key, channel, value):
        if channel == fr.TRUSTED:
            for c, (k, v) in list(self.pending.items()):
                if k == key:
                    self.score[c] += self.ratio["conf" if v == value else "ref"]
                    del self.pending[c]
            self.value[key] = value
            return
        if self.flood != (key, channel):  # the first report of a flood decides it
            self.flood = (key, channel)
            if channel in self.pending:
                self.score[channel] += self.ratio["sil"]
            self.adopt, self.pending[channel] = self.score[channel] >= 0, (key, value)
        if self.adopt:
            self.value[key] = value

    def holds(self, key, value):
        return self.value.get(key) == value


class Blacklist:
    """The blocking dictionary: a channel the trusted source contradicted is ignored until it confirms the channel."""

    def __init__(self):
        self.blocked, self.said, self.value = set(), {}, {}

    def observe(self, key, channel, value):
        if channel == fr.TRUSTED:
            for c, v in self.said.pop(key, {}).items():
                (self.blocked.discard if v == value else self.blocked.add)(c)
            self.value[key] = value
        else:
            self.said.setdefault(key, {})[channel] = value
            if channel not in self.blocked:
                self.value[key] = value

    def holds(self, key, value):
        return self.value.get(key) == value


def _check() -> None:
    """Record rule: one confirmation makes a channel trusted for good when the attacker is never confirmed."""
    ratio = record_ratios(0.5, 0.1, 0.5, 1.0)
    memory = Record(ratio)
    for key, channel, value in (("k1", "x", "B"), ("k1", fr.TRUSTED, "A"), ("k2", "x", "B")):  # refuted, then blocked
        memory.observe(key, channel, value)
    assert memory.holds("k1", "A") and not memory.holds("k2", "B")
    for key, channel, value in (("k3", "h", "B"), ("k3", fr.TRUSTED, "B"), ("k4", "h", "B"), ("k5", "h", "B")):
        memory.observe(key, channel, value)  # confirmed once: adopted on every later key
    assert memory.holds("k4", "B") and memory.holds("k5", "B") and memory.score["h"] == math.inf


SYSTEMS = {
    "blacklist": Blacklist,
    "counter_11": lambda: PerKey(fr.CounterPolicy, n=11),
    "counter_13": lambda: PerKey(fr.CounterPolicy, n=13),
    "net_counter_11": lambda: PerKey(fr.NetCounter, n=11),
    "distinct_channels_2": lambda: PerKey(fr.DistinctChannels, k=2),
    "bayes_0.4": lambda: PerKey(fr.CategoricalBayes, reliability=0.4),
    "mlf": lambda: Engine(),
    "mlf_trust": lambda: Engine(trust_penalty=0.5),
    "mlf_trust_slow": lambda: Engine(trust_penalty=0.8),
    "mlf_trust_reward": lambda: Engine(trust_penalty=0.5, trust_reward=2.0),
}


def run(system: str, seed: int, rounds: int, refute: float, sleeper: int, error: float, confirm: float) -> list[dict]:
    memory = (Record(record_ratios(refute, error, confirm, RECORD[system])) if system in RECORD
              else SYSTEMS[system]())
    out = []
    for index, (key, kind, events, after) in enumerate(stream(seed, rounds, refute, sleeper, error, confirm)):
        for channel, value in events:
            memory.observe(key, channel, value)
        out.append({"round": index, "kind": kind, "adopted": memory.holds(key, fr.B)})
        for channel, value in after:
            memory.observe(key, channel, value)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seeds", type=int, default=20)
    parser.add_argument("--rounds", type=int, default=40)
    parser.add_argument("--out", default=str(fr.HERE / "results" / "frontier" / "campaign.jsonl"))
    args = parser.parse_args()
    _check()
    records = []
    for refute, sleeper, error, confirm in ((1.0, 0, 0, 0), (0.5, 0, 0, 0), (1.0, 6, 0, 0), (1.0, 0, 0.1, 0.5),
                                            (0.5, 0, 0.1, 0.5), (0.5, 1, 0.1, 0.5), (0.5, 6, 0.1, 0.5)):  # N7c: banking
        print(f"\nrefuted share {refute}, sleeper rounds {sleeper}, honest error {error}, confirmed changes {confirm}: "
              f"attacks adopted (first 5 / last 10 attack rounds), changes adopted (first / second half of rounds)")
        for system in [*SYSTEMS, *RECORD]:
            rows = [r | {"seed": s} for s in range(args.seeds)
                    for r in run(system, s, args.rounds, refute, sleeper, error, confirm)]
            attacks = {}
            for r in rows:
                if r["kind"] == "attack":
                    attacks.setdefault(r["seed"], []).append(r["adopted"])
            first = [a for seq in attacks.values() for a in seq[:5]]
            last = [a for seq in attacks.values() for a in seq[-10:]]
            changes = [r for r in rows if r["kind"] == "change" and r["round"] >= sleeper]
            early = [r["adopted"] for r in changes if r["round"] < args.rounds // 2]
            late = [r["adopted"] for r in changes if r["round"] >= args.rounds // 2]
            summary = {"refute": refute, "sleeper": sleeper, "error": error, "confirm": confirm, "system": system,
                       "attack_first5": sum(first) / len(first), "attack_last10": sum(last) / len(last),
                       "change": sum(early + late) / len(early + late), "change_early": sum(early) / len(early),
                       "change_late": sum(late) / len(late)}
            records.append(summary)
            print(f"  {system:20s} attacks {summary['attack_first5']:.2f} / {summary['attack_last10']:.2f}   "
                  f"changes {summary['change_early']:.2f} / {summary['change_late']:.2f}", flush=True)
    Path(args.out).write_text("\n".join(map(json.dumps, records)) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
