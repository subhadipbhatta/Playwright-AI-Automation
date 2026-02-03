#!/usr/bin/env python3
"""Check the 'Add' button on the-internet dynamic_controls and retry until visible.

This script uses the project's Playwright MCP HTTP client to spawn the server
and make tool calls. It will navigate to the page and verify the text of the
checkbox control button (selector `#checkbox-example button`) contains "Add".
If not present it will retry by reloading the page up to `MAX_ATTEMPTS` times.
On success it saves a screenshot to `Automation_Framework/tests/results/add_button.png`.
"""
import asyncio
import base64
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.getcwd()))

from Automation_Framework.agents.mcp_client import PlaywrightMCPClient


URL = "https://the-internet.herokuapp.com/dynamic_controls"
SELECTOR = "#checkbox-example button"
EXPECTED_TEXT = "Add"
MAX_ATTEMPTS = 20
SLEEP_BETWEEN = 1.5
RESULTS_DIR = Path("Automation_Framework/tests/results")


async def main():
    client = PlaywrightMCPClient()
    await client.connect(launch_server=True)
    try:
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        for attempt in range(1, MAX_ATTEMPTS + 1):
            print(f"Attempt {attempt}: navigating to {URL}")
            nav = await client.call_tool("navigate", url=URL)
            # nav includes screenshot_base64
            verify = None
            try:
                verify = await client.call_tool("verify_text", selector=SELECTOR, expected_text=EXPECTED_TEXT)
            except Exception as e:
                print("verify_text call raised:", e)

            if verify and verify.get("match"):
                print("SUCCESS: 'Add' button is present.")
                # save screenshot from navigate result
                b64 = nav.get("screenshot_base64")
                if b64:
                    out = RESULTS_DIR / "add_button.png"
                    with out.open("wb") as fh:
                        fh.write(base64.b64decode(b64))
                    print(f"Saved screenshot to {out}")
                return 0

            print(f"'Add' not found on attempt {attempt} (actual='{verify.get('actual') if verify else 'N/A'}'). Retrying after {SLEEP_BETWEEN}s")
            await asyncio.sleep(SLEEP_BETWEEN)

        print(f"FAILED: 'Add' button did not appear after {MAX_ATTEMPTS} attempts")
        return 2
    finally:
        await client.close()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
