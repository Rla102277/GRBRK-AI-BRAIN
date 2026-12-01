import json
import subprocess
import sys
import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory

from brain.core import Brain
from brain.cursor import configure


class CursorTests(unittest.TestCase):
    def test_config_updates_only_brain_entry_when_explicitly_requested(self):
        with TemporaryDirectory() as temporary:
            brain = Brain(temporary)
            brain.initialize(("Personal",))
            cursor = brain.root / "Personal" / ".cursor" / "mcp.json"
            other = {"command": "example"}
            cursor.write_text(json.dumps({"mcpServers": {"other": other}}), encoding="utf-8")
            configure(brain, "Personal")
            configure(brain, "Personal", replace=True, capture=True)
            config = json.loads(cursor.read_text(encoding="utf-8"))["mcpServers"]
            self.assertEqual(config["other"], other)
            self.assertEqual(config["brain"]["args"][-2:], ["Personal", "--allow-capture"])


@unittest.skipUnless(find_spec("mcp"), "install the mcp extra to test stdio")
class MCPTests(unittest.IsolatedAsyncioTestCase):
    async def test_stdio_scope_and_human_gate(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        with TemporaryDirectory() as temporary:
            brain = Brain(Path(temporary))
            brain.initialize()
            brain.capture("Personal", "A note", "quartz private example")
            brain.capture("Enterprise", "Other note", "quartz enterprise example")
            for scope, flags in (("Personal", []), ("Enterprise", ["--allow-capture"])):
                stdio = StdioServerParameters(
                    command=sys.executable,
                    args=["-m", "brain", "--home", temporary, "mcp", scope, *flags],
                )
                async with (
                    stdio_client(stdio) as (incoming, outgoing),
                    ClientSession(incoming, outgoing) as session,
                ):
                    await session.initialize()
                    tools = {tool.name for tool in (await session.list_tools()).tools}
                    self.assertEqual("capture" in tools, bool(flags))
                    self.assertTrue({"approve", "publish", "promote"}.isdisjoint(tools))
                    results = await session.call_tool("search", {"query": "quartz"})
                    text = results.model_dump_json()
                    expected = "private" if scope == "Personal" else "enterprise"
                    unexpected = "enterprise" if scope == "Personal" else "private"
                    self.assertIn(expected, text)
                    self.assertNotIn(unexpected, text)
                    blocked = await session.call_tool("recall", {"path": "../Personal/Home.md"})
                    self.assertTrue(blocked.isError)


class CLITests(unittest.TestCase):
    def test_piped_approval_is_rejected(self):
        from brain.governance import stage

        with TemporaryDirectory() as temporary:
            brain = Brain(temporary)
            brain.initialize()
            path = brain.capture("Personal", "A note", "Synthetic content", "portable")
            digest = stage(brain, path)
            result = subprocess.run(
                [sys.executable, "-m", "brain", "--home", temporary, "approve", digest],
                input=f"APPROVE {digest}\n",
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("interactive terminal", result.stderr)
