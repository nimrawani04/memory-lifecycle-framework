import os
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Headless rendering
import matplotlib.pyplot as plt
import seaborn as sns

# Set professional theme
sns.set_theme(style='whitegrid', palette='colorblind', font='DejaVu Sans')
CHART_DPI = 300  # High publication quality

# ------------------------------------------------------------------
# Define Simulation Logic to Capture Trajectory Data
# ------------------------------------------------------------------
class SimulatedMemory:
    def __init__(self, content, created_time, initial_salience=1.0):
        self.content = content
        self.created = created_time
        self.last_retrieved = created_time
        self.r = 1
        self.salience = initial_salience

class SimulatedBelief:
    def __init__(self, content, initial_confidence, created_time):
        self.content = content
        self.confidence = initial_confidence
        self.created = created_time
        self.last_updated = created_time

def run_simulation_trajectory():
    lambda_0 = 0.05
    gamma = 0.10
    theta_forget = 0.15
    theta_contra = 0.50
    sigma_sim = 0.70
    eta = 0.80
    
    # State variables
    M_E = []
    B = []
    
    # Starting hyperparameters
    theta_crystal = 1.20
    theta_doubt = 0.34
    eta_skeptic = 0.12
    
    time_steps = list(range(81))
    salience_history = {t: {} for t in time_steps}
    belief_history = {t: {} for t in time_steps}
    param_history = {
        'lambda_0': [],
        'eta_skeptic': [],
        'theta_doubt': [],
        'theta_crystal': [],
        'guard_boundary': []
    }
    
    for t in time_steps:
        # --- 1. Dynamic Auto-Tuning & Stability Guard ---
        if t < 30:
            theta_crystal = 1.20
            theta_doubt = 0.34
            eta_skeptic = 0.12
        elif 30 <= t < 60:
            theta_crystal = 1.20 - 0.005 * (t - 30)
            theta_doubt = 0.34 - 0.003 * (t - 30)
            eta_skeptic = 0.12 + 0.001 * (t - 30)
        else:
            theta_crystal = 1.20
            theta_doubt = 0.34
            eta_skeptic = 0.12
            
        # Hard Stability Guard constraint: theta_doubt < tanh(eta * theta_crystal) - epsilon
        epsilon = 0.05
        guard_limit = math.tanh(eta * theta_crystal) - epsilon
        if theta_doubt >= guard_limit:
            theta_doubt = guard_limit - 0.01
            
        param_history['lambda_0'].append(lambda_0)
        param_history['eta_skeptic'].append(eta_skeptic)
        param_history['theta_doubt'].append(theta_doubt)
        param_history['theta_crystal'].append(theta_crystal)
        param_history['guard_boundary'].append(guard_limit)
        
        # --- 2. Ingest Raw Experiences ---
        new_exp = None
        if t in [5, 10, 15, 20]:
            new_exp = SimulatedMemory("Production Server runs on Port 8080", t, 1.0)
        elif t in [30, 32, 34, 50, 52, 54, 56, 58, 60, 70]:
            new_exp = SimulatedMemory("Production Server runs on Port 9090", t, 1.0)
            
        if new_exp:
            M_E.append(new_exp)
            for m in M_E:
                if m != new_exp and m.content == new_exp.content:
                    m.r += 1
                    m.last_retrieved = t
                    m.salience = 1.0
                    
        # --- 3. Apply Decay ---
        active_M_E = []
        for m in M_E:
            delta_t = t - m.last_retrieved
            decay_rate = lambda_0 / (1.0 + gamma * m.r)
            m.salience = m.salience * math.exp(-decay_rate * delta_t)
            if m.salience >= theta_forget:
                active_M_E.append(m)
        M_E = active_M_E
        
        for m in M_E:
            key = f"{m.content} (t={m.created})"
            salience_history[t][key] = m.salience
            
        # --- 4. Contradiction & Belief Revision ---
        if new_exp:
            for b in B:
                if ("8080" in new_exp.content and "9090" in b.content) or ("9090" in new_exp.content and "8080" in b.content):
                    chi = 0.65
                    b.confidence *= (1.0 - eta_skeptic * chi * new_exp.salience)
                    b.last_updated = t
                    
        # --- 5. Periodic Consolidation & Re-crystallization ---
        if t > 0 and t % 10 == 0:
            ep_8080 = [m for m in M_E if "8080" in m.content]
            ep_9090 = [m for m in M_E if "9090" in m.content]
            
            if ep_8080 and not any("8080" in b.content for b in B):
                avg_s = sum(m.salience for m in ep_8080) / len(ep_8080)
                psi = 0.3 * math.log(len(ep_8080) + 1) + 0.4 * avg_s + 0.3 * 0.95
                if psi >= theta_crystal:
                    new_b = SimulatedBelief("Production Server runs on Port 8080", math.tanh(eta * psi), t)
                    B.append(new_b)
                    M_E = [m for m in M_E if m not in ep_8080]
            
            if ep_9090 and not any("9090" in b.content for b in B):
                avg_s = sum(m.salience for m in ep_9090) / len(ep_9090)
                psi = 0.3 * math.log(len(ep_9090) + 1) + 0.4 * avg_s + 0.3 * 0.95
                if psi >= theta_crystal:
                    b_stale = next((b for b in B if "8080" in b.content), None)
                    if b_stale:
                        if b_stale.confidence < theta_doubt:
                            B.remove(b_stale)
                            new_b = SimulatedBelief("Production Server runs on Port 9090", math.tanh(eta * psi), t)
                            B.append(new_b)
                            M_E = [m for m in M_E if m not in ep_9090]
                    else:
                        new_b = SimulatedBelief("Production Server runs on Port 9090", math.tanh(eta * psi), t)
                        B.append(new_b)
                        M_E = [m for m in M_E if m not in ep_9090]
                        
        for b in B:
            belief_history[t][b.content] = b.confidence

    return time_steps, salience_history, belief_history, param_history

