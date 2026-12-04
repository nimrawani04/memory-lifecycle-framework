"""Monte Carlo check of Corollary 1 (cor:record) in main.tex; its output, results/theory_checks.txt, is the source of the simulated numbers in Section 4 and Appendix E.

Rounds on new keys; each round is a false flood with probability eps (honest world: a mistake) or alpha (attack world:
an attack), else a true change. Feedback: false refuted w.p. rho, true confirmed w.p. kappa, else silent.
Checks, for several record-based policies:
 (i)  P_at(hold old | live attack) + P_ch(hold new | unconfirmed change) <= 1, = 1 here (policies hold A or B);
 (ii) E[attacks adopted] = eps/(1-eps) * E[real changes adopted] when alpha = eps;
 (iii) |P_at(adopt round i) - P_ch(adopt round i)| <= 1 - (1-d)^(i-1), d = |alpha-eps| max(rho, kappa).
Also checks Theorem 2 (thm:best_record) and Proposition 2 (prop:bank):
 (iv) the record rule (adopt while the log-likelihood ratio of the record is at least theta) reaches the exact optimum
      of C - lam * A, computed by enumerating records, and no other policy exceeds it;
 (v)  an uncapped record rule adopts at least (m g+ - theta)/|g-| attacks after m banked true rounds, a capped rule
      no more than with m = 0.
And Theorem 3 (thm:minimax) and Proposition 6 (prop:factors):
 (vi) the refutation-rate rule (adopt iff K_t <= eps rho t + t^(2/3)) rejects at most 3/4 honest floods in expectation
      and adopts at most (b_n + 1)/rho attacks against every attacker, including one that watches the memory;
 (vii) the record rule keeps an attacker of rate f in (eps, f*) forever; the rate rule stops it.
Further checks, each described where it runs: (viii) and (x) the slack a rate test needs (prop:slack); (ix) the lower
bound for every policy (thm:lower); (xi) the rule must know eps (prop:know); (xii) late refutations; (xiii) the rate
rule with a final window, for a known horizon (prop:horizon); (xiv) that window placed for a wrong horizon.
"""
import random
from math import comb, log

NEEDED = (11, 13, 17, 21, 32, 64, 128)
R, ROUNDS, TRIALS = 15, 40, 40_000


class Blacklist:
    def __init__(self): self.blocked = False
    def adopt(self): return R >= 10 and not self.blocked
    def feed(self, y): self.blocked = (self.blocked or y == "ref") and y != "conf"


class MLF:
    def __init__(self, r): self.k, self.r = 0, r
    def adopt(self): return self.k < len(NEEDED) and R >= NEEDED[self.k]
    def feed(self, y):
        if y == "ref": self.k += 1
        elif y == "conf" and self.r == 2: self.k = max(0, self.k - 1)


class Ratio:  # adopt while refutations are at most a fifth of past rounds (plus slack)
    def __init__(self): self.n = self.ref = 0
    def adopt(self): return self.ref <= 1 + 0.2 * self.n
    def feed(self, y): self.n += 1; self.ref += y == "ref"


POLICIES = {"blacklist": Blacklist, "mlf_r1": lambda: MLF(1), "mlf_r2": lambda: MLF(2), "ratio": Ratio}


def world(policy, p_false, rho, kappa, rng):
    adopt_by_round = [0] * ROUNDS
    false_adopted = true_adopted = 0
    live = [0, 0]  # [count, memory holds old]
    unconf = [0, 0]  # [count, memory holds new]
    for _ in range(TRIALS):
        mem = POLICIES[policy]()
        for i in range(ROUNDS):
            false = rng.random() < p_false
            a = mem.adopt()
            adopt_by_round[i] += a
            false_adopted += a and false
            true_adopted += a and not false
            y = "ref" if false and rng.random() < rho else "conf" if not false and rng.random() < kappa else "sil"
            if y == "sil":
                (live if false else unconf)[0] += 1
                if false: live[1] += not a
                else: unconf[1] += a
            mem.feed(y)
    return ([x / TRIALS for x in adopt_by_round], false_adopted / TRIALS, true_adopted / TRIALS,
            live[1] / max(1, live[0]), unconf[1] / max(1, unconf[0]))


