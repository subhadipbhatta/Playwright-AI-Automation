**Framework Summary**

- The framework uses small agent scripts (`api_agent.py`, `web_agent.py`, `salesforce_agent.py`) to run focused tasks.
- An LLM decides what to do, picks an agent, and gives it a short plan in plain words.
- The `web_agent` and `salesforce_agent` drive a local Playwright MCP server to control a real browser.
- The Playwright MCP server exposes simple JSON tools: `navigate`, `click_element`, `fill_input`, `verify_text`, `screenshot`.
- Agents call the MCP server using the `mcp_client` wrapper that sends HTTP POST requests for each tool call.
- The framework saves screenshots, JSON reports, and logs to `Automation_Framework/tests/results/` for later review.

**How the LLM invokes agents and Playwright MCP (step-by-step)**

1. User or test plan: The LLM receives a high-level instruction (for example: "register a new user and transfer $2000").
2. Agent selection: The LLM chooses a suitable agent: `api_agent.py` for APIs, `web_agent.py` for general browser tasks, or `salesforce_agent.py` for Salesforce flows.
3. Build plan: The chosen agent translates the instruction into an ordered list of actions (navigate, fill fields, click buttons, take screenshots).
4. Use MCP client: The agent uses `mcp_client` to send each action as a JSON `tool` call to the local Playwright MCP HTTP server.
5. Playwright MCP executes: The MCP server runs Playwright commands in a real browser and returns results (success/failure, text, or screenshot in base64).
6. Agent processes results: The agent inspects the response, logs details, and decides the next step (retry, capture evidence, or fail fast).
7. Interactive steps (if needed): For flows requiring human input (MFA), the agent can pause and wait while the browser is visible; the user completes the step, then the agent continues.
8. Save artifacts: The agent writes screenshots and a JSON run report to `Automation_Framework/tests/results/` and returns a summary to the LLM.
9. LLM finalizes: The LLM evaluates the run output, marks the overall status (PASS/FAIL), and can instruct follow-up actions (re-run, refine selectors, or harden retries).

**Quick notes**

- Keep selectors stable: the agents prefer exact selectors but fall back to text or XPath when needed.
- Retries and waits: Agents include retry loops and longer timeouts for flaky UI steps.
- Screenshots: Agents capture key checkpoints (for example: step 6 and 11 in the Parabank test) and store them for evidence.

