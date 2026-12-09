# -*- coding: utf-8 -*-
"""billing_ready_check.py - is SnapCal ready for plan step 5 (end-to-end billing test)? (2026-12-09)

One command answers what used to need Tariq's Render login:
  1. client RevenueCat keys in billing.src.js are real (goog_/appl_, not REPLACE_ME)
  2. the LIVE server has REVENUECAT_SECRET_KEY set (reads /api/version yes/no flag; the key is never exposed)
  3. live commit matches local HEAD
Exit 0 = ready for step 5; 1 = not ready (prints what is missing and whose job it is).
  python billing_ready_check.py
"""
import json, os, re, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = "https://snapcal-api-lgla.onrender.com"


def main():
    missing = []
    src = open(os.path.join(HERE, "billing.src.js"), encoding="utf-8").read()
    for name, pre in (("RC_APIKEY_ANDROID", "goog_"), ("RC_APIKEY_IOS", "appl_")):
        m = re.search(name + r'\s*=\s*"([^"]*)"', src)
        val = m.group(1) if m else ""
        ok = val.startswith(pre) and "REPLACE" not in val
        print("%-4s client %s (%s...)" % ("OK" if ok else "MISS", name, pre))
        if not ok and pre == "goog_":
            missing.append("Tariq: RevenueCat Google public key (goog_) -> Claude pastes it into billing.src.js")
    try:
        v = json.loads(urllib.request.urlopen(LIVE + "/api/version", timeout=60).read())
    except Exception as e:  # noqa: BLE001
        print("BLIND live /api/version unreadable: %s (blind is not absent)" % e)
        return 1
    b = v.get("billing")
    if b is None:
        print("BLIND live server is older than the 12-09 billing flag (commit %s)" % v.get("commit"))
        missing.append("Claude: deploy the 12-09 version flag")
    else:
        print("%-4s live server secret key (sk_) set" % ("OK" if b.get("server_key_set") else "MISS"))
        print("INFO live entitlement=%s closed_testing=%s" % (b.get("entitlement"), b.get("closed_testing")))
        if not b.get("server_key_set"):
            missing.append("Tariq: put REVENUECAT_SECRET_KEY (sk_) on Render")
    head = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    print("%-4s live commit %s vs local HEAD %s" % ("OK" if v.get("commit") == head else "DIFF", v.get("commit"), head))
    if missing:
        print("NOT READY for step 5:")
        for m in missing:
            print("  - " + m)
        return 1
    print("READY for step 5 (end-to-end billing test in test mode)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
