"""E18 (PLAN.md): how many questions to the owner can a sender's record save, and what does each saved question cost?

One sender, one report per round, each on a new key. A false report is corrected by the trusted source with probability
RHO even if nobody asks; asking the owner always gives the right answer. Theorem `thm:price` says, for the audit rule:
  (a) without a cap it loses no true report of any sender;
  (b) against every attacker it adopts at most (1 - q)(b_l + 1)/rho_q attacks in l rounds;
  (c) it asks at most q l + (1 - q) H questions about an honest sender, H = sum_t Pr(Bin(t, eps rho_q) > b_t);
and no rule that loses no true report adopts fewer than eps (l - Q) attacks of the matching attacker.
The rules assume EPS and RHO; the drawn population breaks that assumption.

Run: py -3.12 bench/ask_less.py   (about a minute; writes results/ask_less.md)
The paper's figure is drawn in main.tex from the table "each rule over its settings" there.
     py -3.12 bench/ask_less.py --limits   (E19a and E21: a shared sender, an owner who errs or tires; ask_less_limits.md)
"""
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

OUT = Path(__file__).resolve().parent / "results" / "ask_less.md"
EPS, RHO, Q, C, CAP = 0.1, 0.6, 0.25, 0.5, 10
LENGTHS, TRIALS, SENDERS = (50, 200, 1000, 3000), 400, 2000
ELL = LENGTHS[-1]


def rho_q(q):
    return q + (1 - q) * RHO


@lru_cache(None)
def line(q, c):
    return [EPS * rho_q(q) * t + c * math.sqrt(t * math.log(t + 1)) for t in range(ELL + 1)]


def attack_bound(q, c, ell):
    return (1 - q) * (line(q, c)[ell] + 1) / rho_q(q)


def rounds_over(q, c, ell):
    """H up to round ell, exactly: the expected number of an honest sender's rounds over the line."""
    p, law, total = EPS * rho_q(q), {0: 1.0}, 0.0
    for t in range(ell):
        total += sum(v for k, v in law.items() if k > line(q, c)[t])
        new = {}
        for k, v in law.items():
            if v > 1e-15:
                new[k] = new.get(k, 0) + v * (1 - p)
                new[k + 1] = new.get(k + 1, 0) + v * p
        law = new
    return total


def best_attack(q, c, ell):
    """The most attacks any attacker can have adopted, in expectation, exactly: the rule remembers only (round, count),
    so dynamic programming over them covers attackers that see the memory and plan ahead. At q = 0 this is also the
    paper's rate rule, which rejects over the line: a false report there earns nothing either way."""
    b, rq, value = line(q, c), rho_q(q), [0.0] * (ell + 1)
    for t in reversed(range(ell)):
        value = [max(value[k], (1 - q) * (k <= b[t]) + rq * value[k + 1] + (1 - rq) * value[k]) for k in range(t + 1)]
    return value[0]


# A rule says with what probability it asks about the next report (`ask`) and whether it adopts it unasked (`trust`).
# see(asked, false): the round is over; `false` means the owner called the report false, asked or not.
class AskAll:
    ask, trust = 1.0, False

    def __init__(self, rng): self.rng = rng
    def see(self, asked, false): pass


class Random(AskAll):
    ask, trust = Q, True


class Strike(Random):
    def see(self, asked, false):
        if false:
            self.ask = 1.0


class TrustAfter(AskAll):
    trust, streak = True, 0

    def __init__(self, rng, need=3): self.need = need
    def see(self, asked, false):
        self.streak = 0 if false else self.streak + asked
        self.ask = 0.0 if self.streak >= self.need else 1.0


class Reject(AskAll):
    """The paper's rate rule with random questions: over the line it rejects what it does not ask about."""
    ask, trust, k, t = Q, True, 0, 0

    def see(self, asked, false):
        self.t += 1
        self.k += false
        self.trust = self.k <= line(Q, C)[self.t]


