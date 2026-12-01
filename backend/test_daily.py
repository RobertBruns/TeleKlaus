import time
from types import SimpleNamespace
from unittest.mock import Mock, patch

import push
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

    def attention_with_devices(self):
        session = new_id()
        self.client.post("agent/sessions/upsert", headers=AGENT, json={"id": session, "project": "Test"})
        for kind, token in (("alert", "a" * 64), ("voip", "b" * 64)):
            self.client.post("devices/register", headers=USER, json={"token": token, "kind": kind})
        with patch("app.time.time", return_value=1000):
            self.client.post(f"agent/sessions/{session}/events", headers=AGENT, json={"id": new_id(), "kind": "attention"})
        return session

    def test_close_clears_escalation_and_queued_call(self):
        for path, headers in (("agent/sessions/{}/close", AGENT), ("sessions/{}/close", USER)):
            with self.subTest(path=path):
                session = self.attention_with_devices()
                with db() as connection:
                    queue_escalations(connection, 1599)
                self.assertEqual(self.client.post(path.format(session), headers=headers).json(), {"closed": True})
                with db() as connection:
                    queue_escalations(connection, 1600)
                    tokens = [row[0] for row in connection.execute(
                        "SELECT q.token FROM push_queue q JOIN events e ON e.id=q.event WHERE e.session=?", (session,))]
                    self.assertEqual(tokens, ["a" * 64])
                    connection.execute("DELETE FROM push_queue")
                session = self.attention_with_devices()
                with db() as connection:
                    queue_escalations(connection, 1600)
                self.client.post(path.format(session), headers=headers)
                with db() as connection:
                    self.assertEqual([row[0] for row in connection.execute("SELECT token FROM push_queue")], ["a" * 64])
                    connection.execute("DELETE FROM push_queue")

    def test_worker_skips_call_resumed_during_the_batch(self):
        session = self.attention_with_devices()
        sent = []

        class Stop(Exception):
            pass

        class APNs:
            def __init__(inner, **_):
                pass

            def post(inner, path, headers, json):
                sent.append(headers["apns-push-type"])
                # The session resumes after the worker read the batch but before it reaches the call.
                self.client.post(f"agent/sessions/{session}/events", headers=AGENT,
                                 json={"id": new_id(), "kind": "resumed"})
                return type("Response", (), {"status_code": 200, "json": lambda _: {}})()

        key = Path(os.environ["REMOTE_DB"]).with_name("key")
        key.write_text("key")
        with patch.dict(os.environ, {"REMOTE_APNS_KEY_FILE": str(key), "REMOTE_APNS_TEAM": "T",
                                     "REMOTE_APNS_KEY_ID": "K", "REMOTE_APNS_TOPIC": "topic"}), \
                patch.object(push.httpx, "Client", APNs), patch.object(push.jwt, "encode", return_value="jwt"), \
                patch.object(push, "time", SimpleNamespace(time=time.time, sleep=Mock(side_effect=Stop))), self.assertRaises(Stop):
            push.main()
        self.assertEqual(sent, ["alert"])
        with db() as connection:
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM push_queue").fetchone()[0], 0)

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

    def test_start_of_runner_marks_running_jobs_interrupted(self):
        self.client.post("agent/projects", headers=AGENT, json={"names": ["Test"]})
        job = {"id": new_id(), "project": "Test", "prompt": "Prüfe", "profile": "lesen"}
        self.client.post("jobs", headers=USER, json=job)
        self.client.post("agent/jobs/claim", headers=AGENT)
        self.assertEqual(self.client.post("agent/jobs/interrupt", headers=AGENT).json(), {"count": 1})
        self.assertEqual(self.client.post("agent/jobs/interrupt", headers=AGENT).json(), {"count": 0})
        stored = self.client.get("jobs", headers=USER).json()[0]
        self.assertEqual((stored["state"], stored["summary"]), ("interrupted", "Unterbrochen – bitte prüfen"))
