import unittest
import json
import tempfile
from pathlib import Path

from mlf.evaluation import (
    EvaluationConfig,
    PortObservation,
    PortStreamConfig,
    RunMetrics,
    SeedResult,
    _make_engine_runner,
    compute_metrics,
    generate_port_stream,
    aggregate_seed_results,
    run_parameter_sweep,
    run_evaluation,
    write_results,
)


class EvaluationTests(unittest.TestCase):
    def test_port_stream_is_repeatable_for_a_seed(self):
        config = PortStreamConfig(horizon=20, shift_at=7, noise_probability=0.35)

        first = generate_port_stream(config, seed=17)
        second = generate_port_stream(config, seed=17)
        different = generate_port_stream(config, seed=18)

        self.assertEqual(first, second)
        self.assertNotEqual(first, different)
        self.assertEqual(first[6].ground_truth, "8080")
        self.assertEqual(first[7].ground_truth, "9090")

    def test_metrics_compute_accuracy_footprint_noise_and_latency(self):
        stream = (
            PortObservation(1, "8080", "8080", False),
            PortObservation(2, "8080", "443", True),
            PortObservation(3, "9090", "9090", False),
            PortObservation(4, "9090", "9090", True),
        )
        metrics = compute_metrics(
            stream,
            ("8080", "443", "9090", "9090"),
            (1, 2, 3, 4),
            shift_at=2,
        )

        self.assertAlmostEqual(metrics.factual_accuracy, 0.75)
        self.assertAlmostEqual(metrics.active_footprint, 2.5)
        self.assertAlmostEqual(metrics.noise_resilience, 0.5)
        self.assertEqual(metrics.adaptation_latency, 1)

    def test_seed_aggregation_uses_mean_and_population_std(self):
        seed_results = (
            SeedResult(0, RunMetrics(0.5, 2.0, 0.25, 2)),
            SeedResult(1, RunMetrics(0.75, 4.0, 0.75, 4)),
        )

        aggregate = aggregate_seed_results(seed_results, strategy="mlf")

        self.assertEqual(aggregate.n_seeds, 2)
        self.assertAlmostEqual(aggregate.metrics["factual_accuracy"].mean, 0.625)
        self.assertAlmostEqual(aggregate.metrics["factual_accuracy"].std, 0.125)
        self.assertAlmostEqual(aggregate.metrics["active_footprint"].mean, 3.0)
        self.assertAlmostEqual(aggregate.metrics["adaptation_latency"].mean, 3.0)
        self.assertAlmostEqual(aggregate.metrics["adaptation_latency"].std, 1.0)

    def test_immediate_consolidation_ablation_changes_first_step(self):
        config = EvaluationConfig(
            n_seeds=1,
            stream=PortStreamConfig(horizon=4, shift_at=2, noise_probability=0.0),
        )
        observation = generate_port_stream(config.stream, seed=0)[0]
        standard = _make_engine_runner(config, None)
        immediate = _make_engine_runner(config, "immediate_consolidation")

        standard.step(observation)
        immediate.step(observation)

        self.assertFalse(standard.engine.active_beliefs)
        self.assertEqual(len(immediate.engine.active_beliefs), 1)
        self.assertEqual(immediate.engine.active_beliefs[0].claim.value, "8080")

    def test_all_paper_ablations_run_on_short_protocol(self):
        report = run_evaluation(
            EvaluationConfig(
                n_seeds=1,
                stream=PortStreamConfig(horizon=8, shift_at=4, noise_probability=0.0),
                strategies=("mlf",),
                ablations=(
                    "no_decay",
                    "immediate_consolidation",
                    "naive_overwrite",
                    "no_recrystallization",
                ),
            )
        )
        self.assertEqual(len(report.results), 5)
        self.assertEqual({result.ablation for result in report.results[1:]}, {
            "no_decay",
            "immediate_consolidation",
            "naive_overwrite",
            "no_recrystallization",
        })

    def test_parameter_sweep_and_json_csv_outputs(self):
        config = EvaluationConfig(
            n_seeds=1,
            stream=PortStreamConfig(horizon=6, shift_at=3, noise_probability=0.0),
            strategies=("mlf",),
        )
        report = run_parameter_sweep(
            config,
            {"eta_skeptic": (0.10, 0.12)},
        )
        self.assertEqual(len(report.results), 2)
        with tempfile.TemporaryDirectory() as directory:
            json_path = Path(directory) / "results.json"
            csv_path = Path(directory) / "results.csv"
            write_results(report, json_path, include_seed_results=False)
            write_results(report, csv_path)
            payload = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(len(payload["results"]), 2)
            self.assertIn("factual_accuracy_mean", csv_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
