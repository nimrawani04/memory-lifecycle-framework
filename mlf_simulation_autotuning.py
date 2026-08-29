import math
import random

class EpisodicMemory:
    def __init__(self, content, created_time, initial_salience, embedding):
        self.content = content
        self.created = created_time
        self.retrieved = created_time
        self.r = 1
        self.salience = initial_salience
        self.embedding = embedding

class DurableBelief:
    def __init__(self, content, confidence, last_updated, evidence, embedding):
        self.content = content
        self.confidence = confidence
        self.last_updated = last_updated
        self.evidence = evidence
        self.embedding = embedding

class CognitiveAutoTuner:
    """
    Monitors the state of the Memory Lifecycle Framework and dynamically calibrates
    hyperparameters while strictly enforcing the Stability Guard constraint.
    """
    def __init__(self, epsilon=0.05):
        self.epsilon = epsilon

    def tune(self, system_metadata, current_params):
        proposed_params = current_params.copy()
        conflict_volatility = system_metadata["conflict_volatility"]
        cluster_coherence = system_metadata["cluster_coherence"]
        footprint_ratio = system_metadata["footprint_ratio"]

        # Rule 1: Adjust skepticism sensitivity under high conflict volatility
        if conflict_volatility > 0.3:
            proposed_params["eta_skeptic"] = min(0.25, current_params["eta_skeptic"] + 0.005)
            proposed_params["theta_crystal"] = min(1.45, current_params["theta_crystal"] + 0.01)
        else:
            proposed_params["eta_skeptic"] = max(0.12, current_params["eta_skeptic"] - 0.005)
            proposed_params["theta_crystal"] = max(1.2, current_params["theta_crystal"] - 0.01)

        # Rule 2: Adjust temporal decay under memory bloat
        if footprint_ratio > 0.7:
            proposed_params["lambda_0"] = min(0.12, current_params["lambda_0"] + 0.005)
        else:
            proposed_params["lambda_0"] = max(0.04, current_params["lambda_0"] - 0.002)

        # Rule 3: Metacognitively adjust the doubt threshold
        if cluster_coherence > 0.8:
            proposed_params["theta_doubt"] = min(0.45, current_params["theta_doubt"] + 0.01)
        else:
            proposed_params["theta_doubt"] = max(0.25, current_params["theta_doubt"] - 0.01)

        # --- Strict Mathematical Stability Guard ---
        # theta_doubt(t) < tanh(eta(t) * theta_crystal(t)) - epsilon
        lhs = proposed_params["theta_doubt"]
        rhs = math.tanh(proposed_params["eta"] * proposed_params["theta_crystal"]) - self.epsilon

        guard_triggered = False
        if lhs >= rhs:
            guard_triggered = True
            # Project theta_doubt back to the safety manifold to preserve cognitive safety
            proposed_params["theta_doubt"] = rhs - 0.01

        return proposed_params, guard_triggered

