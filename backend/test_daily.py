from unittest.mock import patch

from push import queue_escalations
from test_app import AGENT, USER, TestClient, app, db, new_id
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


class DailyTest(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, {
            "REMOTE_DB": str(Path(directory) / "db"), "REMOTE_AGENT_TOKEN": "a" * 32,
            "REMOTE_USER_TOKEN": "u" * 32, "REMOTE_ESCALATE_SECONDS": "600",
        }))
        self.client = self.enterContext(TestClient(app, base_url="https://testserver/api/v1"))

    def test_escalation_and_resume(self):
        session = new_id()
        self.client.post("agent/sessions/upsert", headers=AGENT, json={"id": session, "project": "Test"})
        for kind, token in (("alert", "a" * 64), ("voip", "b" * 64)):
            self.client.post("devices/register", headers=USER, json={"token": token, "kind": kind})
        path = f"agent/sessions/{session}/events"
        first, second = new_id(), new_id()
        with patch("app.time.time", return_value=1000):
            self.assertEqual(self.client.post(path, headers=AGENT, json={"id": first, "kind": "attention"}).status_code, 200)
            self.assertEqual(self.client.post(path, headers=AGENT, json={"id": new_id(), "kind": "resumed"}).status_code, 200)
        with db() as connection:
            queue_escalations(connection, 2000)
            self.assertEqual(connection.execute("SELECT token FROM push_queue").fetchone()[0], "a" * 64)
        with patch("app.time.time", return_value=2000):
            self.assertEqual(self.client.post(path, headers=AGENT, json={"id": second, "kind": "attention"}).status_code, 200)
        with db() as connection:
            queue_escalations(connection, 2599)
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM push_queue").fetchone()[0], 2)
            queue_escalations(connection, 2600)
            queue_escalations(connection, 2601)
            queued = [tuple(row) for row in connection.execute("SELECT event,token FROM push_queue ORDER BY rowid")]
            self.assertEqual(queued, [(first, "a" * 64), (second, "a" * 64), (second, "b" * 64)])
