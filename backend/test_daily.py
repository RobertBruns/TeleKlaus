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

    def test_jobs_claim_cancel_and_replay(self):
        from concurrent.futures import ThreadPoolExecutor

        self.assertEqual(self.client.post("agent/projects", headers=AGENT,
                                         json={"names": ["Test"]}).json(), {"count": 1})
        self.assertEqual(self.client.get("projects", headers=USER).json(), ["Test"])
        job = {"id": new_id(), "project": "Test", "prompt": "Prüfe", "profile": "lesen"}
        self.assertEqual(self.client.post("jobs", headers=USER, json=job).json()["state"], "queued")
        self.assertEqual(self.client.post("jobs", headers=USER, json=job).status_code, 200)
        self.assertEqual(self.client.post("jobs", headers=USER, json={**job, "prompt": "Andere"}).status_code, 409)
        with ThreadPoolExecutor(max_workers=2) as threads:
            results = list(threads.map(lambda _: self.client.post("agent/jobs/claim", headers=AGENT), range(2)))
        self.assertEqual(sorted(response.status_code for response in results), [200, 204])
        self.assertEqual(next(response.json()["id"] for response in results if response.status_code == 200), job["id"])
        self.assertEqual(self.client.post(f"jobs/{job['id']}/cancel", headers=USER).status_code, 409)
        path = f"agent/jobs/{job['id']}/state"
        complete = {"state": "done", "session": new_id(), "summary": "Erledigt"}
        self.assertEqual(self.client.post(path, headers=AGENT, json=complete).json()["state"], "done")
        self.assertEqual(self.client.post(path, headers=AGENT, json=complete).status_code, 200)

        queued = {**job, "id": new_id(), "source": "cron"}
        self.assertEqual(self.client.post("agent/jobs", headers=AGENT, json=queued).json()["source"], "cron")
        self.assertEqual(self.client.post(f"jobs/{queued['id']}/cancel", headers=USER).json()["state"], "cancelled")
        self.assertEqual(self.client.post("agent/jobs/claim", headers=AGENT).status_code, 204)
        self.assertEqual(self.client.get("jobs", headers=USER).json()[0]["id"], queued["id"])
