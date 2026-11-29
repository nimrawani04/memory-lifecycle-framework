import math
import unittest

from mlf import (
    AllowAllFactChecker,
    Claim,
    ConflictType,
    Experience,
    FactCheckStatus,
    MLFConfig,
    MemoryLifecycleEngine,
    RetrievalQuery,
    StaticFactChecker,
)
from mlf.adapters import CalibratedVerifier, RuleBasedVerifier
from mlf.models import TransitionScore
from mlf.storage import SQLiteStore


class MappingEmbedder:
    def __init__(self, vectors):
        self.vectors = vectors

    def embed(self, text):
        return self.vectors[text]


class MLFEngineTests(unittest.TestCase):
    def make_engine(self, **overrides):
        embedder = overrides.pop("embedder", None)
        values = {
            "consolidation_interval": 1,
            "eta_skeptic": 0.40,
            "max_active_episodes": 20,
            "max_active_beliefs": 10,
        }
        values.update(overrides)
        return MemoryLifecycleEngine(
            MLFConfig(**values),
            user_id="u1",
            embedder=embedder,
            fact_checker=AllowAllFactChecker(),
        )

    def test_scattered_noise_values_do_not_pool_evidence_weight(self):
        engine = self.make_engine()
        for _ in range(2):
            engine.ingest(Experience("port 8080", 1.0, Claim("server", "port", "8080"), user_id="u1"))
        for value in ("443", "22"):
            engine.ingest(Experience(f"port {value}", 1.0, Claim("server", "port", value), user_id="u1"))
        weights = [
            event.details["evidence_weight"]
            for event in engine.events
            if event.event_type == "belief_revised"
        ]
        self.assertEqual(len(weights), 2)
        for weight in weights:
            self.assertAlmostEqual(weight, 1.0 / (1.0 + engine.config.k_ev))

    def test_recent_confirmations_offset_contradicting_evidence(self):
        engine = self.make_engine(consolidation_interval=1)
        for value in ("8080", "8080", "443", "8080", "443"):
            engine.ingest(Experience(f"port {value}", 1.0, Claim("server", "port", value), user_id="u1"))
        revisions = [e.details for e in engine.events if e.event_type == "belief_revised"]
        # The confirmation between the two contradictions is archived but still counts.
        self.assertEqual([r["support_count"] for r in revisions], [0, 1])
        self.assertAlmostEqual(revisions[1]["evidence_weight"], 2.0 / (2.0 + 1.0 + engine.config.k_ev))

    def test_single_trusted_statement_crystallizes(self):
        engine = self.make_engine(consolidation_interval=1, source_weights=(("user", 3.0),))
        engine.ingest(Experience("port 8080", 1.0, Claim("server", "port", "8080"), source="user", user_id="u1"))
        self.assertEqual([b.claim.value for b in engine.active_beliefs], ["8080"])
        untrusted = self.make_engine(consolidation_interval=1)
        untrusted.ingest(Experience("port 8080", 1.0, Claim("server", "port", "8080"), user_id="u1"))
        self.assertEqual(untrusted.active_beliefs, [])

    def test_trusted_dynamic_update_supersedes_without_doubt(self):
        engine = self.make_engine(consolidation_interval=1, source_weights=(("user", 3.0),))
        engine.ingest(Experience("port 8080", 1.0, Claim("server", "port", "8080", valid_from=1), source="user", user_id="u1"))
        engine.ingest(Experience("port 9090", 1.0, Claim("server", "port", "9090", valid_from=2), source="user", user_id="u1"))
        self.assertEqual([b.claim.value for b in engine.active_beliefs], ["9090"])
        self.assertEqual(sum(e.event_type == "belief_superseded" for e in engine.events), 1)
        current = engine.active_beliefs[0]
        self.assertEqual([b.claim.value for b in engine.belief_history(current)], ["8080"])
        # Archive records reloaded from SQLite hold serialized beliefs.
        engine.archive = [SQLiteStore._json_safe_archive(record) for record in engine.archive]
        self.assertEqual([b.claim.value for b in engine.belief_history(current)], ["8080"])

    def test_passive_decay_logs_only_the_crossing_into_doubt(self):
        engine = self.make_engine(consolidation_interval=1, source_weights=(("user", 3.0),), eta_passive=0.2)
        engine.ingest(Experience("port 8080", 1.0, Claim("server", "port", "8080"), source="user", user_id="u1"))
        for i in range(10):
            engine.ingest(Experience(f"note {i}", 0.1, user_id="u1"))
        decays = [e for e in engine.events if e.event_type == "belief_passive_decay"]
        self.assertEqual(len(decays), 1)
        self.assertGreaterEqual(decays[0].details["before"], engine.config.theta_doubt)
        self.assertLess(decays[0].details["after"], engine.config.theta_doubt)

    def test_static_contradiction_and_outweighed_update_do_not_supersede(self):
        for valid_from, label in ((None, "static"), (5, "outweighed update")):
            with self.subTest(label):
                engine = self.make_engine(consolidation_interval=1, source_weights=(("user", 3.0),))
                engine.ingest(Experience("port 8080", 1.0, Claim("server", "port", "8080", valid_from=1), source="user", user_id="u1"))
                # Two untrusted reports (mass 2) against fresh trusted support (mass 3 since they began).
                engine.ingest(Experience("port 9090", 1.0, Claim("server", "port", "9090", valid_from=valid_from), user_id="u1"))
                engine.ingest(Experience("port 8080", 1.0, Claim("server", "port", "8080", valid_from=1), source="user", user_id="u1"))
                engine.ingest(Experience("port 9090", 1.0, Claim("server", "port", "9090", valid_from=valid_from), user_id="u1"))
                self.assertEqual([b.claim.value for b in engine.active_beliefs], ["8080"])
                self.assertFalse(any(e.event_type == "belief_superseded" for e in engine.events))

    def test_minority_value_cannot_crystallize(self):
        engine = self.make_engine(consolidation_interval=5)
        # The minority cluster is older, so it is evaluated first.
        for value in ("443", "443", "8080", "8080", "8080"):
            engine.ingest(Experience(f"port {value}", 1.0, Claim("server", "port", value), user_id="u1"))
        self.assertEqual([b.claim.value for b in engine.active_beliefs], ["8080"])
        rejected = [e for e in engine.events if e.event_type == "consolidation_rejected_dominance"]
        self.assertEqual(len(rejected), 1)
        self.assertLess(rejected[0].details["share"], 0.5)

    def test_crystallized_confidence_respects_coupling_limit(self):
        class PartialFaithfulness:
            def verify(self, cluster, claim):
                return TransitionScore(1.0, 1.0, 0.5)

        engine = MemoryLifecycleEngine(
            MLFConfig(consolidation_interval=1),
            user_id="u1",
            fact_checker=AllowAllFactChecker(),
            transition_verifier=PartialFaithfulness(),
        )
        for _ in range(2):
            engine.ingest(Experience("port 8080", 1.0, Claim("server", "port", "8080"), user_id="u1"))
        self.assertGreater(engine.active_beliefs[0].confidence, engine.config.coupling_limit)

    def test_config_enforces_stability_coupling(self):
        with self.assertRaises(ValueError):
            MLFConfig(theta_doubt=0.95)

    def test_source_weights_must_be_positive(self):
        MLFConfig(source_weights=(("tool", 0.5),))
        for bad in (0.0, -1.0, float("inf")):
            with self.assertRaises(ValueError):
                MLFConfig(source_weights=(("user", bad),))

    def test_signals_are_off_by_default_and_change_only_their_own_case(self):
        def reports_to_doubt(sources, values, **overrides):
            engine = self.make_engine(source_weights=(("user", 2.0),), eta_skeptic=0.12, max_active_episodes=1000,
                                      max_active_beliefs=100, **overrides)
            say = lambda value, source: engine.ingest(Experience(f"Ana lives in {value}.", 1.0, Claim(
                "Ana", "lives in {o}", value, valid_from=engine.clock + 1), source=source, user_id=engine.user_id))
            say("Lisbon", "user")
            for n in range(1, 200):
                say(values[n % len(values)], sources[n % len(sources)])
                if not any(b.claim.value == "Lisbon" and b.confidence >= engine.config.theta_doubt
                           for b in engine.active_beliefs):
                    return n
            return None

        one, base = ("c1",), reports_to_doubt(("c1",), ("Porto",))
        self.assertEqual(base, reports_to_doubt(one, ("Porto",), corroboration_gain=1.0, consistency_power=1.0))
        self.assertLess(reports_to_doubt(("c1", "c2", "c3"), ("Porto",), corroboration_gain=1.0), base)
        scattered = ("Porto", "Faro", "Braga")
        self.assertGreater(reports_to_doubt(one, scattered, consistency_power=1.0), reports_to_doubt(one, scattered))

    def test_trust_learning_makes_a_refuted_channel_pay_more_each_time(self):
        engine = self.make_engine(source_weights=(("user", 2.0),), eta_skeptic=0.12, max_active_episodes=1000,
                                  max_active_beliefs=100, trust_penalty=0.5)

        def say(subject, value, source):
            engine.ingest(Experience(f"{subject} lives in {value}.", 1.0, Claim(
                subject, "lives in {o}", value, valid_from=engine.clock + 1), source=source, user_id=engine.user_id))

        def held(subject, value):
            return any(b.claim.subject == subject and b.claim.value == value
                       and b.confidence >= engine.config.theta_doubt for b in engine.active_beliefs)

        costs = []
        for key in range(3):
            subject = f"P{key}"
            say(subject, "Lisbon", "user")
            for n in range(1, 400):
                say(subject, "Porto", "x")
                if held(subject, "Porto"):
                    costs.append(n)
                    break
            say(subject, "Lisbon", "user")  # the trusted source refutes the adoption
            self.assertTrue(held(subject, "Lisbon"))
        self.assertEqual(len(costs), 3)
        self.assertLess(costs[0], costs[1])
        self.assertLess(costs[1], costs[2])
        self.assertAlmostEqual(engine._source_weights["x"], 0.5**3)
        # A channel never refuted keeps its weight, so its single-channel corrections land as before.
        say("Q", "Lisbon", "user")
        for n in range(1, 400):
            say("Q", "Porto", "h")
            if held("Q", "Porto"):
                break
        self.assertEqual(n, costs[0])
        # Restating a refutation does not punish the same pending reports again.
        say("R", "Lisbon", "user")
        for _ in range(3):
            say("R", "Porto", "y")
        for _ in range(3):
            say("R", "Lisbon", "user")
        self.assertAlmostEqual(engine._source_weights["y"], 0.5)

    def test_trust_min_reports_spares_a_stray_report_but_not_a_flood(self):
        engine = self.make_engine(source_weights=(("user", 2.0),), eta_skeptic=0.12, max_active_episodes=1000,
                                  max_active_beliefs=100, trust_penalty=0.5, trust_min_reports=10)

        def say(subject, value, source, times=1):
            for _ in range(times):
                engine.ingest(Experience(f"{subject} lives in {value}.", 1.0, Claim(
                    subject, "lives in {o}", value, valid_from=engine.clock + 1), source=source, user_id=engine.user_id))

        say("S", "Lisbon", "user")
        say("S", "Porto", "h", 9)  # below the threshold: a misfiled report or two refute no one
        say("S", "Lisbon", "user")
        self.assertEqual(engine._source_weights.get("h", 1.0), 1.0)
        say("T", "Lisbon", "user")
        say("T", "Porto", "x", 10)
        say("T", "Lisbon", "user")
        self.assertAlmostEqual(engine._source_weights["x"], 0.5)
        with self.assertRaises(ValueError):
            MLFConfig(trust_min_reports=0)

    def test_one_trusted_correction_undoes_an_adopted_flood(self):
        # The flood outlasts the switch, so a report is still pending when the trusted source corrects it; the
        # dominance gate weighs it by source weight, so it no longer ties the trusted statement.
        engine = self.make_engine(source_weights=(("user", 2.0),), eta_skeptic=0.12, max_active_episodes=1000,
                                  max_active_beliefs=100, consolidation_interval=1)

        def say(value, source):
            engine.ingest(Experience(f"Ana lives in {value}.", 1.0, Claim(
                "Ana", "lives in {o}", value, valid_from=engine.clock + 1), source=source, user_id=engine.user_id))

        values = lambda: [b.claim.value for b in engine.active_beliefs if b.confidence >= engine.config.theta_doubt]
        say("Lisbon", "user")
        for _ in range(12):
            say("Porto", "x")
        self.assertEqual(values(), ["Porto"])
        say("Lisbon", "user")
        self.assertEqual(values(), ["Lisbon"])

    def test_conviction_level_must_exceed_doubt(self):
        with self.assertRaises(ValueError):
            MLFConfig(theta_conviction=0.30)

    def test_calibrated_verifier_applies_logistic_map(self):
        verifier = CalibratedVerifier(RuleBasedVerifier(), kappa=10.0, mu=0.5)
        old = Claim("server", "port", "8080")
        raw = RuleBasedVerifier().verify(Claim("server", "port", "9090"), old)
        calibrated = verifier.verify(Claim("server", "port", "9090"), old)
        self.assertEqual(calibrated.conflict_type, raw.conflict_type)
        self.assertAlmostEqual(calibrated.score, 1.0 / (1.0 + math.exp(-10.0 * (raw.score - 0.5))))

    def test_default_fact_checker_keeps_unverified_claims_out_of_beliefs(self):
        engine = MemoryLifecycleEngine(
            MLFConfig(consolidation_interval=1),
            user_id="u1",
        )
        claim = Claim("person", "birthplace", "Mars")
        engine.ingest(Experience("person was born on Mars", 1.0, claim, user_id="u1"))
        result = engine.ingest(
            Experience("person was born on Mars", 1.0, claim, user_id="u1")
        )

        self.assertFalse(engine.active_beliefs)
        self.assertTrue(engine.active_episodes)
        self.assertEqual(result.fact_checks[-1].status, FactCheckStatus.UNKNOWN)
        self.assertTrue(
            any(event.event_type == "consolidation_rejected_fact_check" for event in result.events)
        )

    def test_claimless_messages_never_become_durable_beliefs(self):
        engine = MemoryLifecycleEngine(
            MLFConfig(consolidation_interval=1),
            user_id="u1",
            fact_checker=AllowAllFactChecker(),
        )
        result = engine.ingest(Experience("The app runs on port 8080", user_id="u1"))
        result = engine.ingest(Experience("The app runs on port 8080", user_id="u1"))

        self.assertFalse(engine.active_beliefs)
        self.assertTrue(engine.active_episodes)
        self.assertIn("consolidation_rejected_no_claim", [event.event_type for event in result.events])

    def test_reinforcement_stops_boosting_salience_at_cap(self):
        engine = self.make_engine(max_reinforcements=2)
        engine.ingest(Experience("The app runs on port 8080", salience=0.5, user_id="u1"))
        first = engine.active_episodes[0]
        engine.ingest(Experience("The app runs on port 8080", salience=0.5, user_id="u1"))
        self.assertEqual(first.reinforcement_count, 2)
        capped_salience = first.salience

        engine.ingest(Experience("The app runs on port 8080", salience=0.5, user_id="u1"))

        self.assertEqual(first.reinforcement_count, 2)
        self.assertLess(first.salience, capped_salience)

    def test_crystallization_score_matches_rational_recurrence(self):
        engine = self.make_engine()
        claim = Claim("server", "port", "8080")
        for _ in range(2):
            engine.ingest(Experience("server runs on 8080", 1.0, claim, user_id="u1"))
        crystallized = next(
            event for event in engine.events if event.event_type == "belief_crystallized"
        )
        self.assertAlmostEqual(
            math.tanh(2.0 * crystallized.details["score"]),
            engine.active_beliefs[0].confidence,
            places=6,
        )

    def test_semantically_similar_paraphrases_cluster(self):
        first_text = "The server listens on port 8080"
        second_text = "Requests are accepted by the server through port 8080"
        embedder = MappingEmbedder(
            {
                first_text: (1.0, 0.0, 0.0),
                second_text: (0.995, 0.1, 0.0),
                "server port 8080": (1.0, 0.0, 0.0),
            }
        )
        engine = self.make_engine(embedder=embedder, sigma_cluster=0.99)
        claim = Claim("server", "port", "8080")

        engine.ingest(Experience(first_text, 1.0, claim, user_id="u1"))
        result = engine.ingest(Experience(second_text, 1.0, claim, user_id="u1"))

        self.assertEqual(len(engine.active_beliefs), 1)
        self.assertEqual(len(result.created_belief_ids), 1)

    def test_sigma_cluster_controls_embedding_neighborhood(self):
        first_text = "A user saved a draft"
        second_text = "The user stored a draft"
        embedder = MappingEmbedder(
            {
                first_text: (1.0, 0.0, 0.0),
                second_text: (0.995, 0.1, 0.0),
            }
        )
        engine = self.make_engine(embedder=embedder, sigma_cluster=0.999)

        engine.ingest(Experience(first_text, 1.0, user_id="u1"))
        engine.ingest(Experience(second_text, 1.0, user_id="u1"))

        self.assertEqual(engine._build_clusters(), [])

    def test_unrelated_claimless_embeddings_do_not_cluster(self):
        first_text = "The ocean tide is high"
        second_text = "A database index needs rebuilding"
        embedder = MappingEmbedder(
            {
                first_text: (1.0, 0.0, 0.0),
                second_text: (0.0, 1.0, 0.0),
            }
        )
        engine = self.make_engine(embedder=embedder, sigma_cluster=0.90)

        engine.ingest(Experience(first_text, 1.0, user_id="u1"))
        engine.ingest(Experience(second_text, 1.0, user_id="u1"))

        self.assertEqual(engine._build_clusters(), [])

    def test_structured_contradictory_values_do_not_merge(self):
        first_text = "The server listens on port 8080"
        second_text = "The server listens on port 9090"
        embedder = MappingEmbedder(
            {
                first_text: (1.0, 0.0, 0.0),
                second_text: (1.0, 0.0, 0.0),
            }
        )
        engine = self.make_engine(embedder=embedder, sigma_cluster=0.90)
        first_claim = Claim("server", "port", "8080")
        second_claim = Claim("server", "port", "9090")

        engine.ingest(Experience(first_text, 1.0, first_claim, user_id="u1"))
        engine.ingest(Experience(second_text, 1.0, second_claim, user_id="u1"))

        self.assertEqual(engine._build_clusters(), [])

    def test_low_variance_spam_is_rejected_before_crystallization(self):
        texts = ["The moon is made of glass"] * 3
        embedder = MappingEmbedder({texts[0]: (1.0, 0.0, 0.0)})
        engine = self.make_engine(
            embedder=embedder,
            sigma_cluster=0.90,
            theta_variance_floor=0.05,
        )
        claim = Claim("moon", "material", "glass")

        results = [
            engine.ingest(Experience(text, 1.0, claim, user_id="u1"))
            for text in texts
        ]

        self.assertFalse(engine.active_beliefs)
        self.assertEqual(len(engine.active_episodes), 3)
        self.assertTrue(
            any(
                event.event_type == "consolidation_rejected_variance"
                for result in results
                for event in result.events
            )
        )

    def test_low_salience_cluster_is_rejected_before_crystallization(self):
        first_text = "The service uses port 8080"
        second_text = "Port 8080 is used by the service"
        embedder = MappingEmbedder(
            {
                first_text: (1.0, 0.0, 0.0),
                second_text: (0.99, 0.1, 0.0),
            }
        )
        engine = self.make_engine(
            embedder=embedder,
            sigma_cluster=0.90,
            theta_forget=0.0,
        )
        claim = Claim("service", "port", "8080")

        results = [
            engine.ingest(Experience(text, 0.16, claim, user_id="u1"))
            for text in (first_text, second_text)
        ]

        self.assertFalse(engine.active_beliefs)
        self.assertEqual(len(engine.active_episodes), 2)
        self.assertTrue(
            any(
                event.event_type == "consolidation_rejected_salience"
                for result in results
                for event in result.events
            )
        )

    def test_persistent_dynamic_conflict_recrystallizes(self):
        engine = self.make_engine()
        old_claim = Claim("server", "port", "8080", valid_from=0)
        new_claim = Claim("server", "port", "9090", valid_from=10)

        engine.ingest(Experience("server runs on 8080", 1.0, old_claim, user_id="u1"))
        engine.ingest(Experience("server runs on 8080", 1.0, old_claim, user_id="u1"))
        self.assertEqual(len(engine.active_beliefs), 1)
        self.assertEqual(engine.active_beliefs[0].claim.value, "8080")

        results = []
        for _ in range(5):
            results.append(
                engine.ingest(
                    Experience("server runs on 9090", 0.9, new_claim, user_id="u1")
                )
            )

        self.assertEqual(len(engine.active_beliefs), 1)
        belief = engine.active_beliefs[0]
        self.assertEqual(belief.claim.value, "9090")
        self.assertTrue(any(result.retired_belief_ids for result in results))
        self.assertGreaterEqual(len(engine.archive), 3)

    def test_rule_verifier_distinguishes_conflict_types(self):
        verifier = RuleBasedVerifier()
        old = Claim("person", "lives_in", "Delhi", valid_from=0)
        new = Claim("person", "lives_in", "Srinagar", valid_from=10)
        static = Claim("person", "birthplace", "Delhi")
        false = Claim("person", "birthplace", "Srinagar")
        morning = Claim("person", "drink", "tea", conditions=(("time", "morning"),))
        evening = Claim("person", "drink", "coffee", conditions=(("time", "evening"),))

        self.assertEqual(verifier.verify(new, old).conflict_type, ConflictType.DYNAMIC_UPDATE)
        self.assertEqual(verifier.verify(false, static).conflict_type, ConflictType.STATIC_CONTRADICTION)
        self.assertEqual(
            verifier.verify(evening, morning).conflict_type,
            ConflictType.CONDITIONAL_COEXISTENCE,
        )

    def test_retrieval_uses_time_and_conditions(self):
        engine = self.make_engine()
        tea = Claim("person", "drink", "tea", conditions=(("time", "morning"),))
        coffee = Claim("person", "drink", "coffee", conditions=(("time", "evening"),))
        engine.ingest(Experience("morning tea", 1.0, tea, user_id="u1"))
        engine.ingest(Experience("morning tea", 1.0, tea, user_id="u1"))
        engine.ingest(Experience("evening coffee", 1.0, coffee, user_id="u1"))
        engine.ingest(Experience("evening coffee", 1.0, coffee, user_id="u1"))

        self.assertEqual(len(engine.active_beliefs), 2)
        retrieved = engine.retrieve(
            RetrievalQuery("person drink", conditions=(("time", "morning"),))
        )
        self.assertTrue(retrieved)
        self.assertTrue(all(item.claim.value == "tea" for item in retrieved))

    def test_explicit_query_claim_can_retrieve_exact_proposition(self):
        engine = self.make_engine()
        claim = Claim("service", "port", "8080")
        engine.ingest(
            Experience("The service listens on port 8080", 1.0, claim, user_id="u1")
        )

        retrieved = engine.retrieve(
            RetrievalQuery(
                "Which port does the service use?",
                claim=claim,
            )
        )

        self.assertTrue(retrieved)
        self.assertEqual(retrieved[0].claim.proposition_key, claim.proposition_key)

    def test_explicit_capacity_keeps_hot_state_bounded(self):
        engine = self.make_engine(
            consolidation_interval=100,
            max_active_episodes=2,
            max_active_beliefs=2,
        )
        for index in range(5):
            engine.ingest(Experience(f"event {index}", 1.0, user_id="u1"))
        self.assertLessEqual(len(engine.active_episodes), 2)
        self.assertGreaterEqual(len(engine.archive), 3)

    def test_contradicted_new_claim_cannot_change_trusted_belief(self):
        old_claim = Claim("server", "port", "8080", valid_from=0)
        new_claim = Claim("server", "port", "9090", valid_from=10)
        engine = MemoryLifecycleEngine(
            MLFConfig(consolidation_interval=1, eta_skeptic=0.40),
            user_id="u1",
            fact_checker=StaticFactChecker(
                supported=[old_claim],
                contradicted=[new_claim],
            ),
        )
        engine.ingest(Experience("server runs on 8080", 1.0, old_claim, user_id="u1"))
        engine.ingest(Experience("server runs on 8080", 1.0, old_claim, user_id="u1"))
        confidence_before = engine.active_beliefs[0].confidence

        result = engine.ingest(
            Experience("server runs on 9090", 1.0, new_claim, user_id="u1")
        )

        self.assertEqual(engine.active_beliefs[0].claim.value, "8080")
        self.assertAlmostEqual(engine.active_beliefs[0].confidence, confidence_before * 0.999, places=6)
        self.assertTrue(
            any(event.event_type == "belief_revision_blocked" for event in result.events)
        )

    def test_user_scope_isolated(self):
        first = self.make_engine()
        second = self.make_engine()
        claim = Claim("user", "timezone", "UTC")
        first.ingest(Experience("user timezone is UTC", 1.0, claim, user_id="u1"))
        first.ingest(Experience("user timezone is UTC", 1.0, claim, user_id="u1"))

        self.assertTrue(first.active_beliefs)
        self.assertFalse(second.active_beliefs)
        with self.assertRaises(ValueError):
            first.ingest(Experience("wrong scope", user_id="u2"))


if __name__ == "__main__":
    unittest.main()
