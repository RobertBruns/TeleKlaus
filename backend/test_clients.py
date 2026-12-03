import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import app
from clients import change_clients, read_clients, token_digest
from test_app import AGENT, USER, new_id


class ScopedClientTest(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        self.clients = root / "clients.json"
        self.enterContext(patch.dict(os.environ, {
            "REMOTE_DB": str(root / "db"), "REMOTE_AGENT_TOKEN": "a" * 32,
            "REMOTE_USER_TOKEN": "u" * 32, "REMOTE_CLIENTS_FILE": str(self.clients),
        }))
        self.client = self.enterContext(TestClient(app, base_url="https://testserver/api/v1"))
        self.ask = self.credential("reviewer", "ask")
        self.jobs = self.credential("submitter", "jobs")
        self.other = self.credential("other-reviewer", "ask")

    def credential(self, name, *scopes):
        token = change_clients(self.clients, "add", name, scopes)
        return {"Authorization": "Bearer " + token}

    def test_ask_session_and_scope_isolation(self):
        session = new_id()
        body = {"id": session, "project": "Test", "mode": "autonomous"}
        upsert = "agent/sessions/upsert"
        self.assertEqual(self.client.post(upsert, headers=self.jobs, json=body).status_code, 403)
        self.assertEqual(self.client.post(upsert, headers=self.ask, json=body).json()["client"], "reviewer")
        self.assertEqual(self.client.get("sessions", headers=USER).json()[0]["client"], "reviewer")
        self.assertEqual(self.client.get(f"sessions/{session}", headers=USER).json()["client"], "reviewer")
        self.assertEqual(self.client.post(upsert, headers=self.other, json=body).status_code, 404)
        base = f"agent/sessions/{session}"
        batch = {"id": new_id(), "summary": "Test", "questions": [{"id": new_id(), "prompt": "Farbe?"}]}
        self.assertEqual(self.client.post(base + "/batches", headers=self.other, json=batch).status_code, 404)
        self.assertEqual(self.client.post(base + "/batches", headers=self.ask, json=batch).status_code, 200)
        self.assertEqual(self.client.get(base + "/decisions", headers=self.other).status_code, 404)
        self.assertEqual(self.client.post(base + "/events", headers=self.ask,
                                         json={"id": new_id(), "kind": "attention"}).status_code, 403)
        answer = {"id": new_id(), "answers": [
            {"question_id": batch["questions"][0]["id"], "action": "answer", "text": "Blau"}
        ]}
        self.assertEqual(self.client.post(f"question-batches/{batch['id']}/answers", headers=USER,
                                         json=answer).status_code, 200)
        self.assertEqual(self.client.get(base + "/decisions", headers=self.ask).json()[0]["id"], answer["id"])
        ack = base + f"/decisions/{answer['id']}/ack"
        self.assertEqual(self.client.post(ack, headers=self.other).status_code, 404)
        self.assertEqual(self.client.post(ack, headers=self.ask).json(), {"state": "acknowledged"})
        self.assertEqual(self.client.post(base + "/close", headers=self.other).status_code, 404)
        self.assertEqual(self.client.post(base + "/close", headers=self.ask).json(), {"closed": True})
        self.assertEqual(self.client.post(base + "/batches", headers=self.ask,
                                         json={**batch, "id": new_id()}).status_code, 409)
        full = {**body, "id": new_id()}
        self.assertEqual(self.client.post(upsert, headers=AGENT, json=full).status_code, 200)
        self.assertEqual(self.client.get(f"agent/sessions/{full['id']}/decisions", headers=self.ask).status_code, 404)

    def test_jobs_scope_only_lists_owned_jobs_and_cannot_dispatch(self):
        self.assertEqual(self.client.post("agent/projects", headers=AGENT,
                                         json={"names": ["Test"]}).status_code, 200)
        self.assertEqual(self.client.get("agent/projects", headers=self.jobs).json(), ["Test"])
        self.assertEqual(self.client.get("agent/projects", headers=self.ask).status_code, 403)
        self.assertEqual(self.client.post("agent/projects", headers=self.jobs,
                                         json={"names": []}).status_code, 403)
        body = {"id": new_id(), "project": "Test", "prompt": "Prüfe", "profile": "lesen"}
        self.assertEqual(self.client.post("agent/jobs", headers=self.ask, json=body).status_code, 403)
        self.assertEqual(self.client.post("agent/jobs", headers=self.jobs,
                                         json={**body, "source": "cron"}).status_code, 403)
        self.assertEqual(self.client.post("agent/jobs", headers=self.jobs, json=body).json()["client"], "submitter")
        self.assertEqual(self.client.post("agent/jobs", headers=self.jobs, json=body).status_code, 200)
        self.assertEqual(self.client.post("agent/jobs", headers=AGENT, json={**body, "id": new_id()}).status_code, 200)
        self.assertEqual([job["id"] for job in self.client.get("agent/jobs", headers=self.jobs).json()], [body["id"]])
        self.assertEqual(len(self.client.get("agent/jobs", headers=AGENT).json()), 2)
        self.assertEqual(self.client.post("agent/jobs/claim", headers=self.jobs).status_code, 403)
        self.assertEqual(self.client.post(f"agent/jobs/{body['id']}/state", headers=self.jobs,
                                         json={"state": "done"}).status_code, 403)
        self.assertEqual(self.client.get("jobs", headers=self.jobs).status_code, 401)

    def test_registry_hashes_credentials_and_removal_applies_without_restart(self):
        token = self.ask["Authorization"].split()[-1]
        self.assertEqual(self.clients.stat().st_mode & 0o777, 0o600)
        self.assertNotIn(token, self.clients.read_text())
        self.assertEqual(read_clients(self.clients)["reviewer"]["sha256"], token_digest(token))
        self.assertEqual(self.client.get("agent/projects", headers=self.jobs).status_code, 200)
        change_clients(self.clients, "remove", "submitter", ())
        self.assertEqual(self.client.get("agent/projects", headers=self.jobs).status_code, 401)
        self.clients.write_text(json.dumps({"bad": {"sha256": "not-a-hash", "scopes": ["ask"]}}))
        self.assertEqual(self.client.post("agent/sessions/upsert", headers=self.ask, json={
            "id": new_id(), "project": "Test", "mode": "autonomous"}).status_code, 401)
        self.assertEqual(self.client.get("agent/projects", headers=AGENT).status_code, 200)

    def submit_questions(self, headers, count=1):
        session = new_id()
        self.assertEqual(self.client.post("agent/sessions/upsert", headers=headers, json={
            "id": session, "project": "Test", "mode": "autonomous"}).status_code, 200)
        body = {"id": new_id(), "summary": "Test", "questions": [
            {"id": new_id(), "prompt": "Weiter?"} for _ in range(count)]}
        path = f"agent/sessions/{session}/batches"
        return path, body

    def test_limit_counts_questions_across_sessions_and_keeps_retries_idempotent(self):
        from app import db
        path, body = self.submit_questions(self.ask, 20)
        with patch("app.time.time", return_value=10000):
            self.assertEqual(self.client.post(path, headers=self.ask, json=body).status_code, 200)
            self.assertEqual(self.client.post(path, headers=self.ask, json=body).status_code, 200)
            blocked_path, blocked = self.submit_questions(self.ask)
            response = self.client.post(blocked_path, headers=self.ask, json=blocked)
            self.assertEqual(response.status_code, 429)
            self.assertEqual(response.headers["Retry-After"], "3600")
            other_path, other = self.submit_questions(self.other)
            self.assertEqual(self.client.post(other_path, headers=self.other, json=other).status_code, 200)
        with db() as connection:
            self.assertIsNone(connection.execute("SELECT 1 FROM batches WHERE id=?", (blocked["id"],)).fetchone())
            self.assertIsNone(connection.execute("SELECT 1 FROM events WHERE subject=?", (blocked["id"],)).fetchone())
        with patch("app.time.time", return_value=13600):
            self.assertEqual(self.client.post(blocked_path, headers=self.ask, json=blocked).status_code, 200)

    def test_quiet_hours_wrap_midnight_and_do_not_block_read_or_close(self):
        from clients import write_clients
        registry = read_clients(self.clients)
        registry["reviewer"].update(quiet_hours_utc=[22, 7], questions_per_hour=2)
        write_clients(self.clients, registry)
        path, body = self.submit_questions(self.ask)
        for hour in (22, 23, 0, 6):
            with patch("app.time.time", return_value=hour * 3600):
                result = self.client.post(path, headers=self.ask, json=body)
                self.assertEqual(result.status_code, 429)
                self.assertGreater(int(result.headers["Retry-After"]), 0)
                self.assertEqual(self.client.get(path.replace("batches", "decisions"), headers=self.ask).status_code, 200)
        with patch("app.time.time", return_value=7 * 3600):
            self.assertEqual(self.client.post(path, headers=self.ask, json=body).status_code, 200)
        with patch("app.time.time", return_value=22 * 3600):
            self.assertEqual(self.client.post(path, headers=self.ask, json=body).status_code, 200)
            self.assertEqual(self.client.post(path.replace("batches", "close"), headers=self.ask).status_code, 200)

    def test_invalid_policy_is_rejected(self):
        from clients import validate_policy
        for policy in ({"questions_per_hour": 0}, {"questions_per_hour": True},
                       {"quiet_hours_utc": [22, 22]}, {"quiet_hours_utc": [24, 7]}):
            with self.assertRaises(ValueError):
                validate_policy(policy)