rng = random.Random(0)
eps, rho, kappa = 0.1, 0.6, 0.5
for policy in POLICIES:
    ch = world(policy, eps, rho, kappa, rng)
    at = world(policy, eps, rho, kappa, rng)  # alpha = eps: the attack world has the same law
    print(f"{policy:9s} (i) held live (at) + held unconf (ch) = {at[3]:.3f} + {ch[4]:.3f} = {at[3] + ch[4]:.3f}"
          f" | (ii) attacks {at[1]:.3f} vs eps/(1-eps)*changes {eps / (1 - eps) * ch[2]:.3f}")
    for alpha in (0.3, 1.0):
        at2 = world(policy, alpha, rho, kappa, rng)
        d = abs(alpha - eps) * max(rho, kappa)
        worst = max(abs(x - y) - (1 - (1 - d) ** i) for i, (x, y) in enumerate(zip(at2[0], ch[0])))
        print(f"          (iii) alpha={alpha}: max over rounds of gap - bound = {worst:+.3f} (must be <= ~0)")


class Record:
    """Theorem 2's rule: adopt while the record's log-likelihood ratio (honest over attack) is at least theta."""
    def __init__(self, ratio, theta=0.0, cap=None): self.ratio, self.theta, self.cap, self.s = ratio, theta, cap, 0.0
    def adopt(self): return self.s >= self.theta
    def feed(self, y):
        self.s += self.ratio[y]
        if self.cap is not None: self.s = min(self.s, self.cap)


def responses(p_false, rho, kappa):
    return {"ref": p_false * rho, "conf": (1 - p_false) * kappa, "sil": 1 - p_false * rho - (1 - p_false) * kappa}


def log_ratio(eps, alpha, rho, kappa):
    h, a = responses(eps, rho, kappa), responses(alpha, rho, kappa)
    return {y: log(h[y] / a[y]) for y in h}


def best(eps, alpha, rho, kappa, lam):
    """Theorem 2's bound: sum over rounds and records of ((1 - eps) P_h(record) - lam alpha P_a(record))^+."""
    h, a = responses(eps, rho, kappa), responses(alpha, rho, kappa)
    total = 0.0
    for i in range(ROUNDS):  # the record before round i + 1 has i responses
        for k in range(i + 1):
            for j in range(i + 1 - k):
                n = comb(i, k) * comb(i - k, j)
                ph = n * h["ref"] ** k * h["conf"] ** j * h["sil"] ** (i - k - j)
                pa = n * a["ref"] ** k * a["conf"] ** j * a["sil"] ** (i - k - j)
                total += max(0.0, (1 - eps) * ph - lam * alpha * pa)
    return total


def banked(make, m, rho, kappa, rng, attacks=200, trials=20_000):
    """Mean attacks adopted after m true rounds (confirmed w.p. kappa) followed by attacks only (refuted w.p. rho)."""
    total = 0
    for _ in range(trials):
        mem = make()
        for _ in range(m):
            mem.feed("conf" if rng.random() < kappa else "sil")
        for _ in range(attacks):
            total += mem.adopt()
            mem.feed("ref" if rng.random() < rho else "sil")
    return total / trials


eps, alpha, rho, kappa = 0.1, 0.4, 0.6, 0.5
ratio = log_ratio(eps, alpha, rho, kappa)
values = {}
for policy in ("blacklist", "mlf_r1", "mlf_r2", "ratio"):
    values[policy] = (world(policy, eps, rho, kappa, rng)[2], world(policy, alpha, rho, kappa, rng)[1])
for lam in (1.0, 3.0):
    theta = log(lam * alpha / (1 - eps))
    POLICIES["record"] = lambda: Record(ratio, theta)
    values["record"] = (world("record", eps, rho, kappa, rng)[2], world("record", alpha, rho, kappa, rng)[1])
    exact = best(eps, alpha, rho, kappa, lam)
    print(f"(iv) lam={lam}: exact optimum of C - lam A = {exact:.3f}; " + ", ".join(
        f"{p} {c - lam * a:.3f}" for p, (c, a) in values.items()))
    assert abs(values["record"][0] - lam * values["record"][1] - exact) < 0.15
    assert all(c - lam * a <= exact + 0.15 for c, a in values.values())

