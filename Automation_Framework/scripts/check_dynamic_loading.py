#!/usr/bin/env python3
"""Run both Dynamic Loading examples and validate that "Hello World!" appears.

This script uses the project's Playwright MCP HTTP client to spawn the server
and make tool calls. It will:
 - navigate to https://the-internet.herokuapp.com/
 - click the "Dynamic Loading" link
 - for each example (1 and 2):
     - click the example link
     - click the Start button
     - wait for the "Hello World" text to appear
     - save a screenshot and print PASS/FAIL
"""
import asyncio
import base64
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.getcwd()))

from Automation_Framework.agents.mcp_client import PlaywrightMCPClient


BASE = "https://the-internet.herokuapp.com/"
DYNAMIC_LINK = "text=Dynamic Loading"
EXAMPLES = [
    {"text": "Example 1", "href": "/dynamic_loading/1"},
    {"text": "Example 2", "href": "/dynamic_loading/2"},
]
START_SELECTOR = "#start button"
FINISH_SELECTOR = "#finish"
EXPECTED = "Hello World"
RESULTS_DIR = Path("Automation_Framework/tests/screenshots")


async def run_example(client: PlaywrightMCPClient, example: dict, idx: int) -> bool:
    print(f"Running {example['text']} ({example['href']})")
    # Click example link by text
    await client.call_tool("click_element", selector=f"text={example['text']}")
    # Wait a moment for navigation
    await asyncio.sleep(0.6)
    # Click Start
    await client.call_tool("click_element", selector=START_SELECTOR)
    # Wait for the expected text to appear using verify_text (server waits up to 30s)
    try:
        res = await client.call_tool("verify_text", selector=FINISH_SELECTOR, expected_text=EXPECTED)
    except Exception as e:
        print(f"verify_text raised: {e}")
        res = None

    # Capture a screenshot of current page via navigate call (gets screenshot)
    nav = await client.call_tool("navigate", url=BASE + example["href"].lstrip("/"))
    b64 = nav.get("screenshot_base64") if nav else None
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out = RESULTS_DIR / f"dynamic_{idx+1}_result.png"
    if b64:
        with out.open("wb") as fh:
            fh.write(base64.b64decode(b64))
        print(f"Saved screenshot: {out}")

    passed = bool(res and res.get("match"))
    print(f"{example['text']}: {'PASS' if passed else 'FAIL'} (actual='{res.get('actual') if res else 'N/A'}')")
    return passed


async def main():
    client = PlaywrightMCPClient()
    await client.connect(launch_server=True)
    # Give server/playwright a moment to be ready
    await asyncio.sleep(2)
    try:
        # Navigate to base
        await client.call_tool("navigate", url=BASE)
        # Click Dynamic Loading link
        await client.call_tool("click_element", selector=DYNAMIC_LINK)
        await asyncio.sleep(0.6)

        results = []
        for idx, ex in enumerate(EXAMPLES):
            try:
                passed = await run_example(client, ex, idx)
            except Exception as e:
                print(f"Error running {ex['text']}: {e}")
                passed = False
            results.append({"example": ex["text"], "passed": passed})
            # go back to dynamic loading main page to click next example
            await client.call_tool("navigate", url=BASE + "dynamic_loading")
            await asyncio.sleep(0.6)

        # Summarize
        all_pass = all(r["passed"] for r in results)
        print("Summary:")
        for r in results:
            print(f" - {r['example']}: {'PASS' if r['passed'] else 'FAIL'}")

        return 0 if all_pass else 2
    finally:
        await client.close()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
