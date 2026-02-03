from playwright.sync_api import sync_playwright, TimeoutError
import os
import json
import time
from datetime import datetime

ROOT = os.path.join(os.path.dirname(__file__), '..')
RESULTS = os.path.join(ROOT, 'tests', 'screenshots')
os.makedirs(RESULTS, exist_ok=True)
from Automation_Framework.scripts.reporting import write_json_report, write_html_report, write_markdown

report = {
    'run_at': datetime.utcnow().isoformat() + 'Z',
    'cases': []
}


def save_json(obj, name):
    path = write_json_report(name, obj)
    print('Saved', path)


def add_case(name):
    c = {'name': name, 'steps': []}
    report['cases'].append(c)
    return c


def screenshot(page, filename):
    path = os.path.join(RESULTS, filename)
    page.screenshot(path=path, full_page=True)
    return path


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        # Test Case 1 - Dynamic Content (observe row changes)
        tc1 = add_case('Test Case 1 - Dynamic Content (run A)')
        try:
            page.goto('https://the-internet.herokuapp.com/', timeout=30000)
            page.click("text=Dynamic Content", timeout=10000)
            page.wait_for_load_state('networkidle')

            # Step 4 snapshot
            try:
                row1 = page.query_selector('.row:nth-of-type(2)') or page.query_selector('#content .row')
                text1 = row1.inner_text().strip() if row1 else page.inner_text('body')[:200]
            except Exception:
                text1 = page.inner_text('body')[:200]
            s4 = screenshot(page, 'selfhealing_tc1_step4.png')
            tc1['steps'].append({'step':4, 'screenshot': s4, 'content': text1})

            # Step 5 refresh
            page.reload()
            page.wait_for_load_state('networkidle')
            # Step 6 snapshot
            try:
                row1b = page.query_selector('.row:nth-of-type(2)') or page.query_selector('#content .row')
                text2 = row1b.inner_text().strip() if row1b else page.inner_text('body')[:200]
            except Exception:
                text2 = page.inner_text('body')[:200]
            s6 = screenshot(page, 'selfhealing_tc1_step6.png')
            changed = text1 != text2
            tc1['steps'].append({'step':6, 'screenshot': s6, 'content': text2, 'changed_from_step4': changed})

            # Step 7 refresh again
            page.reload()
            page.wait_for_load_state('networkidle')
            try:
                row1c = page.query_selector('.row:nth-of-type(2)') or page.query_selector('#content .row')
                text3 = row1c.inner_text().strip() if row1c else page.inner_text('body')[:200]
            except Exception:
                text3 = page.inner_text('body')[:200]
            s8 = screenshot(page, 'selfhealing_tc1_step8.png')
            changed2 = (text2 != text3)
            tc1['steps'].append({'step':8, 'screenshot': s8, 'content': text3, 'changed_from_step6': changed2})

            tc1['result'] = 'PASS' if (changed and changed2) else 'WARN'
        except Exception as e:
            tc1['result'] = 'ERROR'
            tc1['error'] = str(e)

        # Test Case 2 - Repeat of Dynamic Content (run B)
        tc2 = add_case('Test Case 2 - Dynamic Content (run B)')
        try:
            page.goto('https://the-internet.herokuapp.com/', timeout=30000)
            page.click("text=Dynamic Content", timeout=10000)
            page.wait_for_load_state('networkidle')
            # similar steps
            row1 = page.query_selector('.row:nth-of-type(2)') or page.query_selector('#content .row')
            t1 = row1.inner_text().strip() if row1 else page.inner_text('body')[:200]
            s4 = screenshot(page, 'selfhealing_tc2_step4.png')
            page.reload(); page.wait_for_load_state('networkidle')
            row1b = page.query_selector('.row:nth-of-type(2)') or page.query_selector('#content .row')
            t2 = row1b.inner_text().strip() if row1b else page.inner_text('body')[:200]
            s6 = screenshot(page, 'selfhealing_tc2_step6.png')
            page.reload(); page.wait_for_load_state('networkidle')
            row1c = page.query_selector('.row:nth-of-type(2)') or page.query_selector('#content .row')
            t3 = row1c.inner_text().strip() if row1c else page.inner_text('body')[:200]
            s8 = screenshot(page, 'selfhealing_tc2_step8.png')
            tc2['steps'].append({'step':4,'screenshot':s4,'content':t1})
            tc2['steps'].append({'step':6,'screenshot':s6,'content':t2,'changed': t1!=t2})
            tc2['steps'].append({'step':8,'screenshot':s8,'content':t3,'changed': t2!=t3})
            tc2['result'] = 'PASS' if (t1!=t2 and t2!=t3) else 'WARN'
        except Exception as e:
            tc2['result'] = 'ERROR'
            tc2['error'] = str(e)

        # Test Case 3 - Dynamic Loading Example 2
        tc3 = add_case('Test Case 3 - Dynamic Loading (Example 2)')
        try:
            page.goto('https://the-internet.herokuapp.com/', timeout=30000)
            page.click("text=Dynamic Loading", timeout=10000)
            page.wait_for_load_state('networkidle')
            page.click("text=Example 2: Element rendered after the fact", timeout=10000)
            page.wait_for_load_state('networkidle')
            # Verify Hello World not visible
            try:
                hello = page.query_selector('#finish')
                visible_before = hello and hello.is_visible()
            except Exception:
                visible_before = False
            s4 = screenshot(page, 'selfhealing_tc3_step4_before.png')
            tc3['steps'].append({'step':4, 'screenshot': s4, 'visible_before': visible_before})

            # Click Start
            page.click("text=Start", timeout=10000)
            # Wait up to 10s for Hello World
            try:
                page.wait_for_selector('#finish:has-text("Hello World!")', timeout=10000)
                visible_after = True
            except TimeoutError:
                visible_after = False
            s7 = screenshot(page, 'selfhealing_tc3_step7_after.png')
            tc3['steps'].append({'step':7,'screenshot': s7, 'visible_after': visible_after})
            tc3['result'] = 'PASS' if visible_after else 'FAIL'
        except Exception as e:
            tc3['result'] = 'ERROR'
            tc3['error'] = str(e)

        # Test Case 4 - Dynamic Controls (remove checkbox + enable input)
        tc4 = add_case('Test Case 4 - Dynamic Controls')
        try:
            page.goto('https://the-internet.herokuapp.com/dynamic_controls', timeout=30000)
            page.wait_for_load_state('networkidle')
            # Ensure checkbox present
            chk = page.query_selector('#checkbox')
            tc4['steps'].append({'step':2,'checkbox_present_before': bool(chk)})
            # Click Remove
            page.click("text=Remove", timeout=10000)
            # Wait for message "It's gone!"
            try:
                page.wait_for_selector("text=It's gone!", timeout=10000)
                gone = True
            except TimeoutError:
                gone = False
            s_after_remove = screenshot(page, 'selfhealing_tc4_after_remove.png')
            tc4['steps'].append({'step':7,'screenshot': s_after_remove, 'gone_message': gone})
            # Verify checkbox removed
            chk2 = page.query_selector('#checkbox')
            tc4['steps'].append({'step':8, 'checkbox_present_after': bool(chk2)})

            # Section 2: Enable text input
            # Click Enable
            page.click("text=Enable", timeout=10000)
            try:
                page.wait_for_selector("text=It's enabled!", timeout=10000)
                enabled_msg = True
            except TimeoutError:
                enabled_msg = False
            s_enabled = screenshot(page, 'selfhealing_tc4_enabled.png')
            tc4['steps'].append({'step':16, 'screenshot': s_enabled, 'enabled_message': enabled_msg})
            # Type into input
            try:
                page.fill('#input-example input', 'Test Successful', timeout=5000)
                typed = page.input_value('#input-example input')
            except Exception:
                typed = None
            tc4['steps'].append({'step':20, 'typed_text': typed})
            tc4['result'] = 'PASS' if (gone and enabled_msg and typed == 'Test Successful') else 'FAIL'
        except Exception as e:
            tc4['result'] = 'ERROR'
            tc4['error'] = str(e)

        # cleanup
        try:
            context.close()
            browser.close()
        except Exception:
            pass

    # write consolidated report and HTML
    save_json(report, 'selfhealing_run_report.json')
    generate_html_report(report)
    # write summary markdown
    save_summary_markdown(report)