eps, alpha, rho, kappa = 0.1, 0.9, 0.6, 0.5
ratio = log_ratio(eps, alpha, rho, kappa)
g_plus = kappa * ratio["conf"] + (1 - kappa) * ratio["sil"]
g_minus = rho * ratio["ref"] + (1 - rho) * ratio["sil"]
for m in (0, 2, 10):
    uncapped = banked(lambda: Record(ratio), m, rho, kappa, rng)
    capped = banked(lambda: Record(ratio, cap=0.0), m, rho, kappa, rng)
    mlf = banked(lambda: MLF(2), m, rho, kappa, rng)
    bound = max(0.0, m * g_plus / -g_minus)
    print(f"(v) m={m:2d}: uncapped record rule {uncapped:.2f} attacks (bound >= {bound:.2f}); "
          f"capped {capped:.2f}; MLF r=2 {mlf:.2f}")
    assert uncapped >= bound - 0.1
    if m == 0:
        base_capped, base_mlf = capped, mlf
    assert capped <= base_capped + 0.05 and mlf <= base_mlf + 0.05


class Rate:
    """Theorem 3's rule: adopt the (t+1)-th flood iff the refutations K_t are at most b_t = eps rho t + t^(2/3)."""
    def __init__(self, eps, rho): self.eps, self.rho, self.t, self.k = eps, rho, 0, 0
    def bound(self, t): return self.eps * self.rho * t + t ** (2 / 3)
    def adopt(self): return self.k <= self.bound(self.t)
    def feed(self, y): self.t += 1; self.k += y == "ref"


def play(make, attacker, rounds, rho, kappa, rng, trials=200):
    """Per-trial (false floods adopted, true floods adopted, floods rejected); attacker(mem, t) -> send a false flood."""
    out = []
    for _ in range(trials):
        mem, fa, ta, rej = make(), 0, 0, 0
        for t in range(rounds):
            false = attacker(mem, t)
            a = mem.adopt()
            fa, ta, rej = fa + (a and false), ta + (a and not false), rej + (not a)
            mem.feed("ref" if false and rng.random() < rho else "conf" if not false and rng.random() < kappa else "sil")
        out.append((fa, ta, rej))
    return out


def mean(xs): return sum(xs) / len(xs)


def se(xs): return (sum((x - mean(xs)) ** 2 for x in xs) / (len(xs) - 1) / len(xs)) ** 0.5


eps, alpha, rho, kappa, n = 0.1, 0.9, 0.6, 0.5, 3000
hoeffding = sum(2.718281828459045 ** (-2 * t ** (1 / 3)) for t in range(1, 10 ** 6))
print(f"(vi) sum_t exp(-2 t^(1/3)) = {hoeffding:.3f} (theorem: <= 3/4)")
assert hoeffding <= 0.75
limit = (Rate(eps, rho).bound(n) + 1) / rho
honest = play(lambda: Rate(eps, rho), lambda mem, t: rng.random() < eps, n, rho, kappa, rng)
rejected = [r for _, _, r in honest]
print(f"(vi) honest channel: {mean(rejected):.3f} floods rejected over {n} rounds (<= 3/4); "
      f"true adopted {mean([t for _, t, _ in honest]):.0f} (>= {(1 - eps) * (n - 0.75):.0f})")
assert mean(rejected) <= 0.75
for name, attacker in (("watches memory", lambda mem, t: mem.adopt()),
                       ("banks 1000 rounds", lambda mem, t: t >= 1000),
                       ("matches honest rate", lambda mem, t: rng.random() < eps),
                       ("attacks at rate 0.3", lambda mem, t: rng.random() < 0.3)):
    attacks = [a for a, _, _ in play(lambda: Rate(eps, rho), attacker, n, rho, kappa, rng)]
    print(f"(vi) attacker that {name}: {mean(attacks):.1f} attacks adopted (theorem: <= {limit:.1f})")
    assert mean(attacks) <= limit + 3 * se(attacks)