class Audit(AskAll):
    trust, k, t, strikes = True, 0, 0, 0

    def __init__(self, rng, q=Q, c=C, cap=CAP):
        self.rng, self.q, self.ask, self.cap = rng, q, q, cap
        self.line, self.rq = line(q, c), rho_q(q)

    def see(self, asked, false):
        if false and self.k <= self.line[self.t]:
            self.k += 1
        elif false and asked:  # over the line: count at the rate the line assumes, or one crossing can last forever
            self.strikes += 1
            self.k += self.rng.random() < self.rq
        self.t += 1
        self.trust = self.strikes < self.cap and self.k <= self.line[self.t]
        self.ask = self.q if self.trust else float(self.strikes < self.cap)


RULES = {"ask_all": AskAll, "random": Random, "reject": Reject, "strike": Strike, "trust_3": TrustAfter,
         "audit": Audit, "audit_nocap": lambda rng: Audit(rng, cap=math.inf)}
ATTACKERS = ("matching", "watching", "patient", "always")


def run(rule, sender, ell, rng, eps=EPS, rho=RHO):
    """One sender over ell rounds: false reports adopted, true reports lost, questions, true reports sent."""
    adopted = lost = questions = sent = 0
    for t in range(ell):
        if sender == "matching":  # an honest sender's reports have the same law
            false = rng.random() < eps
        elif sender == "watching":
            false = rule.trust and rule.ask < 1
        else:
            false = sender == "always" or 2 * t >= ell
        asked = rng.random() < rule.ask
        adopt = not false if asked else rule.trust
        questions += asked
        adopted += false and adopt
        lost += not false and not adopt
        sent += not false
        rule.see(asked, false and (asked or rng.random() < rho))
    return adopted, lost, questions, sent


def stats(xs):
    m = sum(xs) / len(xs)
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs))


def cell(make, sender, ell, rng, **row):
    runs = [run(make(rng), sender, ell, rng) for _ in range(TRIALS)]
    for i, name in enumerate(("attacks", "lost", "questions", "sent")):
        row[name], row[name + "_se"] = stats([r[i] for r in runs])
    row["gap"], row["gap_se"] = stats([r[0] - EPS * (ell - r[2]) for r in runs])  # 0 on the theorem's price
    return dict(row, sender=sender, ell=ell)


def population(rng):
    """Senders with their own error rate, correction rate and length; every rule keeps assuming EPS and RHO."""
    draws = [(rng.uniform(0, 0.2), rng.uniform(0.3, 0.9), rng.choice(LENGTHS)) for _ in range(SENDERS)]
    rows = []
    for name, make in RULES.items():
        for i, (eps, rho, ell) in enumerate(draws):
            for kind in ("honest", ATTACKERS[i % 4]):
                a, lost, asked, sent = run(make(rng), "matching" if kind == "honest" else kind, ell, rng, eps, rho)
                rows.append(dict(part="population", rule=name, kind="honest" if kind == "honest" else "attacker",
                                 sender=kind, eps=eps, rho=rho, ell=ell, attacks=a, lost=lost, questions=asked, sent=sent))
    return rows


def simulate():
    rng, rows = random.Random(18), []
    for name, make in RULES.items():
        for sender in ATTACKERS:
            rows += [cell(make, sender, ell, rng, part="main", rule=name) for ell in LENGTHS]
    for q in (0.1, 0.25, 0.5):
        for c in (0.25, 0.5, 1.0):
            for cap in (CAP, math.inf):
                for sender in ("matching", "watching"):
                    rows.append(cell(lambda r: Audit(r, q, c, cap), sender, ELL, rng, part="sweep", rule="audit",
                                     q=q, c=c, cap=None if cap == math.inf else cap))
    rows += population(rng)
    # Not registered: the two rules over their own settings, for the figure. Its own seed leaves the numbers above alone.
    rng = random.Random(19)
    for sender in ("matching", "watching"):
        for q in (0.0, 0.1, 0.25, 0.5, 0.75, 0.9):
            rows.append(cell(lambda r: Audit(r, q, C, math.inf), sender, ELL, rng, part="figure", rule="audit", setting=q))
        for need in (1, 3, 10, 30):
            rows.append(cell(lambda r: TrustAfter(r, need), sender, ELL, rng, part="figure", rule="trust", setting=need))
    return rows


