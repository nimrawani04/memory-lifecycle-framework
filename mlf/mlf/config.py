"""Configuration and validation for the MLF state machine."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class MLFConfig:
    """Validated lifecycle parameters.

    The paper's equations are retained, while explicit hot-memory capacities
    make the operational footprint bound enforceable rather than assumed.
    """

    lambda_0: float = 0.05
    gamma: float = 0.10
    theta_forget: float = 0.15
    theta_crystal: float = 0.70
    theta_doubt: float = 0.35
    theta_contra: float = 0.50
    # Durable-conviction level: contradicting episodes of a belief at or above it get no reinforcement.
    theta_conviction: float = 0.70
    sigma_retrieve: float = 0.70
    sigma_conflict: float = 0.70
    sigma_cluster: float = 0.70
    # A zero default preserves exact-repeat crystallization for existing
    # deterministic embedders. A positive floor rejects tightly concentrated
    # paraphrase floods, but must be calibrated for the embedding model.
    theta_variance_floor: float = 0.0
    theta_salience_floor: float = 0.20
    # A claim cluster crystallizes only if its value holds more than this share
    # of the salience mass of all competing values on its topic.
    rho_dominance: float = 0.5
    # Evidential weight per experience source (default 1). A weight of 2 or more lets a single
    # trusted statement form a cluster and count as that many observations as evidence.
    # Above 1 means trusted; below 1 means a less reliable channel, whose reports count for less.
    source_weights: tuple[tuple[str, float], ...] = ()
    # Signals that separate a real change from an attack. All off by default.
    # A trusted restatement of a belief restores its confidence and restarts the challengers' evidence.
    restart_on_trusted: bool = False
    # Erosion is multiplied by 1 + gain * (distinct channels asserting the challenger - 1).
    corroboration_gain: float = 0.0
    # Erosion is multiplied by (challenger's share of all mass contradicting the belief) ** power.
    consistency_power: float = 0.0
    # Online channel trust. A trusted statement multiplies the weight of every untrusted channel that asserted another
    # value on its topic by trust_penalty, and of every one that agreed by trust_reward, up to its configured weight.
    trust_penalty: float = 1.0
    trust_reward: float = 1.0
    # E7d: pending reports refute their channel only for a value it reported at least this often on the topic, one it
    # could have had adopted (a report misfiled under another topic then refutes no one). Adopted beliefs always count.
    trust_min_reports: int = 1
    crystal_scale: float = 2.0
    eta_skeptic: float = 0.12
    eta_passive: float = 0.001
    alpha: float = 0.40
    beta: float = 0.30
    delta: float = 0.30
    k_rec: float = 5.0
    k_ev: float = 2.0
    max_reinforcements: int = 5
    consolidation_interval: int = 10
    theta_garbage: float = 0.05
    t_garbage: int = 50
    max_active_episodes: int = 57
    max_active_beliefs: int = 300
    theta_faithful: float = 0.80
    theta_fact_supported: float = 0.80
    retrieval_limit: int = 8

    @property
    def coupling_limit(self) -> float:
        """Lowest possible confidence of an accepted belief (paper Lemma 3)."""

        return self.theta_faithful * math.tanh(self.crystal_scale * self.theta_crystal)

    def __post_init__(self) -> None:
        probabilities = {
            "theta_forget": self.theta_forget,
            "theta_crystal": self.theta_crystal,
            "theta_doubt": self.theta_doubt,
            "theta_contra": self.theta_contra,
            "theta_conviction": self.theta_conviction,
            "theta_garbage": self.theta_garbage,
            "theta_faithful": self.theta_faithful,
            "theta_fact_supported": self.theta_fact_supported,
            "theta_salience_floor": self.theta_salience_floor,
        }
        for name, value in probabilities.items():
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be in [0, 1]")

        for name in ("sigma_retrieve", "sigma_conflict", "sigma_cluster"):
            value = getattr(self, name)
            if not -1.0 <= value <= 1.0:
                raise ValueError(f"{name} must be in [-1, 1]")

        for source, weight in self.source_weights:
            if not (math.isfinite(weight) and weight > 0.0):
                raise ValueError(f"source weight for {source!r} must be finite and positive")
        if self.corroboration_gain < 0.0 or self.consistency_power < 0.0:
            raise ValueError("corroboration_gain and consistency_power must be non-negative")
        if not (0.0 < self.trust_penalty <= 1.0 and self.trust_reward >= 1.0):
            raise ValueError("trust_penalty must be in (0, 1] and trust_reward at least 1")
        if self.trust_min_reports < 1:
            raise ValueError("trust_min_reports must be at least 1")

        if not 0.0 <= self.rho_dominance < 1.0:
            raise ValueError("rho_dominance must be in [0, 1)")

        if not math.isfinite(self.theta_variance_floor) or self.theta_variance_floor < 0.0:
            raise ValueError("theta_variance_floor must be finite and non-negative")

        if self.lambda_0 <= 0 or self.gamma < 0:
            raise ValueError("lambda_0 must be positive and gamma must be non-negative")
        if self.crystal_scale <= 0 or self.eta_skeptic <= 0:
            raise ValueError("crystal_scale and eta_skeptic must be positive")
        if not 0.0 < self.eta_passive < 1.0:
            raise ValueError("eta_passive must be in (0, 1)")
        if self.k_rec <= 0 or self.k_ev <= 0:
            raise ValueError("k_rec and k_ev must be positive")
        if abs(self.alpha + self.beta + self.delta - 1.0) > 1e-9:
            raise ValueError("alpha + beta + delta must equal 1")
        if self.theta_garbage >= self.theta_doubt:
            raise ValueError("theta_garbage must be lower than theta_doubt")
        if self.theta_doubt >= self.coupling_limit:
            raise ValueError(
                "stability coupling violated: theta_doubt must be below "
                "theta_faithful * tanh(crystal_scale * theta_crystal)"
            )
        if self.theta_conviction <= self.theta_doubt:
            raise ValueError("theta_conviction must be above theta_doubt")
        if self.max_reinforcements < 1:
            raise ValueError("max_reinforcements must be at least 1")
        if self.consolidation_interval < 1 or self.t_garbage < 1:
            raise ValueError("consolidation_interval and t_garbage must be positive")
        if self.max_active_episodes < 1 or self.max_active_beliefs < 1:
            raise ValueError("active-memory capacities must be positive")
        if self.retrieval_limit < 1:
            raise ValueError("retrieval_limit must be positive")
