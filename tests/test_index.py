import math
import tempfile
import unittest
from pathlib import Path

from mlf import (
    AllowAllFactChecker,
    Claim,
    Experience,
    MLFConfig,
    MemoryLifecycleEngine,
    RetrievalQuery,
    SQLiteStore,
)
from mlf.index import ExactVectorIndex, VectorMatch
from mlf.models import StepResult


class ExactVectorIndexTests(unittest.TestCase):
    def test_search_orders_by_score_then_id_and_supports_min_score(self):
        index = ExactVectorIndex()
        index.upsert("b", (1.0, 0.0))
        index.upsert("a", (1.0, 0.0))
        index.upsert("c", (-1.0, 0.0))

        self.assertEqual(
            index.search((1.0, 0.0), 3),
            [
                VectorMatch("a", 1.0),
                VectorMatch("b", 1.0),
                VectorMatch("c", -1.0),
            ],
        )
        self.assertEqual(index.search((1.0, 0.0), 3, min_score=1.0), [VectorMatch("a", 1.0), VectorMatch("b", 1.0)])

    def test_vectors_dimensions_and_search_arguments_are_validated(self):
        index = ExactVectorIndex()

        for vector in ((), (math.nan,), (math.inf,), (0.0, 0.0)):
            with self.subTest(vector=vector):
                with self.assertRaises((TypeError, ValueError)):
                    index.upsert("item", vector)

        index.upsert("item", (1.0, 0.0))
        with self.assertRaises(ValueError):
            index.upsert("other", (1.0, 0.0, 0.0))
        with self.assertRaises(ValueError):
            index.search((1.0, 0.0, 0.0), 1)
        for top_k in (0, -1, True):
            with self.subTest(top_k=top_k):
                with self.assertRaises(ValueError):
                    index.search((1.0, 0.0), top_k)
        with self.assertRaises(ValueError):
            index.search((1.0, 0.0), 1, min_score=math.nan)

    def test_vector_match_is_immutable(self):
        match = VectorMatch("item", 0.5)
        with self.assertRaises((AttributeError, TypeError)):
            match.score = 0.6


class SpyVectorIndex:
    def __init__(self) -> None:
        self.delegate = ExactVectorIndex()
        self.upserts: list[str] = []
        self.removes: list[str] = []
        self.searches: list[tuple[int, float | None]] = []

    def upsert(self, item_id, vector):
        self.upserts.append(item_id)
        self.delegate.upsert(item_id, vector)

    def remove(self, item_id):
        self.removes.append(item_id)
        self.delegate.remove(item_id)

    def search(self, vector, top_k, min_score=None):
        self.searches.append((top_k, min_score))
        return self.delegate.search(vector, top_k, min_score)


class EngineVectorIndexTests(unittest.TestCase):
    def test_factory_indexes_are_separate_and_follow_engine_lifecycle(self):
        indexes: list[SpyVectorIndex] = []

        def factory():
            index = SpyVectorIndex()
            indexes.append(index)
            return index

        engine = MemoryLifecycleEngine(
            MLFConfig(consolidation_interval=1),
            user_id="index-test",
            fact_checker=AllowAllFactChecker(),
            vector_index_factory=factory,
        )
        self.assertEqual(len(indexes), 2)
        self.assertIsNot(indexes[0], indexes[1])

        claim = Claim("server", "port", "8080")
        engine.ingest(Experience("server runs on port 8080", 1.0, claim, user_id="index-test"))
        result = engine.ingest(
            Experience("server runs on port 8080", 1.0, claim, user_id="index-test")
        )

        belief = engine.active_beliefs[0]
        self.assertEqual(len(engine.active_episodes), 0)
        self.assertTrue(
            set(result.archived_episode_ids).issubset(set(indexes[0].removes))
        )
        self.assertIn(belief.belief_id, indexes[1].upserts)
        self.assertTrue(result.created_belief_ids)

        retrieved = engine.retrieve(RetrievalQuery("server port 8080"))
        self.assertEqual(retrieved[0].memory_id, belief.belief_id)
        self.assertEqual(indexes[1].searches[-1][0], len(engine.active_beliefs))
        self.assertEqual(indexes[0].searches, [])

        upserts_before_support = len(indexes[1].upserts)
        engine.ingest(Experience("server runs on port 8080", 1.0, claim, user_id="index-test"))
        engine.ingest(Experience("server runs on port 8080", 1.0, claim, user_id="index-test"))
        self.assertGreater(len(indexes[1].upserts), upserts_before_support)
        self.assertNotIn(belief.belief_id, indexes[1].removes)

        engine._retire_belief(belief, "test_retirement", StepResult(engine.clock, "test"))
        self.assertIn(belief.belief_id, indexes[1].removes)
        self.assertEqual(indexes[1].delegate.search(belief.embedding, 1), [])

    def test_startup_load_rebuilds_both_indexes(self):
        with tempfile.TemporaryDirectory() as directory:
            store = SQLiteStore(str(Path(directory) / "mlf.sqlite3"), user_id="persisted")
            first = MemoryLifecycleEngine(
                MLFConfig(consolidation_interval=1),
                user_id="persisted",
                fact_checker=AllowAllFactChecker(),
                store=store,
            )
            claim = Claim("service", "port", "8080")
            first.ingest(Experience("service port 8080", 1.0, claim, user_id="persisted"))
            first.ingest(Experience("service port 8080", 1.0, claim, user_id="persisted"))
            belief_id = first.active_beliefs[0].belief_id

            indexes: list[SpyVectorIndex] = []

            def factory():
                index = SpyVectorIndex()
                indexes.append(index)
                return index

            restored = MemoryLifecycleEngine(
                MLFConfig(consolidation_interval=1),
                user_id="persisted",
                fact_checker=AllowAllFactChecker(),
                store=store,
                vector_index_factory=factory,
            )

            self.assertEqual(len(indexes), 2)
            self.assertEqual(indexes[0].upserts, [])
            self.assertIn(belief_id, indexes[1].upserts)
            self.assertEqual(restored.retrieve("service port 8080")[0].memory_id, belief_id)
            store.close()

    def test_retrieval_overfetches_active_candidates_before_gates(self):
        indexes: list[SpyVectorIndex] = []

        def factory():
            index = SpyVectorIndex()
            indexes.append(index)
            return index

        engine = MemoryLifecycleEngine(
            MLFConfig(consolidation_interval=100),
            user_id="candidate-test",
            vector_index_factory=factory,
        )
        engine.ingest(Experience("alpha event", user_id="candidate-test"))
        engine.ingest(Experience("beta event", user_id="candidate-test"))

        engine.retrieve(RetrievalQuery("event", top_k=1))

        self.assertEqual(indexes[0].searches[-1][0], len(engine.active_episodes))
        self.assertEqual(indexes[1].searches, [])


if __name__ == "__main__":
    unittest.main()
