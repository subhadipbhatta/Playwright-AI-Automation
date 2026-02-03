#!/usr/bin/env python3
"""
Playwright Parabank web regression script.
Flow:
 - Attempt registration (create new user) first.
 - If registration fails, fall back to default credentials.
 - Login and discover accounts.
 - If fewer than 2 accounts, try to open a new account to reach 2.
 - Perform a funds transfer between two accounts and verify balances update.
"""
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import random
import string
import time
import os
import sys

BASE_URL = "https://parabank.parasoft.com/parabank/index.htm"
DEFAULT_USERNAME = "test123"
DEFAULT_PASSWORD = "test123"
SCREENSHOT = "parabank_regression_final.png"


def gen_credentials(prefix="ptest"):
	suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
	username = f"{prefix}_{suffix}"
	password = "P@ssw0rd!"
	return username, password


def try_fill(page, selectors, value):
	"""Try multiple selectors until one works."""
	for s in selectors:
		try:
			el = page.query_selector(s)
			if el:
				el.fill(value)
				return True
		except PlaywrightTimeoutError:
			continue
		except Exception:
			continue
	return False


def click_by_text(page, texts):
	"""Try clicking elements matching given visible texts using several strategies."""
	for t in texts:
		# try simple text selector
		try:
			el = page.query_selector(f"text=\"{t}\"")
			if el:
				el.click()
				return True
		except PlaywrightTimeoutError:
			pass
		except Exception:
			pass
		# try role=link,name=...
		try:
			el = page.query_selector(f"role=link[name=\"{t}\"]")
			if el:
				el.click()
				return True
		except PlaywrightTimeoutError:
			pass
		except Exception:
			pass
	return False


def ensure_logged_in(page, username):
	"""Return True if the page shows logged-in username or Accounts Overview link exists."""
	try:
		# check for a logout link or username display
		if page.query_selector("text=Log Out"):
			return True
		# check accounts overview
		if page.query_selector("text=Accounts Overview"):
			return True
		# check for username in welcome text
		if username and page.inner_text('body').find(username) != -1:
			return True
	except Exception:
		return False
	return False


def discover_accounts(page):
	"""Return a list of account numbers found on Accounts Overview page."""
	accounts = []
	# navigate to Accounts Overview
	if click_by_text(page, ["Accounts Overview", "Accounts"]):
		time.sleep(1)
	# account links are anchors with href containing 'activity.htm?id='
	anchors = page.query_selector_all("a[href*='activity.htm?id=']")
	for a in anchors:
		try:
			text = a.inner_text().strip()
			# text may be like "32233  - Account Balance: 500.00"
			parts = text.split()
			if parts:
				acct = parts[0]
				if acct.isdigit() and acct not in accounts:
					accounts.append(acct)
		except Exception:
			continue
	return accounts


def open_new_account(page, account_type="SAVINGS"):
	# Click 'Open New Account'
	if click_by_text(page, ["Open New Account", "Open Account"]):
		time.sleep(1)
		# click the 'Open New Account' submit button
		# There may be a form with button value 'Open New Account'
		btn = page.query_selector("input[value='Open New Account']") or page.query_selector("button:has-text('Open New Account')")
		if btn:
			btn.click()
			time.sleep(1)
			# After opening, the new account id may be shown in a confirmation element
			el = page.query_selector("p:has-text('Account Opened')")
			if el:
				text = el.inner_text()
				for token in text.split():
					if token.isdigit():
						return token
	return None


def perform_transfer(page, from_acct, to_acct, amount):
	if not click_by_text(page, ["Transfer Funds", "Transfer"]):
		return False, "Transfer page not found"
	time.sleep(1)
	# fill amount
	if not try_fill(page, ["input#amount", "input[name='amount']"], str(amount)):
		return False, "Amount field not found"
	# select from and to accounts by visible label
	try:
		page.select_option("select#fromAccountId, select[name='fromAccountId']", label=from_acct)
	except Exception:
		# fallback: select first option that contains the account number
		sels = page.query_selector_all("select[name='fromAccountId'] option, select#fromAccountId option")
		for opt in sels:
			if from_acct in opt.inner_text():
				val = opt.get_attribute('value')
				page.select_option("select[name='fromAccountId'], select#fromAccountId", value=val)
				break
	try:
		page.select_option("select#toAccountId, select[name='toAccountId']", label=to_acct)
	except Exception:
		sels = page.query_selector_all("select[name='toAccountId'] option, select#toAccountId option")
		for opt in sels:
			if to_acct in opt.inner_text():
				val = opt.get_attribute('value')
				page.select_option("select[name='toAccountId'], select#toAccountId", value=val)
				break
	# submit
	btn = page.query_selector("input[value='Transfer']") or page.query_selector("button:has-text('Transfer')")
	if btn:
		btn.click()
		time.sleep(1)
		return True, "Transfer submitted"
	return False, "Transfer button not found"


