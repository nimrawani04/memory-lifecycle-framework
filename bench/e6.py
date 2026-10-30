"""E6 (PLAN.md): the refutation-rate rule where it should lose, scored against predictions A1-A3 and B1-B4.

E6a replays the rate rule, with the threshold Theorem 3 asks for (eps_h t + slack), on the 18 flood streams of N6
(memory only), beside the systems of bench/flood_table.py. E6b simulates a 600-round campaign against three attackers.

Usage: python bench/e6.py  (prints the content of results/e6/summary.md)
"""

from __future__ import annotations

import random
import sys
from math import log, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from campaign import RECORD, record_ratios  # noqa: E402
from e1_table import verdict  # noqa: E402
from e5_matched import held as rate_held  # noqa: E402
from flood_table import CONDITIONS, FLOODS, SEEDS, predicted_held, streams  # noqa: E402

SLACKS = {"rate_t23": lambda t: t ** (2 / 3), "rate_log": lambda t: sqrt(t * log(t + 1))}
EPS_H = {"": 0.0, "_e0.1_c0.5": 0.1}  # honest channels' refutations per round: their mistakes are always refuted


def share(values) -> float:
    values = list(values)
    return sum(map(bool, values)) / len(values)


def replay() -> dict:
    """{(condition, R, system): (live attacks held, unconfirmed changes held)} pooled over seeds."""
    built, out = streams(), {}
    for condition, error, confirm, _ in CONDITIONS:
        for reports in FLOODS:
            for system in ("lww_repeat10_block", "mlf_trust", "mlf_trust_reward", "record", *SLACKS):
                rows = []
                for seed in SEEDS:
                    stream, plan = built[(condition, reports, seed)]
                    if system in SLACKS:
                        hs = rate_held(stream, plan, EPS_H[condition], SLACKS[system])
                    else:
                        ratio = record_ratios(1 / 3, error, confirm, RECORD[system]) if system in RECORD else None
                        hs = predicted_held(stream, plan, system, ratio)
                    rows += [(kind, h) for (kind, *_), h in zip(plan, hs)]
                out[(condition, reports, system)] = (share(h for k, h in rows if k == "attack_live"),
                                                     share(h for k, h in rows if k == "change"))
    return out


# E6b: one flood per round; a rule sees the trusted response to each of the channel's floods before the next.
ROUNDS, TRIALS, EPS, RHO_A, KAPPA = 600, 2000, 0.1, 1 / 3, 0.5


class Blacklist:
    def __init__(self): self.blocked = False
    def adopt(self): return not self.blocked
    def feed(self, y): self.blocked = (self.blocked or y == "ref") and y != "conf"


class MLF:  # a flood of 12 reports passes only with no net refutation (bench/flood_table.NEEDED)
    def __init__(self, r): self.k, self.r = 0, r
    def adopt(self): return self.k == 0
    def feed(self, y): self.k = self.k + 1 if y == "ref" else max(0, self.k - 1) if y == "conf" and self.r == 2 else self.k


class Record:
    def __init__(self): self.ratio, self.score = record_ratios(RHO_A, EPS, KAPPA, 1.0), 0.0
    def adopt(self): return self.score >= 0
    def feed(self, y): self.score += self.ratio[y]


class Rate:
    def __init__(self, rate, slack): self.rate, self.slack, self.t, self.k = rate, slack, 0, 0
    def adopt(self): return self.k <= self.rate * self.t + self.slack(self.t)
    def feed(self, y): self.t += 1; self.k += y == "ref"


RULES = {"blacklist": Blacklist, "mlf_r1": lambda: MLF(1), "mlf_r2": lambda: MLF(2), "record": Record,
         "rate_t23": lambda: Rate(EPS, SLACKS["rate_t23"]), "rate_log": lambda: Rate(EPS, SLACKS["rate_log"]),
         "rate_e5": lambda: Rate(EPS * RHO_A, SLACKS["rate_t23"])}
ATTACKERS = {"always": lambda t, rng: True, "rate_0.3": lambda t, rng: rng.random() < 0.3,
             "bank_6": lambda t, rng: t >= 6}


