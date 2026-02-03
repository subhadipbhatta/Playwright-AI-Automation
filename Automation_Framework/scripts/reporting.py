import os
import json
from datetime import datetime


BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'tests'))
REPORTS_DIR = os.path.join(BASE_DIR, 'reports')
JSON_DIR = os.path.join(REPORTS_DIR, 'json_reports')
HTML_DIR = os.path.join(REPORTS_DIR, 'html_reports')
MD_DIR = os.path.join(REPORTS_DIR, 'markdown')
SCREENSHOT_DIR = os.path.join(BASE_DIR, 'screenshots')


def ensure_dirs():
    for d in (REPORTS_DIR, JSON_DIR, HTML_DIR, MD_DIR, SCREENSHOT_DIR):
        os.makedirs(d, exist_ok=True)


def timestamped_filename(name: str) -> str:
    ts = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    return f"{ts}-{name}"


def write_json_report(filename: str, data: dict) -> str:
    ensure_dirs()
    path = os.path.join(JSON_DIR, filename)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    return path


def write_html_report(filename: str, html: str) -> str:
    ensure_dirs()
    path = os.path.join(HTML_DIR, filename)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    return path


def write_markdown(filename: str, md: str) -> str:
    ensure_dirs()
    path = os.path.join(MD_DIR, filename)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(md)
    return path


def save_screenshot(filename: str, bytes_data: bytes) -> str:
    ensure_dirs()
    path = os.path.join(SCREENSHOT_DIR, filename)
    with open(path, 'wb') as f:
        f.write(bytes_data)
    return path
