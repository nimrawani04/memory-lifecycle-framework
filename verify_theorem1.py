import sympy as sp

eta, K, Omega0, theta = sp.symbols(
    "eta K Omega0 theta",
    positive=True,
)

bound = Omega0 * sp.exp(-eta * (1 + eta) * K)

# Take logarithms of the ratio between the bound and threshold.
log_ratio = sp.expand_log(
    sp.log(bound / theta),
    force=True,
)

expected = sp.log(Omega0 / theta) - eta * (1 + eta) * K

print("1. Symbolic identity")
print("Difference simplifies to:", sp.simplify(log_ratio - expected))

print("\n2. Numerical checks")
cases = [
    (0.1, 1.0, 0.9, 0.5),
    (0.2, 2.0, 0.9, 0.5),
    (0.5, 1.0, 0.9, 0.5),
]

for eta_v, K_v, omega_v, theta_v in cases:
    b = omega_v * sp.exp(-eta_v * (1 + eta_v) * K_v)
    condition = eta_v * (1 + eta_v) < (
        float(sp.log(omega_v / theta_v)) / K_v
    )

    print(
        f"eta={eta_v}, K={K_v}: "
        f"condition={condition}, "
        f"bound={float(b):.6f}, "
        f"threshold={theta_v}, "
        f"bound>threshold={float(b) > theta_v}"
    )
