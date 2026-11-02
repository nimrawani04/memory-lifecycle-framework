import json
import sqlite3
import tempfile
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading

from mlf.adapters import StaticFactChecker
from mlf.evidence import (
    CompositeFactChecker,
    DirectoryEvidenceProvider,
    EvidenceFactChecker,
    EvidenceLoadError,
    HttpEvidenceProvider,
    SQLiteEvidenceProvider,
)
from mlf.models import Claim, FactCheckStatus
from mlf.ui import DashboardState


class EvidenceTests(unittest.TestCase):
    def test_sqlite_provider_reads_read_only_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "evidence.sqlite3"
            connection = sqlite3.connect(database)
            connection.execute(
                "CREATE TABLE facts (subject TEXT, predicate TEXT, value TEXT, status TEXT, source TEXT, score REAL, conditions_json TEXT)"
            )
            connection.execute(
                "INSERT INTO facts VALUES (?, ?, ?, ?, ?, ?, ?)",
                ("service", "port", "8080", "supported", "ops-sqlite", 0.95, "{}"),
            )
            connection.commit()
            connection.close()
            provider = SQLiteEvidenceProvider(database)
            provider.refresh()
            result = EvidenceFactChecker(provider).check(
                Claim("service", "port", "8080"), [], []
            )
            self.assertEqual(result.status, FactCheckStatus.SUPPORTED)
            self.assertEqual(result.source, "ops-sqlite")
            self.assertAlmostEqual(result.score, 0.95)

    def test_http_provider_reads_json_snapshot(self):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                body = json.dumps(
                    {
                        "subject": "api",
                        "predicate": "version",
                        "value": "v2",
                        "status": "supported",
                        "source": "api-registry",
                    }
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_args):
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/facts"
            provider = HttpEvidenceProvider(url)
            provider.refresh()
            result = EvidenceFactChecker(provider).check(
                Claim("api", "version", "v2"), [], []
            )
            self.assertEqual(result.status, FactCheckStatus.SUPPORTED)
            self.assertEqual(result.source, "api-registry")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_http_provider_keeps_last_snapshot_after_malformed_response(self):
        responses = [
            json.dumps(
                {
                    "subject": "api",
                    "predicate": "version",
                    "value": "v2",
                    "status": "supported",
                    "source": "api-registry",
                }
            ),
            "not-json",
        ]

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                body = responses.pop(0).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_args):
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            provider = HttpEvidenceProvider(
                f"http://127.0.0.1:{server.server_port}/facts"
            )
            provider.refresh()
            with self.assertRaises(EvidenceLoadError):
                provider.refresh()
            self.assertEqual(len(provider.records()), 1)
            self.assertTrue(provider.last_errors)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_directory_provider_and_fact_checker(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "facts.jsonl"
            path.write_text(
                "\n".join(
                    [
                        json.dumps(
                            {
                                "subject": "server",
                                "predicate": "port",
                                "value": "8080",
                                "status": "supported",
                                "source": "ops-db",
                            }
                        ),
                        json.dumps(
                            {
                                "subject": "server",
                                "predicate": "port",
                                "value": "9090",
                                "status": "contradicted",
                                "source": "incident-log",
                            }
                        ),
                    ]
                ),
                encoding="utf-8",
            )
            provider = DirectoryEvidenceProvider(directory)
            checker = EvidenceFactChecker(provider)
            provider.refresh()

            supported = checker.check(Claim("server", "port", "8080"), [], [])
            contradicted = checker.check(Claim("server", "port", "9090"), [], [])
            unknown = checker.check(Claim("server", "port", "7070"), [], [])

            self.assertEqual(supported.status, FactCheckStatus.SUPPORTED)
            self.assertEqual(supported.source, "ops-db")
            self.assertEqual(contradicted.status, FactCheckStatus.CONTRADICTED)
            self.assertEqual(unknown.status, FactCheckStatus.UNKNOWN)

    def test_conflicting_sources_are_not_accepted(self):
        claim = Claim("server", "port", "8080")
        manual = StaticFactChecker(supported=[claim], source="manual")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "facts.json"
            path.write_text(
                json.dumps(
                    {
                        "subject": "server",
                        "predicate": "port",
                        "value": "8080",
                        "status": "contradicted",
                        "source": "incident-log",
                    }
                ),
                encoding="utf-8",
            )
            provider = DirectoryEvidenceProvider(directory)
            provider.refresh()
            checker = CompositeFactChecker(manual, EvidenceFactChecker(provider))
            result = checker.check(claim, [], [])

            self.assertEqual(result.status, FactCheckStatus.CONFLICTING_SOURCE)
            self.assertEqual(set(result.sources), {"manual", "incident-log"})

    def test_unknown_evidence_record_stays_unknown(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "facts.json"
            path.write_text(
                json.dumps(
                    {
                        "subject": "server",
                        "predicate": "port",
                        "value": "8080",
                        "status": "unknown",
                        "source": "unverified-report",
                    }
                ),
                encoding="utf-8",
            )
            provider = DirectoryEvidenceProvider(directory)
            checker = EvidenceFactChecker(provider)
            provider.refresh()
            result = checker.check(Claim("server", "port", "8080"), [], [])
            self.assertEqual(result.status, FactCheckStatus.UNKNOWN)

    def test_reload_is_atomic_on_malformed_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "facts.json"
            path.write_text(
                json.dumps(
                    {
                        "subject": "server",
                        "predicate": "port",
                        "value": "8080",
                        "status": "supported",
                    }
                ),
                encoding="utf-8",
            )
            provider = DirectoryEvidenceProvider(directory)
            provider.refresh()
            path.write_text("{not valid json", encoding="utf-8")

            with self.assertRaises(EvidenceLoadError):
                provider.refresh()
            self.assertEqual(len(provider.records()), 1)

    def test_dashboard_reloads_evidence_and_promotes_pending_claim(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_dir = Path(directory) / "evidence"
            evidence_dir.mkdir()
            database = str(Path(directory) / "mlf.sqlite3")
            dashboard = DashboardState(database, str(evidence_dir))
            payload = {
                "content": "The app runs on port 8080",
                "subject": "app",
                "predicate": "port",
                "value": "8080",
                "salience": "1.0",
            }
            dashboard.add_message(payload)
            dashboard.add_message(payload)
            (evidence_dir / "operations.json").write_text(
                json.dumps(
                    {
                        "subject": "app",
                        "predicate": "port",
                        "value": "8080",
                        "status": "supported",
                        "source": "operations-db",
                    }
                ),
                encoding="utf-8",
            )

            response = dashboard.reload_evidence()
            self.assertEqual(response["reloaded_records"], 1)
            self.assertEqual(response["state"]["beliefs"][0]["content"], "app port 8080")
            self.assertEqual(response["state"]["facts"][0]["source"], "operations-db")
            dashboard.close()

    def test_restart_rechecks_pending_messages_when_evidence_already_exists(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_dir = Path(directory) / "evidence"
            evidence_dir.mkdir()
            database = str(Path(directory) / "mlf.sqlite3")
            payload = {
                "content": "The service runs on port 8080",
                "subject": "service",
                "predicate": "port",
                "value": "8080",
                "salience": "1.0",
            }
            first = DashboardState(database, str(evidence_dir))
            first.add_message(payload)
            first.add_message(payload)
            first.close()
            (evidence_dir / "ops.json").write_text(
                json.dumps(
                    {
                        "subject": "service",
                        "predicate": "port",
                        "value": "8080",
                        "status": "supported",
                        "source": "ops-db",
                    }
                ),
                encoding="utf-8",
            )
            restarted = DashboardState(database, str(evidence_dir))
            state = restarted.snapshot()
            self.assertEqual(len(state["beliefs"]), 1)
            self.assertEqual(state["user_messages"][0]["fact_check"]["status"], "supported")
            restarted.close()


if __name__ == "__main__":
    unittest.main()
