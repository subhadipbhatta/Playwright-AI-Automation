#!/usr/bin/env python3
import urllib.request
import ssl
import certifi
import json
import os
from datetime import datetime

RESULTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'tests', 'results')
os.makedirs(RESULTS_DIR, exist_ok=True)

BOOKING_ID = 1795
EXPECTED_FIRST = 'Goku'
URL = f'https://restful-booker.herokuapp.com/booking/{BOOKING_ID}'

report = {
    'run_at': datetime.utcnow().isoformat() + 'Z',
    'booking_id': BOOKING_ID,
    'expected_first': EXPECTED_FIRST,
    'status': 'NOT RUN',
}

try:
    req = urllib.request.Request(URL, headers={'Accept': 'application/json'})
    # use certifi CA bundle for SSL verification
    ctx = ssl.create_default_context(cafile=certifi.where())
    with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
        body = resp.read()
        data = json.loads(body)
        report['response'] = data
        first = data.get('firstname') or data.get('firstName') or data.get('first_name')
        report['actual_first'] = first
        if first == EXPECTED_FIRST:
            report['status'] = 'PASS'
            report['message'] = f"First name matched: {first}"
        else:
            report['status'] = 'FAIL'
            report['message'] = f"First name did not match (actual: {first})"
except Exception as e:
    report['status'] = 'ERROR'
    report['error'] = str(e)

out_path = os.path.join(RESULTS_DIR, f'api_booking_{BOOKING_ID}_report.json')
with open(out_path, 'w') as f:
    json.dump(report, f, indent=2)
print('Wrote report:', out_path)
print('Status:', report['status'])
