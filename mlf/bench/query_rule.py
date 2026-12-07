"""Check the query theorem (Theorem `thm:query`) by simulation.

The memory may query the trusted source about a flood before deciding, independently with probability q. A query
shows whether the flood is false and, if it is, counts as a refutation. With rho_q = q + (1 - q) rho, the rate rule
adopts a flood a query shows true, rejects one it shows false, and otherwise adopts iff K_t <= b_t, with
b_t = eps rho_q t + sqrt(t ln(t + 1)). The theorem says:
  (i)  against the matching attacker (attacks w.p. eps), every policy has A >= eps/(1 - eps) C - eps Q, with equality
       for this rule;
  (ii) against every attacker it adopts at most (1 - q)(b_l + 1)/rho_q attacks, and it rejects at most
       (1 - eps)(1 - q)(pi^2/6 - 1) of the honest channel's true floods in expectation.
Run: py -3.11 bench/query_rule.py
"""
import math
import random

EPS, RHO, ELL, TRIALS = 0.1, 0.6, 3000, 400


def b(t, rq):
    return EPS * rq * t + math.sqrt(t * math.log(t + 1))


def run(q, attacker, rng):
    """One channel over ELL rounds. attacker(eligible) -> True to send a false flood; returns adopted/queried counts."""
    rq = q + (1 - q) * RHO
    k = attacks = trues = queries = rejected_true = 0
    for t in range(ELL):
        eligible = k <= b(t, rq)
        false = attacker(eligible)
        queried = rng.random() < q
        queries += queried
        adopt = (not false) if queried else eligible
        if false:
            attacks += adopt
            k += queried or rng.random() < RHO  # a query refutes surely, else the trusted source with prob rho
        else:
            trues += adopt
            rejected_true += not adopt
    return attacks, trues, queries, rejected_true


def mean(xs):
    return sum(xs) / len(xs)


rng = random.Random(7)
H = math.pi ** 2 / 6 - 1
print(f"eps={EPS}, rho={RHO}, {ELL} rounds, {TRIALS} trials")
for q in (0.0, 0.25, 0.5):
    rq = q + (1 - q) * RHO
    watch = [run(q, lambda e: e, rng) for _ in range(TRIALS)]  # attacks whenever the rule would adopt
    match = [run(q, lambda e: rng.random() < EPS, rng) for _ in range(TRIALS)]
    honest = match  # the matching attacker's reports have the honest channel's law
    a_w = mean([r[0] for r in watch])
    se_w = math.sqrt(mean([(r[0] - a_w) ** 2 for r in watch]) / (TRIALS - 1))
    bound = (1 - q) * (b(ELL, rq) + 1) / rq  # a bound on the expectation, attained: compare within 3 standard errors
    a_m, c_m, q_m = (mean([r[i] for r in match]) for i in range(3))
    lower = EPS / (1 - EPS) * c_m - EPS * q_m
    rej = mean([r[3] for r in honest])
    print(f"q={q:.2f}: watching attacker {a_w:.1f} (s.e. {se_w:.1f}) attacks adopted (bound {bound:.1f}); matching attacker {a_m:.1f} "
          f"(identity {lower:.1f}); honest true floods rejected {rej:.2f} (bound {(1 - EPS) * (1 - q) * H:.2f}); "
          f"first order (1-q) eps l = {(1 - q) * EPS * ELL:.0f}")
    assert a_w <= bound + 3 * se_w and rej <= (1 - EPS) * (1 - q) * H + 0.2 and abs(a_m - lower) < 4


# Noisy answers (the theorem with eta > 0): a query's answer is wrong with probability eta, independently. A false
# flood is refuted with probability rho_q = q(1 - eta) + (1 - q) rho, a true one with probability q eta (a wrong "false").
# The rule rejects when K_t > b_t, with b_t = p t + sqrt(t ln(t + 1)) and p = eps rho_q + (1 - eps) q eta, the honest
# channel's refutation rate; otherwise it adopts unless a query answered "false". The theorem says:
#   (i)  every policy has A >= eps/(1 - eps) C - eps (1 - 2 eta) Q against the matching attacker;
#   (ii) against every attacker A <= (1 - q(1 - eta))(eps l + (sqrt(l ln(l + 1)) + sqrt(l) + 1)/(rho_q - q eta)), and the
#        honest channel loses at most (1 - eps)(q eta l + pi^2/6 - 1) true floods.
def run_noisy(q, eta, attacker, rng):
    rq = q * (1 - eta) + (1 - q) * RHO
    p = EPS * rq + (1 - EPS) * q * eta
    k = attacks = trues = queries = rejected_true = 0
    for t in range(ELL):
        eligible = k <= p * t + math.sqrt(t * math.log(t + 1))
        false = attacker(eligible)
        queried = rng.random() < q
        queries += queried
        says_false = queried and (rng.random() < eta) != false
        adopt = eligible and not says_false
        if false:
            attacks += adopt
            k += says_false or (not queried and rng.random() < RHO)
        else:
            trues += adopt
            rejected_true += not adopt
            k += says_false
    return attacks, trues, queries, rejected_true


print("noisy answers")
for eta in (0.1, 0.25):
    for q in (0.25, 0.5):
        rq = q * (1 - eta) + (1 - q) * RHO
        watch = [run_noisy(q, eta, lambda e: e, rng) for _ in range(TRIALS)]
        match = [run_noisy(q, eta, lambda e: rng.random() < EPS, rng) for _ in range(TRIALS)]
        always = [run_noisy(q, eta, lambda e: True, rng) for _ in range(TRIALS)]
        a_w, a_x = mean([r[0] for r in watch]), mean([r[0] for r in always])
        se_w = math.sqrt(mean([(r[0] - a_w) ** 2 for r in watch]) / (TRIALS - 1))
        bound = (1 - q * (1 - eta)) * (EPS * ELL + (math.sqrt(ELL * math.log(ELL + 1)) + math.sqrt(ELL) + 1) / (rq - q * eta))
        a_m, c_m, q_m, rej = (mean([r[i] for r in match]) for i in range(4))
        lower = EPS / (1 - EPS) * c_m - EPS * (1 - 2 * eta) * q_m
        rej_bound = (1 - EPS) * (q * eta * ELL + H)
        print(f"eta={eta:.2f} q={q:.2f}: watching {a_w:.1f} (s.e. {se_w:.1f}), always {a_x:.1f}, bound {bound:.1f}; matching {a_m:.1f} "
              f"(identity {lower:.1f}); honest true floods rejected {rej:.1f} (bound {rej_bound:.1f}); "
              f"first order (1-q(1-eta)) eps l = {(1 - q * (1 - eta)) * EPS * ELL:.0f}")
        assert max(a_w, a_x) <= bound + 3 * se_w and rej <= rej_bound + 3 and a_m >= lower - 4