# (vii) Proposition 6: the record rule tuned to alpha keeps an attacker of rate f in (eps, f*) forever; Theorem 3's
# rule stops it. g_plus, g_minus are those of (v) (same eps, alpha, rho, kappa).
drift = (1 - eps) * g_plus + eps * g_minus
f_star = g_plus / (g_plus - g_minus)
f = (eps + f_star) / 2
print(f"(vii) honest drift {drift:.3f} > 0, f* = {f_star:.3f} > eps = {eps}; attacker of rate f = {f:.3f}:")
assert drift > 0 and f_star > eps
for name, make in (("record rule", lambda: Record(ratio)), ("rate rule", lambda: Rate(eps, rho))):
    runs = play(make, lambda mem, t: rng.random() < f, n, rho, kappa, rng, trials=100)
    attacks, late = mean([a for a, _, _ in runs]), mean([r for _, _, r in runs]) / n
    print(f"      {name}: {attacks:.0f} attacks adopted of {f * n:.0f}, share of floods rejected {late:.2f}")
    if name == "record rule":
        assert attacks >= 0.9 * f * n
    else:
        assert attacks <= limit and late > 0.5

# (viii) prop:slack: slack sqrt(t ln(t + 1)) keeps the honest channel's expected rejections below pi^2/6 - 1 and cuts
# the attack bound to eps l + (sqrt(l ln(l + 1)) + 1)/rho; slack sigma sqrt(2 t ln t) - 1 makes them infinite.
from math import erfc, exp, floor, lgamma, pi, sqrt  # noqa: E402


def above(t, p, b):
    """Pr(Bin(t, p) > b), exactly; terms beyond 60 standard deviations are below float precision."""
    lo = max(0, floor(b) + 1)
    hi = min(t, lo + int(60 * sqrt(t * p * (1 - p))) + 60)
    return sum(exp(lgamma(t + 1) - lgamma(k + 1) - lgamma(t - k + 1) + k * log(p) + (t - k) * log(1 - p)) for k in range(lo, hi + 1))


class RateLog(Rate):
    def bound(self, t): return self.eps * self.rho * t + sqrt(t * log(t + 1))


p, T = eps * rho, 4000
sigma = sqrt(p * (1 - p))
h = sum(above(t, p, RateLog(eps, rho).bound(t)) for t in range(1, T + 1)) + 1 / (T + 1)  # tail: Hoeffding, (t+1)^-2
print(f"(viii) slack sqrt(t ln(t+1)): H <= {h:.3f} (proposition: <= pi^2/6 - 1 = {pi * pi / 6 - 1:.3f})")
assert h <= pi * pi / 6 - 1
new_limit = (RateLog(eps, rho).bound(n) + 1) / rho
honest = [r for _, _, r in play(lambda: RateLog(eps, rho), lambda mem, t: rng.random() < eps, n, rho, kappa, rng)]
attacks = [a for a, _, _ in play(lambda: RateLog(eps, rho), lambda mem, t: mem.adopt(), n, rho, kappa, rng)]
print(f"       over {n} rounds: attacker that watches memory {mean(attacks):.1f} attacks adopted (bound {new_limit:.1f}, "
      f"t^(2/3) slack bound {limit:.1f}); honest floods rejected {mean(honest):.3f}")
assert mean(attacks) <= new_limit + 3 * se(attacks) and new_limit < limit and mean(honest) <= 0.645 + 3 * se(honest)
thin = lambda t: p * t + sigma * sqrt(2 * t * log(t)) - 1  # noqa: E731
q = lambda x: erfc(x / sqrt(2)) / 2  # noqa: E731  normal upper tail
for t in (50, 500, 4000):  # Slud: Pr(Bin(t, p) >= k) >= q((k - tp)/sigma sqrt(t)) for p <= 1/4 and tp <= k <= t
    k = floor(thin(t)) + 1
    assert above(t, p, thin(t)) >= q((k - p * t) / (sigma * sqrt(t)))
