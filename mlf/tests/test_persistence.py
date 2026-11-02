import tempfile
import unittest
from pathlib import Path

from mlf.ui import DashboardState


class PersistenceTests(unittest.TestCase):
    def test_pending_messages_and_beliefs_survive_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            database = str(Path(directory) / "mlf.sqlite3")
            first = DashboardState(database)
            payload = {
                "content": "The app runs on port 8080",
                "subject": "app",
                "predicate": "port",
                "value": "8080",
                "salience": "1.0",
            }
            first.add_message(payload)
            first.add_message(payload)
            pending = first.snapshot()
            self.assertEqual(len(pending["beliefs"]), 0)
            self.assertEqual(len(pending["user_messages"]), 2)
            first.close()

            second = DashboardState(database)
            restored = second.snapshot()
            self.assertEqual(restored["time"], 2)
            self.assertEqual(len(restored["user_messages"]), 2)
            self.assertGreater(len(restored["events"]), 0)

            verified = second.add_fact(
                {
                    "subject": "app",
                    "predicate": "port",
                    "value": "8080",
                    "status": "supported",
                    "source": "operations-db",
                }
            )
            self.assertEqual(len(verified["state"]["beliefs"]), 1)
            self.assertEqual(verified["state"]["facts"][0]["source"], "operations-db")
            second.close()

            third = DashboardState(database)
            final = third.snapshot()
            self.assertEqual(len(final["facts"]), 1)
            self.assertEqual(len(final["beliefs"]), 1)
            self.assertEqual(final["beliefs"][0]["content"], "app port 8080")
            self.assertEqual(final["user_messages"][0]["fact_check"]["status"], "supported")
            third.close()

    def test_reset_clears_persistent_user_state(self):
        with tempfile.TemporaryDirectory() as directory:
            database = str(Path(directory) / "mlf.sqlite3")
            dashboard = DashboardState(database)
            dashboard.add_fact(
                {
                    "subject": "server",
                    "predicate": "port",
                    "value": "8080",
                    "status": "supported",
                }
            )
            dashboard.add_message(
                {
                    "content": "server uses port 8080",
                    "subject": "server",
                    "predicate": "port",
                    "value": "8080",
                }
            )
            dashboard.reset()
            dashboard.close()

            reopened = DashboardState(database)
            state = reopened.snapshot()
            self.assertEqual(state["time"], 0)
            self.assertFalse(state["facts"])
            self.assertFalse(state["beliefs"])
            self.assertFalse(state["user_messages"])
            self.assertFalse(state["events"])
            reopened.close()


if __name__ == "__main__":
    unittest.main()
