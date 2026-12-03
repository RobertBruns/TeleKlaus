"""Local integration: MCP tool -> real dispatcher -> simulated operator."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "agent"), str(ROOT / "backend")]

from fastapi.testclient import TestClient
from app import app, db
from clients import change_clients
import tk_claude
import tk_mcp


class MCPDispatcherTest(unittest.IsolatedAsyncioTestCase):
    async def test_named_client_receives_answer_acknowledges_and_closes(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.dict(os.environ, {
                "REMOTE_DB": str(root / "db"), "REMOTE_AGENT_TOKEN": "a" * 32,
                "REMOTE_USER_TOKEN": "u" * 32, "REMOTE_CLIENTS_FILE": str(root / "clients.json"),
                "REMOTE_URL": "https://local-test.example",
            }):
                token = change_clients(root / "clients.json", "add", "cody-webbster", ["ask"])
                user = {"Authorization": "Bearer " + "u" * 32}
                with TestClient(app, base_url="https://local-test.example/api/v1") as client:
                    def dispatch(path, data=None):
                        headers = {"Authorization": "Bearer " + token}
                        if data is None:
                            response = client.get("agent" + path, headers=headers)
                        else:
                            response = client.post("agent" + path, headers=headers, json=data)
                        response.raise_for_status()
                        if path.endswith("/batches"):
                            answer = client.post(f"question-batches/{data['id']}/answers", headers=user,
                                json={"id": str(uuid4()), "answers": [
                                    {"question_id": question["id"], "action": "answer", "text": "Blau"}
                                    for question in data["questions"]]})
                            answer.raise_for_status()
                        return None if response.status_code == 204 else response.json()

                    def local_api(path, data=None):
                        # Adapter and dispatcher normally have separate environments.
                        with patch.dict(os.environ, REMOTE_AGENT_TOKEN="a" * 32):
                            return dispatch(path, data)

                    with patch.dict(os.environ, REMOTE_AGENT_TOKEN=token):
                        with patch.object(tk_claude, "api", side_effect=local_api):
                            result = await tk_mcp.mcp.call_tool("ask_operator", {
                                "project": "Integration", "questions": ["Blau oder grün?"], "wait_seconds": 10,
                            })
                    self.assertIn("answered", str(result))
                    self.assertIn("Blau", str(result))
                    sessions = client.get("sessions?all=true", headers=user).json()
                    self.assertEqual(len(sessions), 1)
                    self.assertEqual(sessions[0]["client"], "cody-webbster")
                    detail = client.get(f"sessions/{sessions[0]['id']}", headers=user).json()
                    self.assertEqual(detail["client"], "cody-webbster")
                    with db() as connection:
                        session = connection.execute("SELECT client,closed FROM sessions").fetchone()
                        self.assertEqual(tuple(session), ("cody-webbster", 1))
                        self.assertEqual(connection.execute("SELECT state FROM decisions").fetchone()[0], "acknowledged")
                        self.assertEqual(connection.execute("SELECT questions FROM client_questions").fetchone()[0], 1)
                        self.assertEqual(connection.execute("SELECT count(*) FROM push_queue").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
