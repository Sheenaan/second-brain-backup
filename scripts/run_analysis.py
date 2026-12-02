#!/usr/bin/env python3
"""Run analyses beyond Garmin's and the coach's views: race and session autopsies, the blow-up study, and race-course
rehearsals. Reads the kept original files (raw/running/garmin/fit/) and the run JSONs; writes nothing into raw/.

  python scripts/run_analysis.py autopsy <date or activity id>        -> Markdown on stdout
  python scripts/run_analysis.py study                                -> Markdown tables on stdout
  python scripts/run_analysis.py recovery                             -> Markdown tables on stdout (recovery review)
  python scripts/run_analysis.py hillgrade                            -> Markdown tables on stdout (hill sprint grade)
  python scripts/run_analysis.py rehearse <date or id> <goal h:mm:ss or mm:ss>  -> Markdown on stdout

The pacing rules checked in autopsies and used in rehearsals are in RULES; they come from the blow-up study
(2-Areas/running/analysis/climb-pacing-rules.md) and change only on the owner's instruction.
"""
import io
import json
import pathlib
import statistics
import sys
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import climbs as cm  # noqa: E402

VAULT = pathlib.Path(__file__).resolve().parent.parent
RAW = VAULT / "raw" / "running" / "garmin"

# Personal pacing rules (study of 01.12.2026, 7 races and 42 steady climbs; small sample, treat as working rules)
RULES = {
    "start_max": 0.0,       # km 1 no faster than the plan's km-1 pace (0 % faster)
    "early_hr": 0.91,       # average HR over km 0-2 at most 91 % of LT HR
    "climb_peak": 0.97,     # HR peak on a climb at most 97 % of LT HR
    "climb_push": 0.90,     # climb GAP no more than 10 % faster than the pace of the km before
}
RACE_WORDS = ("10k", "5k", "21k", "half", "marathon", "lauf", "race", "gara", "corsa")


# ---------- loading ----------

def find(ref):
    """Run JSON path for a date (YYYY-MM-DD or DD.MM.YYYY) or an activity id; the last run of the day wins."""
    ref = str(ref)
    if len(ref) == 10 and ref[2] == ".":
        ref = f"{ref[6:]}-{ref[3:5]}-{ref[:2]}"
    hits = sorted(f for f in RAW.glob("*.json") if "-climbs" not in f.stem and (f.stem.startswith(ref) or
                                                                                 f.stem.endswith(ref)))
    if not hits:
        raise SystemExit(f"No run for {ref}")
    return hits[-1]


def messages(stem):
    from garmin_fit_sdk import Decoder, Stream
    with zipfile.ZipFile(RAW / "fit" / f"{stem}.zip") as z:
        data = z.read(next(n for n in z.namelist() if n.lower().endswith(".fit")))
    return Decoder(Stream.from_byte_array(bytearray(data))).read()[0]


def load(ref):
    f = find(ref)
    run = json.loads(f.read_text())
    m = messages(f.stem)
    rec = m.get("record_mesgs") or []
    laps = m.get("lap_mesgs") or []
    lthr = ((m.get("zones_target_mesgs") or [{}])[0]).get("threshold_heart_rate")
    a = cm.analyse(rec, lthr)
    cm.snap_reps_to_laps(a["reps"], laps)
    cm.gate_flags(a["climbs"], laps)
    pts = cm._resample(rec)
    import weather as wm
    weather = wm.analysis_weather(RAW / "weather", f.stem)
    return {"stem": f.stem, "run": run, "records": rec, "laps": laps, "lthr": lthr, "pts": pts,
            "climbs": a["climbs"], "reps": a["reps"], "weather": weather}


# Races the watch did not flag and whose name has no race word (owner's word, dated): activity ids.
RACE_IDS = {18950296617}  # 27.04.2025 "Aarau Running", 10.13 km (owner, 01.12.2026)


def is_race(run):
    if run.get("activity_id") in RACE_IDS:
        return True
    et = ((run.get("garmin_summary") or {}).get("eventType") or {}).get("typeKey")
    name = (run.get("name") or "").lower()
    return et == "race" or (any(w in name for w in RACE_WORDS) and "pre-" not in name)


# ---------- readiness ----------

_WELL = {}


def _wellness_days():
    """calendarDate -> {sleep, hrv, body_battery, stress, daily} from raw/running/garmin/wellness/."""
    if _WELL:
        return _WELL
    for f in sorted((RAW / "wellness").glob("*_*.json")):
        d = json.loads(f.read_text())
        def items(x, key=None):
            if isinstance(x, dict) and "error" in x:
                return []
            if key and isinstance(x, dict):
                x = x.get(key) or []
            return x if isinstance(x, list) else []
        for name, lst, dk in (("sleep", items(d.get("sleep")), "calendarDate"),
                              ("hrv", items(d.get("hrv"), "hrvSummaries"), "calendarDate"),
                              ("body_battery", items(d.get("body_battery")), "date"),
                              ("stress", items(d.get("stress")), "calendarDate"),
                              ("daily", items(d.get("daily_summary"), "data"), "calendarDate")):
            for it in lst:
                if isinstance(it, dict) and it.get(dk):
                    _WELL.setdefault(it[dk], {})[name] = it
    return _WELL


def readiness(run):
    """Sleep, HRV, resting HR and Body Battery for the run's day, plus training load of the 7 days before."""
    import datetime as dt
    date = run["date"]
    day = _wellness_days().get(date, {})
    out = {}
    sl = day.get("sleep") or {}
    if sl.get("sleepTimeSeconds"):
        out["sleep_h"] = sl["sleepTimeSeconds"] / 3600
        out["sleep_score"] = ((sl.get("sleepScores") or {}).get("overall") or {}).get("value")
    hv = day.get("hrv") or {}
    if hv.get("lastNightAvg"):
        out["hrv"] = hv["lastNightAvg"]
        out["hrv_status"] = hv.get("status")
        bl = hv.get("baseline") or {}
        out["hrv_band"] = (bl.get("balancedLow"), bl.get("balancedUpper"))
    rhr = ((day.get("daily") or {}).get("heartRate") or {}).get("restingValue")
    if rhr:
        out["rhr"] = rhr
    bb = (day.get("body_battery") or {}).get("bodyBatteryValuesArray") or []
    start = run["garmin_summary"].get("beginTimestamp")
    if bb and start:
        before = [v for t, v in bb if t <= start and v is not None]
        if before:
            out["body_battery"] = before[-1]
    d0 = dt.date.fromisoformat(date)
    load = 0.0
    for f in RAW.glob("*.json"):
        if "-climbs" in f.stem:
            continue
        dd = dt.date.fromisoformat(f.stem[:10])
        if d0 - dt.timedelta(days=7) <= dd < d0:
            load += json.loads(f.read_text())["garmin_summary"].get("activityTrainingLoad") or 0
    out["load_7d"] = load
    return out


def readiness_line(run):
    r = readiness(run)
    parts = []
    if "sleep_h" in r:
        parts.append(f"sleep {r['sleep_h']:.1f} h" + (f" (score {r['sleep_score']})" if r.get("sleep_score") else ""))
    if "hrv" in r:
        lo, hi = r.get("hrv_band") or (None, None)
        parts.append(f"HRV {r['hrv']} ms" + (f" (normal {lo}–{hi}, {str(r['hrv_status']).lower()})" if lo else ""))
    if "rhr" in r:
        parts.append(f"resting HR {r['rhr']}")
    if "body_battery" in r:
        parts.append(f"Body Battery at the start {r['body_battery']}")
    parts.append(f"training load of the 7 days before {r['load_7d']:.0f}")
    return " · ".join(parts)


# ---------- metrics ----------

def idx(pts, metres):
    return max(0, min(len(pts) - 1, int(round(metres / cm.STEP))))


