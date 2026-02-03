"""Playwright MCP client (HTTP-based)

This client talks to the local `playwright_server.py` HTTP MCP server.
It preserves the `connect`, `call_tool`, `close` async interface used by agents.
"""

import asyncio
import os
import sys
import aiohttp


class PlaywrightMCPClient:
    def __init__(self, base_url: str = None, server_cmd: list | None = None):
        # By default, use the HTTP server at localhost:8765
        self.base_url = base_url or os.environ.get("PLAYWRIGHT_MCP_URL", "http://127.0.0.1:8765")
        default_script = os.path.join(os.getcwd(), "Automation_Framework", "mcp_server", "playwright_server.py")
        # Use the same Python interpreter that's running this process when launching the server
        self.server_cmd = server_cmd or [sys.executable or "python3", default_script]
        self._session: aiohttp.ClientSession | None = None
        self._proc = None

    async def connect(self, launch_server: bool = False):
        """Connect to the Playwright MCP server.

        If `launch_server` is True, this will spawn the server process locally.
        Otherwise it assumes a server is already running at `self.base_url`.
        """
        if launch_server:
            # start the HTTP server as a background process
            # note: using asyncio.create_subprocess_exec so it stays independent
            self._proc = await asyncio.create_subprocess_exec(*self.server_cmd)
            # give server a moment to start
            await asyncio.sleep(0.5)

        self._session = aiohttp.ClientSession()

    async def call_tool(self, tool_name: str, **kwargs):
        if not self._session:
            raise Exception("MCP client not connected. Call connect() first.")
        # Normalize tool_name by allowing optional prefixes like 'playwright-test/'
        # e.g. 'playwright-test/browser_navigate' -> 'browser_navigate'
        normalized = tool_name.split('/')[-1] if isinstance(tool_name, str) and '/' in tool_name else tool_name

        # map high-level agent tool names to server tool names
        mapping = {
            "browser_navigate": "navigate",
            "browser_click": "click_element",
            "browser_type": "fill_input",
            "browser_wait_for_selector": "wait_for_selector",
            "browser_evaluate": "evaluate",
            "browser_snapshot": "screenshot",
            "browser_press": "press",
            "planner_save_plan": "save_plan",
            # also accept alternative canonical names without browser_ prefix if used
            "navigate": "navigate",
            "click": "click_element",
            "fill": "fill_input",
            "screenshot": "screenshot",
            "press": "press",
            "evaluate": "evaluate",
            "wait_for_selector": "wait_for_selector",
            "save_plan": "save_plan",
        }

        server_tool = mapping.get(normalized, normalized)
        url = f"{self.base_url}/call"
        payload = {"tool": server_tool, "params": kwargs}
        async with self._session.post(url, json=payload) as resp:
            data = await resp.json()
            if resp.status != 200:
                raise Exception(f"MCP tool call failed: {data}")
            return data.get("result")

    async def close(self):
        if self._session:
            await self._session.close()
            self._session = None
        if self._proc:
            try:
                self._proc.terminate()
            except Exception:
                pass
            self._proc = None
