"""HTML Reporter

Generates a nicer, color-coded HTML report and also writes a copy to
`playwright-report/custom_report.html` so it appears alongside Playwright's
native report files.
"""

from datetime import datetime
import os


def _status_color(status: str) -> str:
    s = (status or "").lower()
    if s in ("passed", "success", "ok"):
        return "#16a34a"  # green
    if s in ("failed", "failure", "error"):
        return "#dc2626"  # red
    if s in ("skipped", "skipped"):
        return "#f59e0b"  # amber
    return "#6b7280"  # gray


def generate_html_report(results, output_path):
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%SZ")
    summary_counts = {"passed": 0, "failed": 0, "skipped": 0, "other": 0}
    for e in results:
        st = (e.get("result", {}).get("status", "") or "").lower()
        if st in ("passed", "success", "ok"):
            summary_counts["passed"] += 1
        elif st in ("failed", "failure", "error"):
            summary_counts["failed"] += 1
        elif st in ("skipped",):
            summary_counts["skipped"] += 1
        else:
            summary_counts["other"] += 1

    title = f"Test Report — {summary_counts['passed']} passed, {summary_counts['failed']} failed"

    css = '''
    body{font-family:Inter,Segoe UI,Roboto,Helvetica,Arial,sans-serif;background:#0f172a;color:#e6eef8}
    .container{max-width:1100px;margin:32px auto;padding:24px;background:#021124;border-radius:8px;box-shadow:0 8px 30px rgba(2,6,23,.6)}
    h1{margin:0 0 12px 0;font-size:20px}
    .summary{display:flex;gap:12px;margin-bottom:16px}
    .card{padding:12px 16px;border-radius:8px;background:#071226;color:#cfe9ff}
    table{width:100%;border-collapse:collapse;margin-top:12px}
    th,td{padding:10px;text-align:left;border-bottom:1px solid rgba(255,255,255,0.04)}
    th{color:#9fb7d6;font-size:13px}
    .status{font-weight:600;padding:6px 10px;border-radius:6px;color:white;display:inline-block}
    tr.passed{background:linear-gradient(90deg, rgba(22,163,74,0.06), transparent)}
    tr.failed{background:linear-gradient(90deg, rgba(220,38,38,0.06), transparent)}
    tr.skipped{background:linear-gradient(90deg, rgba(245,158,11,0.04), transparent)}
    tr.other{background:linear-gradient(90deg, rgba(107,114,128,0.02), transparent)}
    .thumb{width:120px;height:80px;border-radius:6px;object-fit:cover;border:1px solid rgba(255,255,255,0.04)}
    pre{background:rgba(255,255,255,0.02);padding:8px;border-radius:6px;overflow:auto}
    a.button{display:inline-block;padding:8px 12px;background:#2563eb;color:white;border-radius:6px;text-decoration:none}
    '''

    rows = []
    for idx, entry in enumerate(results, start=1):
        step = entry.get("step", {}).get("description", "(no description)")
        status = (entry.get("result", {}).get("status", "") or "").lower()
        details = entry.get("result", {})
        color = _status_color(status)
        # determine row class for background
        rowcls = "other"
        if status in ("passed", "success", "ok"):
            rowcls = "passed"
        elif status in ("failed", "failure", "error"):
            rowcls = "failed"
        elif status in ("skipped",):
            rowcls = "skipped"

        # embed screenshot if present
        thumb_html = ""
        screenshot_b64 = None
        if isinstance(details, dict):
            screenshot_b64 = details.get("screenshot_base64") or details.get("screenshot")
        if screenshot_b64:
            thumb_html = f"<a href=\"data:image/png;base64,{screenshot_b64}\" target=\"_blank\"><img class=\"thumb\" src=\"data:image/png;base64,{screenshot_b64}\"/></a>"

        rows.append(f"""
        <tr class="{rowcls}">
          <td style="width:48px;color:#9fb7d6">{idx}</td>
          <td style="min-width:240px">{step}</td>
          <td><span class="status" style="background:{color}">{status}</span></td>
          <td>
            <div style=\"display:flex;gap:12px;align-items:center\">{thumb_html}<pre style=\"margin:0\">{details}</pre></div>
          </td>
        </tr>
        """)

    # build HTML after collecting all rows (handles empty results too)
    html = f"""
    <html><head><meta charset='utf-8'><title>{title}</title>
    <style>{css}</style>
    </head><body>
    <div class="container">
        <h1>{title}</h1>
        <div style="color:#9fb7d6;margin-bottom:8px">Generated: {now}</div>
        <div class="summary">
            <div class="card">Passed: <strong style="color:#a7f3d0">{summary_counts['passed']}</strong></div>
            <div class="card">Failed: <strong style="color:#fecaca">{summary_counts['failed']}</strong></div>
            <div class="card">Skipped: <strong style="color:#fde68a">{summary_counts['skipped']}</strong></div>
            <div class="card">Other: <strong style="color:#c7d2fe">{summary_counts['other']}</strong></div>
        </div>

        <div style="margin-bottom:14px"><a class="button" href="../playwright-report/index.html" target="_blank">Open Playwright Report</a> </div>

        <table>
            <tr><th>#</th><th>Step</th><th>Status</th><th>Duration</th><th>Details</th></tr>
            {''.join(rows)}
        </table>
    </div>
    </body></html>
    """

    # write primary output
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    # also write a copy into the Playwright report folder for convenience
    try:
        plreport_dir = os.path.join(os.getcwd(), "playwright-report")
        if os.path.isdir(plreport_dir):
            custom = os.path.join(plreport_dir, "custom_report.html")
            with open(custom, "w", encoding="utf-8") as f:
                f.write(html)
    except Exception:
        pass
