# Test Reports Layout

This folder contains organized test artifacts produced by the automation framework.

Structure:
- `json_reports/` — machine-readable run reports (JSON). Use these for aggregation and CI.
- `html_reports/` — human-friendly HTML reports with color coding.
- `markdown/` — short markdown summaries for quick review.
- `../screenshots/` — screenshot images captured during runs.

Usage:
- Runners and helpers now use `Automation_Framework/scripts/reporting.py` to write artifacts into these folders.
- To run a test and collect artifacts, execute a runner in `Automation_Framework/scripts/` (e.g., `run_parabank_test.py`).

Example:
```
./.venv/bin/python Automation_Framework/scripts/run_parabank_test.py
```

This will write JSON to `Automation_Framework/tests/reports/json_reports/`, HTML to `Automation_Framework/tests/reports/html_reports/`, and screenshots to `Automation_Framework/tests/screenshots/`.
