# specs

This directory is used to store generated test plan Markdown files created by the `playwright-test-planner` agent or the `planner_save_plan` MCP tool.

Agent tool naming
-----------------
The framework exposes MCP tools that agents can call. The client accepts both bare tool names and names prefixed by an agent namespace (for example `playwright-test/browser_navigate`).

Supported agent tool names (aliases accepted):
- `playwright-test/browser_navigate` or `browser_navigate` -> navigates the page
- `playwright-test/browser_click` or `browser_click` -> clicks an element
- `playwright-test/browser_type` or `browser_type` -> fills input (mapped to `fill_input`)
- `playwright-test/browser_wait_for_selector` or `browser_wait_for_selector` -> waits for selector
- `playwright-test/browser_evaluate` or `browser_evaluate` -> evaluate JS on page
- `playwright-test/browser_snapshot` or `browser_snapshot` -> capture screenshot
- `playwright-test/browser_press` or `browser_press` -> press key on element
- `playwright-test/planner_save_plan` or `planner_save_plan` -> save generated Markdown plan into `specs/`

If you add new chatmodes, ensure the client maps the tool name (or add a server endpoint) accordingly.
