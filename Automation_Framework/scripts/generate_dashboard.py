import os
import json
from pathlib import Path
from Automation_Framework.scripts.reporting import write_html_report

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
JSON_DIR = os.path.join(ROOT, 'tests', 'reports', 'json_reports')
HTML_DIR = os.path.join(ROOT, 'tests', 'reports', 'html_reports')
SCREENSHOT_DIR = os.path.join(ROOT, 'tests', 'screenshots')

def status_to_color(s):
    if s == 'PASS' or s == 'Pass' or s == 'pass':
        return 'lightgreen'
    if s == 'WARN' or s == 'Warning':
        return 'orange'
    if s == 'FAIL' or s == 'Fail' or s == 'FAILURE':
        return 'tomato'
    if s == 'ERROR':
        return 'tomato'
    return 'lightgray'

def summarize_json(path: Path):
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    # Try to determine a friendly name and status
    name = path.stem
    status = None
    details = ''
    # common shapes
    if isinstance(data, dict):
        if 'status' in data:
            status = data.get('status')
        elif 'result' in data:
            status = data.get('result')
        elif 'cases' in data:
            # aggregate cases
            cases = data.get('cases')
            all_pass = all((c.get('result') == 'PASS') for c in cases)
            status = 'PASS' if all_pass else 'FAIL'
            details = '<ul>' + ''.join([f"<li>{c.get('name')}: {c.get('result')}</li>" for c in cases]) + '</ul>'
        else:
            # fallback
            status = 'UNKNOWN'
    else:
        status = 'UNKNOWN'

    return name, status, data, details

def generate():
    os.makedirs(HTML_DIR, exist_ok=True)
    files = sorted(Path(JSON_DIR).glob('*.json'))
    rows = []
    for p in files:
        name, status, data, details = summarize_json(p)
        color = status_to_color(status)
        json_link = os.path.relpath(p, HTML_DIR)
        html_link = os.path.relpath(Path(JSON_DIR).parent / 'html_reports' / (p.stem + '.html'), HTML_DIR)
        md_link = os.path.relpath(Path(JSON_DIR).parent / 'markdown' / (p.stem + '.md'), HTML_DIR)
        # screenshots extraction (best-effort)
        scre_links = ''
        def find_screenshots(obj):
            links = []
            if isinstance(obj, dict):
                for v in obj.values():
                    links += find_screenshots(v)
            elif isinstance(obj, list):
                for item in obj:
                    links += find_screenshots(item)
            elif isinstance(obj, str):
                if 'screenshots' in obj or obj.endswith('.png') or obj.endswith('.jpg'):
                    links.append(obj)
            return links
        s_list = find_screenshots(data)
        for s in s_list:
            basename = os.path.basename(s)
            scre_links += f"<a href='../screenshots/{basename}'>{basename}</a> "

        rows.append(f"<tr style='background:{color};'><td>{name}</td><td>{status}</td><td>{details}</td><td><a href='{json_link}'>json</a> | <a href='{html_link}'>html</a> | <a href='{md_link}'>md</a></td><td>{scre_links}</td></tr>")

    html = f"<html><head><meta charset='utf-8'><title>Consolidated Test Dashboard</title></head><body><h1>Consolidated Test Dashboard</h1><table border='1' style='width:100%;border-collapse:collapse;'><tr><th>Suite</th><th>Status</th><th>Details</th><th>Reports</th><th>Screenshots</th></tr>{''.join(rows)}</table></body></html>"
    out = write_html_report('index.html', html)
    print('Dashboard written to', out)

if __name__ == '__main__':
    generate()