class MLFSimulation:
    def __init__(self):
        self.params = {
            "lambda_0": 0.05,        # Base decay rate
            "gamma": 0.10,           # Reinforcement coefficient
            "theta_forget": 0.15,    # Forgetting threshold
            "theta_crystal": 1.2,    # Crystallization threshold
            "theta_doubt": 0.35,     # Doubt threshold
            "theta_contra": 0.50,    # Contradiction threshold
            "sigma_sim": 0.70,       # Semantic similarity threshold
            "eta": 0.80,             # Scaling parameter
            "eta_skeptic": 0.14      # Skepticism sensitivity coefficient
        }

        self.M_E = []
        self.B = []
        self.tuner = CognitiveAutoTuner(epsilon=0.05)
        self.history = []
        self.conflict_history = []

    def get_system_metadata(self):
        recent_conflicts = self.conflict_history[-10:] if self.conflict_history else [0]
        conflict_volatility = sum(recent_conflicts) / max(1, len(recent_conflicts))
        active_unique_contents = len(set(m.content for m in self.M_E))
        cluster_coherence = 0.90 if active_unique_contents == 1 and len(self.M_E) > 1 else 0.50
        footprint_ratio = len(self.M_E) / 15.0

        return {
            "conflict_volatility": conflict_volatility,
            "cluster_coherence": cluster_coherence,
            "footprint_ratio": footprint_ratio
        }

    def evaluate_contradiction(self, m_new, b):
        if "8080" in m_new.content and "9090" in b.content:
            return 1.0
        if "9090" in m_new.content and "8080" in b.content:
            return 1.0
        return 0.0

    def step(self, t, content, initial_salience, embedding):
        m_new = EpisodicMemory(content, t, initial_salience, embedding)
        self.M_E.append(m_new)

        # 1. Retrieve & Reinforce
        for m in self.M_E[:-1]:
            sim = 1.0 if m.content == m_new.content else 0.0
            if sim >= self.params["sigma_sim"]:
                m.r += 1
                m.retrieved = t
                m.salience = 1.0

        # 2. Apply Ebbinghaus Decay & Pruning
        active_ME = []
        for m in self.M_E:
            delta_t = t - m.retrieved
            lambda_i = self.params["lambda_0"] / (1.0 + self.params["gamma"] * m.r)
            m.salience = m.salience * math.exp(-lambda_i * delta_t)
            if m.salience >= self.params["theta_forget"]:
                active_ME.append(m)
        self.M_E = active_ME

        # 3. Contradiction Detection & Multiplicative Belief Revision
        is_conflict = 0
        for b in self.B:
            sim = 0.80  # Assume related concept
            if sim >= self.params["sigma_sim"]:
                chi = self.evaluate_contradiction(m_new, b)
                if chi >= self.params["theta_contra"]:
                    is_conflict = 1
                    old_conf = b.confidence
                    b.confidence *= (1.0 - self.params["eta_skeptic"] * chi * m_new.salience)
                    print(f"  [Revision] t={t:02d} | Belief '{b.content}' confidence degraded: {old_conf:.3f} -> {b.confidence:.3f}")

        self.conflict_history.append(is_conflict)

        # 4. Periodic Clustering, Crystallization, and Re-crystallization
        if t % 5 == 0:
            groups = {}
            for m in self.M_E:
                groups.setdefault(m.content, []).append(m)

            for content_key, cluster in groups.items():
                if content_key == "Background environment logs":
                    continue
                
                recurrence = len(cluster)
                avg_salience = sum(m.salience for m in cluster) / recurrence
                coherence = 1.0
                
                # Equation 3: Crystallization Score
                psi = 0.4 * math.log(recurrence + 1) + 0.4 * avg_salience + 0.2 * coherence

                if psi >= self.params["theta_crystal"]:
                    stale_belief = None
                    for b in self.B:
                        if ("8080" in content_key and "9090" in b.content) or ("9090" in content_key and "8080" in b.content):
                            stale_belief = b
                            break

                    if stale_belief:
                        if stale_belief.confidence < self.params["theta_doubt"]:
                            # Re-crystallization
                            self.B.remove(stale_belief)
                            new_conf = math.tanh(self.params["eta"] * psi)
                            b_new = DurableBelief(content_key, new_conf, t, cluster, embedding)
                            self.B.append(b_new)
                            self.M_E = [m for m in self.M_E if m not in cluster]
                            print(f"  ✨ [Re-crystallization] t={t:02d} | Retired stale belief '{stale_belief.content}' -> Crystallized new belief '{b_new.content}' with confidence {b_new.confidence:.3f}")
                        else:
                            print(f"  [Info] t={t:02d} | Stale belief '{stale_belief.content}' confidence ({stale_belief.confidence:.3f}) is above doubt threshold ({self.params['theta_doubt']:.3f}). Delayed re-crystallization.")
                    else:
                        # Check if exact same belief already exists
                        existing_exact_belief = None
                        for b in self.B:
                            if b.content == content_key:
                                existing_exact_belief = b
                                break
                        if existing_exact_belief:
                            existing_exact_belief.confidence = max(existing_exact_belief.confidence, math.tanh(self.params["eta"] * psi))
                            self.M_E = [m for m in self.M_E if m not in cluster]
                            print(f"  💎 [Consolidation/Reinforcement] t={t:02d} | Reinforced existing belief '{existing_exact_belief.content}' confidence to {existing_exact_belief.confidence:.3f}")
                        else:
                            new_conf = math.tanh(self.params["eta"] * psi)
                            b_new = DurableBelief(content_key, new_conf, t, cluster, embedding)
                            self.B.append(b_new)
                            self.M_E = [m for m in self.M_E if m not in cluster]
                            print(f"  💎 [Crystallization] t={t:02d} | Consolidated episodes into new belief: '{b_new.content}' with initial confidence {b_new.confidence:.3f}")

        # 5. Dynamic Parameter Tuning
        metadata = self.get_system_metadata()
        proposed_params, guard_triggered = self.tuner.tune(metadata, self.params)
        
        if guard_triggered:
            print(f"  🛡️ [Stability Guard Triggered] t={t:02d} | Auto-tuner proposed unsafe doubt threshold ({proposed_params['theta_doubt']:.3f}) for crystal threshold ({proposed_params['theta_crystal']:.3f}). Re-constrained to preserve cognitive safety.")
        
        self.params = proposed_params

        self.history.append({
            "t": t,
            "params": self.params.copy(),
            "M_E_size": len(self.M_E),
            "B_size": len(self.B),
            "beliefs": [(b.content, b.confidence) for b in self.B],
            "guard_triggered": guard_triggered
        })

