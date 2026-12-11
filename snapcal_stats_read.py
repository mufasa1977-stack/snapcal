#!/usr/bin/env python3
"""snapcal_stats_read.py - read the LIVE SnapCal lane numbers (counts only) for the daily run + the 12-20 first read.

Key: the admin key (= Render env PUSH_RUN_SECRET) lives in the git-ignored .secrets/admin_key.txt; it is sent
in a header, never printed, never put in a URL. Writes the numbers into apps/SNAPCAL_LANE_NUMBER.json under
"live_stats" so lane_plan_check.py and the journal read a measured number, not a remembered one.
Exit: 0 = read OK, 2 = BLIND (no key file / 403 / unreachable) - blindness is reported as blindness, never as 0 users.
"""
import json, os, sys, urllib.request, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
KEY = os.path.join(HERE, ".secrets", "admin_key.txt")
URL = "https://snapcal-api-lgla.onrender.com/api/admin/stats"
LANE = os.path.join(HERE, "..", "SNAPCAL_LANE_NUMBER.json")

def main():
    if not os.path.exists(KEY):
        print("BLIND: no .secrets/admin_key.txt (Tariq: paste Render's PUSH_RUN_SECRET value into it)"); return 2
    key = open(KEY, encoding="utf-8").read().strip()
    req = urllib.request.Request(URL, headers={"X-Admin-Key": key, "User-Agent": "snapcal-lane-read"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        print(f"BLIND: HTTP {e.code} (403 = key in the file does not match PUSH_RUN_SECRET on Render)"); return 2
    except Exception as e:
        print(f"BLIND: unreachable ({type(e).__name__})"); return 2
    for k in ("devices_ever", "devices_last_7d", "devices_returning_7d", "devices_today", "feedback_total",
              "push_subscribers", "closed_testing", "paying_users"):
        print(f"{k:22} {data.get(k)}")
    try:
        lane = json.load(open(LANE, encoding="utf-8"))
    except Exception:
        lane = {}
    lane["live_stats"] = dict(data, read_at=datetime.datetime.now().isoformat(timespec="minutes"))
    json.dump(lane, open(LANE, "w", encoding="utf-8"), indent=1)
    return 0

if __name__ == "__main__":
    sys.exit(main())