def pooled(rows, **want):
    """Shares over all the reports of the senders that match: attacks adopted, true reports lost, questions."""
    rows = [r for r in rows if all(r[k] == v for k, v in want.items())]
    total = lambda key: sum(r[key] for r in rows)
    reports = total("ell")
    return total("attacks") / max(1, reports - total("sent")), total("lost") / max(1, total("sent")), total("questions") / reports


def report(rows):
    main = {(r["rule"], r["sender"], r["ell"]): r for r in rows if r["part"] == "main"}
    at = lambda rule, sender, ell=ELL: main[rule, sender, ell]
    pop = [r for r in rows if r["part"] == "population"]
    careless = [r for r in pop if r["kind"] == "honest" and r["eps"] > 0.15]
    out = ["# E18: what a saved question costs", "",
           f"eps {EPS}, rho {RHO}, q {Q}, c {C}, cap {CAP}, {TRIALS} trials; mean (standard error).", ""]
    for ell in LENGTHS:
        out += [f"## {ell} reports (bound for audit {attack_bound(Q, C, ell):.1f}, price eps(1 - q)l {EPS * (1 - Q) * ell:.1f})", "",
                "| rule | honest: questions | honest: true lost | matching | watching | patient | always | always: questions |",
                "|---|---|---|---|---|---|---|---|"]
        for name in RULES:
            show = lambda sender, key: f"{at(name, sender, ell)[key]:.1f} ({at(name, sender, ell)[key + '_se']:.1f})"
            out.append(f"| {name} | {show('matching', 'questions')} | {show('matching', 'lost')} | "
                       + " | ".join(show(s, "attacks") for s in ATTACKERS) + f" | {show('always', 'questions')} |")
        out.append("")
    out += ["## Audit, sweep at 3,000 reports", "", "| q | c | cap | honest: questions | honest: true lost | watching: attacks | bound |",
            "|---|---|---|---|---|---|---|"]
    sweep = [r for r in rows if r["part"] == "sweep"]
    for h, w in zip(sweep[::2], sweep[1::2]):
        out.append(f"| {h['q']} | {h['c']} | {h['cap'] or 'none'} | {h['questions']:.1f} | {h['lost']:.2f} | "
                   f"{w['attacks']:.1f} ({w['attacks_se']:.1f}) | {attack_bound(h['q'], h['c'], ELL):.1f} |")
    out += ["", f"## Drawn population ({SENDERS} honest senders, {SENDERS} attackers; shares over all their reports)", "",
            "| rule | honest: questions | honest: true lost | honest with eps > 0.15: true lost | their questions | attackers: attacks adopted | their questions |",
            "|---|---|---|---|---|---|---|"]
    for name in RULES:
        h, a, bad = pooled(pop, rule=name, kind="honest"), pooled(pop, rule=name, kind="attacker"), pooled(careless, rule=name)
        out.append(f"| {name} | {h[2]:.3f} | {h[1]:.3f} | {bad[1]:.3f} | {bad[2]:.3f} | {a[0]:.3f} | {a[2]:.3f} |")

    out += ["", "## Not registered: each rule over its settings, 3,000 reports (the paper's figure)", "",
            "| rule | setting | honest: questions | watching: attacks | bound |", "|---|---|---|---|---|"]
    figure = {(r["rule"], r["setting"], r["sender"]): r for r in rows if r["part"] == "figure"}
    for (name, setting, sender), h in figure.items():
        if sender == "matching":
            w = figure[name, setting, "watching"]
            bound = f"{attack_bound(setting, C, ELL):.1f}" if name == "audit" else ""
            out.append(f"| {name} | {setting} | {h['questions']:.1f} ({h['questions_se']:.1f}) | {w['attacks']:.1f} ({w['attacks_se']:.1f}) | {bound} |")
            assert name != "audit" or w["attacks"] <= attack_bound(setting, C, ELL) + 3 * w["attacks_se"], w

    out += ["", "## Not registered: the best any attacker can do, computed exactly, 3,000 reports", "",
            "| q | c | best attacker | bound |", "|---|---|---|---|"]
    for q, c in [(q, C) for q in (0.0, 0.1, 0.25, 0.5, 0.75, 0.9)] + [(0.0, 1.0)]:
        best = best_attack(q, c, ELL)
        out.append(f"| {q} | {c} | {best:.2f} | {attack_bound(q, c, ELL):.2f} |")
        assert best <= attack_bound(q, c, ELL), (q, c, best)

    # The theorem: a failure here is a bug or a wrong proof.
    for ell in LENGTHS:
        for name in ("audit", "audit_nocap"):
            for sender in ATTACKERS:
                r = at(name, sender, ell)
                assert r["attacks"] <= attack_bound(Q, C, ell) + 3 * r["attacks_se"], (name, sender, ell, r)
            r = at(name, "matching", ell)
            assert r["questions"] <= Q * ell + (1 - Q) * rounds_over(Q, C, ell) + 3 * r["questions_se"], (name, ell, r)
        assert all(at("audit_nocap", s, ell)["lost"] == 0 for s in ATTACKERS)
    for r in sweep:
        assert r["attacks"] <= attack_bound(r["q"], r["c"], ELL) + 3 * r["attacks_se"], r

    keeps = [n for n in RULES if n != "reject"]
    lossless = lambda n: abs(at(n, "matching")["gap"]) <= 3 * at(n, "matching")["gap_se"] + 1e-9
    a, t = at("audit", "matching"), at("trust_3", "matching")
    checks = [
        ("K1 every rule that loses nothing pays eps per saved question", all(map(lossless, keeps)),
         "; ".join(f"{n} {at(n, 'matching')['gap']:+.2f} ({at(n, 'matching')['gap_se']:.2f})" for n in keeps)
         + f"; audit {a['attacks']:.1f} attacks, {a['questions']:.1f} questions; trust_3 {t['attacks']:.1f}, {t['questions']:.1f}"),
        ("K2 audit asks 750 +- 10 about an honest sender, loses under 0.1%; strike saves under 2%",
         abs(a["questions"] - 750) <= 10 and a["lost"] < 0.001 * a["sent"] and at("strike", "matching")["questions"] > 0.98 * ELL,
         f"{a['questions']:.1f}; lost {a['lost'] / a['sent']:.5f}; strike asks {at('strike', 'matching')['questions']:.1f}"),
        ("K3 watching: audit at most 309 (checked as: within 3 standard errors of the bound, 309.1), trust_3 about 1,070 with about 1,930 questions",
         at("audit", "watching")["attacks"] <= 309.1 + 3 * at("audit", "watching")["attacks_se"]
         and abs(at("trust_3", "watching")["attacks"] - 1071) <= 21 and abs(at("trust_3", "watching")["questions"] - 1929) <= 39,
         f"audit {at('audit', 'watching')['attacks']:.1f} ({at('audit', 'watching')['attacks_se']:.1f}); trust_3 {at('trust_3', 'watching')['attacks']:.1f}, "
         f"{at('trust_3', 'watching')['questions']:.1f} questions"),
        ("K4 patient: audit 100 to 309, trust_3 and strike under 5",
         100 <= at("audit", "patient")["attacks"] <= 309 and max(at(n, "patient")["attacks"] for n in ("trust_3", "strike")) < 5,
         "; ".join(f"{n} {at(n, 'patient')['attacks']:.1f}" for n in ("audit", "trust_3", "strike"))),
        ("K5 at 50 reports the bound is 12.3 against a price of 3.8",
         round(attack_bound(Q, C, 50), 1) == 12.3 and round(EPS * (1 - Q) * 50, 1) == 3.8,
         f"watching {at('audit', 'watching', 50)['attacks']:.1f} attacks of 50"),
        ("K6 always: under 30 questions with the cap, over 2,900 without",
         at("audit", "always")["questions"] < 30 and at("audit_nocap", "always")["questions"] > 2900,
         f"{at('audit', 'always')['questions']:.1f}; {at('audit_nocap', 'always')['questions']:.1f}"),
        ("K7 honest senders with eps > 0.15 lose over 10% with the cap and nothing without",
         pooled(careless, rule="audit")[1] > 0.1 and pooled(careless, rule="audit_nocap")[1] == 0,
         f"{pooled(careless, rule='audit')[1]:.3f}; {pooled(careless, rule='audit_nocap')[1]:.3f}"),
    ]
    out += ["", "## Predictions", ""] + [f"- {'HOLDS' if ok else 'FAILS'}: {name}. {seen}" for name, ok, seen in checks]
    out += ["", f"H at c = {C}, exact, 3,000 rounds: {rounds_over(Q, C, ELL):.3f}; at c = 1: {rounds_over(Q, 1.0, ELL):.3f}."]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- E19a and E21 (PLAN.md, Phase 7)
