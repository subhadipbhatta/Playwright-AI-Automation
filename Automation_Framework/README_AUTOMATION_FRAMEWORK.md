**Automation Framework — Overview**

This document summarizes the key components, workflow, and how to run the automation framework in this repository.

- **Architecture:** Multi-agent architecture (Web, API, Salesforce, Data) coordinated by a central `AgentOrchestrator`.
- **MCP (Control) Layer:** A lightweight HTTP-based Playwright control server (`Automation_Framework/mcp_server/playwright_server.py`) exposes simple tools (`navigate`, `click_element`, `fill_input`, `verify_text`) that agents call via the MCP client.
- **MCP Client:** `Automation_Framework/agents/mcp_client.py` is an async HTTP client used by agents to call server tools. It can optionally spawn the server using the workspace venv Python.
- **Web Agent:** `Automation_Framework/agents/web_agent.py` translates high-level step actions (navigate, click, fill, verify_text) into MCP tool calls.
- **Orchestrator:** `Automation_Framework/orchestrator.py` loads scenarios, dispatches steps to the right agent, performs self-healing attempts when actions fail, and collects per-step results and durations.
- **Self‑Healing / Element Repository:** The self-healing engine (`self_healing/`) stores known locators and attempts to find alternatives when locators fail, improving resilience to UI changes.
- **Test Data & Generators:** `Automation_Framework/data_management` contains generators and data agents to create and cleanup test data used by scenarios.
- **Scenario Files:** Test scenarios are authored as JSON under `Automation_Framework/tests/` (e.g., `parabank_transfer_scenario.json`). Each scenario lists ordered steps with `action`, `selector_value`, `target`/`value`, and optional descriptions.
- **Runner:** `Automation_Framework/scripts/run_tests.py` is the entry point: it loads a scenario JSON, runs the orchestrator, and generates a report.
- **Reporting:** `Automation_Framework/reporting/html_reporter.py` produces a color-coded HTML report with per-step statuses, optional screenshots, and duration metadata. Generated reports are saved under `Automation_Framework/tests/results/` and a copy is written to `playwright-report/custom_report.html` when that folder exists.
- **Environment & Logs:** Use the workspace venv (`.venv`) for Python. Server logs are written to `Automation_Framework/mcp_server/server.log` and run logs to `Automation_Framework/tests/results/*.log`.
- **How to run (quick):**

```bash
# start server (headed) using workspace venv
./.venv/bin/python Automation_Framework/mcp_server/playwright_server.py &> Automation_Framework/mcp_server/server.log &

# run a scenario and generate report
./.venv/bin/python Automation_Framework/scripts/run_tests.py Automation_Framework/tests/parabank_transfer_scenario.json

# open report
open Automation_Framework/tests/results/report_actual.html
```

If you want, I can:

- convert more markdown test cases into scenario JSON files,
- refine selectors in scenarios to better match the UI, or
- commit these docs and scenario files to git for you.

**Step-by-step flow — what happens when you run a script**

1. **User command:** You run the test runner, e.g.
	`./.venv/bin/python Automation_Framework/scripts/run_tests.py Automation_Framework/tests/parabank_transfer_scenario.json`.
2. **Scenario load:** The runner loads the JSON scenario and creates an `AgentOrchestrator` instance.
3. **MCP client connect:** The orchestrator (via the MCP client) connects to the Playwright MCP HTTP server. If configured, the client can spawn the server in the workspace venv.
4. **Test data setup:** The orchestrator asks the Data Agent to generate any required test data (users, accounts, test records).
5. **Step dispatch:** For each step in the scenario the orchestrator determines the responsible agent (web, api, salesforce) and calls that agent's `execute_step()`.
6. **Agent -> MCP:** The Web/API agent translates the abstract step (navigate/click/fill/verify/get/post) into an MCP tool invocation and calls the MCP client.
7. **MCP -> Server:** The MCP client sends an HTTP POST `/call` with the tool name and parameters to the Playwright HTTP server.
8. **Playwright action:** The server ensures the browser and page are available, executes the Playwright command (e.g., `page.goto`, `locator.click`, `locator.fill`, `locator.text_content()`), and captures any artifacts (screenshots, page HTML) as needed.
9. **Result return:** The server returns a JSON result for the tool call; the MCP client forwards it back to the calling agent.
10. **Orchestrator handling:** The orchestrator collects the step result and duration. On failure, it invokes the self-healing engine to attempt locator repair and may retry the step.
11. **Teardown:** After all steps, the orchestrator asks the Data Agent to cleanup created data, closes the MCP client connection, and (optionally) stops the Playwright server.
12. **Reporting & logs:** The runner invokes the HTML reporter to produce a color-coded report with per-step status, durations and screenshots. Logs and reports are written to `Automation_Framework/mcp_server/server.log` and `Automation_Framework/tests/results/`.

This flow is designed to be resilient: the MCP server isolates Playwright (browser) execution, agents keep step logic simple, and the self-healing layer attempts to recover from flaky UI changes.