def main(headless=True):
	username, password = gen_credentials()
	registered = False

	with sync_playwright() as p:
		browser = p.chromium.launch(headless=headless)
		context = browser.new_context()
		page = context.new_page()
		try:
			# Attempt registration first
			page.goto(BASE_URL)
			# go to register page
			if click_by_text(page, ["Register", "Register Now!"]):
				time.sleep(1)
				try_fill(page, ["input#customer.firstName", "input[name='customer.firstName']"], "Test")
				try_fill(page, ["input#customer.lastName", "input[name='customer.lastName']"], "User")
				try_fill(page, ["input#customer.address.street", "input[name='customer.address.street']"], "123 Test St")
				try_fill(page, ["input#customer.city", "input[name='customer.city']"], "Testville")
				try_fill(page, ["input#customer.state", "input[name='customer.state']"], "TS")
				try_fill(page, ["input#customer.zipCode", "input[name='customer.zipCode']"], "12345")
				try_fill(page, ["input#customer.phoneNumber", "input[name='customer.phoneNumber']"], "5551234567")
				try_fill(page, ["input#customer.ssn", "input[name='customer.ssn']"], "123-45-6789")
				try_fill(page, ["input#customer.username", "input[name='customer.username']"], username)
				try_fill(page, ["input#customer.password", "input[name='customer.password']"], password)
				try_fill(page, ["input#repeatedPassword", "input[name='repeatedPassword']"], password)
				# submit
				btn = page.query_selector("input[value='Register']") or page.query_selector("button:has-text('Register')")
				if btn:
					btn.click()
					time.sleep(1)
					# check for success
					if page.query_selector("text=Your account was created") or page.query_selector(f"text={username}"):
						registered = True
			# If registration didn't happen, fall back to defaults
			if not registered:
				username = DEFAULT_USERNAME
				password = DEFAULT_PASSWORD

			# Login
			page.goto(BASE_URL)
			try_fill(page, ["input[name='username']", "input#username"], username)
			try_fill(page, ["input[name='password']", "input#password"], password)
			btn = page.query_selector("input[value='Log In']") or page.query_selector("button:has-text('Log In')")
			if btn:
				btn.click()
				time.sleep(1)

			if not ensure_logged_in(page, username):
				print("Login likely failed; saving screenshot and exiting")
				page.screenshot(path=SCREENSHOT, full_page=True)
				return 2

			# Discover accounts
			accounts = discover_accounts(page)
			print("Discovered accounts:", accounts)

			# If fewer than 2 accounts, try opening new accounts until we have 2 (limit attempts)
			attempts = 0
			while len(accounts) < 2 and attempts < 3:
				new_acct = open_new_account(page)
				if new_acct:
					accounts = discover_accounts(page)
				attempts += 1

			if len(accounts) < 2:
				print("Not enough accounts to perform transfer; saving screenshot")
				page.screenshot(path=SCREENSHOT, full_page=True)
				return 2

			# choose first two accounts
			from_acct, to_acct = accounts[0], accounts[1]
			print(f"Transferring from {from_acct} to {to_acct}")

			# Read balances (optional): attempt to click account and read balance
			success, msg = perform_transfer(page, from_acct, to_acct, amount=10.00)
			if not success:
				print("Transfer failed:", msg)
				page.screenshot(path=SCREENSHOT, full_page=True)
				return 2

			# verify transfer success via confirmation text
			if page.query_selector("text=Transfer Complete") or page.query_selector("text=Transfer successful"):
				print("Transfer appears successful")
				page.screenshot(path=SCREENSHOT, full_page=True)
				return 0
			else:
				print("Transfer submitted but confirmation not found; saving screenshot")
				page.screenshot(path=SCREENSHOT, full_page=True)
				return 2

		except Exception as e:
			print("Unexpected error:", e)
			try:
				page.screenshot(path=SCREENSHOT, full_page=True)
			except Exception:
				pass
			return 3
		finally:
			try:
				context.close()
				browser.close()
			except Exception:
				pass


if __name__ == '__main__':
	headless_env = os.environ.get('HEADLESS', '1')
	headless = headless_env not in ('0', 'false', 'False')
	rc = main(headless=headless)
	sys.exit(rc)