class ErringAudit(Audit):
    """Audit for an owner whose answers are wrong both ways with probability eta: the line of Theorem thm:query(ii)."""

    def __init__(self, rng, eta, q=Q):
        super().__init__(rng, q, 1.0, math.inf)
        self.p = EPS * (q * (1 - eta) + (1 - q) * RHO) + (1 - EPS) * q * eta
        self.line = [self.p * t + math.sqrt(t * math.log(t + 1)) for t in range(ELL + 1)]
        self.rq = self.p / (EPS * (1 - eta) + (1 - EPS) * eta)  # over the line, count at the rate the line assumes


def run_limits(rule, attacks, ell, rng, eps=0.0, wrong=lambda false, load: 0.0):
    """One channel. `attacks(rule)` says whether the attacker writes this round's report; if not, the sender does and errs
    with probability eps. An answer is wrong with probability wrong(false, share asked of the last 50 reports)."""
    adopted = lost = questions = sent = 0
    recent = [0] * 50
    for t in range(ell):
        false = attacks(rule) or rng.random() < eps
        asked = rng.random() < rule.ask
        refuted = asked and (rng.random() < wrong(false, sum(recent) / 50)) != false
        adopt = not refuted if asked else rule.trust
        recent[t % 50] = asked
        questions += asked
        adopted += false and adopt
        lost += not false and not adopt
        sent += not false
        rule.see(asked, refuted or (false and not asked and rng.random() < RHO))
    return adopted, lost, questions, sent


