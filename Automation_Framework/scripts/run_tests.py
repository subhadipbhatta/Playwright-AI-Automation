
import sys
import json
import asyncio
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from Automation_Framework.orchestrator import AgentOrchestrator
from Automation_Framework.reporting.html_reporter import generate_html_report

async def main():
    scenario_path = sys.argv[1] if len(sys.argv) > 1 else "../tests/sample_scenario.json"
    with open(scenario_path) as f:
        scenario = json.load(f)
    orchestrator = AgentOrchestrator()
    result = await orchestrator.execute_test_scenario(scenario)
    print("Test execution complete. Generating report...")
    output_path = "../tests/reports/html_reports/report.html"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    generate_html_report(result["results"], output_path)
    print(f"Report generated at {output_path}")

if __name__ == "__main__":
    asyncio.run(main())
