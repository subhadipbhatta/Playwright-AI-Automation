import asyncio
import base64
import json
import os
import sys
import time
from datetime import datetime

# ensure project root on path
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from agents.mcp_client import PlaywrightMCPClient

RESULTS = os.path.join(ROOT, 'tests', 'results')
os.makedirs(RESULTS, exist_ok=True)

PARABANK_URL = 'https://parabank.parasoft.com/parabank/register.htm'

async def save_b64(b64, name):
    path = os.path.join(RESULTS, name)
    with open(path, 'wb') as f:
        f.write(base64.b64decode(b64))
    return path

async def safe_call(client, tool, **kwargs):
    try:
        return await client.call_tool(tool, **kwargs)
    except Exception as e:
        return {'error': str(e)}

async def run():
    client = PlaywrightMCPClient()
    # try to connect to existing server first
    try:
        await client.connect(launch_server=False)
    except Exception:
        # fallback: launch server
        await client.connect(launch_server=True)

    report = {'run_at': datetime.utcnow().isoformat()+'Z', 'test': 'Parabank via MCP', 'steps': []}

    # Step 1: navigate
    res = await safe_call(client, 'navigate', url=PARABANK_URL)
    report['steps'].append({'step':1, 'tool':'navigate', 'result': res})

    # Step 2-3: fill registration form
    fields = {
        "input[name='customer.firstName']": 'AutoF',
        "input[name='customer.lastName']": 'AutoL',
        "input[name='customer.address.street']": '123 Test St',
        "input[name='customer.address.city']": 'Testville',
        "input[name='customer.address.state']": 'TS',
        "input[name='customer.address.zipCode']": '90210',
        "input[name='customer.phoneNumber']": '5550001111',
        "input[name='customer.ssn']": '111-22-3333',
        "input[name='customer.username']": 'autouser_mcp_'+str(int(time.time())),
        "input[name='customer.password']": 'RunPass!2026',
        "input[name='repeatedPassword']": 'RunPass!2026'
    }

    for sel, val in fields.items():
        r = await safe_call(client, 'fill_input', selector=sel, value=val)
        report['steps'].append({'step':'fill', 'selector': sel, 'result': r})

    # Step 4: click register
    r = await safe_call(client, 'click_element', selector="input[type='submit']")
    report['steps'].append({'step':4, 'tool':'click_element', 'selector': "input[type='submit']", 'result': r})

    # wait and screenshot after registration
    time.sleep(1)
    scr = await safe_call(client, 'screenshot')
    if 'screenshot_base64' in scr:
        p = await save_b64(scr['screenshot_base64'], 'parabank_mcp_after_register.png')
        report['steps'].append({'step':4.5, 'screenshot': p})

    # Step 5: Click Open New Account
    # try to find and click open account link/button
    r = await safe_call(client, 'click_element', selector="text=Open New Account")
    report['steps'].append({'step':5, 'action':'open_new_account', 'result': r})
    time.sleep(1)
    scr = await safe_call(client, 'screenshot')
    if 'screenshot_base64' in scr:
        p = await save_b64(scr['screenshot_base64'], 'parabank_mcp_after_open_new.png')
        report['steps'].append({'step':5.1, 'screenshot': p})

    # find account number by taking screenshot and letting human inspection or parse page text via navigate->screenshot only
    # We'll navigate to Accounts Overview to list accounts
    r = await safe_call(client, 'click_element', selector="text=Accounts Overview")
    report['steps'].append({'step':5.2, 'action':'accounts_overview_click', 'result': r})
    time.sleep(1)
    scr = await safe_call(client, 'screenshot')
    if 'screenshot_base64' in scr:
        p = await save_b64(scr['screenshot_base64'], 'parabank_mcp_accounts_overview.png')
        report['steps'].append({'step':5.3, 'screenshot': p})

    # Step 6: Click the (first) account number link to check transactions
    r = await safe_call(client, 'click_element', selector="a[href*='activity.htm?id=']")
    report['steps'].append({'step':6, 'action':'open_first_account', 'result': r})
    time.sleep(1)
    scr = await safe_call(client, 'screenshot')
    if 'screenshot_base64' in scr:
        p6 = await save_b64(scr['screenshot_base64'], 'parabank_mcp_step6.png')
        report['steps'].append({'step':6, 'screenshot': p6})

    # attempt to capture an amount by using verify_text on a table cell with $ or 'Amount'
    # We'll try verifying presence of '$' text in page body via verify_text on body selector
    v = await safe_call(client, 'verify_text', selector='body', expected_text='$')
    report['steps'].append({'step':6.1, 'action':'capture_amount_presence', 'result': v})

    # Step 7: Click Transfer Funds
    r = await safe_call(client, 'click_element', selector="text=Transfer Funds")
    report['steps'].append({'step':7, 'action':'navigate_transfer', 'result': r})
    time.sleep(1)
    scr = await safe_call(client, 'screenshot')
    if 'screenshot_base64' in scr:
        p = await save_b64(scr['screenshot_base64'], 'parabank_mcp_transfer_page.png')
        report['steps'].append({'step':7.1, 'screenshot': p})

    # Step 8: fill amount and submit transfer
    # Try multiple selectors via calls
    amt_sel = "input[name='amount']"
    ramt = await safe_call(client, 'fill_input', selector=amt_sel, value='2000')
    report['steps'].append({'step':8, 'action':'fill_amount', 'result': ramt})
    # select accounts - use select elements via JS not available; attempt click target options not supported
    # submit transfer
    r = await safe_call(client, 'click_element', selector="input[value='Transfer']")
    report['steps'].append({'step':8.1, 'action':'submit_transfer', 'result': r})
    time.sleep(1)
    scr = await safe_call(client, 'screenshot')
    if 'screenshot_base64' in scr:
        p = await save_b64(scr['screenshot_base64'], 'parabank_mcp_after_transfer.png')
        report['steps'].append({'step':8.2, 'screenshot': p})

    # Step 9: Accounts Overview
    r = await safe_call(client, 'click_element', selector="text=Accounts Overview")
    report['steps'].append({'step':9, 'action':'accounts_overview', 'result': r})
    time.sleep(1)
    scr = await safe_call(client, 'screenshot')
    if 'screenshot_base64' in scr:
        p = await save_b64(scr['screenshot_base64'], 'parabank_mcp_accounts_overview_after_transfer.png')
        report['steps'].append({'step':9.1, 'screenshot': p})

    # Step 10: Click newly created account link (attempt first activity link)
    r = await safe_call(client, 'click_element', selector="a[href*='activity.htm?id=']")
    report['steps'].append({'step':10, 'action':'open_new_account_link', 'result': r})
    time.sleep(1)
    scr = await safe_call(client, 'screenshot')
    if 'screenshot_base64' in scr:
        p = await save_b64(scr['screenshot_base64'], 'parabank_mcp_step10.png')
        report['steps'].append({'step':10.1, 'screenshot': p})

    # Step 11: Verify transfer amount $2000 appears
    v = await safe_call(client, 'verify_text', selector='body', expected_text='$2000')
    report['steps'].append({'step':11, 'action':'verify_transfer_amount', 'result': v})

    # finalize
    await client.close()

    # save JSON report
    rpt = os.path.join(RESULTS, 'parabank_mcp_run_report.json')
    with open(rpt, 'w') as f:
        json.dump(report, f, indent=2)
    print('Saved report:', rpt)

    # generate HTML report
    html = os.path.join(RESULTS, 'parabank_mcp_report.html')
    rows = []
    for s in report['steps']:
        ok = 'PASS' if (isinstance(s.get('result'), dict) and s.get('result').get('status') in ('success','success')) else ''
        rows.append(f"<tr><td>{s.get('step')}</td><td>{s.get('action','')}</td><td>{s.get('selector','')}</td><td>{ok}</td><td>{s.get('result') or ''}</td></tr>")
    html_content = f"<html><head><meta charset='utf-8'><title>Parabank MCP Report</title></head><body><h1>Parabank MCP Run</h1><table border='1'><tr><th>Step</th><th>Action</th><th>Selector</th><th>Pass</th><th>Result</th></tr>{''.join(rows)}</table></body></html>"
    with open(html, 'w') as f:
        f.write(html_content)
    print('Saved HTML report:', html)

    # summary markdown
    md = os.path.join(RESULTS, 'PARABANK_MCP_SUMMARY.md')
    lines = [f"# Parabank MCP Run Summary", f"Run at: {report['run_at']}", '', 'High-level steps:']
    lines += ['- Started/connect to Playwright MCP server via `PlaywrightMCPClient`.', '- Invoked MCP tools: `navigate`, `fill_input`, `click_element`, `screenshot`, `verify_text`.', '- Captured screenshots at key steps and saved to `Automation_Framework/tests/results/`.', '- Generated JSON and HTML reports.']
    lines.append('')
    lines.append('Per-step results:')
    for s in report['steps']:
        lines.append(f"- Step {s.get('step')}: {s.get('action') or s.get('tool') or ''} -> {s.get('result')}")
    with open(md, 'w') as f:
        f.write('\n'.join(lines))
    print('Saved markdown summary:', md)

if __name__ == '__main__':
    asyncio.run(run())
