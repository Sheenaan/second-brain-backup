#!/usr/bin/env python3
"""Pull new runs from the Garmin Connect Personal API into the vault (run by .github/workflows/garmin-sync.yml).

For each running activity not yet in raw/running/garmin/, it downloads Garmin's original FIT file,
decodes the session and laps (incl. running dynamics) with Garmin's FIT SDK, finds climbs and their
grade-adjusted pace (scripts/climbs.py), saves them as raw/running/garmin/<date>-<id>.json (no per-second
records) with the watch RPE and activity notes from Garmin's summary, and writes one inbox note per batch,
0-Inbox/garmin-runs-<today>.md, for Claude to ingest.

Environment: GARMIN_PERSONAL_API_KEY (required), OLDEST (YYYY-MM-DD, optional; default 7 days ago),
RECLIMB=1 (optional: instead of fetching new runs, add climbs to runs saved before climb detection existed;
writes raw/running/garmin/<date>-<id>-climbs.json and 0-Inbox/garmin-climbs-<today>.md).
Every downloaded original file is kept in raw/running/garmin/fit/<date>-<id>.zip.
Packages: garmin-connect-personal-api-python, garmin-fit-sdk (Garmin's official clients).
"""
import datetime as dt
import io
import json
import os
import pathlib
import sys
import time
import zipfile

from climbs import find_climbs

VAULT = pathlib.Path(__file__).resolve().parent.parent
RAW = VAULT / "raw" / "running" / "garmin"
FIT = RAW / "fit"   # Garmin's original activity files, kept as downloaded (ZIP), one per run
INBOX = VAULT / "0-Inbox"
DETAIL_LIMIT = 10  # batches up to this size get a lap table per run; larger batches (backfill) get one summary table
PAGE = 100

# Columns from FIT session/lap messages (Garmin FIT SDK field names and units).
DYNAMICS = [
    ("cadence", "Cad spm"),                     # derived: (avg_running_cadence + avg_fractional_cadence) x 2
    ("avg_stance_time", "GCT ms"),
    ("avg_stance_time_balance", "GCT bal % L"),
    ("avg_vertical_oscillation", "VO mm"),
    ("avg_vertical_ratio", "VR %"),
    ("avg_step_length", "Step mm"),
]
KEEP = {
    "start_time", "timestamp", "sport", "sub_sport", "total_distance", "total_timer_time", "total_elapsed_time",
    "avg_cadence", "avg_speed", "enhanced_avg_speed", "max_speed", "enhanced_max_speed", "avg_heart_rate", "max_heart_rate",
    "avg_running_cadence", "max_running_cadence", "avg_fractional_cadence", "avg_stance_time",
    "avg_stance_time_percent", "avg_stance_time_balance", "avg_vertical_oscillation", "avg_vertical_ratio",
    "avg_step_length", "total_ascent", "total_descent", "total_calories", "avg_power", "normalized_power",
    "total_training_effect", "total_anaerobic_training_effect", "intensity", "lap_trigger",
}


def slim(m):
    out = {k: v for k, v in m.items() if k in KEEP and v is not None}
    rc = m.get("avg_running_cadence", m.get("avg_cadence"))  # running cadence is a sub-field of avg_cadence
    fc = m.get("avg_fractional_cadence") or 0
    if rc is not None:
        out["cadence"] = round((rc + fc) * 2, 1)
    return out


def save_fit(date, activity_id, zip_bytes):
    FIT.mkdir(parents=True, exist_ok=True)
    f = FIT / f"{date}-{activity_id}.zip"
    if not f.exists():
        f.write_bytes(zip_bytes)


def get_fit(client, date, activity_id):
    """The original file from the local copy if saved, else from Garmin (and saved)."""
    f = FIT / f"{date}-{activity_id}.zip"
    if f.exists():
        return f.read_bytes()
    data = client.download_activity(activity_id)
    save_fit(date, activity_id, data)
    return data