def generate_html_report(rep):
    html = ''
    rows = []
    for c in rep['cases']:
        color = 'green' if c.get('result') == 'PASS' else 'orange' if c.get('result') == 'WARN' else 'red' if c.get('result') == 'FAIL' else 'gray'
        steps_html = ''
        for s in c['steps']:
            step_num = s.get('step')
            screenshot = s.get('screenshot')
            screentag = f"<a href='../screenshots/{os.path.basename(screenshot)}'>screenshot</a>" if screenshot else ''
            detail = ''
            for k,v in s.items():
                if k not in ('step','screenshot'):
                    detail += f"<div><b>{k}:</b> {v}</div>"
            steps_html += f"<li><b>Step {step_num}:</b> {screentag}{detail}</li>"
        rows.append(f"<tr style='background:{color};'><td>{c['name']}</td><td>{c.get('result','')}</td><td><ul>{steps_html}</ul></td></tr>")
    html = f"<html><head><meta charset='utf-8'><title>Self-Healing Report</title></head><body><h1>Self-Healing Test Report</h1><table border='1' style='width:100%;border-collapse:collapse;'><tr><th>Case</th><th>Result</th><th>Details</th></tr>{''.join(rows)}</table></body></html>"
    html_path = write_html_report('selfhealing_report.html', html)
    print('Saved HTML report:', html_path)


def save_summary_markdown(rep):
    md_path = write_markdown('SELFHEALING_SUMMARY.md', '\n'.join(["# Self-Healing Test Execution Summary", f"Run at: {rep.get('run_at')}", ""] + [f"## {c['name']} - {c.get('result','')}\n" + '\n'.join([f"- Step {s.get('step')}: {', '.join([f'{k}={v}' for k,v in s.items() if k!='step'])}" for s in c['steps']]) for c in rep['cases']]))
    print('Saved summary markdown:', md_path)


if __name__ == '__main__':
    run()
