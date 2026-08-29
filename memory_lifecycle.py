class MemoryLifecycleFramework:
    def __init__(self, lambda_0, gamma, theta_forget, theta_crystal, 
                 theta_doubt, theta_contra, sigma_retrieve, sigma_conflict,
                 sigma_cluster, eta, eta_skeptic, consolidation_interval=10,
                 alpha=0.4, beta=0.3, delta=0.3, k_rec=5.0, k_ev=2.0,
                 r_max=5, theta_garbage=0.05, t_garbage=50,
                 eta_passive=0.001, theta_faithful=0.80, theta_entropy=1.5,
                 theta_salience_floor=0.20):
        # Additional GC, passive decay, and security params initialized
        self.eta_passive = eta_passive
        self.theta_faithful = theta_faithful
        self.theta_entropy = theta_entropy
        self.theta_salience_floor = theta_salience_floor
        self.M_E = []             # Episodic memory buffer
        self.B = []               # Belief base of durable beliefs
        self.lambda_0 = lambda_0
        self.gamma = gamma
        self.theta_forget = theta_forget
        self.theta_crystal = theta_crystal
        self.theta_doubt = theta_doubt
        self.theta_contra = theta_contra
        self.sigma_retrieve = sigma_retrieve
        self.sigma_conflict = sigma_conflict
        self.sigma_cluster = sigma_cluster
        self.eta = eta
        self.eta_skeptic = eta_skeptic
        self.consolidation_interval = consolidation_interval

        self.alpha = alpha
        self.beta = beta
        self.delta = delta
        self.k_rec = k_rec
        self.k_ev = k_ev
        self.r_max = r_max
        self.theta_garbage = theta_garbage
        self.t_garbage = t_garbage
        self.belief_doubt_timers = {} # Tracks low-confidence steps
        self.eta_passive = eta_passive
        self.theta_faithful = theta_faithful
        self.theta_entropy = theta_entropy
        self.theta_salience_floor = theta_salience_floor

        # Ensure mathematical stability coupling inequality is satisfied
        assert self.theta_doubt < math.tanh(self.eta * self.theta_crystal), \
            "Stability coupling inequality violated: theta_doubt must be < tanh(eta * theta_crystal)"

    def step(self, current_time, raw_experience):
        # Phase 1: Ingestion & Caching of Semantic Embedding
        content, initial_salience = raw_experience
        m_new = {
            "content": content,
            "created": current_time,
            "retrieved": current_time,
            "r": 1,
            "salience": initial_salience,
            "embedding": get_embedding(content)  # Cached once
        }
        self.M_E.append(m_new)
        
        # Phase 1.5: Retrieve & Reinforce Similar Memories
        self.retrieve_and_reinforce(m_new, current_time)
        
        # Phase 2: Salience-Based Decay
        self.apply_decay(current_time)
        
        # Phase 3 & 5: Contradiction & Belief Revision
        self.detect_and_revise(m_new, current_time)
        
        # Phase 4 & 6: Clustering & Consolidation (Executed periodically)
        if current_time % self.consolidation_interval == 0:
            self.periodic_consolidation(current_time)
            
        # Phase 6.5: Passive Belief Decay
        self.apply_passive_decay(current_time)
            
        # Phase 7: Garbage Collection Sweep
        self.garbage_collection_sweep(current_time)

    def retrieve_and_reinforce(self, m_new, current_time):
        for m in self.M_E:
            if m != m_new:
                if cosine_similarity(m_new["embedding"], m["embedding"]) >= self.sigma_retrieve:
                    # Gating Check: Only reinforce if consistent with active Belief Base
                    is_consistent = True
                    for b in self.B:
                        if b["confidence"] >= 0.70 and cosine_similarity(m["embedding"], b["embedding"]) >= self.sigma_conflict:
                            chi = evaluate_logical_contradiction(m["content"], b["content"])
                            if chi >= self.theta_contra:
                                is_consistent = False
                                break
                    if is_consistent:
                        m["r"] = min(m["r"] + 1, self.r_max) # Cap reinforcement count
                        m["retrieved"] = current_time
                        # Incremental Salience Boost to prevent "living-dead memory" accumulation
                        m["salience"] = min(m["salience"] + 0.1 * m_new["salience"], 1.0)

    def apply_decay(self, current_time):
        active_M_E = []
        for m in self.M_E:
            delta_t = current_time - m["retrieved"]
            lambda_i = self.lambda_0 / (1.0 + self.gamma * m["r"])
            m["salience"] = m["salience"] * math.exp(-lambda_i * delta_t)
            if m["salience"] >= self.theta_forget:
                active_M_E.append(m)
        self.M_E = active_M_E

    def detect_and_revise(self, m_new, current_time):
        for b in self.B:
            if cosine_similarity(m_new["embedding"], b["embedding"]) >= self.sigma_conflict:
                # Active logical verification
                chi = evaluate_logical_contradiction(m_new["content"], b["content"])
                if chi >= self.theta_contra:
                    # Compute Evidence Weight based on contradictory episodes in M_E
                    conflicting_episodes = [m for m in self.M_E if cosine_similarity(m["embedding"], b["embedding"]) >= self.sigma_conflict and evaluate_logical_contradiction(m["content"], b["content"]) >= self.theta_contra]
                    w_ev = len(conflicting_episodes) / (len(conflicting_episodes) + self.k_ev)
                    # Evidence-Weighted Multiplicative Exponential Degradation
                    b["confidence"] *= (1.0 - self.eta_skeptic * chi * m_new["salience"] * w_ev)
                    b["last_updated"] = current_time
                    m_new["r"] = min(m_new["r"] + 1, self.r_max)  # Reinforce contradictory episode

    def periodic_consolidation(self, current_time):
        clusters = perform_semantic_clustering(self.M_E, self.sigma_cluster)
        for cluster in clusters:
            psi = compute_crystallization_score(cluster)
            if psi >= self.theta_crystal:
                contradicted_belief = self.find_contradicted_belief(cluster)
                if contradicted_belief:
                    if contradicted_belief["confidence"] < self.theta_doubt:
                        # Re-crystallization
                        self.B.remove(contradicted_belief)
                        b_new = self.crystallize_cluster(cluster, psi, current_time)
                        self.B.append(b_new)
                        self.M_E = [m for m in self.M_E if m not in cluster]
                else:
                    # Standard Crystallization
                    b_new = self.crystallize_cluster(cluster, psi, current_time)
                    self.B.append(b_new)
                    self.M_E = [m for m in self.M_E if m not in cluster]

    def apply_passive_decay(self, current_time):
        # Passively decay beliefs not updated in the current step
        for b in self.B:
            if b["last_updated"] < current_time:
                b["confidence"] *= (1.0 - self.eta_passive)

    def crystallize_cluster(self, cluster, psi, current_time):
        # Sybil attack defense: Information Entropy & Salience Floor checks
        avg_salience = sum(m["salience"] for m in cluster) / len(cluster)
        if avg_salience < self.theta_salience_floor:
            return None # Reject weak adversarial clusters
            
        entropy = compute_shannon_entropy(cluster)
        if entropy < self.theta_entropy:
            return None # Reject redundant duplicate spam
            
        synthesized_content = synthesize_with_llm(cluster)
        # Write-path Faithfulness Verification
        h_score = evaluate_synthesis_faithfulness(synthesized_content, cluster)
        if h_score < self.theta_faithful:
            return None # Reject unfaithful/hallucinated crystallization
            
        confidence = math.tanh(self.eta * psi) * h_score
        return {
            "id": generate_unique_id(), # Stable unique identifier
            "content": synthesized_content,
            "confidence": confidence,
            "last_updated": current_time,
            "evidence": cluster,
            "embedding": get_embedding(synthesized_content)  # Cached once
        }

    def find_contradicted_belief(self, cluster):
        cluster_content = " ".join([m["content"] for m in cluster])
        e_c = get_embedding(cluster_content)
        for b in self.B:
            if cosine_similarity(e_c, b["embedding"]) >= self.sigma_conflict:
                chi = evaluate_logical_contradiction(cluster_content, b["content"])
                if chi >= self.theta_contra:
                    return b
        return None

    def compute_crystallization_score(self, cluster):
        rec_term = len(cluster) / (len(cluster) + self.k_rec)
        avg_salience = sum(m["salience"] for m in cluster) / len(cluster)
        # Handle singleton coherence division-by-zero boundary case
        coherence = 1.0 if len(cluster) <= 1 else compute_semantic_coherence(cluster)
        return self.alpha * rec_term + self.beta * avg_salience + self.delta * coherence

    def garbage_collection_sweep(self, current_time):
        active_B = []
        for b in self.B:
            b_id = b["id"]
            if b["confidence"] < self.theta_doubt:
                # Increment continuous doubt timer
                self.belief_doubt_timers[b_id] = self.belief_doubt_timers.get(b_id, 0) + 1
                if b["confidence"] < self.theta_garbage and self.belief_doubt_timers[b_id] >= self.t_garbage:
                    # Garbage collect / Purge belief
                    archive_to_cold_storage(b)
                    continue
            else:
                # Reset the timer when confidence recovers
                self.belief_doubt_timers[b_id] = 0
            active_B.append(b)
        self.B = active_B