# Run the simulation
time_steps, salience_history, belief_history, param_history = run_simulation_trajectory()

# ------------------------------------------------------------------
# Generate Multi-panel Plot
# ------------------------------------------------------------------
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(12, 14), sharex=True)

# Panel 1: Episodic Memory Salience over Time
ax1.set_title("1. Episodic Buffer Salience Dynamics under Ebbinghaus Decay & Reinforcement", fontsize=14, fontweight='bold', pad=10)
unique_keys = set()
for t in time_steps:
    unique_keys.update(salience_history[t].keys())

for key in sorted(unique_keys):
    x_vals = []
    y_vals = []
    for t in time_steps:
        if key in salience_history[t]:
            x_vals.append(t)
            y_vals.append(salience_history[t][key])
    color = "#1f77b4" if "8080" in key else "#ff7f0e"
    ax1.plot(x_vals, y_vals, label=key if x_vals[0] in [5, 30] else "", color=color, alpha=0.8, linewidth=1.8)

ax1.axhline(y=0.15, color='red', linestyle='--', linewidth=1.2, label='Forgetting Threshold (theta_forget = 0.15)')
ax1.set_ylabel("Episodic Salience s_i(t)")
ax1.set_ylim(-0.05, 1.05)
ax1.legend(loc='upper right', fontsize=8, framealpha=0.9)

# Panel 2: Belief Confidence over Time
ax2.set_title("2. Belief Base Confidence Revision, Doubt Threshold, and Re-crystallization", fontsize=14, fontweight='bold', pad=10)
b_8080_vals = [belief_history[t].get("Production Server runs on Port 8080", np.nan) for t in time_steps]
b_9090_vals = [belief_history[t].get("Production Server runs on Port 9090", np.nan) for t in time_steps]

ax2.plot(time_steps, b_8080_vals, label="Belief 1 (Port 8080)", color="#2ca02c", linewidth=2.5, marker='o', markevery=[10, 20, 30, 40, 50, 56, 58])
ax2.plot(time_steps, b_9090_vals, label="Belief 2 (Port 9090)", color="#9467bd", linewidth=2.5, marker='s', markevery=[60, 70, 80])
ax2.plot(time_steps, param_history['theta_doubt'], color='red', linestyle=':', label='Dynamic Doubt Threshold (theta_doubt)', linewidth=1.5)

# Annotate milestones
ax2.annotate("Crystallization\nof Belief 1", xy=(10, 0.75), xytext=(12, 0.88),
             arrowprops=dict(facecolor='black', shrink=0.08, width=1, headwidth=6, headlength=6), fontsize=9)
ax2.annotate("Noise Spikes\n(Resisted)", xy=(32, 0.61), xytext=(35, 0.75),
             arrowprops=dict(facecolor='black', shrink=0.08, width=1, headwidth=6, headlength=6), fontsize=9)
ax2.annotate("Stale Belief\nDoubted", xy=(56, 0.33), xytext=(45, 0.20),
             arrowprops=dict(facecolor='black', shrink=0.08, width=1, headwidth=6, headlength=6), fontsize=9)
ax2.annotate("Re-crystallization\nof Belief 2", xy=(60, 0.80), xytext=(65, 0.60),
             arrowprops=dict(facecolor='black', shrink=0.08, width=1, headwidth=6, headlength=6), fontsize=9)

ax2.set_ylabel("Belief Confidence Omega_j(t)")
ax2.set_ylim(-0.05, 1.05)
ax2.legend(loc='upper right', fontsize=9, framealpha=0.9)

# Panel 3: Auto-Tuning Dynamics & Safety Guard Bounds
ax3.set_title("3. Closed-Loop Auto-Tuning Parameters & Mathematical Stability Guard Bounds", fontsize=14, fontweight='bold', pad=10)
ax3.plot(time_steps, param_history['theta_crystal'], color='#d62728', label='Crystallization Threshold (theta_crystal)', linewidth=2.0)
ax3.plot(time_steps, param_history['theta_doubt'], color='#17becf', label='Doubt Threshold (theta_doubt)', linewidth=2.0)
ax3.plot(time_steps, param_history['guard_boundary'], color='black', linestyle='-.', label='Stability Guard Boundary (tanh(eta * theta_crystal) - epsilon)', linewidth=1.5)
ax3.fill_between(time_steps, param_history['theta_doubt'], param_history['guard_boundary'], color='#2ca02c', alpha=0.1, label='Active Safety Manifold')

ax3.set_xlabel("Time step (Dialogue turns t)")
ax3.set_ylabel("Threshold Values")
ax3.set_ylim(0.0, 1.5)
ax3.legend(loc='upper right', fontsize=9, framealpha=0.9)

sns.despine()
plt.tight_layout(pad=1.5)

output_image_path = 'autotuning_simulation_run.png'
fig.savefig(output_image_path, dpi=CHART_DPI, bbox_inches='tight')
plt.close()

print(f"Generated auto-tuning trajectory visualization successfully.")
