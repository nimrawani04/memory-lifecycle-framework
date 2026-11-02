import json
import math
import unittest
from dataclasses import FrozenInstanceError

from mlf import MLFConfig
from mlf.tuning import (
    StabilityGuard,
    calibration_result_to_dict,
    calibrate,
)


class StabilityGuardTests(unittest.TestCase):
    def test_guard_requires_positive_epsilon_and_is_immutable(self):
        with self.assertRaises(ValueError):
            StabilityGuard(epsilon=0.0)

        guard = StabilityGuard(epsilon=0.01)
        with self.assertRaises(FrozenInstanceError):
            guard.epsilon = 0.02

    def test_guard_enforces_strict_margin_with_epsilon(self):
        limit = 0.8 * math.tanh(2.0 * 0.7)
        config = MLFConfig(theta_doubt=limit - 0.01)
        guard = StabilityGuard(epsilon=0.02)

        self.assertFalse(guard.check(config))
        with self.assertRaisesRegex(ValueError, "stability margin"):
            guard.validate(config)


class CalibrationTests(unittest.TestCase):
    def test_selects_best_valid_candidate_and_serializes_records(self):
        base = MLFConfig()
        result = calibrate(
            base,
            {"gamma": [0.05, 0.20], "eta_skeptic": [0.10, 0.40]},
            lambda config: config.gamma + config.eta_skeptic,
        )

        self.assertEqual(result.best_config.gamma, 0.20)
        self.assertEqual(result.best_config.eta_skeptic, 0.40)
        self.assertAlmostEqual(result.best_score, 0.60)
        self.assertEqual(len(result.accepted), 4)
        self.assertFalse(result.rejected)

        payload = calibration_result_to_dict(result)
        self.assertEqual(payload["best_config"]["gamma"], 0.20)
        self.assertEqual(len(payload["accepted"]), 4)
        json.dumps(payload)

    def test_rejects_stability_violations_and_constructor_failures(self):
        limit = 0.8 * math.tanh(2.0 * 0.7)
        scored = []
        guard = StabilityGuard(epsilon=0.02)
        result = calibrate(
            MLFConfig(),
            {
                "gamma": [-1.0, 0.20],
                "theta_doubt": [limit - 0.01, 0.20],
            },
            lambda config: scored.append(config) or config.gamma,
            guard=guard,
        )

        self.assertEqual(len(result.accepted), 1)
        self.assertEqual(len(result.rejected), 3)
        self.assertEqual(len(scored), 1)
        self.assertTrue(all(guard.check(config) for config in scored))
        reasons = [candidate.reason for candidate in result.rejected]
        self.assertTrue(any("constructor failed" in reason for reason in reasons))
        self.assertTrue(any("guard failed" in reason for reason in reasons))
        self.assertTrue(all(candidate.config is None for candidate in result.rejected))

    def test_ties_use_field_ordered_lexicographic_parameter_tuple(self):
        result = calibrate(
            MLFConfig(),
            {
                "theta_doubt": [0.30, 0.20],
                "gamma": [0.20, 0.10],
            },
            lambda config: 1.0,
        )

        self.assertEqual(result.parameter_names, ("gamma", "theta_doubt"))
        self.assertEqual(result.best_parameter_tuple, (0.10, 0.20))
        self.assertEqual(result.best_config.gamma, 0.10)
        self.assertEqual(result.best_config.theta_doubt, 0.20)

    def test_does_not_mutate_base_config_and_rejects_nonfinite_scores(self):
        base = MLFConfig(gamma=0.10)
        before = base
        result = calibrate(
            base,
            {"gamma": [0.20]},
            lambda config: math.nan,
        )

        self.assertIs(base, before)
        self.assertEqual(base.gamma, 0.10)
        self.assertIsNone(result.best_config)
        self.assertEqual(len(result.rejected), 1)
        self.assertIn("score must be finite", result.rejected[0].reason)

    def test_validates_grid_and_scorer_inputs(self):
        base = MLFConfig()

        with self.assertRaises(ValueError):
            calibrate(base, {"not_a_field": [1]}, lambda config: 1.0)
        with self.assertRaises(ValueError):
            calibrate(base, {"gamma": []}, lambda config: 1.0)
        with self.assertRaises(TypeError):
            calibrate(base, {"gamma": 0.1}, lambda config: 1.0)
        with self.assertRaises(TypeError):
            calibrate(base, {}, object())


if __name__ == "__main__":
    unittest.main()