def hr_avg(pts, a, b):
    h = [p[3] for p in pts[a:b] if p[3]]
    return sum(h) / len(h) if h else None


def metrics(r):
    """Run-level numbers used by the autopsy and the study."""
    pts, lthr = r["pts"], r["lthr"]
    n = len(pts)
    if n < 300:
        return None
    gap = lambda a, b: cm._gap(pts, a, b, downhill_as_flat=True)  # noqa: E731
    k1, k2 = idx(pts, 1000), idx(pts, 2000)
    half = n // 2
    first, rest = gap(0, k1), gap(k1, n - 1)
    k5 = idx(pts, 5000)
    early_rest = gap(k1, k5) if pts[-1][0] > 5500 else None  # km 2-5: a comparison that excludes the slow second half
    g1, g2 = gap(0, half), gap(half, n - 1)
    early = hr_avg(pts, 0, k2)
    above, crossed, back = 0.0, None, None
    for i in range(1, n):
        if lthr and pts[i][3] and pts[i][3] >= lthr:
            above += pts[i][2] - pts[i - 1][2]
            if crossed is None:
                crossed = pts[i][0]
    # turning point: first km mark after which every rolling 1 km is > 5 % slower than km 0-2
    base = gap(0, k2)
    turn = None
    for i in range(k2, n - 100, 50):
        if all((gap(j, min(n - 1, j + 100)) or 0) > base * 1.05 for j in range(i, n - 100, 50)):
            turn = pts[i][0]
            break
    first_climb = next((c for c in r["climbs"] if not c["warmup"]), None)
    return {
        "km": pts[-1][0] / 1000, "time_s": pts[-1][2] - pts[0][2],
        "km1_vs_rest": first / rest - 1 if first and rest else None,
        "km1_vs_km2_5": first / early_rest - 1 if first and early_rest else None,
        # fade: km 6-10 against km 2-5. Unlike the half split it does not contain km 1, so a fast km 1 cannot
        # lower the first half and raise the split by arithmetic alone.
        "fade": gap(idx(pts, 5000), n - 1) / early_rest - 1 if early_rest and pts[-1][0] > 9500 else None,
        "half_split": g2 / g1 - 1 if g1 and g2 else None,
        "early_hr": early, "early_hr_lt": early / lthr if early and lthr else None,
        "above_lt_s": above, "crossed_lt_km": crossed / 1000 if crossed else None,
        "turn_km": turn / 1000 if turn else None,
        "first_climb": first_climb,
        "last2_hr": hr_avg(pts, idx(pts, pts[-1][0] - 2000), n),
    }


def per_km(r):
    pts, lthr = r["pts"], r["lthr"]
    out, k = [], 0
    while (k + 1) * 1000 <= pts[-1][0] + 1 or k == 0:
        a, b = idx(pts, k * 1000), idx(pts, min((k + 1) * 1000, pts[-1][0]))
        if b <= a + 5:
            break
        secs = pts[b][2] - pts[a][2]
        h = hr_avg(pts, a, b)
        out.append({"km": k + 1, "pace": secs / ((pts[b][0] - pts[a][0]) / 1000), "gap": cm._gap(pts, a, b, True),
                    "gain": pts[b][1] - pts[a][1], "hr": h, "hr_lt": h / lthr if h and lthr else None})
        k += 1
    return out


# ---------- formatting ----------

def hms(s):
    if s is None:
        return ""
    s = int(round(s))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def pct(x, signed=True):
    return "" if x is None else (f"{100 * x:+.0f} %" if signed else f"{100 * x:.0f} %")


def ddmm(date):
    return f"{date[8:10]}.{date[5:7]}.{date[:4]}"


def weather_line(r):
    w = r["weather"]
    if w and w.get("start"):
        s, e = w["start"], w["end"]
        n = lambda x: "n/a" if x is None else x  # noqa: E731
        return (f"{s['temperature_2m']} °C → {e['temperature_2m']} °C, feels like {n(s['apparent_temperature'])} → "
                f"{n(e['apparent_temperature'])} °C, humidity {n(s['relative_humidity_2m'])} → {n(e['relative_humidity_2m'])} %, "
                f"dew point {s['dew_point_2m']} °C, wind {s['wind_speed_10m']} km/h ({w['source']})")
    s = r["run"]["garmin_summary"]
    wt = (w or {}).get("watch")
    if wt:
        return f"watch {wt['start_c']} → {wt['end_c']} °C (reads high: sensor on the wrist)"
    return f"watch {s.get('minTemperature')}–{s.get('maxTemperature')} °C (reads high: sensor on the wrist)"


def data_tables(r, m):
    """The race's opening data as two Markdown tables: race and weather, readiness."""
    run, s, w = r["run"], r["run"]["garmin_summary"], r["weather"]
    rows = [("Distance and time", f"{m['km']:.2f} km in {hms(m['time_s'])}"),
            ("Elevation gain", f"{s.get('elevationGain') or 0:.0f} m"), ("LT HR (watch)", f"{r['lthr']} bpm")]
    if w and w.get("start"):
        a, b = w["start"], w["end"]
        rows += [("Air temperature, start → end", f"{a['temperature_2m']} → {b['temperature_2m']} °C"),
                 ("Feels like", f"{a['apparent_temperature'] if a['apparent_temperature'] is not None else 'n/a'} → "
                  f"{b['apparent_temperature'] if b['apparent_temperature'] is not None else 'n/a'} °C"),
                 ("Humidity", f"{a['relative_humidity_2m'] if a['relative_humidity_2m'] is not None else 'n/a'} → "
                 f"{b['relative_humidity_2m'] if b['relative_humidity_2m'] is not None else 'n/a'} %"),
                 ("Dew point", f"{a['dew_point_2m']} °C"), ("Wind", f"{a['wind_speed_10m']} km/h")]
        if a.get("shortwave_radiation") is not None:
            rows.append(("Sun (solar radiation)", f"{a['shortwave_radiation']:.0f} → {b['shortwave_radiation']:.0f} W/m², "
                         f"cloud cover {a.get('cloud_cover')} %"))
        rows.append(("Weather source", w["source"]))
    else:
        rows.append(("Weather", weather_line(r)))
    rd = readiness(run)
    rrows = []
    if "sleep_h" in rd:
        rrows.append(("Sleep", f"{rd['sleep_h']:.1f} h" + (f" (score {rd['sleep_score']})" if rd.get("sleep_score") else "")))
    if "hrv" in rd:
        lo, hi = rd.get("hrv_band") or (None, None)
        rrows.append(("HRV", f"{rd['hrv']} ms" + (f" (normal {lo}–{hi}, {str(rd['hrv_status']).lower()})" if lo else "")))
    if "rhr" in rd:
        rrows.append(("Resting HR", f"{rd['rhr']} bpm"))
    if "body_battery" in rd:
        rrows.append(("Body Battery at the start", f"{rd['body_battery']}"))
    rrows.append(("Training load, 7 days before", f"{rd['load_7d']:.0f}"))
    def table(head, rs):
        return [f"| {head} | |", "| --- | --- |"] + [f"| {k} | {v} |" for k, v in rs]
    return table("Race and weather", rows) + [""] + table("Readiness", rrows)


# ---------- autopsy ----------

def rule_checks(m, lthr):
    out = []
    if m["km1_vs_rest"] is not None:
        ok = m["km1_vs_rest"] >= -0.02
        out.append(("Start", ok, f"km 1 {pct(-m['km1_vs_rest'], False) if m['km1_vs_rest'] < 0 else 'not'} faster "
                                 f"than the rest of the run (grade-adjusted)"))
    if m["early_hr_lt"] is not None:
        out.append(("Early HR", m["early_hr_lt"] <= RULES["early_hr"],
                    f"km 0–2 averaged {m['early_hr']:.0f} bpm = {pct(m['early_hr_lt'], False)} of LT HR "
                    f"(rule: ≤ {pct(RULES['early_hr'], False)})"))
    for c in [c for c in climbs_of(m) if c.get("hr_max") and lthr]:
        peak = c["hr_max"] / lthr
        out.append((f"Climb km {c['start_km']:.1f}", peak <= RULES["climb_peak"],
                    f"{c['gain_m']} m at {c['grade_pct']} %: HR peak {c['hr_max']} = {pct(peak, False)} of LT HR "
                    f"(rule: ≤ {pct(RULES['climb_peak'], False)})"))
    return out


