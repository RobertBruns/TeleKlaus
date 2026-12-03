import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

try:
    import tk_mcp
except ModuleNotFoundError as error:
    if error.name != "mcp":
        raise
    tk_mcp = None


@unittest.skipIf(tk_mcp is None, "Optionales MCP-SDK nicht installiert")
class MCPTest(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {
            "REMOTE_URL": "https://teleklaus.example", "REMOTE_AGENT_TOKEN": "t" * 32,
        }))

    def test_answers_and_timeout_have_distinct_status(self):
        expected = [{"question_id": "q", "action": "answer", "text": "Blau"}]
        with patch.object(tk_mcp, "ask", return_value=expected) as ask:
            result = tk_mcp._ask_operator("Test", ["Welche Farbe?"], 10)
        self.assertEqual(result, {"status": "answered", "answers": expected})
        ask.assert_called_once_with("Test", 10, ["Welche Farbe?"])
        with patch.object(tk_mcp, "ask", side_effect=tk_mcp.Failure("timeout", 3)):
            self.assertEqual(tk_mcp._ask_operator("Test", ["Weiter?"])["status"], "timeout")

    def test_requires_explicit_credentials_and_valid_input_without_sending(self):
        with patch.object(tk_mcp, "ask") as ask:
            for url in ("http://host", "https://user:pass@host", "https://host?token=secret"):
                with patch.dict(os.environ, REMOTE_URL=url), self.assertRaises(ValueError):
                    tk_mcp._ask_operator("Test", ["Weiter?"])
            with patch.dict(os.environ, REMOTE_AGENT_TOKEN=""), self.assertRaises(ValueError):
                tk_mcp._ask_operator("Test", ["Weiter?"])
            for questions, wait in (([], 10), ([""], 10), (["Weiter?"], 601)):
                with self.assertRaises(ValueError):
                    tk_mcp._ask_operator("Test", questions, wait)
            ask.assert_not_called()

    def test_parallel_call_is_rejected_and_failures_release_lock(self):
        tk_mcp._pending.acquire()
        try:
            with patch.object(tk_mcp, "ask") as ask, self.assertRaises(ValueError):
                tk_mcp._ask_operator("Test", ["Weiter?"])
            ask.assert_not_called()
        finally:
            tk_mcp._pending.release()
        for error in (tk_mcp.Failure("secret-token"), OSError("secret-token")):
            with patch.object(tk_mcp, "ask", side_effect=error), self.assertRaises(ValueError) as caught:
                tk_mcp._ask_operator("Test", ["Weiter?"])
            self.assertNotIn("secret-token", str(caught.exception))
            self.assertFalse(tk_mcp._pending.locked())


@unittest.skipIf(tk_mcp is None, "Optionales MCP-SDK nicht installiert")
class ProtocolTest(unittest.IsolatedAsyncioTestCase):
    async def test_sdk_exposes_tool_schema_and_invokes_adapter(self):
        tools = await tk_mcp.mcp.list_tools()
        self.assertEqual([tool.name for tool in tools], ["ask_operator"])
        self.assertEqual(set(tools[0].inputSchema["required"]), {"project", "questions"})
        self.assertFalse(tools[0].annotations.readOnlyHint)
        with patch.dict(os.environ, REMOTE_URL="https://teleklaus.example", REMOTE_AGENT_TOKEN="t" * 32):
            with patch.object(tk_mcp, "ask", return_value=[]):
                result = await tk_mcp.mcp.call_tool("ask_operator", {"project": "Test", "questions": ["Weiter?"]})
        self.assertIn("answered", str(result))

    async def test_stdio_initialization_listing_and_validation_error(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        params = StdioServerParameters(command=sys.executable,
            args=[str(Path(__file__).with_name("tk_mcp.py").resolve())],
            env={"REMOTE_URL": "https://teleklaus.example", "REMOTE_AGENT_TOKEN": "t" * 32})
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                listing = await session.list_tools()
                self.assertEqual(listing.tools[0].name, "ask_operator")
                result = await session.call_tool("ask_operator", {"project": "Test", "questions": []})
                self.assertTrue(result.isError)
