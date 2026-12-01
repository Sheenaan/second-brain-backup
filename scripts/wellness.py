"""Readiness data from the Garmin Connect Personal API: sleep, HRV, Body Battery, stress and daily summaries.

Saved as returned, one file per date range, raw/running/garmin/wellness/<first>_<last>.json, only for days that are
over (up to yesterday), so a file never changes once written. The first run backfills from the earliest run's date in
28-day chunks; later runs add the days since the last file. Response formats are Garmin's and unverified; the blow-up
study reads them.
"""
import datetime as dt
import json
import sys
import time

CHUNK = 28
CALLS = [("sleep", "get_daily_sleep_summaries"), ("hrv", "get_daily_hrv_summaries"),
         ("body_battery", "get_daily_body_battery"), ("stress", "get_daily_stress"),
         ("daily_summary", "get_daily_summaries")]


def ranges(first, last):
    d = first
    while d <= last:
        e = min(last, d + dt.timedelta(days=CHUNK - 1))
        yield d, e
        d = e + dt.timedelta(days=1)


def covered_until(folder):
    ends = [dt.date.fromisoformat(f.stem.split("_")[1]) for f in folder.glob("*_*.json")]
    return max(ends) if ends else None


def fill(client, folder, earliest, today):
    """Fetch every missing day from earliest (or the day after the last file) to yesterday. Returns files written."""
    folder.mkdir(parents=True, exist_ok=True)
    last = covered_until(folder)
    start = (last + dt.timedelta(days=1)) if last else earliest
    written = []
    for a, b in ranges(start, today - dt.timedelta(days=1)):
        rec = {"first": a.isoformat(), "last": b.isoformat()}
        ok = False
        for key, method in CALLS:
            try:
                rec[key] = getattr(client, method)(a, b)
                ok = True
            except Exception as exc:  # one endpoint failing must not stop the others
                rec[key] = {"error": str(exc)[:300]}
                print(f"Wellness {key} {a}–{b}: {exc}", file=sys.stderr)
            time.sleep(1)
        if not ok:  # nothing came back (e.g. key expired): stop and retry these days next run
            break
        f = folder / f"{a.isoformat()}_{b.isoformat()}.json"
        f.write_text(json.dumps(rec, indent=1, ensure_ascii=False, default=str) + "\n")
        written.append(f)
    return written