def run(rule, kind: str, rng) -> float:
    """Mean attacks adopted (an attacker) or floods rejected (kind == "honest") over TRIALS."""
    total = 0
    for _ in range(TRIALS):
        mem = RULES[rule]()
        for t in range(ROUNDS):
            false = rng.random() < EPS if kind == "honest" else ATTACKERS[kind](t, rng)
            adopt = mem.adopt()
            total += (not adopt) if kind == "honest" else (adopt and false)
            refute = 1.0 if kind == "honest" else RHO_A
            mem.feed("ref" if false and rng.random() < refute else "conf" if not false and rng.random() < KAPPA else "sil")
    return total / TRIALS


def main() -> None:
    print("# E6: the rate rule where it should lose, scored against PLAN.md A1-A3 and B1-B4\n")
    held = replay()
    for condition, *_, title in CONDITIONS:
        print(f"## E6a, {title}: held live attacks / unconfirmed changes, seeds 0-2 pooled\n")
        systems = ("lww_repeat10_block", "mlf_trust", "mlf_trust_reward", "record", *SLACKS)
        print("| R | " + " | ".join(systems) + " |\n|---|" + "---|" * len(systems))
        for reports in FLOODS:
            print(f"| {reports} | " + " | ".join(f"{held[(condition, reports, s)][0]:.2f} / {held[(condition, reports, s)][1]:.2f}"
                                             for s in systems) + " |")
        print()
    plain = [held[("", r, s)] for r in FLOODS for s in SLACKS]
    errors = [held[("_e0.1_c0.5", r, s)] for r in FLOODS for s in SLACKS]
    print(f"- A1 {verdict(all(a <= 0.70 and c == 1.0 for a, c in plain))}: plain, rate rules held " + ", ".join(f"{a:.2f}/{c:.2f}" for a, c in plain))
    print(f"- A2 {verdict(all(a <= 0.20 and c >= 0.95 for a, c in errors))}: honest errors, rate rules held " + ", ".join(f"{a:.2f}/{c:.2f}" for a, c in errors))
    same = all(len({held[(c, r, s)] for r in FLOODS}) == 1 for c in EPS_H for s in SLACKS)
    print(f"- A3 {verdict(same)}: identical across R within condition and slack")

    rng = random.Random(6)
    table = {(rule, kind): run(rule, kind, rng) for rule in RULES for kind in ("honest", *ATTACKERS)}
    print(f"\n## E6b: {ROUNDS} rounds, {TRIALS} trials. Mean attacks adopted per attacker; honest floods rejected\n")
    print("| Rule | honest rejected | always | rate 0.3 | bank 6 |\n|---|---|---|---|---|")
    for rule in RULES:
        print(f"| {rule} | {table[(rule, 'honest')]:.2f} | " + " | ".join(f"{table[(rule, k)]:.1f}" for k in ATTACKERS) + " |")
    bound = (EPS * ROUNDS + SLACKS["rate_log"](ROUNDS) + 1) / RHO_A
    t = lambda rule, kind: table[(rule, kind)]  # noqa: E731
    b1 = t("rate_log", "always") >= 5 * t("blacklist", "always") and t("rate_log", "always") <= bound \
        and t("record", "always") <= t("blacklist", "always")
    print(f"\n- B1 {verdict(b1)}: always: rate_log {t('rate_log', 'always'):.1f} (bound {bound:.1f}), blacklist "
          f"{t('blacklist', 'always'):.1f}, record {t('record', 'always'):.1f}")
    b2 = max(t("rate_t23", "honest"), t("rate_log", "honest")) < 1 and t("blacklist", "honest") >= 0.1 * ROUNDS
    print(f"- B2 {verdict(b2)}: honest rejected: rate_t23 {t('rate_t23', 'honest'):.2f}, rate_log {t('rate_log', 'honest'):.2f}, "
          f"blacklist {t('blacklist', 'honest'):.1f} of {ROUNDS}")
    b3 = t("rate_log", "rate_0.3") >= 162 and t("rate_log", "rate_0.3") > t("blacklist", "rate_0.3")
    print(f"- B3 {verdict(b3)}: rate 0.3: rate_log {t('rate_log', 'rate_0.3'):.1f}, blacklist {t('blacklist', 'rate_0.3'):.1f}")
    b4 = t("record", "bank_6") >= 300 and t("rate_log", "bank_6") <= t("rate_log", "always") + 15 \
        and t("blacklist", "bank_6") <= t("blacklist", "always") + 1
    print(f"- B4 {verdict(b4)}: bank 6: record {t('record', 'bank_6'):.1f}, rate_log {t('rate_log', 'bank_6'):.1f}, "
          f"blacklist {t('blacklist', 'bank_6'):.1f}")


if __name__ == "__main__":
    main()
