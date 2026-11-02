import json
import sqlite3
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from mlf.ui import DashboardState


class DashboardStateTests(unittest.TestCase):
    def test_unknown_message_is_visible_but_not_crystallized(self):
        dashboard = DashboardState()
        for _ in range(2):
            response = dashboard.add_message(
                {
                    "content": "The person was born on Mars",
                    "subject": "person",
                    "predicate": "birthplace",
                    "value": "Mars",
                    "salience": "1.0",
                }
            )

        state = response["state"]
        self.assertEqual(len(state["beliefs"]), 0)
        self.assertEqual(len(state["user_messages"]), 2)
        self.assertEqual(state["user_messages"][0]["fact_check"]["status"], "unknown")

    def test_trusted_fact_becomes_visible_belief_after_messages(self):
        dashboard = DashboardState()
        dashboard.add_fact(
            {
                "subject": "server",
                "predicate": "port",
                "value": "8080",
                "status": "supported",
                "source": "operations-db",
            }
        )
        for _ in range(2):
            response = dashboard.add_message(
                {
                    "content": "Production server runs on port 8080",
                    "subject": "server",
                    "predicate": "port",
                    "value": "8080",
                    "salience": "1.0",
                }
            )

        state = response["state"]
        self.assertEqual(len(state["beliefs"]), 1)
        self.assertEqual(state["beliefs"][0]["confidence"], 0.8913734677347187)
        self.assertEqual(state["user_messages"][0]["fact_check"]["status"], "supported")

    def test_pending_claim_is_promoted_when_fact_is_verified_later(self):
        dashboard = DashboardState()
        for _ in range(2):
            response = dashboard.add_message(
                {
                    "content": "The app runs on port 8080",
                    "subject": "app",
                    "predicate": "port",
                    "value": "8080",
                    "salience": "1.0",
                }
            )

        self.assertEqual(len(response["state"]["beliefs"]), 0)
        self.assertEqual(response["state"]["user_messages"][0]["fact_check"]["status"], "unknown")

        verified = dashboard.add_fact(
            {
                "subject": "app",
                "predicate": "port",
                "value": "8080",
                "status": "supported",
                "source": "operations-db",
            }
        )

        self.assertEqual(len(verified["state"]["beliefs"]), 1)
        self.assertEqual(verified["state"]["beliefs"][0]["content"], "app port 8080")
        self.assertEqual(
            verified["state"]["user_messages"][0]["fact_check"]["status"],
            "supported",
        )

    def test_external_http_and_sqlite_sources_are_loaded(self):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                body = json.dumps(
                    {
                        "subject": "service",
                        "predicate": "version",
                        "value": "v2",
                        "status": "supported",
                        "source": "release-registry",
                    }
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_args):
                return

        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "evidence.sqlite3"
            connection = sqlite3.connect(database)
            connection.execute(
                "CREATE TABLE facts (subject TEXT, predicate TEXT, value TEXT, status TEXT, source TEXT)"
            )
            connection.execute(
                "INSERT INTO facts VALUES (?, ?, ?, ?, ?)",
                ("service", "port", "8080", "supported", "operations-db"),
            )
            connection.commit()
            connection.close()

            server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            dashboard = None
            try:
                dashboard = DashboardState(
                    evidence_urls=(
                        f"http://127.0.0.1:{server.server_port}/facts",
                    ),
                    evidence_sqlite=(str(database),),
                )
                state = dashboard.snapshot()
                self.assertEqual(state["evidence_records"], 2)
                self.assertEqual(len(state["evidence_sources"]), 2)
                response = None
                for _ in range(2):
                    response = dashboard.add_message(
                        {
                            "content": "The service runs on port 8080",
                            "subject": "service",
                            "predicate": "port",
                            "value": "8080",
                        }
                    )
                assert response is not None
                self.assertEqual(response["message"]["fact_check"]["status"], "supported")
                self.assertEqual(response["message"]["fact_check"]["source"], "operations-db")
            finally:
                if dashboard is not None:
                    dashboard.close()
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