def climbs_of(m):
    return m.get("_climbs", [])


def autopsy(ref):
    r = load(ref)
    run, lthr = r["run"], r["lthr"]
    m = metrics(r)
    if not m:
        return f"Run {ref} is too short for an autopsy."
    m["_climbs"] = [c for c in r["climbs"] if not c["warmup"]]
    s = run["garmin_summary"]
    title = f"{run['date'].replace('-', '.')}: {run['name']}"  # YYYY.MM.DD so titles sort by date (owner, 01.12.2026)
    lines = [f"# {title}", ""] + data_tables(r, m) + ["", "## Verdict", ""]
    v = []
    if m["km1_vs_rest"] is not None:
        v.append(f"Start: km 1 was {abs(100 * m['km1_vs_rest']):.0f} % {'faster' if m['km1_vs_rest'] < 0 else 'slower'} "
                 f"than the rest of the run (grade-adjusted).")
    if m["half_split"] is not None:
        v.append(f"Split: second half {abs(100 * m['half_split']):.1f} % {'slower' if m['half_split'] > 0 else 'faster'}"
                 f" than the first (grade-adjusted, descents as flat).")
    km = per_km(r)
    if len(km) > 1 and km[0]["hr"] and km[1]["hr"]:
        v.append(f"HR lag: km 1 averaged {km[0]['hr']:.0f} bpm, km 2 {km[1]['hr']:.0f} bpm "
                 f"({pct(km[0]['hr_lt'], False)} → {pct(km[1]['hr_lt'], False)} of LT HR).")
    if m["early_hr_lt"]:
        v.append(f"Early HR: {m['early_hr']:.0f} bpm over km 0–2 = {pct(m['early_hr_lt'], False)} of LT HR.")
    v.append(f"Time at or above LT HR: {hms(m['above_lt_s']) or '0:00'}"
             + (f", first reached at km {m['crossed_lt_km']:.1f}." if m["crossed_lt_km"] else "."))
    if m["turn_km"]:
        v.append(f"Turning point: from km {m['turn_km']:.1f} every following km was more than 5 % slower "
                 f"(grade-adjusted) than km 0–2.")
    lines += [f"- {x}" for x in v]
    checks = rule_checks(m, lthr)
    if checks:
        lines += ["", "## Pacing rules", "", "| Rule | Kept | Detail |", "| --- | --- | --- |"]
        lines += [f"| {n} | {'yes' if ok else 'no'} | {d} |" for n, ok, d in checks]
    if m["_climbs"]:
        lines += ["", "## Climbs", "", "| Start km | m | Gain m | Grade % | Pace | GAP | Km before → 2 km after | "
                  "HR start → peak | Peak % LT | Flags |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for c in m["_climbs"]:
            flags = ", ".join(n for k, n in (("faded_in_climb", "faded"), ("slowed_after", "slowed after"),
                                             ("faded_later", "faded later"), ("stopped_or_walked", "stopped/walked"))
                              if c.get(k)) or "held"
            lines.append(f"| {c['start_km']:.2f} | {c['length_m']} | {c['gain_m']} | {c['grade_pct']} | "
                         f"{hms(c['pace_s_per_km'])} | {hms(c['gap_s_per_km'])} | "
                         f"{hms(c.get('pace_1km_before_s_per_km'))} → {hms(c.get('pace_2km_after_s_per_km'))} | "
                         f"{c['hr_start']} → {c['hr_max']} | {pct(c['hr_max'] / lthr, False) if lthr and c['hr_max'] else ''}"
                         f" | {flags} |")
    lines += ["", "## Kilometre by kilometre", "", "| Km | Pace | GAP | Gain m | HR | % LT |", "| --- | --- | --- | --- | --- | --- |"]
    for k in per_km(r):
        lines.append(f"| {k['km']} | {hms(k['pace'])} | {hms(k['gap'])} | {k['gain']:+.0f} | "
                     f"{k['hr']:.0f} | {pct(k['hr_lt'], False)} |" if k["hr"] else
                     f"| {k['km']} | {hms(k['pace'])} | {hms(k['gap'])} | {k['gain']:+.0f} | | |")
    lines += ["", "GAP = grade-adjusted pace (Minetti 2002; descents counted as flat in the verdict, credited in the "
              "table). LT HR = the lactate threshold HR your watch stored in this file."]
    return "\n".join(lines) + "\n"


# ---------- study ----------

def all_runs():
    for f in sorted(RAW.glob("*.json")):
        if "-climbs" not in f.stem:
            yield f.stem


def _ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def _rho(x, y):
    a, b = _ranks(x), _ranks(y)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    den = (sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b)) ** 0.5
    return num / den if den else 0.0


def start_tests(races):
    """Spearman rank correlation with an exact permutation p-value (two-sided), 10K races only, no cut-offs:
    km 1 against km 2-5 and early HR, each against the fade (km 6-10 against km 2-5)."""
    import itertools
    rows = [m for r, m in races if m["km"] >= 9.5 and m["fade"] is not None and m["early_hr_lt"]
            and m["km1_vs_km2_5"] is not None]
    out = [f"## Start tests ({len(rows)} 10K races, Spearman, exact two-sided p)", "",
           "| Predictor | Outcome | rho | p |", "| --- | --- | --- | --- |"]
    for lab, key, out_key in (("Km 1 vs km 2–5", "km1_vs_km2_5", "fade"), ("HR km 0–2 % LT", "early_hr_lt", "fade"),
                              ("Km 1 vs km 2–5", "km1_vs_km2_5", "half_split")):
        x, y = [m[key] for m in rows], [m[out_key] for m in rows]
        rho = _rho(x, y)
        perms = list(itertools.permutations(y))
        p = sum(abs(_rho(x, list(q))) >= abs(rho) - 1e-12 for q in perms) / len(perms)
        out.append(f"| {lab} | {'fade (km 6–10 vs km 2–5)' if out_key == 'fade' else '2nd half (contains km 1)'} "
                   f"| {rho:+.2f} | {p:.3f} |")
    return out