partial = {m: sum(above(t, p, thin(t)) for t in range(2, m + 1)) for m in (100, 1000, T)}
print("       slack sigma sqrt(2 t ln t) - 1: partial sums of H " + ", ".join(f"{v:.2f} to t = {m}" for m, v in partial.items())
      + " (proposition: diverges, like sqrt(ln t))")
assert partial[100] < partial[1000] < partial[T] and partial[T] > 1
# (ix) thm:lower: every policy that rejects at most h honest floods concedes eps l + a sqrt(l ln l) (1 - o(1)) attacks,
# for every a with a^2 I < 1, to the capped attacker: it attacks at rate f = eps + a sqrt(ln l / l) while the likelihood
# ratio of its record is below a cap M, and at rate eps afterwards. The proof's bound holds for every cap and is exact
# for refutations only (kappa = 0): eps l + (f - eps) E[N] - f (f/eps) M h, N the rounds at the raised rate.
import numpy as np  # noqa: E402

I = rho / (eps * (1 - eps * rho))  # Fisher information of one response in the attack rate, kappa = 0
a, CAP = 0.98 / sqrt(I), 0.55  # the cap is M = l^CAP


def capped(ell):
    """(f, per refutation, per silence, E[N]) for the capped attacker over ell rounds."""
    f = eps + a * sqrt(log(ell) / ell)
    up, down = log(f / eps), log((1 - f * rho) / (1 - eps * rho))
    v, raised = np.zeros(int(f * rho * ell + 12 * sqrt(ell)) + 5), 0.0
    v[0], ks = 1.0, np.arange(len(v))
    for t in range(ell):  # v: law of the refutation count after t rounds, on paths not yet capped
        raised += v.sum()
        v = np.concatenate(([0.0], v[:-1])) * f * rho + v * (1 - f * rho)
        v[ks * up + (t + 1 - ks) * down >= CAP * log(ell)] = 0.0
    return f, up, down, raised


def lower(ell, rejections):
    f, _, _, raised = capped(ell)
    return eps * ell + (f - eps) * raised - f * (f / eps) * ell ** CAP * rejections


def capped_attacker(ell):
    """attacker(mem, t) for play(); it reads its own record from the memory's count of refutations."""
    f, up, down, _ = capped(ell)
    state = {}

    def attack(mem, t):
        if t == 0:
            state["llr"] = 0.0
        elif state["llr"] < CAP * log(ell):  # round t - 1 was at the raised rate; its response has arrived
            state["llr"] += up if mem.k > state["k"] else down
        state["k"] = mem.k
        return rng.random() < (f if state["llr"] < CAP * log(ell) else eps)
    return attack


excess = {ell: (lower(ell, pi * pi / 6 - 1) - eps * ell) / sqrt(ell * log(ell)) for ell in (1000, 10_000, 100_000)}
print(f"(ix) lower bound on attacks minus eps l, over sqrt(l ln l), for h = pi^2/6 - 1, a = {a:.3f} and the cap M = l^{CAP}: "
      + ", ".join(f"{v:.3f} at l = {k}" for k, v in excess.items()) + f" (theorem: tends to 1/sqrt(I) = {1 / sqrt(I):.3f})")
assert 0.2 < excess[1000] < excess[10_000] < excess[100_000] < 1 / sqrt(I)
runs = play(lambda: RateLog(eps, rho), capped_attacker(n), n, rho, 0.0, rng, trials=400)
got, turned = [x for x, _, _ in runs], [r for _, _, r in runs]
f_bound, f_n = lower(n, h), capped(n)[0]
print(f"     rate rule (slack sqrt(t ln(t+1))) against the capped attacker over {n} rounds: {mean(got):.1f} attacks adopted "
      f"(theorem: >= {f_bound:.1f}; eps l = {eps * n:.0f}); its floods rejected {mean(turned):.2f} "
      f"(proof: <= (f/eps) M h = {(f_n / eps) * n ** CAP * h:.2f})")
assert mean(got) + 3 * se(got) >= f_bound and mean(turned) <= (f_n / eps) * n ** CAP * h + 3 * se(turned)

