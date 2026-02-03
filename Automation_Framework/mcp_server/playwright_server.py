


"""Playwright-based MCP replacement server (HTTP)

This module implements a small HTTP-based control server for Playwright actions.
It replaces the prior stdio-based MCP implementation because stdio piping proved
fragile across environments. The HTTP server exposes a JSON API that the
framework's MCP client can call. It runs Playwright in headed mode by default.
"""

import asyncio
import base64
import json
import logging
from aiohttp import web
from playwright.async_api import async_playwright
import os
from typing import Any

logging.basicConfig(level=logging.INFO)


class PlaywrightHTTPServer:
    def __init__(self, host="127.0.0.1", port=8765, headless=False):
        self.host = host
        self.port = port
        self.headless = headless
        self._playwright = None
        self._browser = None
        self._page = None

    async def start_browser(self):
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(headless=self.headless)
        self._page = await self._browser.new_page()

    async def _is_page_alive(self):
        if not self._page:
            return False
        try:
            # simple check: try to read title
            await self._page.title()
            return True
        except Exception:
            return False

    async def ensure_page(self):
        alive = await self._is_page_alive()
        if not alive:
            await self.stop_browser()
            await self.start_browser()

    async def stop_browser(self):
        if self._page:
            await self._page.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def navigate(self, url: str):
        await self._page.goto(url, wait_until="networkidle")
        screenshot_bytes = await self._page.screenshot()
        screenshot_b64 = base64.b64encode(screenshot_bytes).decode("utf-8")
        return {
            "status": "success",
            "url": self._page.url,
            "title": await self._page.title(),
            "screenshot_base64": screenshot_b64,
        }

    async def click_element(self, selector: str):
        await self.ensure_page()
        element = self._page.locator(selector).first
        await element.wait_for(state="visible", timeout=30000)
        await element.click()
        await self._page.wait_for_load_state("networkidle")
        return {"status": "success", "selector": selector}

    async def fill_input(self, selector: str, value: str):
        await self.ensure_page()
        element = self._page.locator(selector).first
        await element.wait_for(state="visible", timeout=30000)
        await element.fill(value)
        return {"status": "success", "selector": selector, "value": value}

    async def verify_text(self, selector: str, expected_text: str):
        await self.ensure_page()
        element = self._page.locator(selector).first
        await element.wait_for(state="visible", timeout=30000)
        actual_text = await element.text_content()
        match = expected_text in (actual_text or "")
        return {"status": "success" if match else "failure", "expected": expected_text, "actual": actual_text, "match": match}

    async def press(self, selector: str, key: str = "Enter"):
        await self.ensure_page()
        element = self._page.locator(selector).first
        await element.wait_for(state="visible", timeout=30000)
        await element.press(key)
        await self._page.wait_for_load_state("networkidle")
        return {"status": "success", "selector": selector, "key": key}

    async def evaluate(self, script: str) -> Any:
        await self.ensure_page()
        # run arbitrary script in page context and return JSON-serializable result
        result = await self._page.evaluate(script)
        return {"status": "success", "result": result}

    async def wait_for_selector(self, selector: str, timeout: int = 30000):
        await self.ensure_page()
        element = self._page.locator(selector).first
        await element.wait_for(state="visible", timeout=timeout)
        return {"status": "success", "selector": selector}

    async def save_plan(self, filename: str, content: str):
        # write test plan markdown to a specs/ directory at repo root (cwd)
        specs_dir = os.path.join(os.getcwd(), "specs")
        os.makedirs(specs_dir, exist_ok=True)
        # sanitize filename
        safe = os.path.basename(filename)
        path = os.path.join(specs_dir, safe)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return {"status": "success", "path": path}

    async def screenshot(self):
        await self.ensure_page()
        screenshot_bytes = await self._page.screenshot()
        screenshot_b64 = base64.b64encode(screenshot_bytes).decode("utf-8")
        return {"status": "success", "screenshot_base64": screenshot_b64, "url": self._page.url}

    async def handle_call(self, request):
        body = await request.json()
        tool = body.get("tool")
        params = body.get("params", {})
        logging.info("Received tool call: %s %s", tool, params)
        try:
            if tool == "navigate":
                result = await self.navigate(**params)
            elif tool == "click_element":
                result = await self.click_element(**params)
            elif tool == "fill_input":
                result = await self.fill_input(**params)
            elif tool == "verify_text":
                result = await self.verify_text(**params)
            elif tool == "screenshot":
                result = await self.screenshot()
            elif tool == "press":
                result = await self.press(**params)
            elif tool == "evaluate":
                result = await self.evaluate(**params)
            elif tool == "wait_for_selector":
                result = await self.wait_for_selector(**params)
            elif tool == "save_plan":
                result = await self.save_plan(**params)
            else:
                return web.json_response({"error": f"Unknown tool: {tool}"}, status=400)
            return web.json_response({"result": result})
        except Exception as e:
            logging.exception("Tool call failed")
            return web.json_response({"error": str(e)}, status=500)

    async def run(self):
        await self.start_browser()
        app = web.Application()
        app.router.add_post("/call", self.handle_call)
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, self.host, self.port)
        logging.info("Starting Playwright HTTP MCP on %s:%s (headless=%s)", self.host, self.port, self.headless)
        await site.start()

        # wait forever
        while True:
            await asyncio.sleep(3600)


async def main():
    server = PlaywrightHTTPServer(host="127.0.0.1", port=8765, headless=False)
    try:
        await server.run()
    finally:
        await server.stop_browser()


if __name__ == "__main__":
    asyncio.run(main())
    asyncio.run(main())
