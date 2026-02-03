#!/usr/bin/env python3
import json
import ssl
import certifi
from urllib import request, error
from datetime import datetime
from Automation_Framework.scripts.reporting import write_json_report

URL = "https://restful-booker.herokuapp.com/booking/43"
EXPECTED_FIRSTNAME = "Jim"

result = {
    "url": URL,
    "expected_firstname": EXPECTED_FIRSTNAME,
    "timestamp": datetime.utcnow().isoformat() + "Z",
}

ctx = ssl.create_default_context(cafile=certifi.where())
req = request.Request(URL, headers={"Accept": "application/json"})

try:
    with request.urlopen(req, context=ctx, timeout=30) as resp:
        status = resp.getcode()
        body = resp.read().decode('utf-8')
        try:
            data = json.loads(body)
        except Exception:
            data = None

        result.update({
            "http_status": status,
            "response": data,
        })

        if isinstance(data, dict) and data.get('firstname') == EXPECTED_FIRSTNAME:
            result["status"] = "PASS"
            result["message"] = f"Firstname matches: {data.get('firstname')}"
        else:
            result["status"] = "FAIL"
            found = data.get('firstname') if isinstance(data, dict) else None
            result["message"] = f"Firstname did not match. Found: {found}"

except error.HTTPError as e:
    result.update({
        "http_status": e.code,
        "status": "ERROR",
        "message": f"HTTPError: {e.reason}",
    })
except Exception as e:
    result.update({
        "http_status": None,
        "status": "ERROR",
        "message": f"Exception: {e}",
    })

filename = "api_booking_43_report.json"
path = write_json_report(filename, result)
print(f"Wrote report: {path}")
print(f"Status: {result.get('status')}")