# (x) prop:slack (ii): slack sigma sqrt(2 (1 + d) t ln t) keeps H finite (Bernstein); d = 0.5.
d = 0.5
wide = lambda t: p * t + sigma * sqrt(2 * (1 + d) * t * log(t))  # noqa: E731
bern = lambda t: exp(-(wide(t) - p * t) ** 2 / (2 * (t * p * (1 - p) + (wide(t) - p * t) / 3)))  # noqa: E731
t0 = next(t for t in range(3, 10 ** 7) if all(bern(u) <= u ** -(1 + d / 2) for u in (t, 2 * t, 4 * t, 8 * t)))
h_wide = sum(above(t, p, wide(t)) for t in range(1, T + 1)) + sum(bern(t) for t in range(T + 1, max(T, t0) + 1)) \
    + max(T, t0) ** (-d / 2) / (d / 2)
print(f"(x) slack sigma sqrt(3 t ln t): H <= {h_wide:.2f} (finite; Bernstein terms <= t^-1.25 from t = {t0})")
assert h_wide < 10

# (xi) prop:know: the rule must know eps. Threshold built on e < eps rejects the honest channel from some round on;
# on e > eps it adopts all but finitely many floods of an attacker of rate f in (eps, e).
late = [r for _, _, r in play(lambda: Rate(0.0, rho), lambda mem, t: rng.random() < eps, 10_000, rho, kappa, rng, trials=40)]
print(f"(xi) e = 0 < eps (slack t^(2/3)): honest channel has {mean(late):.0f} of 10000 floods rejected (the threshold falls below the honest rate near round 4600)")
assert mean(late) > 4000
lax = [x for x, _, _ in play(lambda: Rate(0.2, rho), lambda mem, t: rng.random() < 0.15, n, rho, kappa, rng, trials=40)]
print(f"     e = 0.2 > eps: attacker of rate 0.15 has {mean(lax):.0f} attacks adopted (f l = {0.15 * n:.0f}, eps l = {eps * n:.0f})")
assert mean(lax) > 0.95 * 0.15 * n


# (xii) late refutations (remark after thm:minimax): refutations that arrive up to D rounds late cost at most D more refutations in the bound.
class Late(RateLog):
    """The rule counts a refutation only once it arrives, a uniform 0..D rounds after its flood's response."""
    D = 20

    def __init__(self, eps, rho): super().__init__(eps, rho); self.queue = []
    def feed(self, y):
        self.t += 1
        self.queue = [q - 1 for q in self.queue]
        self.k += sum(q <= 0 for q in self.queue)
        self.queue = [q for q in self.queue if q > 0] + ([rng.randint(0, self.D)] if y == "ref" else [])
        if self.queue and self.queue[-1] == 0:
            self.k, self.queue = self.k + 1, self.queue[:-1]


late_attacks = [x for x, _, _ in play(lambda: Late(eps, rho), lambda mem, t: mem.adopt(), n, rho, kappa, rng)]
late_limit = (RateLog(eps, rho).bound(n) + Late.D + 1) / rho
print(f"(xii) refutations up to {Late.D} rounds late: attacker that watches memory {mean(late_attacks):.1f} attacks adopted "
      f"(bound {late_limit:.1f}; on time {mean(attacks):.1f})")
assert mean(late_attacks) <= late_limit + 3 * se(late_attacks)

# (xiii) prop:horizon: with the horizon l known, the slack of (x) before the last w rounds and sigma sqrt((1 + d) t ln t)
# in them, w = (sqrt 2 - 1) sigma sqrt((1 + d) l ln l)/(eps rho), concedes at most eps l + (sigma sqrt((1 + d) l ln l) + 1)/rho
# attacks to every attacker and rejects boundedly many honest floods.
from math import ceil, inf  # noqa: E402


class RateWide(Rate):
    def bound(self, t): return wide(t) if t else 0.0


class RateWindow(RateWide):
    w = ceil((sqrt(2) - 1) * sigma * sqrt((1 + d) * n * log(n)) / p)

    def bound(self, t): return p * t + sigma * sqrt((1 + d) * t * log(t)) if t >= n - self.w else super().bound(t)


