#!/usr/bin/env python3
"""Pull new runs from Intervals.icu into the vault (run by .github/workflows/intervals-sync.yml).

For each run not yet in raw/running/intervals/, it saves the activity JSON (summary, laps and
running dynamics averages; no per-second streams) to raw/running/intervals/<date>-<id>.json and
writes one inbox note per batch, 0-Inbox/garmin-runs-<today>.md, for Claude to ingest.

Environment: INTERVALS_API_KEY (required), OLDEST (YYYY-MM-DD, optional; default 7 days ago).
Standard library only.
"""
import base64, datetime as dt, json, os, pathlib, sys, urllib.request

API = "https://intervals.icu/api/v1"
VAULT = pathlib.Path(__file__).resolve().parent.parent
RAW = VAULT / "raw" / "running" / "intervals"
INBOX = VAULT / "0-Inbox"
DETAIL_LIMIT = 10  # batches up to this size get a lap table per run; larger batches (backfill) get one summary table

# Activity and lap fields shown in the inbox note: (field, column header). Units as Intervals.icu reports them.
DYNAMICS = [
    ("average_cadence", "Cad"),
    ("average_stance_time", "GCT"),
    ("average_stance_time_balance", "GCT bal"),
    ("average_vertical_oscillation", "VO"),
    ("average_vertical_ratio", "VR"),
    ("average_step_length", "Step"),
]


def get(path):
    key = os.environ["INTERVALS_API_KEY"]
    auth = base64.b64encode(f"API_KEY:{key}".encode()).decode()
    req = urllib.request.Request(API + path, headers={"Authorization": f"Basic {auth}", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def hms(s):
    if not s:
        return ""
    s = int(round(s))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def pace(a):
    d, t = a.get("distance") or 0, a.get("moving_time") or 0
    return hms(t / (d / 1000)) if d and t else ""


def num(v, nd=2):
    if v is None or v == "":
        return ""
    return f"{v:.{nd}f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def row(a, first):
    km = num((a.get("distance") or 0) / 1000, 2)
    cells = [first, km, hms(a.get("moving_time")), pace(a), num(a.get("average_heartrate"), 0)]
    cells += [num(a.get(f)) for f, _ in DYNAMICS]
    return "| " + " | ".join(cells) + " |"


def header(first):
    cols = [first, "km", "Time", "Pace /km", "HR"] + [h for _, h in DYNAMICS]
    return "| " + " | ".join(cols) + " |\n|" + " --- |" * len(cols)


def main():
    today = dt.date.today()
    oldest = os.environ.get("OLDEST") or (today - dt.timedelta(days=7)).isoformat()
    acts = get(f"/athlete/0/activities?oldest={oldest}&newest={today.isoformat()}")
    runs = [a for a in acts if "Run" in (a.get("type") or "")]
    RAW.mkdir(parents=True, exist_ok=True)
    new = []
    for a in sorted(runs, key=lambda x: x.get("start_date_local") or ""):
        date = (a.get("start_date_local") or "")[:10]
        f = RAW / f"{date}-{a['id']}.json"
        if f.exists():
            continue
        full = get(f"/activity/{a['id']}?intervals=true")
        f.write_text(json.dumps(full, indent=1, ensure_ascii=False) + "\n")
        new.append((f, full))
    if not new:
        print(f"No new runs since {oldest}.")
        return
    note = INBOX / f"garmin-runs-{today.isoformat()}.md"
    n = 1
    while note.exists():
        n += 1
        note = INBOX / f"garmin-runs-{today.isoformat()}-{n}.md"
    lines = [
        "---", "type: source", "owner: claude", f"created: {today}", f"updated: {today}",
        "tags: [running]", 'source: "raw/running/intervals/"', "publish: false", "draft: false", "---",
        f"# Garmin runs synced {today.strftime('%d.%m.%Y')}", "",
        f"{len(new)} new run(s) from Intervals.icu. Full data per run in raw/running/intervals/. "
        "Units as Intervals.icu reports them (GCT ms, GCT bal % left, VO and step length as reported, VR %).", "",
    ]
    if len(new) > DETAIL_LIMIT:
        lines += [header("Date"), *[row(a, (a.get("start_date_local") or "")[:10]) for _, a in new]]
    else:
        for f, a in new:
            sd = a.get("start_date_local") or ""
            start = f"{sd[8:10]}.{sd[5:7]}.{sd[:4]} {sd[11:16]}"
            lines += [f"## {start} · {a.get('name') or a.get('type')}", "",
                      f"Raw: {f.relative_to(VAULT)} · type {a.get('type')} · load {num(a.get('icu_training_load'), 0)}"
                      f" · elevation gain {num(a.get('total_elevation_gain'), 0)} m · max HR {num(a.get('max_heartrate'), 0)}", "",
                      header("Lap"), row(a, "Total")]
            for i, lap in enumerate(a.get("icu_intervals") or [], 1):
                lines.append(row(lap, f"{i} {(lap.get('type') or '').lower()}".strip()))
            lines.append("")
    note.write_text("\n".join(lines).rstrip() + "\n")
    print(f"{len(new)} new run(s); wrote {note.relative_to(VAULT)}")


if __name__ == "__main__":
    sys.exit(main())
