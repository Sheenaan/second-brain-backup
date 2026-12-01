#!/usr/bin/env python3
"""Pull new runs from the Garmin Connect Personal API into the vault (run by .github/workflows/garmin-sync.yml).

For each running activity not yet in raw/running/garmin/, it downloads Garmin's original FIT file,
decodes the session and laps (incl. running dynamics) with Garmin's FIT SDK, finds climbs and their
grade-adjusted pace (scripts/climbs.py), saves them as raw/running/garmin/<date>-<id>.json (no per-second
records) with the watch RPE and activity notes from Garmin's summary, and writes one inbox note per batch,
0-Inbox/garmin-runs-<today>.md, for Claude to ingest.

Environment: GARMIN_PERSONAL_API_KEY (required), OLDEST (YYYY-MM-DD, optional; default 7 days ago),
RECLIMB=1 (optional: instead of fetching new runs, recompute climbs and hill reps for runs saved with an older
detection version, from the kept original files; writes raw/running/garmin/<date>-<id>-climbs-v<N>.json and
0-Inbox/garmin-climbs-<today>.md).
Every downloaded original file is kept in raw/running/garmin/fit/<date>-<id>.zip.
Each run also gets raw/running/garmin/weather/<date>-<id>.json (Open-Meteo at its start and end; scripts/weather.py),
and readiness data goes to raw/running/garmin/wellness/ (scripts/wellness.py); both fill any gaps, so the first
run after they were added backfills the whole history. Races get an autopsy in the inbox note
(scripts/run_analysis.py).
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

import climbs as climbmod
import weather as weathermod
import wellness as wellnessmod

VAULT = pathlib.Path(__file__).resolve().parent.parent
RAW = VAULT / "raw" / "running" / "garmin"
FIT = RAW / "fit"   # Garmin's original activity files, kept as downloaded (ZIP), one per run
INBOX = VAULT / "0-Inbox"
WEATHER = RAW / "weather"     # Open-Meteo at start and end of each run (watch fallback), one file per run
WELLNESS = RAW / "wellness"   # sleep, HRV, Body Battery, stress, daily summaries, one file per date range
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


def fit_messages(zip_bytes):
    from garmin_fit_sdk import Decoder, Stream
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        name = next(n for n in z.namelist() if n.lower().endswith(".fit"))
        data = z.read(name)
    messages, errors = Decoder(Stream.from_byte_array(bytearray(data))).read()
    if errors:
        print(f"FIT decode warnings: {errors}", file=sys.stderr)
    return messages


def decode_fit(zip_bytes):
    messages = fit_messages(zip_bytes)
    sessions = messages.get("session_mesgs") or [{}]
    return dict({"session": slim(sessions[0]), "laps": [slim(l) for l in messages.get("lap_mesgs") or []]},
                **hills(messages))


def hills(messages):
    """Climbs, hill reps, the watch's lactate threshold HR and time at or above it (scripts/climbs.py)."""
    records = messages.get("record_mesgs") or []
    lthr = ((messages.get("zones_target_mesgs") or [{}])[0]).get("threshold_heart_rate")
    a = climbmod.analyse(records, lthr)
    above, prev = 0.0, None
    for r in records:
        t = r.get("timestamp")
        t = t.timestamp() if hasattr(t, "timestamp") else t
        if prev and t and lthr and (r.get("heart_rate") or 0) >= lthr and 0 < t - prev <= 10:
            above += t - prev
        prev = t or prev
    laps = messages.get("lap_mesgs") or []
    reps = climbmod.snap_reps_to_laps(a["reps"], laps)
    climbmod.gate_flags(a["climbs"], laps)
    return {"climbs_version": a["version"], "lthr": lthr, "time_above_lthr_s": round(above),
            "climbs": a["climbs"], "reps": reps}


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


FLAG_NAMES = (("faded_in_climb", "faded"), ("slowed_after", "slowed after"), ("faded_later", "faded later"),
              ("stopped_or_walked", "stopped/walked"), ("over_threshold", "over LT"))


def climb_rows(climbs, first=None):
    head = ["Start km", "m", "Gain m", "Grade %", "Pace", "GAP", "500 m before → after", "1 km before → 2 km after",
            "HR start→max", "Flags"]
    if first:
        head = [first] + head
    out = ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    for c in climbs:
        flags = ", ".join(n for k, n in FLAG_NAMES if c.get(k)) or ("warm-up" if c.get("warmup") else "held")
        cells = [num(c["start_km"], 2), str(c["length_m"]), str(c["gain_m"]), num(c["grade_pct"]),
                 hms(c["pace_s_per_km"]), hms(c["gap_s_per_km"]),
                 f"{hms(c.get('gap_before_s_per_km'))} → {hms(c.get('gap_after_s_per_km'))}",
                 f"{hms(c.get('pace_1km_before_s_per_km'))} → {hms(c.get('pace_2km_after_s_per_km'))}",
                 f"{c['hr_start'] or ''}→{c.get('hr_max') or ''}", flags]
        out.append("| " + " | ".join(([c["date"]] if first else []) + cells) + " |")
    return out


