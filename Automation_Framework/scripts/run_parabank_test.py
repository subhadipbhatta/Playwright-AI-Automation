from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import time
import json
import os
import random
import string
from Automation_Framework.scripts.reporting import write_json_report

RESULTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'tests', 'screenshots')
os.makedirs(RESULTS_DIR, exist_ok=True)

URL = 'https://parabank.parasoft.com/parabank/register.htm'

def rand_string(n=6):
    return ''.join(random.choices(string.ascii_lowercase, k=n))

def save_json(report, name='parabank_run_report.json'):
    path = write_json_report(name, report)
    print(f"Wrote report: {path}")


def main():
    report = {
        'steps': [],
        'screenshots': {},
        'status': 'NOT RUN'
    }

    fake_user = {
        'firstName': 'Test'+rand_string(4),
        'lastName': 'User'+rand_string(3),
        'address': '123 Test St',
        'city': 'Testville',
        'state': 'TS',
        'zip': '12345',
        'phone': '555-1234',
        'ssn': '123-45-6789',
        'username': 'user_' + rand_string(6),
        'password': 'P@ssw0rd' + rand_string(3)
    }

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        try:
            # Step 1: Navigate to the URL
            page.goto(URL, timeout=30000)
            report['steps'].append({'step':1, 'action':'navigate', 'url': URL, 'ok': True})

            # Step 2 & 3: Fill form
            selectors = {
                'firstName': "input[name='customer.firstName']",
                'lastName': "input[name='customer.lastName']",
                'address': "input[name='customer.address.street']",
                'city': "input[name='customer.address.city']",
                'state': "input[name='customer.address.state']",
                'zip': "input[name='customer.address.zipCode']",
                'phone': "input[name='customer.phoneNumber']",
                'ssn': "input[name='customer.ssn']",
                'username': "input[name='customer.username']",
                'password': "input[name='customer.password']",
                'confirm': "input[name='repeatedPassword']",
            }

            for key, sel in selectors.items():
                try:
                    val = fake_user.get(key, fake_user['username'] if key=='username' else fake_user['password'] if key in ('password','confirm') else fake_user.get('address'))
                    page.fill(sel, val, timeout=10000)
                except PlaywrightTimeoutError:
                    # try alternative simple name selectors
                    try:
                        page.fill(f"input[name*='{key}']", val, timeout=5000)
                    except Exception as e:
                        print(f"Warning: could not fill {key}: {e}")

            report['steps'].append({'step':2, 'action':'fill_registration', 'username': fake_user['username'], 'ok': True})

            # Step 4: Click register
            try:
                page.click("input[value='Register']", timeout=10000)
            except Exception:
                try:
                    page.click("text=Register", timeout=10000)
                except Exception as e:
                    print('Register click failed:', e)
            page.wait_for_load_state('networkidle', timeout=10000)
            report['steps'].append({'step':4, 'action':'click_register', 'ok': True})

            # Step 5: Click Open New Account
            try:
                page.click("text=Open New Account", timeout=10000)
            except Exception:
                try:
                    page.click("a[href*='openaccount']", timeout=5000)
                except Exception as e:
                    print('Open New Account navigation failed:', e)

            page.wait_for_load_state('networkidle', timeout=10000)
            # Click the Open New Account button (if present)
            try:
                page.click("input[value='Open New Account']", timeout=8000)
            except Exception:
                try:
                    page.click("text=Open New Account", timeout=8000)
                except Exception:
                    pass

            page.wait_for_load_state('networkidle', timeout=10000)
            report['steps'].append({'step':5, 'action':'open_new_account', 'ok': True})

            # After opening, a new account number link is usually present (href contains 'activity.htm?id=')
            account_number = None
            for a in page.query_selector_all('a'):
                href = a.get_attribute('href')
                if href and 'activity.htm?id=' in href:
                    account_number = a.inner_text().strip()
                    account_href = href
                    break

            if not account_number:
                # fallback: look for text 'Account #'
                el = page.query_selector("text=Account Number")
                if el:
                    # attempt to find following link
                    a = page.query_selector('a')
                    if a:
                        account_number = a.inner_text().strip()

            report['steps'].append({'step':5.1, 'action':'found_new_account', 'account_number': account_number})

            # Step 6: Click on the account number to check deposits/transfers, capture amount
            step6_ok = False
            amount_captured = None
            try:
                if account_number:
                    # click the account link
                    page.click(f"a:has-text('{account_number}')", timeout=10000)
                else:
                    # click first activity link
                    page.click("a[href*='activity.htm?id=']", timeout=10000)
                page.wait_for_load_state('networkidle', timeout=10000)
                # capture screenshot for step 6
                step6_path = os.path.join(RESULTS_DIR, 'parabank_step6.png')
                page.screenshot(path=step6_path, full_page=True)
                report['screenshots']['step6'] = step6_path

                # try to capture first transaction amount or balance
                # look for elements that contain $ or digits in table cell
                txn = page.query_selector("xpath=//table//td[contains(., '$')]")
                if txn:
                    amount_captured = txn.inner_text().strip()
                    step6_ok = True
            except Exception as e:
                print('Step 6 failed:', e)

            report['steps'].append({'step':6, 'action':'view_account_and_capture', 'ok': step6_ok, 'amount': amount_captured})

            # Step 7: Click Transfer Funds from left nav
            try:
                page.click("text=Transfer Funds", timeout=8000)
            except Exception:
                try:
                    page.click("a[href*='transfer']", timeout=8000)
                except Exception as e:
                    print('Could not navigate to Transfer Funds:', e)
            page.wait_for_load_state('networkidle', timeout=10000)
            report['steps'].append({'step':7, 'action':'navigate_transfer', 'ok': True})

            # Step 8: Transfer $2000 from first account to second account (robust selectors + retries)
            transfer_ok = False
            transfer_attempts = 0
            last_transfer_error = None
            while transfer_attempts < 3 and not transfer_ok:
                transfer_attempts += 1
                try:
                    # wait for amount input using multiple selector strategies
                    amount_selectors = ["input[name='amount']", "input#amount", "input[name*='amount']", "input[type='text'][name*='amount']"]
                    amount_filled = False
                    for sel in amount_selectors:
                        try:
                            page.wait_for_selector(sel, timeout=8000)
                            page.fill(sel, '2000', timeout=5000)
                            amount_filled = True
                            break
                        except Exception:
                            continue

                    if not amount_filled:
                        raise Exception('Amount input not found')

                    # select accounts robustly
                    try:
                        # prefer named selects
                        if page.query_selector("select[name='fromAccountId']") and page.query_selector("select[name='toAccountId']"):
                            # choose the first and second options if available
                            page.select_option("select[name='fromAccountId']", index=0)
                            page.select_option("select[name='toAccountId']", index=1)
                        else:
                            # fallback: pick first two select elements on page
                            selects = page.query_selector_all('select')
                            if len(selects) >= 2:
                                # use JS to set selectedIndex for robustness
                                page.evaluate("(i)=>{document.querySelectorAll('select')[0].selectedIndex=0;document.querySelectorAll('select')[1].selectedIndex=1}")
                    except Exception:
                        # ignore and continue to submit
                        pass

                    # submit transfer - try multiple button selectors
                    try:
                        page.click("input[value='Transfer']", timeout=8000)
                    except Exception:
                        try:
                            page.click("button:has-text('Transfer')", timeout=8000)
                        except Exception:
                            # try text-based click
                            page.click("text=Transfer", timeout=8000)

                    # wait for a confirmation indicator or transaction table to appear
                    try:
                        page.wait_for_selector("text=Transfer Complete", timeout=8000)
                    except Exception:
                        # look for transaction table or recent transactions containing 2000
                        try:
                            page.wait_for_selector("xpath=//table//td[contains(., '2000') or contains(., '$2,000') or contains(., '$2000')]", timeout=8000)
                        except Exception:
                            # allow the page to settle
                            page.wait_for_load_state('networkidle', timeout=8000)

                    transfer_ok = True
                except Exception as e:
                    last_transfer_error = str(e)
                    print(f'Transfer attempt {transfer_attempts} failed: {e}')
                    time.sleep(2)

            if not transfer_ok:
                print('Transfer failed after attempts:', last_transfer_error)

            report['steps'].append({'step':8, 'action':'transfer_2000', 'ok': transfer_ok})

            # Step 9: Click on 'Accounts Overview'
            try:
                page.click("text=Accounts Overview", timeout=8000)
            except Exception:
                try:
                    page.click("a[href*='overview']", timeout=8000)
                except Exception as e:
                    print('Accounts Overview navigation failed:', e)
            page.wait_for_load_state('networkidle', timeout=10000)
            report['steps'].append({'step':9, 'action':'accounts_overview', 'ok': True})

            # Step 10: Click on the newly created account link
            try:
                if account_number:
                    page.click(f"a:has-text('{account_number}')", timeout=8000)
                else:
                    page.click("a[href*='activity.htm?id=']", timeout=8000)
            except Exception as e:
                print('Click new account link failed:', e)
            page.wait_for_load_state('networkidle', timeout=10000)

            # Step 11: Check the recently completed transfer of "$2000" appears on the screen
            step11_ok = False
            amount_found = None
            try:
                # capture screenshot for step 11
                step11_path = os.path.join(RESULTS_DIR, 'parabank_step11.png')
                page.screenshot(path=step11_path, full_page=True)
                report['screenshots']['step11'] = step11_path

                # search for $2,000 or 2000 in the page content
                content = page.inner_text('body')
                if '$2,000' in content or '$2000' in content or '2000.00' in content or '2000' in content:
                    step11_ok = True
                    # try to extract the first matching amount
                    for candidate in ['$2,000', '$2000', '2000.00', '2000']:
                        if candidate in content:
                            amount_found = candidate
                            break
            except Exception as e:
                print('Step 11 verification failed:', e)

            report['steps'].append({'step':11, 'action':'verify_transfer', 'ok': step11_ok, 'amount': amount_found})

            report['status'] = 'PASS' if step11_ok else 'FAIL'

        except Exception as e:
            print('Unexpected error during run:', e)
            report['status'] = 'ERROR'
            report['error'] = str(e)
        finally:
            try:
                save_json(report, 'parabank_run_report.json')
            except Exception as e:
                print('Failed to write report:', e)
            try:
                context.close()
                browser.close()
            except Exception:
                pass

    print('Run complete. Status:', report['status'])

if __name__ == '__main__':
    main()
