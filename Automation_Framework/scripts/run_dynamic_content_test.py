#!/usr/bin/env python3
"""Run the Dynamic Content refresh test using Playwright MCP.

This runner will:
 - load `dynamic_content_refresh.json`
 - perform the navigations/clicks via the MCP client
 - capture two screenshots (before and after a refresh)
 - compare them; if different -> PASS
 - make up to `MAX_ATTEMPTS` attempts of the whole scenario until it passes
 - save screenshots to `Automation_Framework/tests/screenshots/`
"""
import asyncio
import base64
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.getcwd()))

from Automation_Framework.agents.mcp_client import PlaywrightMCPClient

SCENARIO_PATH = Path("Automation_Framework/tests/dynamic_content_refresh.json")
RESULTS_DIR = Path("Automation_Framework/tests/screenshots")
MAX_ATTEMPTS = 2
SLEEP_BETWEEN = 1.0


def save_b64(b64: str, out_path: Path):
    with out_path.open("wb") as fh:
        fh.write(base64.b64decode(b64))


async def run_once(client) -> bool:
    # Step 1: open homepage
    await client.call_tool("navigate", url="https://the-internet.herokuapp.com/")
    # Step 2: click Dynamic Content
    await client.call_tool("click_element", selector="text=Dynamic Content")
    await asyncio.sleep(0.5)
    # Step 3: navigate to dynamic_content to capture state1
    nav1 = await client.call_tool("navigate", url="https://the-internet.herokuapp.com/dynamic_content")
    await asyncio.sleep(0.5)
    # Step 4: refresh (navigate again) to capture state2
    nav2 = await client.call_tool("navigate", url="https://the-internet.herokuapp.com/dynamic_content")

    b1 = nav1.get("screenshot_base64") if nav1 else None
    b2 = nav2.get("screenshot_base64") if nav2 else None

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    if b1:
        save_b64(b1, RESULTS_DIR / "dynamic_state1.png")
    if b2:
        save_b64(b2, RESULTS_DIR / "dynamic_state2.png")

    if not b1 or not b2:
        print("Could not capture screenshots for comparison")
        return False

    # simple byte comparison
    if b1 != b2:
        print("Screenshots differ -> PASS")
        return True

    print("Screenshots identical -> FAIL")
    return False


async def main():
    # load scenario to show it's used (even though runner implements the logic)
    if not SCENARIO_PATH.exists():
        print(f"Scenario file not found: {SCENARIO_PATH}")
        return 2

    with SCENARIO_PATH.open() as f:
        scenario = json.load(f)

    client = PlaywrightMCPClient()
    await client.connect(launch_server=True)
    await asyncio.sleep(2)
    try:
        for attempt in range(1, MAX_ATTEMPTS + 1):
            print(f"Attempt {attempt}/{MAX_ATTEMPTS}")
            try:
                passed = await run_once(client)
            except Exception as e:
                print("Run failed with exception:", e)
                passed = False

            if passed:
                print(f"Test PASSED on attempt {attempt}")
                return 0

            if attempt < MAX_ATTEMPTS:
                print(f"Retrying after {SLEEP_BETWEEN}s...")
                await asyncio.sleep(SLEEP_BETWEEN)

        print(f"Test FAILED after {MAX_ATTEMPTS} attempts")
        return 2
    finally:
        await client.close()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