def rep_rows(reps):
    head = ["Rep", "Start km", "m", "Gain m", "Grade %", "Time", "GAP", "HR max"]  # time from the lap if marked
    out = ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    for i, r in enumerate(reps, 1):
        out.append("| " + " | ".join([str(i), num(r["start_km"], 2), str(r["length_m"]), str(r["gain_m"]),
                                      num(r["grade_pct"]), f"{r['time_s']} s", hms(r["gap_s_per_km"]),
                                      str(r.get("hr_max") or "")]) + " |")
    return out


def rep_set(reps):
    """One line on a set of hill reps: count and GAP of the first three against the last three."""
    if len(reps) < 3:
        return f"{len(reps)} short hill(s)"
    k = min(3, len(reps) // 2)
    first = sum(r["gap_s_per_km"] or 0 for r in reps[:k]) / k
    last = sum(r["gap_s_per_km"] or 0 for r in reps[-k:]) / k
    return f"{len(reps)} hill reps; GAP first {k} {hms(first)} → last {k} {hms(last)} ({100 * (last / first - 1):+.0f} %)"


CLIMB_NOTE = ("Climbs: ≥ 10 m gain at ≥ 3 % (short dips allowed); hill reps: < 200 m, ≥ 5 m gain, ≥ 6 %. "
              "GAP = grade-adjusted pace (Minetti 2002). Flags: faded = GAP > 15 % slower in the last third; "
              "slowed after = 500 m after > 15 % slower than 500 m before; faded later = 2 km after > 8 % slower "
              "than 1 km before (descents as flat); stopped/walked = below 1.5 m/s for 10 s; over LT = HR reached "
              "the lactate threshold HR stored by the watch. Climbs in the first km are warm-up. Flags explained by a "
              "planned change of effort in the workout (e.g. a recovery lap) are cleared.")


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


def batch_climbs(runs):
    """Flagged climbs and hill-rep sets for a list of (date, fit-like dict with climbs and reps)."""
    blown = [dict(c, date=d) for d, x in runs for c in x["climbs"] if climbmod.blown(c)]
    total = sum(len(x["climbs"]) for _, x in runs)
    lines = ["", f"## Climbs with a blow-up flag ({len(blown)} of {total}; all climbs in the raw files)", ""]
    lines += climb_rows(blown, "Date") if blown else ["None."]
    sets = [(d, x["reps"]) for d, x in runs if len(x.get("reps") or []) >= 3]
    lines += ["", f"## Hill-rep sessions ({len(sets)})", ""]
    lines += [f"- {d}: {rep_set(r)}" for d, r in sets] or ["None."]
    return lines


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
        "GCT = ground contact time, VO = vertical oscillation, VR = vertical ratio. " + CLIMB_NOTE, "",
    ]
    if missing:
        lines += [f"Running dynamics missing in {len(missing)} run(s): not in Garmin's file.", ""]
    if len(new) > DETAIL_LIMIT:
        lines += [header("Date")] + [row(r["fit"]["session"], r["date"]) for _, r in new]
        lines += batch_climbs([(r["date"], r["fit"]) for _, r in new])
        notes = [(r["date"], r["subjective"]) for _, r in new if r["subjective"]]
        if notes:
            lines += ["", "## RPE and notes from Garmin", ""]
            lines += [f"- {d}: " + " · ".join(f"{lbl} {sj[k]}" for k, lbl in SUBJECTIVE if k in sj) for d, sj in notes]
    else:
        for f, r in new:
            s, sd = r["fit"]["session"], r["start_local"]
            fit = r["fit"]
            lines += [f"## {sd[8:10]}.{sd[5:7]}.{sd[:4]} {sd[11:16]} · {r['name']}", "",
                      f"Raw: {f.relative_to(VAULT)} · {r['type']} · elevation gain {num(s.get('total_ascent'), 0)} m"
                      f" · max HR {num(s.get('max_heart_rate'), 0)} · LT HR {fit.get('lthr') or '?'}"
                      f" · at or above LT {hms(fit.get('time_above_lthr_s')) or '0:00'}", "",
                      header("Lap"), row(s, "Total")]
            lines += [row(lap, str(i)) for i, lap in enumerate(r["fit"]["laps"], 1)]
            sj = r["subjective"]
            lines += ["", "Garmin RPE and notes: " + (" · ".join(f"{lbl} {sj[k]}" for k, lbl in SUBJECTIVE if k in sj)
                                                     if sj else "none recorded")]
            wf = weathermod.weather_file(WEATHER, f.stem)
            if wf:
                import run_analysis
                lines += ["", "Weather: " + run_analysis.weather_line({"weather": json.loads(wf.read_text()),
                                                                       "run": r})]
            lines += ["", "Climbs:", ""] + (climb_rows(fit["climbs"]) if fit["climbs"] else ["None."])
            if fit.get("reps"):
                lines += ["", f"Hill reps: {rep_set(fit['reps'])}", ""] + rep_rows(fit["reps"])
            lines.append("")
    races = [(f, r) for f, r in new if is_race_run(r)]
    for f, r in races:
        try:
            import run_analysis
            body = run_analysis.autopsy(f.stem).replace("# Autopsy", "## Autopsy", 1)
            lines += ["", body.replace("\n## ", "\n### ").replace("\n### Autopsy", "\n## Autopsy")]
        except Exception as exc:
            lines += ["", f"Autopsy for {f.stem} failed: {exc}"]
    note.write_text("\n".join(lines).rstrip() + "\n")
    return note