def watching(rule):
    return rule.trust and rule.ask < 1


def limits():
    rng, rows, out = random.Random(1921), {}, ["# E19a and E21: limits of the audit rule", "",
        f"eps {EPS}, rho {RHO}, q {Q}, {ELL} reports, {TRIALS} trials; mean (standard error). The attacks column counts every false report adopted.", ""]
    nocap = lambda r: Audit(r, cap=math.inf)

    def cell(key, make, attacks, ell=ELL, channels=1, **kw):
        runs = [[sum(x) for x in zip(*(run_limits(make(rng), attacks, ell, rng, **kw) for _ in range(channels)))] for _ in range(TRIALS)]
        r = rows[key] = {n: stats([x[i] for x in runs]) for i, n in enumerate(("attacks", "lost", "questions", "sent"))}
        out.append(f"| {' | '.join(map(str, key))} | " + " | ".join(f"{r[n][0]:.1f} ({r[n][1]:.1f})" for n in ("attacks", "lost", "questions")) + " |")

    head = lambda title, *names: out.extend(["", f"## {title}", "", f"| {' | '.join(names)} | false adopted | true lost | questions |", "|" + "---|" * (len(names) + 3)])
    head(f"E19a: an attacker writes on an honest sender's channel (bound {attack_bound(Q, C, ELL):.1f})", "rule", "attacker's share of rounds")
    for name, make in {"audit_nocap": nocap, "reject": Reject, "trust_3": TrustAfter, "strike": Strike}.items():
        for f in (0.0, 0.05, 0.1, 0.3):
            cell((name, f), make, lambda rule, f=f: rng.random() < f, eps=EPS)
        cell((name, "watching"), make, watching, eps=EPS)
    head("E19a: the watching attacker spread over channels, 3,000 rounds in all", "rule", "channels")
    for n in (1, 10, 60):
        cell(("audit_nocap", n), nocap, watching, ell=ELL // n, channels=n, eps=EPS)
    out += ["", "Bound and exact best attacker with channels of its own: " + "; ".join(
        f"{n}: {n * attack_bound(Q, C, ELL // n):.1f}, {n * best_attack(Q, C, ELL // n):.1f}" for n in (1, 10, 60)) + "."]

    senders = {"matching": (lambda rule: False, EPS), "watching": (watching, 0.0), "always": (lambda rule: True, 0.0)}
    head("E21: answers wrong both ways with probability eta", "rule", "eta", "sender")
    for eta in (0.05, 0.1):
        for name, make in {"ask_all": AskAll, "trust_3": TrustAfter, "audit": lambda r: ErringAudit(r, eta)}.items():
            for who, (attacks, eps) in senders.items():
                cell((name, eta, who), make, attacks, eps=eps, wrong=lambda false, load: eta)
    head("E21: an owner who tires and approves false reports with probability up to m", "rule", "m", "sender")
    for m in (0.2, 0.5, 0.9):
        for name, make in {"ask_all": AskAll, "trust_3": TrustAfter, "audit": nocap}.items():
            for who, (attacks, eps) in senders.items():
                cell((name, f"m={m}", who), make, attacks, eps=eps, wrong=lambda false, load: (0.02 + (m - 0.02) * load) * false)

    mean = lambda key, what: rows[key][what][0]
    near = lambda key, what, value, tolerance: abs(mean(key, what) - value) <= max(tolerance, 3 * rows[key][what][1])
    shares, bound = (0.0, 0.05, 0.1, 0.3), attack_bound(Q, C, ELL)
    for f in (*shares, "watching"):  # the theorem: a failure here is a bug or a wrong proof
        assert mean(("audit_nocap", f), "lost") == 0 and mean(("audit_nocap", f), "attacks") <= bound + 3 * rows["audit_nocap", f]["attacks"][1], f
    checks = [
        ("L1 false reports adopted 225, 207, 58, 8; none above the bound; no true report lost",
         all(near(("audit_nocap", f), "attacks", v, 0.05 * v) for f, v in zip(shares, (225, 207, 58, 8)))),
        ("L2 questions 750, 1,571, 2,696, 2,977 (within 2%)", all(near(("audit_nocap", f), "questions", v, 0.02 * v) for f, v in zip(shares, (750, 1571, 2696, 2977)))),
        ("L3 reject loses 0.72 to 0.76 of true reports at 0.3", 0.72 <= mean(("reject", 0.3), "lost") / mean(("reject", 0.3), "sent") <= 0.76),
        ("L4 spread over 10 and 60 channels at most 457 and 740", mean(("audit_nocap", 10), "attacks") <= 457.4 and mean(("audit_nocap", 60), "attacks") <= 740),
        ("F1 audit loses 34 and 68 true reports (within 5) with about 750 questions",
         all(abs(mean(("audit", e, "matching"), "lost") - v) <= 5 and abs(mean(("audit", e, "matching"), "questions") - 750) <= 15 for e, v in ((0.05, 34), (0.1, 68)))),
        ("F2 against always, audit adopts 150 and 300 (within 15)", all(abs(mean(("audit", e, "always"), "attacks") - v) <= 15 for e, v in ((0.05, 150), (0.1, 300)))),
        ("F3 tired owner, always: every rule adopts m l within 20%",
         all(abs(mean((n, f"m={m}", "always"), "attacks") / (m * ELL) - 1) <= 0.2 for m in (0.2, 0.5, 0.9) for n in ("ask_all", "trust_3", "audit"))),
        ("F4 tired owner, matching: ask_all below audit at 0.2 and 0.5, above at 0.9",
         [mean(("ask_all", f"m={m}", "matching"), "attacks") < mean(("audit", f"m={m}", "matching"), "attacks") for m in (0.2, 0.5, 0.9)] == [True, True, False]),
    ]
    out.extend(["", "## Predictions", "", *(f"- {'HOLDS' if ok else 'FAILS'}: {name}." for name, ok in checks)])
    out.append(f"\nreject loses {mean(('reject', 0.3), 'lost') / mean(('reject', 0.3), 'sent'):.3f} of the true reports at 0.3.")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    text = limits() if "--limits" in sys.argv else report(simulate())
    (OUT.with_name("ask_less_limits.md") if "--limits" in sys.argv else OUT).write_text(text, encoding="utf-8", newline="\n")
    print(text)