def decode_fit(zip_bytes):
    from garmin_fit_sdk import Decoder, Stream
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        name = next(n for n in z.namelist() if n.lower().endswith(".fit"))
        data = z.read(name)
    messages, errors = Decoder(Stream.from_byte_array(bytearray(data))).read()
    if errors:
        print(f"FIT decode warnings: {errors}", file=sys.stderr)
    sessions = messages.get("session_mesgs") or [{}]
    return {"session": slim(sessions[0]), "laps": [slim(l) for l in messages.get("lap_mesgs") or []],
            "climbs": find_climbs(messages.get("record_mesgs") or [])}


# Subjective fields from Garmin's activity summary (watch post-run prompt and the activity's notes). Names unverified.
SUBJECTIVE = [("directWorkoutRpe", "RPE (watch)"), ("directWorkoutFeel", "Feel (watch)"), ("description", "Notes")]


# Fields left out of the saved summary: identity and exact start/end coordinates are not needed for training.
DROP = {"ownerDisplayName", "ownerFullName", "ownerProfileImageUrlLarge", "ownerProfileImageUrlMedium",
        "ownerProfileImageUrlSmall", "startLatitude", "startLongitude", "endLatitude", "endLongitude"}


def subjective(a, detail=None):
    """RPE, feel and notes: from the search summary, else from the activity detail (summaryDTO or top level)."""
    detail = detail or {}
    dto = detail.get("summaryDTO") or {}
    out = {}
    for k, _ in SUBJECTIVE:
        for src in (a, dto, detail):
            if src.get(k) not in (None, ""):
                out[k] = src[k]
                break
    return out


def climb_rows(climbs, first=None):
    head = ["Start km", "m", "Gain m", "Grade %", "Pace", "GAP", "Before → after", "HR start→end", "Flags"]
    if first:
        head = [first] + head
    out = ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    for c in climbs:
        flags = ", ".join(n for k, n in (("faded_in_climb", "faded"), ("slowed_after", "slowed after"),
                                         ("stopped_or_walked", "stopped/walked")) if c.get(k)) \
            or ("warm-up" if c.get("warmup") else "held")
        cells = [num(c["start_km"], 2), str(c["length_m"]), str(c["gain_m"]), num(c["grade_pct"]),
                 hms(c["pace_s_per_km"]), hms(c["gap_s_per_km"]),
                 f"{hms(c.get('gap_before_s_per_km'))} → {hms(c['gap_after_s_per_km'])}",
                 f"{c['hr_start'] or ''}→{c['hr_end'] or ''}", flags]
        out.append("| " + " | ".join(([c["date"]] if first else []) + cells) + " |")
    return out


def is_run(a):
    return "running" in ((a.get("activityType") or {}).get("typeKey") or "")


def hms(s):
    if not s:
        return ""
    s = int(round(s))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def num(v, nd=1):
    if v is None or v == "":
        return ""
    return f"{v:.{nd}f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def row(m, first):
    d, t = m.get("total_distance") or 0, m.get("total_timer_time") or 0
    cells = [first, num(d / 1000, 2), hms(t), hms(t / (d / 1000)) if d and t else "", num(m.get("avg_heart_rate"), 0)]
    cells += [num(m.get(f)) for f, _ in DYNAMICS]
    return "| " + " | ".join(cells) + " |"


def header(first):
    cols = [first, "km", "Time", "Pace /km", "HR"] + [h for _, h in DYNAMICS]
    return "| " + " | ".join(cols) + " |\n|" + " --- |" * len(cols)


def fetch_runs(client, oldest, newest):
    runs, start = [], 0
    while True:
        page = client.search_activities(start=start, limit=PAGE, start_date=oldest, end_date=newest) or []
        runs += [a for a in page if is_run(a)]
        if len(page) < PAGE:
            return runs
        start += PAGE


