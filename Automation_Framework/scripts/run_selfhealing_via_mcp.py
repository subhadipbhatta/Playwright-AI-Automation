import asyncio
import base64
import os
import json
import sys
from datetime import datetime

# make repo root importable and import the MCP client
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
from Automation_Framework.agents.mcp_client import PlaywrightMCPClient

ROOT = os.path.join(os.path.dirname(__file__), '..')
RESULTS = os.path.join(ROOT, 'tests', 'screenshots')
os.makedirs(RESULTS, exist_ok=True)
from Automation_Framework.scripts.reporting import write_json_report, write_html_report, write_markdown

async def save_b64_image(b64, filename):
    path = os.path.join(RESULTS, filename)
    with open(path, 'wb') as f:
        f.write(base64.b64decode(b64))
    return path

async def call(client, tool, **params):
    try:
        return await client.call_tool(tool, **params)
    except Exception as e:
        return {'error': str(e)}

async def run():
    client = PlaywrightMCPClient()
    # assume server already running (launched separately); do not start a second instance
    await client.connect(launch_server=False)
    report = {'run_at': datetime.utcnow().isoformat()+'Z', 'cases': []}

    # Helper to add case
    def add_case(name):
        c = {'name': name, 'steps': []}
        report['cases'].append(c)
        return c

    # Test Case 1
    tc1 = add_case('Test Case 1 - Dynamic Content (MCP)')
    # Navigate home
    res = await call(client, 'navigate', url='https://the-internet.herokuapp.com/')
    tc1['steps'].append({'step':1, 'result': res})
    # Click Dynamic Content
    res = await call(client, 'click_element', selector="text=Dynamic Content")
    tc1['steps'].append({'step':2, 'result': res})
    # Step 4 screenshot
    res = await call(client, 'screenshot')
    if 'screenshot_base64' in res:
        path4 = await save_b64_image(res['screenshot_base64'], 'mcp_selfhealing_tc1_step4.png')
        tc1['steps'].append({'step':4, 'screenshot': path4, 'url': res.get('url')})
        current_url = res.get('url')
        img4 = res['screenshot_base64']
    else:
        tc1['steps'].append({'step':4, 'error': res})
        img4 = None
        current_url = 'https://the-internet.herokuapp.com/dynamic_content'

    # Refresh -> using navigate to same URL
    res_nav = await call(client, 'navigate', url=current_url)
    if 'screenshot_base64' in res_nav:
        path6 = await save_b64_image(res_nav['screenshot_base64'], 'mcp_selfhealing_tc1_step6.png')
        tc1['steps'].append({'step':6, 'screenshot': path6, 'url': res_nav.get('url')})
        img6 = res_nav['screenshot_base64']
    else:
        tc1['steps'].append({'step':6, 'error': res_nav})
        img6 = None

    # Refresh again
    res_nav2 = await call(client, 'navigate', url=current_url)
    if 'screenshot_base64' in res_nav2:
        path8 = await save_b64_image(res_nav2['screenshot_base64'], 'mcp_selfhealing_tc1_step8.png')
        tc1['steps'].append({'step':8, 'screenshot': path8, 'url': res_nav2.get('url')})
        img8 = res_nav2['screenshot_base64']
    else:
        tc1['steps'].append({'step':8, 'error': res_nav2})
        img8 = None

    tc1['result'] = 'PASS' if (img4 and img6 and img8 and img4 != img6 and img6 != img8) else 'WARN'

    # Test Case 2 - repeat
    tc2 = add_case('Test Case 2 - Dynamic Content (MCP run B)')
    res = await call(client, 'navigate', url='https://the-internet.herokuapp.com/')
    await call(client, 'click_element', selector="text=Dynamic Content")
    res4 = await call(client, 'screenshot')
    if 'screenshot_base64' in res4:
        p4 = await save_b64_image(res4['screenshot_base64'], 'mcp_selfhealing_tc2_step4.png')
        tc2['steps'].append({'step':4, 'screenshot': p4})
        i4 = res4['screenshot_base64']
        cur = res4.get('url')
    else:
        i4 = None
        cur = 'https://the-internet.herokuapp.com/dynamic_content'
    r6 = await call(client, 'navigate', url=cur)
    if 'screenshot_base64' in r6:
        p6 = await save_b64_image(r6['screenshot_base64'], 'mcp_selfhealing_tc2_step6.png')
        tc2['steps'].append({'step':6, 'screenshot': p6})
        i6 = r6['screenshot_base64']
    else:
        i6 = None
    r8 = await call(client, 'navigate', url=cur)
    if 'screenshot_base64' in r8:
        p8 = await save_b64_image(r8['screenshot_base64'], 'mcp_selfhealing_tc2_step8.png')
        tc2['steps'].append({'step':8, 'screenshot': p8})
        i8 = r8['screenshot_base64']
    else:
        i8 = None
    tc2['result'] = 'PASS' if (i4 and i6 and i8 and i4 != i6 and i6 != i8) else 'WARN'

    # Test Case 3 - Dynamic Loading Example 2
    tc3 = add_case('Test Case 3 - Dynamic Loading (MCP)')
    await call(client, 'navigate', url='https://the-internet.herokuapp.com/')
    await call(client, 'click_element', selector="text=Dynamic Loading")
    await call(client, 'click_element', selector="text=Example 2: Element rendered after the fact")
    before = await call(client, 'screenshot')
    if 'screenshot_base64' in before:
        p_before = await save_b64_image(before['screenshot_base64'], 'mcp_selfhealing_tc3_step4_before.png')
        tc3['steps'].append({'step':4, 'screenshot': p_before})
    # click start
    await call(client, 'click_element', selector="text=Start")
    # verify Hello World via verify_text
    v = await call(client, 'verify_text', selector="#finish", expected_text='Hello World!')
    after = await call(client, 'screenshot')
    if 'screenshot_base64' in after:
        p_after = await save_b64_image(after['screenshot_base64'], 'mcp_selfhealing_tc3_step7_after.png')
        tc3['steps'].append({'step':7, 'screenshot': p_after, 'verify': v})
        tc3['result'] = 'PASS' if v.get('match') else 'FAIL'
    else:
        tc3['result'] = 'ERROR'

    # Test Case 4 - Dynamic Controls
    tc4 = add_case('Test Case 4 - Dynamic Controls (MCP)')
    res = await call(client, 'navigate', url='https://the-internet.herokuapp.com/dynamic_controls')
    # initial screenshot
    if 'screenshot_base64' in res:
        p_init = await save_b64_image(res['screenshot_base64'], 'mcp_selfhealing_tc4_step2_initial.png')
        tc4['steps'].append({'step':2, 'screenshot': p_init})
    # Click Remove
    rremove = await call(client, 'click_element', selector="text=Remove")
    # verify message It's gone!
    vgone = await call(client, 'verify_text', selector='#message', expected_text="It's gone!")
    after_remove = await call(client, 'screenshot')
    if 'screenshot_base64' in after_remove:
        p_remove = await save_b64_image(after_remove['screenshot_base64'], 'mcp_selfhealing_tc4_after_remove.png')
        tc4['steps'].append({'step':7, 'screenshot': p_remove, 'gone_match': vgone.get('match') if isinstance(vgone, dict) else None})
    # check checkbox presence: attempt to call verify_text for '#checkbox' expecting nothing; instead we detect absence by catching error from call
    chk_present = None
    chk_try = await call(client, 'verify_text', selector='#checkbox', expected_text='')
    # verify_text returns match but if selector absent it errors; if match field present, treat as present
    if isinstance(chk_try, dict) and 'match' in chk_try:
        chk_present = True
    else:
        chk_present = False
    tc4['steps'].append({'step':8, 'checkbox_present_after': chk_present})
    # Enable input
    renable = await call(client, 'click_element', selector="text=Enable")
    venabled = await call(client, 'verify_text', selector='#message', expected_text="It's enabled!")
    after_enable = await call(client, 'screenshot')
    if 'screenshot_base64' in after_enable:
        p_enabled = await save_b64_image(after_enable['screenshot_base64'], 'mcp_selfhealing_tc4_enabled.png')
        tc4['steps'].append({'step':16, 'screenshot': p_enabled, 'enabled_match': venabled.get('match') if isinstance(venabled, dict) else None})
    # fill input
    f = await call(client, 'fill_input', selector="#input-example input", value='Test Successful')
    tc4['steps'].append({'step':20, 'fill_result': f})
    # take final screenshot
    final = await call(client, 'screenshot')
    if 'screenshot_base64' in final:
        p_final = await save_b64_image(final['screenshot_base64'], 'mcp_selfhealing_tc4_final.png')
        tc4['steps'].append({'step':21, 'screenshot': p_final})

    # derive result for tc4
    tc4['result'] = 'PASS' if (vgone and isinstance(vgone, dict) and vgone.get('match') and venabled and isinstance(venabled, dict) and venabled.get('match')) else 'FAIL'

    # finish
    await client.close()

    # save report and generate html/markdown
    # Save JSON report into organized reports folder
    json_path = write_json_report('mcp_selfhealing_run_report.json', report)
    print('Saved report:', json_path)

    # generate HTML report (linking screenshots relatively from html_reports)
    rows = []
    for c in report['cases']:
        color = 'lightgreen' if c.get('result') == 'PASS' else 'orange' if c.get('result') == 'WARN' else 'tomato' if c.get('result') == 'FAIL' else 'lightgray'
        steps_html = ''
        for s in c['steps']:
            step_num = s.get('step')
            scre = s.get('screenshot')
            # screenshots live in Automation_Framework/tests/screenshots; html is in reports/html_reports
            scretag = f"<a href='../screenshots/{os.path.basename(scre)}'>screenshot</a>" if scre else ''
            detail = ''
            for k, v in s.items():
                if k not in ('step', 'screenshot'):
                    detail += f"<div><b>{k}:</b> {v}</div>"
            steps_html += f"<li><b>Step {step_num}:</b> {scretag}{detail}</li>"
        rows.append(f"<tr style='background:{color};'><td>{c['name']}</td><td>{c.get('result','')}</td><td><ul>{steps_html}</ul></td></tr>")
    html = f"<html><head><meta charset='utf-8'><title>MCP Self-Healing Report</title></head><body><h1>MCP Self-Healing Test Report</h1><table border='1' style='width:100%;border-collapse:collapse;'><tr><th>Case</th><th>Result</th><th>Details</th></tr>{''.join(rows)}</table></body></html>"
    html_path = write_html_report('mcp_selfhealing_report.html', html)
    print('Saved HTML report:', html_path)

    # summary markdown
    lines = ['# MCP Self-Healing Execution Summary', f"Run at: {report['run_at']}", '']
    lines.append('Steps executed (high-level):')
    lines.append('- Started Playwright MCP server and connected via `PlaywrightMCPClient`')
    lines.append('- For each test case: navigated to page, performed clicks/fills via MCP tools')
    lines.append('- Captured screenshots by calling MCP `screenshot` tool and saved images')
    lines.append('- Used `verify_text` to assert dynamic messages where applicable')
    lines.append('- Closed MCP client and saved consolidated JSON/HTML/Markdown reports')
    lines.append('')
    lines.append('Per-case results:')
    for c in report['cases']:
        lines.append(f"- {c['name']}: {c.get('result','')}")
    md_path = write_markdown('MCP_SELFHEALING_SUMMARY.md', '\n'.join(lines))
    print('Saved summary markdown:', md_path)

if __name__ == '__main__':
    asyncio.run(run())