def is_race_run(r):
    import run_analysis
    return run_analysis.is_race(r)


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
        extras(client, today)
        if new:
            print(f"{len(new)} new run(s); wrote {write_note(new, today).relative_to(VAULT)}")
        else:
            print(f"No new runs since {oldest}.")


def extras(client, today):
    """Weather for every run without it, and readiness data up to yesterday. Failures never stop the sync."""
    try:
        WEATHER.mkdir(parents=True, exist_ok=True)
        n = 0
        for f in sorted(RAW.glob("*.json")):
            if "-climbs" in f.stem or not (FIT / f"{f.stem}.zip").exists():
                continue
            have = weathermod.weather_file(WEATHER, f.stem)
            if have and not weathermod.failed(have) and weathermod.has_sun(have):
                continue
            w = weathermod.weather(fit_messages((FIT / f"{f.stem}.zip").read_bytes()).get("record_mesgs") or [])
            if have:  # a retry (Open-Meteo failed) or a refetch for sun data: keep the old file, add -3 if this worked
                if "Open-Meteo failed" in w.get("source", ""):
                    continue
                out = WEATHER / f"{f.stem}-3.json"
            else:
                out = WEATHER / f.name
            out.write_text(json.dumps(w, indent=1, ensure_ascii=False) + "\n")
            n += 1
            time.sleep(0.2)
        print(f"Weather added to {n} run(s).")
    except Exception as exc:
        print(f"Weather skipped: {exc}", file=sys.stderr)
    try:
        dates = sorted(f.stem[:10] for f in RAW.glob("*.json") if "-climbs" not in f.stem)
        if dates:
            earliest = dt.date.fromisoformat(dates[0]) - dt.timedelta(days=1)
            written = wellnessmod.fill(client, WELLNESS, earliest, today)
            print(f"Readiness data: {len(written)} new file(s).")
    except Exception as exc:
        print(f"Readiness data skipped: {exc}", file=sys.stderr)


def reclimb(client, today):
    """Recompute climbs and hill reps for runs saved with an older detection version. Raw run files stay untouched:
    results go to a new <date>-<id>-climbs-v<N>.json next to them."""
    from garmin_fit_sdk import Decoder, Stream
    v = climbmod.VERSION
    done = []
    try:
        for f in sorted(RAW.glob("*.json")):
            if "-climbs" in f.stem:
                continue
            r = json.loads(f.read_text())
            out = f.with_name(f"{f.stem}-climbs-v{v}.json")
            if r.get("fit", {}).get("climbs_version", 0) >= v or out.exists():
                continue
            with zipfile.ZipFile(io.BytesIO(get_fit(client, r["date"], r["activity_id"]))) as z:
                data = z.read(next(n for n in z.namelist() if n.lower().endswith(".fit")))
            messages, _ = Decoder(Stream.from_byte_array(bytearray(data))).read()
            h = hills(messages)
            out.write_text(json.dumps(dict({"activity_id": r["activity_id"], "date": r["date"]}, **h),
                                      indent=1, default=str) + "\n")
            done.append((r["date"], h))
    finally:
        if done:
            note = INBOX / f"garmin-climbs-{today.isoformat()}.md"
            lines = ["---", "type: source", "owner: claude", f"created: {today}", f"updated: {today}",
                     "tags: [running]", 'source: "raw/running/garmin/"', "publish: false", "draft: false", "---",
                     f"# Garmin climbs recomputed {today.strftime('%d.%m.%Y')}", "",
                     f"Climbs and hill reps (detection version {v}) for {len(done)} earlier runs. " + CLIMB_NOTE +
                     f" All climbs per run in raw/running/garmin/*-climbs-v{v}.json."]
            lines += batch_climbs(done)
            note.write_text("\n".join(lines) + "\n")
            print(f"Climbs recomputed for {len(done)} run(s); wrote {note.relative_to(VAULT)}")
        else:
            print("All runs already have the current climb detection.")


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