def write_note(new, today):
    note = INBOX / f"garmin-runs-{today.isoformat()}.md"
    n = 1
    while note.exists():
        n += 1
        note = INBOX / f"garmin-runs-{today.isoformat()}-{n}.md"
    missing = [r for _, r in new if r["fit"]["session"].get("avg_stance_time") is None]
    lines = [
        "---", "type: source", "owner: claude", f"created: {today}", f"updated: {today}",
        "tags: [running]", 'source: "raw/running/garmin/"', "publish: false", "draft: false", "---",
        f"# Garmin runs synced {today.strftime('%d.%m.%Y')}", "",
        f"{len(new)} new run(s) from Garmin Connect. Full session and lap data per run in raw/running/garmin/. "
        "GCT = ground contact time, VO = vertical oscillation, VR = vertical ratio. "
        "Climbs: ≥ 300 m at ≥ 4 %; GAP = grade-adjusted pace (Minetti 2002); flags: GAP > 15 % slower in the last third "
        "(faded), pace in the 500 m after > 15 % slower than in the 500 m before, descents as flat (slowed after), "
        "or below 1.5 m/s for 10 s (stopped/walked); climbs in the first km are warm-up.", "",
    ]
    if missing:
        lines += [f"Running dynamics missing in {len(missing)} run(s): not in Garmin's file.", ""]
    if len(new) > DETAIL_LIMIT:
        lines += [header("Date")] + [row(r["fit"]["session"], r["date"]) for _, r in new]
        blown = [dict(c, date=r["date"]) for _, r in new for c in r["fit"]["climbs"]
                 if c["faded_in_climb"] or c["slowed_after"] or c["stopped_or_walked"]]
        total = sum(len(r["fit"]["climbs"]) for _, r in new)
        lines += ["", f"## Climbs with a blow-up flag ({len(blown)} of {total}; all climbs in the raw files)", ""]
        lines += climb_rows(blown, "Date") if blown else ["None."]
        notes = [(r["date"], r["subjective"]) for _, r in new if r["subjective"]]
        if notes:
            lines += ["", "## RPE and notes from Garmin", ""]
            lines += [f"- {d}: " + " · ".join(f"{lbl} {sj[k]}" for k, lbl in SUBJECTIVE if k in sj) for d, sj in notes]
    else:
        for f, r in new:
            s, sd = r["fit"]["session"], r["start_local"]
            lines += [f"## {sd[8:10]}.{sd[5:7]}.{sd[:4]} {sd[11:16]} · {r['name']}", "",
                      f"Raw: {f.relative_to(VAULT)} · {r['type']} · elevation gain {num(s.get('total_ascent'), 0)} m"
                      f" · max HR {num(s.get('max_heart_rate'), 0)}", "",
                      header("Lap"), row(s, "Total")]
            lines += [row(lap, str(i)) for i, lap in enumerate(r["fit"]["laps"], 1)]
            sj = r["subjective"]
            lines += ["", "Garmin RPE and notes: " + (" · ".join(f"{lbl} {sj[k]}" for k, lbl in SUBJECTIVE if k in sj)
                                                     if sj else "none recorded")]
            lines += ["", "Climbs:", ""] + (climb_rows(r["fit"]["climbs"]) if r["fit"]["climbs"] else ["None."])
            lines.append("")
    note.write_text("\n".join(lines).rstrip() + "\n")
    return note


def main(client=None):
    today = dt.date.today()
    oldest = os.environ.get("OLDEST") or (today - dt.timedelta(days=7)).isoformat()
    if client is None:
        from garmin_personal_api import GarminPersonalApiClient, PersonalApiAuthenticator
        token = PersonalApiAuthenticator().obtain_token(os.environ["GARMIN_PERSONAL_API_KEY"])
        client = GarminPersonalApiClient(token.access_token)
    RAW.mkdir(parents=True, exist_ok=True)
    if os.environ.get("RECLIMB") in ("1", "true"):
        return reclimb(client, today)
    new = []
    try:
        fetch_new(client, oldest, today, new)
    finally:  # a long backfill that stops part-way still gets its inbox note; a rerun resumes after the saved runs
        if new:
            print(f"{len(new)} new run(s); wrote {write_note(new, today).relative_to(VAULT)}")
        else:
            print(f"No new runs since {oldest}.")