if __name__ == "__main__":
    sim = MLFSimulation()
    print("=" * 110)
    print("STARTING CLOSED-LOOP COGNITIVE MEMORY LIFECYCLE SIMULATION WITH AUTO-TUNING & STABILITY GUARDS")
    print("=" * 110)

    for t in range(1, 81):
        content = "Background environment logs"
        salience = 0.10
        emb = [0.1] * 128

        if t in [3, 5, 8, 10, 13, 15, 18, 20]:
            content = "Production Server runs on Port 8080"
            salience = 0.90
            emb = [0.8] * 128

        elif t in [30, 32, 34]:
            content = "Production Server runs on Port 9090"
            salience = 0.85
            emb = [-0.8] * 128

        elif t in [50, 52, 54, 56, 58, 60, 62, 64, 66, 68, 70]:
            content = "Production Server runs on Port 9090"
            salience = 0.95
            emb = [-0.8] * 128

        sim.step(t, content, salience, emb)

    # Print final summary
    print("\n" + "=" * 110)
    print("SIMULATION RUN COMPLETE. EVALUATING COGNITIVE PARAMETER TRAJECTORIES:")
    print("=" * 110)
    for idx, step_log in enumerate(sim.history[::5]):
        t = step_log["t"]
        params = step_log["params"]
        b_info = ", ".join([f"'{name}': {conf:.3f}" for name, conf in step_log["beliefs"]]) if step_log["beliefs"] else "None"
        print(f"Step {t:02d} | M_E Size: {step_log['M_E_size']:02d} | Beliefs: [{b_info}]")
        print(f"        | Tuning -> lambda_0: {params['lambda_0']:.3f} | eta_skeptic: {params['eta_skeptic']:.3f} | theta_doubt: {params['theta_doubt']:.3f} | theta_crystal: {params['theta_crystal']:.3f}")
        if step_log["guard_triggered"]:
            print(f"        | 🛡️  [Guard Status]: STABILITY FILTER TRIGGERED AT THIS TIME STEP")
        print("-" * 110)
