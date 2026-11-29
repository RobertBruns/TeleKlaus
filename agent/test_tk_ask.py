import unittest
from unittest.mock import patch

import tk_ask


class AskTest(unittest.TestCase):
    def test_waits_acks_and_closes_in_question_order(self):
        calls = []
        batch = {}

        def dispatcher(path, data, deadline):
            calls.append(path)
            if path.endswith("/batches"):
                batch.update(data)
            if path.endswith("/decisions"):
                first, second = batch["questions"]
                return [{"id": "decision", "batch": batch["id"], "answers": [
                    {"question_id": second["id"], "action": "decline", "text": ""},
                    {"question_id": first["id"], "action": "answer", "text": "Blau"},
                ]}]

        with patch.object(tk_ask, "call", side_effect=dispatcher):
            result = tk_ask.ask("Test", 30, ["Farbe?", "Fertig?"])
        self.assertEqual([item["action"] for item in result], ["answer", "decline"])
        self.assertTrue(calls[-2].endswith("/decisions/decision/ack"))
        self.assertTrue(calls[-1].endswith("/close"))

    def test_timeout_closes_session_and_returns_code_three(self):
        with patch.object(tk_ask, "call") as call, self.assertRaises(tk_ask.Failure) as error:
            tk_ask.ask("Test", 0, ["Farbe?"])
        self.assertEqual(error.exception.code, 3)
        self.assertTrue(call.call_args.args[0].endswith("/close"))