def reclimb(client, today):
    """Add climbs to runs saved before climb detection existed. Raw run files stay untouched."""
    done = []
    try:
        for f in sorted(RAW.glob("*.json")):
            if f.stem.endswith("-climbs") or f.with_name(f.stem + "-climbs.json").exists():
                continue
            r = json.loads(f.read_text())
            if "climbs" in r.get("fit", {}):
                continue
            from garmin_fit_sdk import Decoder, Stream
            with zipfile.ZipFile(io.BytesIO(get_fit(client, r["date"], r["activity_id"]))) as z:
                data = z.read(next(n for n in z.namelist() if n.lower().endswith(".fit")))
            messages, _ = Decoder(Stream.from_byte_array(bytearray(data))).read()
            climbs = find_climbs(messages.get("record_mesgs") or [])
            out = f.with_name(f.stem + "-climbs.json")
            out.write_text(json.dumps({"activity_id": r["activity_id"], "date": r["date"], "climbs": climbs},
                                      indent=1, default=str) + "\n")
            done.append((r["date"], climbs))
            time.sleep(1)
    finally:
        if done:
            note = INBOX / f"garmin-climbs-{today.isoformat()}.md"
            blown = [dict(c, date=d) for d, cs in done for c in cs
                     if c["faded_in_climb"] or c["slowed_after"] or c["stopped_or_walked"]]
            total = sum(len(cs) for _, cs in done)
            lines = ["---", "type: source", "owner: claude", f"created: {today}", f"updated: {today}",
                     "tags: [running]", 'source: "raw/running/garmin/"', "publish: false", "draft: false", "---",
                     f"# Garmin climbs added {today.strftime('%d.%m.%Y')}", "",
                     f"Climbs for {len(done)} earlier runs: {total} climbs (≥ 300 m at ≥ 4 %), {len(blown)} with a "
                     "blow-up flag. GAP = grade-adjusted pace (Minetti 2002). Flags: see scripts/climbs.py. "
                     "All climbs per run in raw/running/garmin/*-climbs.json.", "",
                     "## Climbs with a blow-up flag", ""]
            lines += climb_rows(blown, "Date") if blown else ["None."]
            note.write_text("\n".join(lines) + "\n")
            print(f"Climbs added to {len(done)} run(s); wrote {note.relative_to(VAULT)}")
        else:
            print("No runs without climbs.")


def fetch_new(client, oldest, today, new):
    for a in sorted(fetch_runs(client, oldest, today.isoformat()), key=lambda x: x.get("startTimeLocal") or ""):
        start_local = (a.get("startTimeLocal") or "").replace("T", " ")
        f = RAW / f"{start_local[:10]}-{a['activityId']}.json"
        if f.exists():
            continue
        try:
            detail = client.get_activity(a["activityId"]) or {}
        except Exception as exc:  # the detail only adds RPE and notes; never lose the run over it
            print(f"Activity detail unavailable for {a['activityId']}: {exc}", file=sys.stderr)
            detail = {}
        rec = {
            "activity_id": a["activityId"], "name": a.get("activityName") or "Run",
            "type": (a.get("activityType") or {}).get("typeKey"), "date": start_local[:10], "start_local": start_local,
            "subjective": subjective(a, detail), "garmin_summary": {k: v for k, v in a.items() if k not in DROP},
            "fit": decode_fit(get_fit(client, start_local[:10], a["activityId"])),
        }
        f.write_text(json.dumps(rec, indent=1, ensure_ascii=False, default=str) + "\n")
        new.append((f, rec))
        time.sleep(1)  # be gentle with Garmin during backfills (no published rate limit)


if __name__ == "__main__":
    main()