def study():
    races, steady = [], []
    for stem in all_runs():
        r = load(stem)
        for c in r["climbs"]:
            if not c["warmup"] and c.get("lap_context") == "steady":
                steady.append((r["run"]["date"], r["lthr"], c))
        if is_race(r["run"]):
            m = metrics(r)
            if m:
                races.append((r, m))
    out = ["## Races", "", "| Date | Race | Time | Gain m | Weather | Km 1 vs rest | Km 1 vs km 2–5 | 2nd half | HR km 0–2 % LT | "
           "At/above LT | First climb peak % LT |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r, m in races:
        fc = next((c for c in r["climbs"] if not c["warmup"]), None) or (r["climbs"][0] if r["climbs"] else None)
        out.append(f"| {ddmm(r['run']['date'])} | {r['run']['name']} | {hms(m['time_s'])} | "
                   f"{r['run']['garmin_summary'].get('elevationGain') or 0:.0f} | {weather_line(r)} | "
                   f"{pct(m['km1_vs_rest'])} | {pct(m['km1_vs_km2_5'])} | {pct(m['half_split'])} | {pct(m['early_hr_lt'], False)} | "
                   f"{hms(m['above_lt_s'])} | {pct(fc['hr_max'] / r['lthr'], False) if fc and fc['hr_max'] and r['lthr'] else ''} |")
    out += ["", ] + start_tests(races) + [""]
    blown = [(d, l, c) for d, l, c in steady if cm.blown(c)]
    out += ["", f"## Steady climbs ({len(steady)}; {len(blown)} with a blow-up flag)", ""]
    for name, fn, bins in (
            ("HR peak % of LT HR", lambda l, c: c["hr_max"] / l if c["hr_max"] and l else None,
             [(0, .90), (.90, .95), (.95, 1.0), (1.0, 9)]),
            ("Push (climb GAP ÷ pace of the km before)",
             lambda l, c: c["gap_s_per_km"] / c["pace_1km_before_s_per_km"]
             if c.get("pace_1km_before_s_per_km") and c["gap_s_per_km"] else None,
             [(0, .8), (.8, .9), (.9, 9)]),
            ("Grade %", lambda l, c: c["grade_pct"], [(3, 5), (5, 6), (6, 100)])):
        out += [f"| {name} | Climbs | Blown |", "| --- | --- | --- |"]
        for lo, hi in bins:
            g = [c for d, l, c in steady if fn(l, c) is not None and lo <= fn(l, c) < hi]
            if g:
                b = sum(cm.blown(c) for c in g)
                out.append(f"| {lo}–{hi if hi < 9 else ''} | {len(g)} | {b} ({100 * b / len(g):.0f} %) |")
        out.append("")
    return "\n".join(out)


# ---------- recovery review ----------
# Owner's hypothesis (02.12.2026): after sprints and uphill efforts he pushes too hard, blows out, and the recovery
# that follows is too slow. Definitions are fixed here, before the results were read:
#   pair       = an active lap with a pace target followed by a recovery lap with a pace target (workout steps)
#   kind       = hill if the session's reps of that step mostly climb 3 % or more; short if 30 s or 200 m or less;
#                else interval
#   over plan  = the rep ran faster than the fast end of its target; in band = within the target
#   at LT      = the rep's maximum HR reached the LT HR stored in the file
#   recovery   = lap speed against the middle of its target band; HR at the end of the recovery lap in % of LT HR
#   comparison = inside one session and one rep step (same plan, day and course), with a linear trend over the
#                rep number removed (fatigue and HR drift); sessions with at least 4 pairs; sign-flip test over
#                the per-session differences (5000 draws, fixed seed)

REC_SLOW = 1.5  # m/s; below this counts as walking or standing


def _ts(t):
    return t.timestamp() if hasattr(t, "timestamp") else t


def recovery_pairs(stem):
    """Rep -> recovery pairs of one run, with plan targets, speeds and HR."""
    import bisect
    run = json.loads((RAW / f"{stem}.json").read_text())
    m = messages(stem)
    lthr = ((m.get("zones_target_mesgs") or [{}])[0]).get("threshold_heart_rate")
    laps = m.get("lap_mesgs") or []
    steps = {s.get("message_index"): s for s in (m.get("workout_step_mesgs") or [])}
    rec = [(_ts(r["timestamp"]), r.get("enhanced_speed", r.get("speed")), r.get("heart_rate"))
           for r in (m.get("record_mesgs") or []) if r.get("timestamp")]
    ts = [r[0] for r in rec]

    def hr_at(t):
        i = bisect.bisect_right(ts, t) - 1
        for j in range(i, max(-1, i - 10), -1):
            if rec[j][2]:
                return rec[j][2]
        return None

    out = []
    for i in range(len(laps) - 1):
        e, r = laps[i], laps[i + 1]
        if e.get("intensity") not in ("active", "interval") or r.get("intensity") != "recovery":
            continue
        se, sr = steps.get(e.get("wkt_step_index")), steps.get(r.get("wkt_step_index"))
        if not (se and sr and se.get("custom_target_speed_high") and sr.get("custom_target_speed_low")):
            continue
        ed, et = e.get("total_distance") or 0, e.get("total_timer_time") or 0
        rd, rt = r.get("total_distance") or 0, r.get("total_timer_time") or 0
        if et < 5 or rt < 10 or ed <= 0:
            continue
        r0 = _ts(r["start_time"])
        r1 = r0 + (r.get("total_elapsed_time") or 0)
        a, b = bisect.bisect_left(ts, r0), bisect.bisect_right(ts, r1)
        sp = [x[1] for x in rec[a:b] if x[1] is not None]
        p = {"stem": stem, "lap": i, "step": e.get("wkt_step_index"), "lthr": lthr,
             "e_dist": ed, "e_time": et, "e_speed": ed / et, "e_gain": e.get("total_ascent") or 0,
             "e_max": e.get("max_heart_rate"), "e_lo": se["custom_target_speed_low"],
             "e_hi": se["custom_target_speed_high"],
             "r_speed": rd / rt, "r_lo": sr["custom_target_speed_low"], "r_hi": sr["custom_target_speed_high"],
             "r_hr_end": hr_at(r1), "r_slow": sum(s < REC_SLOW for s in sp) / len(sp) if sp else None}
        n = laps[i + 2] if i + 2 < len(laps) else None
        if n and n.get("wkt_step_index") == e.get("wkt_step_index") and n.get("total_timer_time"):
            p["n_speed"] = (n.get("total_distance") or 0) / n["total_timer_time"]
        out.append(p)
    return out


def _detrend(ys):
    xs = list(range(len(ys)))
    mx, my = statistics.mean(xs), statistics.mean(ys)
    v = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / v if v else 0
    return [y - my - b * (x - mx) for x, y in zip(xs, ys)]


def _within(groups, cls, yf):
    """Per-session mean difference (class True minus False) of detrended y; sign-flip p over sessions."""
    import random
    diffs, n_t, n_f = [], 0, 0
    for g in groups:
        v = [(cls(p), yf(p)) for p in g]
        v = [(c, y) for c, y in v if c is not None and y is not None]
        if len(v) < 4 or all(c for c, _ in v) or not any(c for c, _ in v):
            continue
        ys = _detrend([y for _, y in v])
        t = [y for (c, _), y in zip(v, ys) if c]
        f = [y for (c, _), y in zip(v, ys) if not c]
        diffs.append(statistics.mean(t) - statistics.mean(f))
        n_t, n_f = n_t + len(t), n_f + len(f)
    if len(diffs) < 3:
        return None
    obs = statistics.mean(diffs)
    rnd, hits = random.Random(1), 0
    for _ in range(5000):
        hits += abs(statistics.mean([d * rnd.choice((1, -1)) for d in diffs])) >= abs(obs) - 1e-12
    return {"diff": obs, "sessions": len(diffs), "neg": sum(d < 0 for d in diffs), "n_t": n_t, "n_f": n_f,
            "p": (hits + 1) / 5001}


def _spearman(x, y):
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2
            i = j + 1
        return r
    a, b = rank(x), rank(y)
    ma, mb = statistics.mean(a), statistics.mean(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    den = (sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b)) ** 0.5
    return num / den if den else 0.0


def _perm_spearman(x, y):
    import random
    obs, rnd, hits = _spearman(x, y), random.Random(1), 0
    for _ in range(5000):
        hits += abs(_spearman(x, rnd.sample(y, len(y)))) >= abs(obs) - 1e-12
    return obs, (hits + 1) / 5001


def recovery():
    pairs, steady = [], []
    for stem in all_runs():
        pairs += recovery_pairs(stem)
        r = load(stem)
        steady += [(r["lthr"], c) for c in r["climbs"] if not c["warmup"] and c.get("lap_context") == "steady"]
    groups = {}
    for p in pairs:
        groups.setdefault((p["stem"], p["step"]), []).append(p)
    for g in groups.values():
        hill = sum(p["e_gain"] / p["e_dist"] >= 0.03 for p in g) > len(g) / 2
        kind = "hill" if hill else ("short" if statistics.median(p["e_time"] for p in g) <= 30
                                    or statistics.median(p["e_dist"] for p in g) <= 200 else "interval")
        for p in g:
            p["kind"] = kind
    over = lambda p: True if p["e_speed"] > p["e_hi"] else (False if p["e_speed"] >= p["e_lo"] else None)  # noqa
    at_lt = lambda p: p["e_max"] >= p["lthr"] if p["e_max"] and p["lthr"] else None  # noqa: E731
    r_pace = lambda p: p["r_speed"] / ((p["r_lo"] + p["r_hi"]) / 2)  # noqa: E731
    r_hr = lambda p: p["r_hr_end"] / p["lthr"] if p["r_hr_end"] and p["lthr"] else None  # noqa: E731
    kinds = ("hill", "short", "interval")
    out = [f"## Planned recoveries ({len(pairs)} rep → recovery pairs in {len({p['stem'] for p in pairs})} sessions)",
           "", "| Kind | Pairs | Sessions | Reps over plan | Reps at LT HR | Recovery slower than plan | "
           "Median recovery pace | Plan, slow end | Time below 1.5 m/s |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for k in kinds:
        g = [p for p in pairs if p["kind"] == k]
        if not g:
            continue
        slow = sum(p["r_speed"] < p["r_lo"] for p in g)
        out.append(f"| {k} | {len(g)} | {len({p['stem'] for p in g})} | {sum(p['e_speed'] > p['e_hi'] for p in g)} | "
                   f"{sum(bool(at_lt(p)) for p in g)} | {slow} ({100 * slow / len(g):.0f} %) | "
                   f"{hms(statistics.median(1000 / p['r_speed'] for p in g))} | "
                   f"{hms(statistics.median(1000 / p['r_lo'] for p in g))} | "
                   f"{100 * statistics.median(p['r_slow'] for p in g if p['r_slow'] is not None):.0f} % |")
    out += ["", "## Same session, rep number trend removed", "",
            "| Kind | Rep class | Measure | Sessions | Reps (class vs rest) | Difference | Sessions with a negative difference | p |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for k in kinds + ("all",):
        gs = [[p for p in g if p["kind"] == k or k == "all"] for g in groups.values()]
        gs = [sorted(g, key=lambda p: p["lap"]) for g in gs if g]
        for cname, cls in (("over plan vs in band", over), ("at LT HR vs below", at_lt)):
            for mname, yf in (("recovery pace vs plan mid", r_pace), ("HR at end of recovery, % LT", r_hr)):
                res = _within(gs, cls, yf)
                if res:
                    out.append(f"| {k} | {cname} | {mname} | {res['sessions']} | {res['n_t']} vs {res['n_f']} | "
                               f"{100 * res['diff']:+.1f} pp | {res['neg']} | {res['p']:.3f} |")
    nx = [p for p in pairs if p["kind"] != "hill" and p.get("n_speed")]
    out += ["", "## Next rep after an over-plan rep (short and interval)", "", "| This rep | Next over plan | "
            "Next in band | Next below plan |", "| --- | --- | --- | --- |"]
    for name, sel in (("over plan", lambda p: p["e_speed"] > p["e_hi"]),
                      ("in band", lambda p: p["e_lo"] <= p["e_speed"] <= p["e_hi"]),
                      ("below plan", lambda p: p["e_speed"] < p["e_lo"])):
        g = [p for p in nx if sel(p)]
        if g:
            c = [sum(p["n_speed"] > p["e_hi"] for p in g), sum(p["e_lo"] <= p["n_speed"] <= p["e_hi"] for p in g),
                 sum(p["n_speed"] < p["e_lo"] for p in g)]
            out.append(f"| {name} ({len(g)}) | " + " | ".join(f"{x} ({100 * x / len(g):.0f} %)" for x in c) + " |")
    out += ["", f"## Steady climbs: HR peak against the pace after ({len(steady)} climbs)", "",
            "| Measure after the climb | Climbs | Spearman rho | p |", "| --- | --- | --- | --- |"]
    for name, a, b in (("500 m after vs 500 m before", "gap_after_s_per_km", "gap_before_s_per_km"),
                       ("2 km after vs 1 km before", "pace_2km_after_s_per_km", "pace_1km_before_s_per_km")):
        xy = [(c["hr_max"] / l, c[a] / c[b] - 1) for l, c in steady if l and c["hr_max"] and c.get(a) and c.get(b)]
        rho, p = _perm_spearman([x for x, _ in xy], [y for _, y in xy])
        out.append(f"| {name} | {len(xy)} | {rho:+.2f} | {p:.3f} |")
    return "\n".join(out) + "\n"


# ---------- hill sprint grade ----------
# Owner's question (02.12.2026): uphill sprints of 10-30 s should run on 6-8 % ground (coach). Is the real grade
# steeper, in Zurich and in Sicily (San Vito Lo Capo, 08.-19.06.2026), and does a steeper grade explain the fade over
# the repeats? Definitions (cut-offs changed after a first pass are marked below):
#   sprint rep   = an active lap of 8-35 s (time or distance step); a session needs 3 or more
#   hill session = the median grade of its sprint reps (below) is 5 % or more; else a flat sprint session, which
#                  counts as a comparison only for reps with a pace target of 4:00/km or faster at the fast end
#                  (sprints, not drills or circuits). Both cut-offs were set after a first pass: 3 % by the
#                  watch's lap ascent missed two hill sessions and 3 % by measured grade let in two rolling flat
#                  sessions (3.4-3.5 %, reps on different slopes); no session falls between 3.5 % and 8.9 %
#   grade        = least-squares slope of barometric altitude against watch distance inside the rep (from 2 s after
#                  the lap start, to skip the standing start), with the altitude shifted by the sensor lag; the lag
#                  (0-6 s) is chosen per session as the one that best fits a straight line in all its reps.
#                  Cross-checks: net rise between lap start and end with and without the lag, and the watch's lap
#                  ascent. Uncertainty: spread of grade between reps on the same hill on the same day, and between days
#   hill         = reps whose start points lie within 40 m of each other
#   fade         = per step (same duration or distance), mean speed of the last third of its reps against the first
#                  third (at least 1 rep each); the session fade weights steps by reps. Negative = slower
#   effort       = a rep's average running power (Garmin, from the lap) in % of the threshold power (FTP) stored in
#                  the file; per session the median over the first third of each step's reps, so the fade itself
#                  does not lower it (added 02.12.2026 after the owner's objection: a constant grade above
#                  threshold can cause the fade through fatigue that builds up over the reps)
#   test         = Spearman rho of hill grade against session fade with a permutation p (5000 draws, fixed seed); and
#                  fade of hill sessions against flat sprint sessions of the same rep length

SPRINT = (8, 35)  # s, active-lap length that counts as a sprint rep
HILL_GRADE = 0.05
SAME_HILL = 40.0  # m between rep start points
LAGS = range(0, 7)  # s, barometric lag candidates
FLAT_SPRINT = 1000 / 240  # m/s; flat comparison reps need a target of 4:00/km or faster at the fast end


def _deg(semi):
    return semi * 180 / 2 ** 31 if semi is not None else None


def _metres(a, b):
    import math
    if None in (*a, *b):
        return None
    k = math.pi / 180
    x = (b[1] - a[1]) * k * math.cos((a[0] + b[0]) / 2 * k)
    return 6371000 * math.hypot(x, (b[0] - a[0]) * k)


def _slope(xs, ys):
    mx, my = statistics.mean(xs), statistics.mean(ys)
    v = sum((x - mx) ** 2 for x in xs)
    if not v:
        return None, None
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / v
    ss = sum((y - my - b * (x - mx)) ** 2 for x, y in zip(xs, ys))
    return b, ss


def sprint_reps(stem, run=None):
    """Sprint reps of one run from the JSON laps (no FIT decode): list of lap dicts with their index."""
    run = run or json.loads((RAW / f"{stem}.json").read_text())
    laps = run.get("fit", {}).get("laps") or []
    return [(i, l) for i, l in enumerate(laps) if l.get("intensity") in ("active", "interval")
            and SPRINT[0] <= (l.get("total_timer_time") or 0) <= SPRINT[1] and (l.get("total_distance") or 0) > 0]


def _steps(reps):
    """Group reps into steps: workout step index if there, else rounded length."""
    g = {}
    for r in reps:
        key = r["step"] if r["step"] is not None else ("t", round(r["time"]))
        g.setdefault(key, []).append(r)
    return [sorted(v, key=lambda r: r["lap"]) for v in g.values()]


def _fade(reps):
    num = den = 0
    for s in _steps(reps):
        if len(s) < 2:
            continue
        k = max(1, len(s) // 3)
        first, last = statistics.mean(r["speed"] for r in s[:k]), statistics.mean(r["speed"] for r in s[-k:])
        num, den = num + (last / first - 1) * len(s), den + len(s)
    return num / den if den else None


def _effort(reps):
    """Median power % FTP over the first third of each step's reps."""
    v = []
    for st in _steps(reps):
        k = max(1, len(st) // 3)
        v += [r["power"] / r["ftp"] for r in st[:k] if r.get("power") and r.get("ftp")]
    return statistics.median(v) if v else None


def hill_session(stem):
    m = messages(stem)
    laps = m.get("lap_mesgs") or []
    rec = [(_ts(r["timestamp"]), r.get("distance"), r.get("enhanced_altitude", r.get("altitude")))
           for r in (m.get("record_mesgs") or []) if r.get("timestamp")]
    by_t = {round(t): (d, a) for t, d, a in rec}
    steps = {s.get("message_index"): s for s in (m.get("workout_step_mesgs") or [])}
    ftp = ((m.get("zones_target_mesgs") or [{}])[0]).get("functional_threshold_power")
    reps = []
    for i, l in enumerate(laps):
        t, d = l.get("total_timer_time") or 0, l.get("total_distance") or 0
        if l.get("intensity") not in ("active", "interval") or not (SPRINT[0] <= t <= SPRINT[1]) or d <= 0:
            continue
        t0 = round(_ts(l["start_time"]))
        t1 = t0 + round(l.get("total_elapsed_time") or t)
        st = steps.get(l.get("wkt_step_index"))
        reps.append({"lap": i, "step": l.get("wkt_step_index"), "time": t, "dist": d, "speed": d / t,
                     "ascent": l.get("total_ascent") or 0, "t0": t0, "t1": t1,
                     "start": (_deg(l.get("start_position_lat")), _deg(l.get("start_position_long"))),
                     "power": l.get("avg_power"), "ftp": ftp,
                     "lo": st.get("custom_target_speed_low") if st else None,
                     "hi": st.get("custom_target_speed_high") if st else None})

    def series(r, lag):
        xs, ys = [], []
        for t in range(r["t0"] + 2, r["t1"] + 1):
            d, a = by_t.get(t, (None, None))[0], by_t.get(t + lag, (None, None))[1]
            if d is not None and a is not None:
                xs.append(d)
                ys.append(a)
        return xs, ys

    def at(t, i):
        for dt in (0, -1, 1, -2, 2):
            v = by_t.get(t + dt, (None, None))[i]
            if v is not None:
                return v
        return None

    best = None
    for lag in LAGS:
        ss = 0
        for r in reps:
            xs, ys = series(r, lag)
            if len(xs) < 5:
                continue
            ss += _slope(xs, ys)[1] or 0
        if best is None or ss < best[1]:
            best = (lag, ss)
    lag = best[0] if best else 0
    for r in reps:
        xs, ys = series(r, lag)
        r["grade"] = _slope(xs, ys)[0] if len(xs) >= 5 else None
        r["lag"] = lag
        d0, d1 = at(r["t0"], 0), at(r["t1"], 0)
        a0, a1, b0, b1 = at(r["t0"], 1), at(r["t1"], 1), at(r["t0"] + lag, 1), at(r["t1"] + lag, 1)
        span = (d1 - d0) if d0 is not None and d1 is not None and d1 > d0 else None
        r["net0"] = (a1 - a0) / span if span and None not in (a0, a1) else None
        r["net_lag"] = (b1 - b0) / span if span and None not in (b0, b1) else None
        r["lap_grade"] = r["ascent"] / r["dist"]
        # first and second half of the rep (does the hill steepen higher up?)
        if len(xs) >= 8:
            h = len(xs) // 2
            r["grade_lo"], r["grade_hi"] = _slope(xs[:h], ys[:h])[0], _slope(xs[h:], ys[h:])[0]
    return reps


def _hills(sessions):
    """Assign a hill label to each rep by start point (within SAME_HILL m of the hill's first rep)."""
    centres = []
    for s in sessions:
        for r in s["reps"]:
            for k, c in enumerate(centres):
                dist = _metres(c, r["start"])
                if dist is not None and dist <= SAME_HILL:
                    r["hill"] = k
                    break
            else:
                r["hill"] = len(centres) if r["start"][0] is not None else None
                if r["start"][0] is not None:
                    centres.append(r["start"])
    return centres


def _place(name):
    n = name.lower()
    return "Sicily" if "san vito" in n else ("Zurich" if "zurich" in n or "zürich" in n else name.split(" - ")[0])


def hillgrade():
    import random
    hill_s, flat_s = [], []
    for stem in all_runs():
        run = json.loads((RAW / f"{stem}.json").read_text())
        sr = sprint_reps(stem, run)
        if len(sr) < 3:
            continue
        s = {"stem": stem, "date": run["date"], "name": run["name"], "place": _place(run["name"])}
        s["reps"] = hill_session(stem)
        gr = [r["grade"] for r in s["reps"] if r.get("grade") is not None]
        if gr and statistics.median(gr) >= HILL_GRADE:
            hill_s.append(s)
        else:
            # flat comparison: only reps with a pace target from the workout (drills, circuits and strides without
            # a target are left out)
            s["reps"] = [r for r in s["reps"] if r.get("hi") and r["hi"] >= FLAT_SPRINT]
            if len(s["reps"]) < 3:
                continue
            flat_s.append(s)
        s["fade"] = _fade(s["reps"])
        s["effort"] = _effort(s["reps"])
        s["per_step"] = max(len(g) for g in _steps(s["reps"])) if s["reps"] else 0
        import weather as wm
        w = wm.analysis_weather(RAW / "weather", stem) or {}
        t = [(w.get(k) or {}).get("temperature_2m") for k in ("start", "end")]
        t = [x for x in t if x is not None]
        s["air"] = statistics.mean(t) if t else None
    _hills(hill_s)
    pc = lambda x: f"{100 * x:.1f}" if x is not None else ""  # noqa: E731
    out = [f"## Hill sprint sessions ({len(hill_s)}; reps of {SPRINT[0]}–{SPRINT[1]} s)", "",
           "| Date | Place | Session | Hill | Reps | Rep length | Lag s | Grade % (median) | Spread between reps (SD) | "
           "Net rise, lag % | Net rise, no lag % | Watch lap ascent % | Lower half % | Upper half % | Reps in plan band | "
           "Most reps per step | Air °C | Fade % |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for s in hill_s:
        g = [r for r in s["reps"] if r.get("grade") is not None]
        if not g:
            continue
        hills = sorted({r["hill"] for r in g if r.get("hill") is not None})
        med = lambda k: statistics.median([r[k] for r in g if r.get(k) is not None]) if any(r.get(k) is not None for r in g) else None  # noqa: E731,E501
        sd = statistics.stdev([r["grade"] for r in g]) if len(g) > 1 else None
        band = [r for r in g if r.get("lo")]
        inb = sum(r["lo"] <= r["speed"] <= r["hi"] for r in band)
        lens = sorted({round(r["time"]) for r in g})
        s["grade"] = med("grade")
        out.append(f"| {ddmm(s['date'])} | {s['place']} | {s['name'].split(' - ')[-1]} | "
                   f"{','.join(chr(65 + h) for h in hills)} | {len(g)} | {lens[0]}–{lens[-1]} s | {g[0]['lag']} | "
                   f"{pc(s['grade'])} | {pc(sd)} | {pc(med('net_lag'))} | {pc(med('net0'))} | {pc(med('lap_grade'))} | "
                   f"{pc(med('grade_lo'))} | {pc(med('grade_hi'))} | "
                   f"{f'{inb} of {len(band)}' if band else ''} | {s['per_step']} | "
                   f"{f"{s['air']:.0f}" if s['air'] is not None else ''} | {pc(s['fade'])} |")
    # per hill across days
    out += ["", "## Per hill, across days", "", "| Hill | Place | Days | Reps | Grade % (median of reps) | "
            "Day medians, range % | SD between days | SD between reps, same day (pooled) |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    allr = [(s, r) for s in hill_s for r in s["reps"] if r.get("grade") is not None and r.get("hill") is not None]
    for h in sorted({r["hill"] for _, r in allr}):
        rs = [(s, r) for s, r in allr if r["hill"] == h]
        days = {}
        for s, r in rs:
            days.setdefault(s["date"], []).append(r["grade"])
        dm = [statistics.median(v) for v in days.values()]
        within = [x - statistics.mean(v) for v in days.values() if len(v) > 1 for x in v]
        dof = sum(len(v) - 1 for v in days.values() if len(v) > 1)
        pooled = (sum(x * x for x in within) / dof) ** 0.5 if dof else None
        out.append(f"| {chr(65 + h)} | {rs[0][0]['place']} | {len(days)} | {len(rs)} | "
                   f"{pc(statistics.median(r['grade'] for _, r in rs))} | {pc(min(dm))}–{pc(max(dm))} | "
                   f"{pc(statistics.stdev(dm)) if len(dm) > 1 else ''} | {pc(pooled)} |")
    # share of reps in the coach's band
    gs = [r["grade"] for _, r in allr]
    for place in sorted({s["place"] for s, _ in allr}):
        v = [r["grade"] for s, r in allr if s["place"] == place]
        out.append("")
        band = [r for s, r in allr if s["place"] == place and r.get("lo")]
        out.append(f"{place}: {len(v)} reps; below 6 %: {sum(x < .06 for x in v)}; 6–8 %: "
                   f"{sum(.06 <= x <= .08 for x in v)}; above 8 %: {sum(x > .08 for x in v)}; "
                   f"above 10 %: {sum(x > .10 for x in v)}. Reps with a pace target: {len(band)}; in the band: "
                   f"{sum(r['lo'] <= r['speed'] <= r['hi'] for r in band)}; slower: "
                   f"{sum(r['speed'] < r['lo'] for r in band)}; faster: {sum(r['speed'] > r['hi'] for r in band)}; "
                   f"targets {', '.join(sorted({hms(1000 / r['hi']) + '–' + hms(1000 / r['lo']) for r in band}))}")
    out.append(f"All: {len(gs)} reps")
    c7 = cm.cost(0.07)
    out += ["", "Energy cost per metre against 7 % (middle of the coach's 6–8 %), Minetti et al. 2002 (steady running; "
            "a rule of thumb for sprints): " + "; ".join(
                f"{place} {pc(statistics.median(v))} % → {100 * (cm.cost(statistics.median(v)) / c7 - 1):+.0f} %"
                for place in sorted({s['place'] for s, _ in allr})
                for v in [[r['grade'] for s2, r in allr if s2['place'] == place]])]
    # sessions that used two hills: same rep length, speed on the steeper hill against the flatter one
    out += ["", "## Sessions on two hills (same rep length; speed in m/s, rep number in brackets)", "",
            "| Date | Rep length | Flatter hill | Reps | Steeper hill | Reps | Steeper against flatter (means) |",
            "| --- | --- | --- | --- | --- | --- | --- |"]
    hill_grade = {}
    for _, r in allr:
        hill_grade.setdefault(r["hill"], []).append(r["grade"])
    hill_grade = {h: statistics.median(v) for h, v in hill_grade.items()}
    zh = sorted((h for h in hill_grade if any(r["hill"] == h and s["place"] == "Zurich" for s, r in allr)),
                key=lambda h: hill_grade[h])
    if len(zh) == 2:
        g0, g1 = hill_grade[zh[0]], hill_grade[zh[1]]
        out.insert(len(out) - 2, f"Cost model: {pc(g1)} % against {pc(g0)} % costs "
                   f"{100 * (cm.cost(g1) / cm.cost(g0) - 1):+.1f} % per metre.\n")
    for s in hill_s:
        hs = sorted({r.get("hill") for r in s["reps"] if r.get("hill") is not None}, key=lambda h: hill_grade[h])
        if len(hs) != 2:
            continue
        for ln in sorted({round(r["time"]) for r in s["reps"]}):
            a, b = ([(k, r["speed"]) for k, r in enumerate(s["reps"]) if r.get("hill") == h
                     and round(r["time"]) == ln] for h in hs)
            if a and b:
                fmt = lambda v: ", ".join(f"{x:.2f} (#{k + 1})" for k, x in v)  # noqa: E731
                d = statistics.mean(x for _, x in b) / statistics.mean(x for _, x in a) - 1
                out.append(f"| {ddmm(s['date'])} | {ln} s | {chr(65 + hs[0])} | {fmt(a)} | {chr(65 + hs[1])} | "
                           f"{fmt(b)} | {100 * d:+.1f} % |")
    # tests
    rows = [s for s in hill_s if s.get("grade") is not None and s["fade"] is not None]
    x, y = [s["grade"] for s in rows], [s["fade"] for s in rows]
    rho, p = _perm_spearman(x, y)
    out += ["", "## Grade against fade", "", "| Test | n | Result | p |", "| --- | --- | --- | --- |",
            f"| Hill sessions: grade against fade (Spearman) | {len(rows)} | rho {rho:+.2f} | {p:.3f} |"]
    zs = [s for s in rows if s["place"] in ("Zurich", "Sicily")]
    r_, p_ = _perm_spearman([s["grade"] for s in zs], [s["fade"] for s in zs])
    out.append(f"| Zurich and Sicily only: grade against fade (Spearman) | {len(zs)} | rho {r_:+.2f} | {p_:.3f} |")
    loo = [_spearman([s["grade"] for j, s in enumerate(rows) if j != k], [s["fade"] for j, s in enumerate(rows) if j != k])
           for k in range(len(rows))]
    out.append(f"| Same, leaving out one session at a time | {len(rows) - 1} | rho {min(loo):+.2f} to {max(loo):+.2f} | |")
    hf = [s["fade"] for s in hill_s if s["fade"] is not None]
    ff = [s["fade"] for s in flat_s if s["fade"] is not None]
    obs = statistics.median(hf) - statistics.median(ff)
    pool, rnd, hits = hf + ff, random.Random(1), 0
    for _ in range(5000):
        rnd.shuffle(pool)
        hits += abs(statistics.median(pool[:len(hf)]) - statistics.median(pool[len(hf):])) >= abs(obs) - 1e-12
    out.append(f"| Fade, hill sessions against flat sprint sessions (median) | {len(hf)} vs {len(ff)} | "
               f"{pc(statistics.median(hf))} % vs {pc(statistics.median(ff))} % | {(hits + 1) / 5001:.3f} |")
    for lab, key in (("air temperature", "air"), ("most reps per step", "per_step"),
                     ("power % FTP, first third of reps", "effort")):
        v = [s for s in rows if s.get(key) is not None]
        r_, p_ = _perm_spearman([s[key] for s in v], [s["fade"] for s in v])
        out.append(f"| Hill sessions: {lab} against fade (Spearman) | {len(v)} | rho {r_:+.2f} | {p_:.3f} |")
        r_, p_ = _perm_spearman([s[key] for s in v], [s["grade"] for s in v])
        out.append(f"| Hill sessions: {lab} against grade (Spearman) | {len(v)} | rho {r_:+.2f} | {p_:.3f} |")
    for lab, sel in (("steeper half of hill sessions", lambda s: s["grade"] >= statistics.median(x)),
                     ("flatter half", lambda s: s["grade"] < statistics.median(x))):
        v = [s["fade"] for s in rows if sel(s)]
        out.append(f"| Fade, {lab} (median) | {len(v)} | {pc(statistics.median(v))} % | |")
    he = [s["effort"] for s in hill_s if s.get("effort")]
    fe = [s["effort"] for s in flat_s if s.get("effort")]
    allp = [s for s in hill_s + flat_s if s.get("effort") and s["fade"] is not None]
    r_, p_ = _perm_spearman([s["effort"] for s in allp], [s["fade"] for s in allp])
    out += [f"| Power % FTP, first third of reps (median): hill against flat sessions | {len(he)} vs {len(fe)} | "
            f"{100 * statistics.median(he):.0f} % vs {100 * statistics.median(fe):.0f} % | |",
            f"| Hill sessions above FTP (first third of reps) | {len(he)} | {sum(x > 1 for x in he)} | |",
            f"| All sprint sessions: power % FTP against fade (Spearman) | {len(allp)} | rho {r_:+.2f} | {p_:.3f} |"]
    out += ["", "## Effort per hill session", "", "| Date | Hill grade % | Power % FTP, first third | Fade % |",
            "| --- | --- | --- | --- |"]
    out += [f"| {ddmm(s['date'])} | {pc(s.get('grade'))} | {pc(s.get('effort'))[:-2] if s.get('effort') else ''} | "
            f"{pc(s['fade'])} |" for s in hill_s]
    out += ["", "## Flat sprint sessions with a pace target (comparison)", "",
            "| Date | Session | Reps | Rep length | Most reps per step | Target, fast end | Air °C | Fade % |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for s in flat_s:
        lens = sorted({round(r["time"]) for r in s["reps"]})
        out.append(f"| {ddmm(s['date'])} | {s['name']} | {len(s['reps'])} | {lens[0]}–{lens[-1]} s | {s['per_step']} | "
                   f"{hms(1000 / max(r['hi'] for r in s['reps']))} | "
                   f"{f"{s['air']:.0f}" if s['air'] is not None else ''} | {pc(s['fade'])} |")
    # rep-level: within each hill session, does a rep's grade (noise around the hill) track its speed?
    return "\n".join(out) + "\n"


# ---------- rehearsal ----------

UP_PER_PCT = 0.033    # planning: +3.3 % time per 1 % uphill (your Rotseelauf 29.08.2026 climbs, a well-paced race)
DOWN_PER_PCT = 0.018  # -1.8 % per 1 % downhill, at most 10 % faster than flat


def plan_cost(i):
    """Time per metre relative to flat for pacing. Minetti's energy model makes climbs far too slow for planning
    (7 % would be 55 % slower; you held 25 % at the Rotseelauf), so a linear model is used instead."""
    g = 100 * i
    return 1 + UP_PER_PCT * g if g >= 0 else max(0.90, 1 + DOWN_PER_PCT * g)


def parse_time(t):
    parts = [int(x) for x in t.split(":")]
    return sum(v * 60 ** k for k, v in enumerate(reversed(parts)))


def current_lthr():
    """LT HR from the most recent run's file (Garmin auto-detects it, so it moves)."""
    stem = list(all_runs())[-1]
    return ((messages(stem).get("zones_target_mesgs") or [{}])[0]).get("threshold_heart_rate"), stem[:10]


def rehearse(ref, goal, title=None):
    r = load(ref)
    pts = r["pts"]
    lthr, lthr_date = current_lthr()
    goal_s = parse_time(goal)
    n = len(pts)
    eq = [cm.STEP * plan_cost((pts[k + 1][1] - pts[k][1]) / cm.STEP) for k in range(n - 1)]
    sec_per_eq = goal_s / sum(eq)   # plan seconds per flat-equivalent watch metre
    total = pts[-1][0]
    scale = 10000 / total if 9500 < total < 10500 else 1.0  # race courses: the watch distance stands for 10 km
    real = total * scale
    lines = [f"# {title or 'Pacing plan: ' + r['run']['name']}", "",
             f"Even-effort plan for a goal of {hms(goal_s)}, built from your watch file of {ddmm(r['run']['date'])} "
             f"(elevation gain {r['run']['garmin_summary'].get('elevationGain') or 0:.0f} m"
             + (f"; the watch measured {total / 1000:.2f} km, scaled to 10 km" if scale != 1 else "") + "). "
             f"Flat pace {hms(goal_s / (sum(eq) * scale / 1000))} /km. HR caps from your pacing rules with LT HR {lthr}"
             f" (your watch, {ddmm(lthr_date)}).", "", "## Kilometre plan", "",
             "| Km | Gain m | Plan pace | Plan split | 2026 pace | Difference | Note |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    k, cum = 0, 0.0
    while k * 1000 < real - 50:
        a, b = idx(pts, k * 1000 / scale), idx(pts, min((k + 1) * 1000, real) / scale)
        dist = (pts[b][0] - pts[a][0]) * scale / 1000
        plan = sec_per_eq * sum(eq[a:b])
        actual = pts[b][2] - pts[a][2]
        cum += plan
        note = []
        if k == 0:
            note.append("start no faster than this")
        if any(c["start_km"] * 1000 < pts[b][0] and c["start_km"] * 1000 + c["length_m"] > pts[a][0]
               for c in r["climbs"]):
            note.append(f"climb: HR ≤ {round(RULES['climb_peak'] * lthr) if lthr else '?'}")
        if k <= 1 and lthr:
            note.append(f"HR ≤ {round(RULES['early_hr'] * lthr)}")
        lines.append(f"| {k + 1} | {pts[b][1] - pts[a][1]:+.0f} | {hms(plan / dist)} | {hms(cum)} | "
                     f"{hms(actual / dist)} | {(actual - plan) / plan * 100:+.0f} % | {'; '.join(note)} |")
        k += 1
    if r["climbs"]:
        lines += ["", "## Climbs", "", "| Start km | m | Gain m | Grade % | Plan pace | 2026 pace | HR cap |",
                  "| --- | --- | --- | --- | --- | --- | --- |"]
        for c in r["climbs"]:
            a, b = idx(pts, c["start_km"] * 1000), idx(pts, c["start_km"] * 1000 + c["length_m"])
            plan = sec_per_eq * sum(eq[a:b]) / (c["length_m"] * scale / 1000)
            lines.append(f"| {c['start_km']:.2f} | {c['length_m']} | {c['gain_m']} | {c['grade_pct']} | {hms(plan)} | "
                         f"{hms(c['pace_s_per_km'] / scale)} | {round(RULES['climb_peak'] * lthr) if lthr else ''} |")
    lines += ["", "Plan pace = even effort over the course: +3.3 % per 1 % uphill, -1.8 % per 1 % downhill (at most "
              "10 % faster than flat), calibrated on your Rotseelauf 2026 climbs. 2026 pace = your pace that day on the "
              "same stretch. "
              "Difference > 0 = you were slower than the plan, < 0 = faster (spent more than even effort)."]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "autopsy":
        print(autopsy(sys.argv[2]))
    elif cmd == "study":
        print(study())
    elif cmd == "recovery":
        print(recovery())
    elif cmd == "hillgrade":
        print(hillgrade())
    elif cmd == "rehearse":
        print(rehearse(sys.argv[2], sys.argv[3], " ".join(sys.argv[4:]) or None))
    else:
        print(__doc__)