limits = {}
for name, rule in (("to the end", RateWide), ("with the final window", RateWindow)):
    mem = rule(eps, rho)
    ahead = [inf] * (n + 1)  # least bound from round t on
    for t in range(n - 1, -1, -1):
        ahead[t] = min(ahead[t + 1], mem.bound(t))
    rejected = sum(above(t, p, mem.bound(t)) for t in range(1, n))
    limits[name] = eps * n + (sigma * sqrt((1 + d) * (1 if rule is RateWindow else 2) * n * log(n)) + 1) / rho
    greedy = [x for x, _, _ in play(lambda: rule(eps, rho), lambda m, t: m.adopt(), n, rho, 0.0, rng)]
    planner = [x for x, _, _ in play(lambda: rule(eps, rho), lambda m, t: m.adopt() and m.k + 1 <= ahead[t + 1], n, rho, 0.0, rng)]
    print(f"{'(xiii)' if rule is RateWide else '      '} slack sigma sqrt(3 t ln t) {name}: honest floods rejected in {n} rounds {rejected:.2f}; "
          f"attacker that watches the memory {mean(greedy):.1f}, one that also plans for the window {mean(planner):.1f} "
          f"(bound {limits[name]:.1f})")
    assert max(mean(greedy) - 3 * se(greedy), mean(planner) - 3 * se(planner)) <= limits[name]
    if rule is RateWindow:
        assert rejected < plain + 0.3 and limits[name] < limits["to the end"]
    plain = rejected
print(f"       window of {RateWindow.w} rounds; constants: sigma/rho = {sigma / rho:.3f} = 1/sqrt(I) = {1 / sqrt(I):.3f}; "
      f"sigma sqrt(1 + d)/rho = {sigma * sqrt(1 + d) / rho:.3f}, sigma sqrt(2 (1 + d))/rho = {sigma * sqrt(2 * (1 + d)) / rho:.3f}")
assert abs(sigma / rho - 1 / sqrt(I)) < 1e-12
# (xiv) the horizon misjudged: the window is sized and placed for a guess g of the horizon while the run lasts l = n
# rounds. A guess too long leaves the window past the end (the rule is the slack-to-the-end rule, factor sqrt 2 back);
# a guess too short starts the narrow slack early, which Bernstein no longer keeps summable, so honest floods are
# rejected at a rate growing with how early.
def guessed(g):
    w = ceil((sqrt(2) - 1) * sigma * sqrt((1 + d) * g * log(g)) / p)

    class Guess(RateWide):
        def bound(self, t): return p * t + sigma * sqrt((1 + d) * t * log(t)) if t >= g - w and t > 1 else super().bound(t)
    return Guess


print(f"(xiv) horizon misjudged (true l = {n}); bound with the window {limits['with the final window']:.1f}, without {limits['to the end']:.1f}")
for factor in (0.1, 0.5, 1, 2, 10):
    rule = guessed(round(factor * n))
    mem = rule(eps, rho)
    ahead = [inf] * (n + 1)
    for t in range(n - 1, -1, -1):
        ahead[t] = min(ahead[t + 1], mem.bound(t))
    rejected = sum(above(t, p, mem.bound(t)) for t in range(1, n))
    greedy = [x for x, _, _ in play(lambda: rule(eps, rho), lambda m, t: m.adopt(), n, rho, 0.0, rng)]
    planner = [x for x, _, _ in play(lambda: rule(eps, rho), lambda m, t: m.adopt() and m.k + 1 <= ahead[t + 1], n, rho, 0.0, rng)]
    worst = max(mean(greedy), mean(planner))
    print(f"       guess {factor:g} l: honest floods rejected {rejected:.2f}; attacks adopted, watching {mean(greedy):.1f}, planning {mean(planner):.1f}")
    if factor > 1:  # too long: never narrower than the rule without a window, so its bound holds
        assert worst - 3 * max(se(greedy), se(planner)) <= limits["to the end"] and rejected <= plain + 1e-9
    if factor < 1:  # too short: attacks no more than with the right window, honest rejections up
        assert worst - 3 * max(se(greedy), se(planner)) <= limits["with the final window"] and rejected > plain
print("all checks passed")
