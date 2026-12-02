"""Six trend analyses over all runs (owner's choice 01.12.2026, "All six"). Prints Markdown for the notes.

  python scripts/trends.py build            decode every run once into scripts/.cache/trends.json (about 3 min)
  python scripts/trends.py heat|durability|dynamics|fitness|climbs|readiness|all
  python scripts/trends.py note             rewrite the generated part of 2-Areas/running/analysis/running-trends.md

Building blocks
- Steady windows: 500 m stretches from 1.5 km on, inside one lap, at even speed (variation under 10 %) and close to
  the speed of the 500 m before, so heart rate has settled. Speed is grade-adjusted with the linear model used for the
  pacing plans (+3.3 % per 1 % uphill, -1.8 % per 1 % downhill, at most 10 % credit).
- Weather per window: Open-Meteo values at the run's start and end, interpolated by time. Solar radiation is used
  once the weather files carry it (weather.py from 01.12.2026; back-filled at the next sync).
- VO2max: Garmin's own estimate, decoded from the undocumented FIT message 140 (field 7 x 3.5 / 65536).
- Step type: from the workout in the FIT file. A "work" step is an active step whose target speed starts above the
  warm-up band; runs without a workout count as aerobic (races as races).
Standard library plus the Garmin FIT SDK; numpy only for the regressions.
"""
import datetime as dt
import json
import math
import pathlib
import random
import re
import statistics as st
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import climbs as cm  # noqa: E402
import run_analysis as ra  # noqa: E402
import weather as wm  # noqa: E402

RAW = ra.RAW
CACHE = pathlib.Path(__file__).parent / ".cache" / "trends.json"
WIN = 500.0
EASY = re.compile(r"lento|\blit\b|rigenerante|easy|fondo|ipossia|cadenza|fat ?max|lipolitico|recovery|recupero", re.I)
LONG_KM = 12.0


# ---------- build ----------

def gap_factor(grade):
    g = 100 * grade
    return 1 + 0.033 * g if g >= 0 else max(0.9, 1 + 0.018 * g)


def vo2max(m):
    v = ((m.get("140") or m.get(140) or [{}])[0]).get(7)
    return round(v * 3.5 / 65536, 1) if v else None


def step_kinds(m, name=""):
    """wkt_step_index -> work | easy | recovery | rest | warmup | cooldown. Without a warm-up band to compare with,
    an active step is easy when the run's name says so."""
    steps = m.get("workout_step_mesgs") or []
    warm = [s.get("custom_target_value_high") for s in steps if str(s.get("intensity")) == "warmup"]
    easy_hi = max([w for w in warm if w] or [0])
    out = {}
    for s in steps:
        i, kind = s.get("message_index"), str(s.get("intensity"))
        if kind == "active":
            lo = s.get("custom_target_value_low")
            if easy_hi:
                kind = "work" if lo and lo > easy_hi * 1.02 else "easy"
            else:
                kind = "easy" if EASY.search(name) or not lo else "work"
        out[i] = kind
    return out


def lap_spans(m, t0, name=""):
    kinds = step_kinds(m, name)
    spans = []
    for lap in m.get("lap_mesgs") or []:
        s = lap.get("start_time")
        s = s.timestamp() if hasattr(s, "timestamp") else s
        e = s + (lap.get("total_elapsed_time") or 0)
        k = kinds.get(lap.get("wkt_step_index"))
        if k is None:
            k = {"active": "easy"}.get(str(lap.get("intensity")), str(lap.get("intensity")))
            if not kinds:
                k = "free"
        spans.append((s, e, k))
    return spans


def lap_of(spans, t):
    for i, (s, e, k) in enumerate(spans):
        if s <= t < e:
            return i, k
    return None, None


def build():
    W = ra._wellness_days()
    runs, wins, climbs = [], [], []
    files = sorted(f for f in RAW.glob("*.json") if "-climbs" not in f.stem)
    load_by_date = {}
    for f in files:
        r = json.loads(f.read_text())
        load_by_date[r["date"]] = load_by_date.get(r["date"], 0) + (r["garmin_summary"].get("activityTrainingLoad") or 0)
    for n, f in enumerate(files):
        try:
            m = ra.messages(f.stem)
        except Exception as exc:
            print(f"{f.stem}: {exc}", file=sys.stderr)
            continue
        run = json.loads(f.read_text())
        g = run["garmin_summary"]
        rec = [x for x in (m.get("record_mesgs") or []) if x.get("timestamp") is not None]
        if len(rec) < 60:
            continue
        lthr = ((m.get("zones_target_mesgs") or [{}])[0]).get("threshold_heart_rate")
        wf = wm.analysis_weather_file(RAW / "weather", f.stem)
        w = json.loads(wf.read_text()) if wf else {}
        ws, we = w.get("start") or {}, w.get("end") or {}
        T0, T1 = rec[0]["timestamp"].timestamp(), rec[-1]["timestamp"].timestamp()
        spans = lap_spans(m, T0, run["name"])
        race = ra.is_race(run)
        has_work = any(k == "work" for _, _, k in spans)
        kind = "race" if race else ("quality" if has_work else ("easy" if EASY.search(run["name"]) else "aerobic"))
        day = W.get(run["date"], {})
        hv = day.get("hrv") or {}
        d0 = dt.date.fromisoformat(run["date"])
        l7 = sum(load_by_date.get((d0 - dt.timedelta(days=i)).isoformat(), 0) for i in range(1, 8))
        l28 = sum(load_by_date.get((d0 - dt.timedelta(days=i)).isoformat(), 0) for i in range(1, 29))
        bb = (day.get("body_battery") or {}).get("bodyBatteryValuesArray") or []
        before = [v for t, v in bb if g.get("beginTimestamp") and t <= g["beginTimestamp"] and v is not None]
        hrv7 = [((W.get((d0 - dt.timedelta(days=i)).isoformat(), {}).get("hrv") or {}).get("lastNightAvg"))
                for i in range(1, 8)]
        hrv7 = [x for x in hrv7 if x]
        R = {"stem": f.stem, "date": run["date"], "name": run["name"], "kind": kind, "race": race,
             "km": (g.get("distance") or 0) / 1000, "dur_s": g.get("duration"), "lthr": lthr, "vo2max": vo2max(m),
             "avg_hr": g.get("averageHR"), "load": g.get("activityTrainingLoad"), "gain": g.get("elevationGain"),
             "air": ws.get("temperature_2m"), "td": ws.get("dew_point_2m"), "air_end": we.get("temperature_2m"),
             "sun": ws.get("shortwave_radiation"), "sun_end": we.get("shortwave_radiation"),
             "watch": w.get("watch"), "start_h": int(run["start_local"][11:13]),
             "hrv": hv.get("lastNightAvg"), "hrv7": st.mean(hrv7) if len(hrv7) >= 4 else None,
             "hrv_status": hv.get("status"),
             "rhr": ((day.get("daily") or {}).get("heartRate") or {}).get("restingValue"),
             "sleep_h": ((day.get("sleep") or {}).get("sleepTimeSeconds") or 0) / 3600 or None,
             "sleep_score": (((day.get("sleep") or {}).get("sleepScores") or {}).get("overall") or {}).get("value"),
             "bb": before[-1] if before else None, "load7": l7, "load28": l28}
        runs.append(R)
        # resampled points with dynamics
        pts = []
        for x in rec:
            d = x.get("distance")
            if d is None:
                continue
            pts.append((float(d), x.get("enhanced_altitude", x.get("altitude")), x["timestamp"].timestamp(),
                        x.get("heart_rate"), x.get("enhanced_speed", x.get("speed")), x.get("stance_time"),
                        x.get("vertical_oscillation"), x.get("cadence"), x.get("step_length"), x.get("temperature")))
        if not pts:
            continue
        end_d = pts[-1][0]
        j = 0
        d = 1500.0
        prev_speed = None
        while d + WIN <= end_d - 200:
            seg = [p for p in pts[j:] if d <= p[0] < d + WIN]
            # advance j
            while j < len(pts) and pts[j][0] < d:
                j += 1
            if len(seg) < 20 or seg[-1][2] <= seg[0][2]:
                d += WIN
                prev_speed = None
                continue
            ta, tb = seg[0][2], seg[-1][2]
            la, ka = lap_of(spans, ta)
            lb, _ = lap_of(spans, tb)
            sp = [p[4] for p in seg if p[4]]
            speed = (seg[-1][0] - seg[0][0]) / (tb - ta)
            cv = st.pstdev(sp) / st.mean(sp) if len(sp) > 5 and st.mean(sp) > 0 else 1
            alts = [p[1] for p in seg if p[1] is not None]
            grade = (alts[-1] - alts[0]) / WIN if len(alts) > 2 else 0
            hrs = [p[3] for p in seg if p[3]]
            frac = ((ta + tb) / 2 - T0) / max(1, T1 - T0)
            def lerp(a, b):
                return None if a is None or b is None else a + frac * (b - a)
            def mean(i):
                v = [p[i] for p in seg if p[i]]
                return round(st.mean(v), 2) if v else None
            steady = (la is not None and la == lb and cv < 0.10 and prev_speed is not None
                      and abs(speed / prev_speed - 1) < 0.08 and speed > 2.0 and len(hrs) > 10)
            wins.append({"stem": f.stem, "d_km": round(d / 1000, 2), "frac": round(frac, 3), "t_min": round((ta - T0) / 60, 1),
                         "kind": ka, "steady": steady, "speed": round(speed, 3),
                         "gap_speed": round(speed * gap_factor(grade), 3), "grade": round(grade, 4),
                         "hr": round(st.mean(hrs), 1) if hrs else None,
                         "air": lerp(ws.get("temperature_2m"), we.get("temperature_2m")),
                         "td": lerp(ws.get("dew_point_2m"), we.get("dew_point_2m")),
                         "sun": lerp(ws.get("shortwave_radiation"), we.get("shortwave_radiation")),
                         "wind": lerp(ws.get("wind_speed_10m"), we.get("wind_speed_10m")),
                         "watch_t": mean(9), "gct": mean(5), "vo": mean(6), "cad": mean(7), "step": mean(8)})
            prev_speed = speed
            d += WIN
        # climbs with step type
        if lthr:
            a = cm.analyse(rec, lthr)
            cm.gate_flags(a["climbs"], m.get("lap_mesgs") or [])
            for c in a["climbs"]:
                t = next((p[2] for p in pts if p[0] >= c["start_km"] * 1000), None)
                _, k = lap_of(spans, t) if t else (None, None)
                climbs.append({"stem": f.stem, "date": run["date"], "kind": kind, "step": k, "warmup": c["warmup"],
                               "start_km": c["start_km"], "gain": c["gain_m"], "len": c["length_m"],
                               "time_s": c["time_s"], "hr_max_lt": c["hr_max"] / lthr if c.get("hr_max") else None,
                               "blown": cm.blown(c)})
        if n % 50 == 0:
            print(f"{n}/{len(files)}", file=sys.stderr)
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps({"runs": runs, "wins": wins, "climbs": climbs}))
    print(f"{len(runs)} runs, {len(wins)} windows, {len(climbs)} climbs")


def data():
    d = json.loads(CACHE.read_text())
    return d["runs"], d["wins"], d["climbs"]


# ---------- helpers ----------

def ols(X, y):
    import numpy as np
    X, y = np.array(X, float), np.array(y, float)
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return b


def boot(rows, fit, groups, n=200, seed=1):
    """Run-level (cluster) bootstrap: 90 % interval for each coefficient."""
    rnd = random.Random(seed)
    keys = sorted(set(groups))
    by = {}
    for r, gk in zip(rows, groups):
        by.setdefault(gk, []).append(r)
    est = []
    for _ in range(n):
        smp = [r for k in (rnd.choice(keys) for _ in keys) for r in by[k]]
        est.append(fit(smp))
    out = []
    for i in range(len(est[0])):
        v = sorted(e[i] for e in est)
        out.append((v[int(0.05 * n)], v[int(0.95 * n) - 1]))
    return out


def ddmm(d):
    return ra.ddmm(d)


def pace(speed):
    s = 1000 / speed
    return f"{int(s // 60)}:{int(round(s % 60)):02d}"


def runs_by_stem(runs):
    return {r["stem"]: r for r in runs}


# ---------- 1. heat cost ----------

BLOCK_DAYS = 21  # fitness is held constant within 3-week blocks, so summer fitness cannot pass for heat tolerance
REF = (15.0, 8.0)  # reference day: 15 °C air, dew point 8 °C


def _block(r):
    return (dt.date.fromisoformat(r["date"]) - dt.date(2024, 7, 1)).days // BLOCK_DAYS


def model_rows(runs, wins, kinds=("easy", "free", "warmup", "cooldown", "work")):
    R = runs_by_stem(runs)
    use = [w for w in wins if w["steady"] and w["hr"] and w["td"] is not None and w["air"] is not None
           and w["kind"] in kinds and not R[w["stem"]]["race"]]
    sun_ok = sum(1 for w in use if w["sun"] is not None) > 0.8 * len(use)
    return R, use, sun_ok


def fit_model(R, use, sun_ok, time_terms=True):
    """HR ~ 3-week block + speed + speed² + [minutes] + dew point above 10 + air + [heat x hours] (+ sun).
    Returns (coefficients of the shared terms, block intercepts, design function)."""
    blocks = sorted({_block(R[w["stem"]]) for w in use})
    ix = {b: i for i, b in enumerate(blocks)}
    def shared(w, t=None):
        s = w["gap_speed"]
        t = w["t_min"] if t is None else t
        x = [s, s * s, max(0, w["td"] - 10), w["air"]]
        if time_terms:
            x += [t, max(0, w["air"] - 15) * t / 60]
        if sun_ok:
            x.append((w["sun"] or 0) / 100)
        return x
    def design(w):
        d = [0] * len(blocks)
        d[ix[_block(R[w["stem"]])]] = 1
        return d + shared(w)
    b = list(ols([design(w) for w in use], [w["hr"] for w in use]))
    k = len(blocks)
    return b[k:], dict(zip(blocks, b[:k])), shared


def heat(runs, wins, _c):
    R, use, sun_ok = model_rows(runs, wins)
    names = ["speed", "speed²", "bpm per °C dew point above 10", "bpm per °C air (at the start)", "bpm per minute running",
             "extra bpm per hour per °C above 15"] + (["bpm per 100 W/m² sun"] if sun_ok else [])
    fit = lambda rows: fit_model(R, rows, sun_ok)[0]  # noqa: E731
    b = fit(use)
    smp = boot(use, lambda rows: fit(rows), [w["stem"] for w in use], n=150)
    out = ["### Heat cost model", "",
           f"Heart rate in {len(use)} steady 500 m stretches from {len({w['stem'] for w in use})} runs (races and recovery "
           "jogs left out), explained by grade-adjusted speed, minutes into the run, dew point above 10 °C, air "
           "temperature, and heat building up over time (°C above 15 x hours)" + (", plus solar radiation" if sun_ok else "") +
           ". Fitness is held constant within 3-week blocks, so the effect comes from day-to-day weather changes, not from "
           "being fitter in summer. 90 % intervals from resampling whole runs.", "",
           "| Term | Effect | 90 % interval |", "| --- | --- | --- |"]
    for i in range(2, len(b)):
        out.append(f"| {names[i]} | {b[i]:+.2f} | {smp[i][0]:+.2f} to {smp[i][1]:+.2f} |")
    s0 = 1000 / 300  # 5:00/km
    slope = b[0] + 2 * b[1] * s0  # bpm per m/s at 5:00/km
    def extra(bb, air, td, mins):
        return (bb[2] * (max(0, td - 10) - max(0, REF[1] - 10)) + bb[3] * (air - REF[0])
                + bb[4] * 0 + bb[5] * (max(0, air - 15) - max(0, REF[0] - 15)) * mins / 60)
    out += ["", f"Extra heart rate at minute 45 (the end of a 10K) against a 15 °C day with dew point 8 °C, at the same "
            f"pace, and what holding the same HR costs instead (at 5:00/km, {slope:.0f} bpm per m/s):", "",
            "| Day | Extra HR at 45 min | Same HR costs |", "| --- | --- | --- |"]
    for lab, air, td in (("Cold: 5 °C, dew point 0", 5, 0), ("Zurich summer evening: 20 °C, dew point 12", 20, 12),
                         ("Lenzburg 30.05.2026: 28 °C, dew point 8", 28, 8), ("Sicily: 24 °C, dew point 20", 24, 20),
                         ("Hot and humid: 30 °C, dew point 20", 30, 20)):
        dh = extra(b, air, td, 45)
        secs = 1000 / (s0 - dh / slope) - 300
        out.append(f"| {lab} | {dh:+.1f} bpm | {secs:+.0f} s/km |")
    if not sun_ok:
        out += ["", "Solar radiation is not in the weather files yet; the next sync back-fills it, then this model adds it."]
    pr = [r for r in runs if r["watch"] and r["air_end"] is not None]
    bw = ols([[1, r["air_end"]] for r in pr], [r["watch"]["end_c"] - r["air_end"] for r in pr])
    for r in pr:
        r["skin_excess"] = (r["watch"]["end_c"] - r["air_end"]) - (bw[0] + bw[1] * r["air_end"])
    day = [r["skin_excess"] for r in pr if 10 <= r["start_h"] < 17]
    oth = [r["skin_excess"] for r in pr if not 10 <= r["start_h"] < 17]
    out += ["", f"Watch signal: after removing the effect of air temperature, the wrist reads {st.mean(day):+.1f} °C on "
            f"daytime runs (10–17 h, {len(day)} runs) and {st.mean(oth):+.1f} °C on early or late runs ({len(oth)})."]
    return "\n".join(out), b


# ---------- 2. durability ----------

def durability(runs, wins, _c):
    """Heart-rate drift in long runs, net of speed, weather and fitness: last third against first third."""
    R, use, sun_ok = model_rows(runs, wins)
    b, blk, shared = fit_model(R, use, sun_ok, time_terms=False)
    by = {}
    for w in use:
        by.setdefault(w["stem"], []).append(w["hr"] - blk[_block(R[w["stem"]])] - sum(a * c for a, c in zip(b, shared(w))))
        by[w["stem"] + "#f"] = by.get(w["stem"] + "#f", []) + [w["frac"]]
    rows = []
    for stem in {w["stem"] for w in use}:
        r = R[stem]
        if r["km"] < LONG_KM:
            continue
        res, fr = by[stem], by[stem + "#f"]
        a = [x for x, f in zip(res, fr) if f < 1 / 3]
        z = [x for x, f in zip(res, fr) if f >= 2 / 3]
        if len(a) < 2 or len(z) < 2:
            continue
        rows.append({"date": r["date"], "name": r["name"], "km": r["km"], "drift": st.mean(z) - st.mean(a),
                     "air": r["air"], "td": r["td"], "gain": r["gain"]})
    rows.sort(key=lambda x: x["date"])
    out = ["### Long-run durability", "",
           f"Heart-rate drift in {len(rows)} long runs (12 km or more, races left out): average HR in the last third "
           "against the first third, at equal grade-adjusted speed, net of weather and of your fitness at the time "
           "(steady stretches only, work blocks included). Lower is more durable; a well-trained aerobic base drifts "
           "under about 5 bpm.", "",
           "| Date | Run | km | Climb m | Drift | Air / dew point °C |", "| --- | --- | --- | --- | --- | --- |"]
    for x in rows:
        out.append(f"| {ddmm(x['date'])} | {x['name'].split(' - ', 1)[-1][:26]} | {x['km']:.1f} | {x['gain'] or 0:.0f} | "
                   f"{x['drift']:+.1f} bpm | {'' if x['air'] is None else round(x['air'])} / {'' if x['td'] is None else round(x['td'])} |")
    out.append("")
    for y in sorted({x["date"][:4] for x in rows}):
        v = [x["drift"] for x in rows if x["date"].startswith(y)]
        out.append(f"- {y}: median {st.median(v):+.1f} bpm over {len(v)} runs.")
    hilly = [x["drift"] for x in rows if (x["gain"] or 0) >= 140]
    flat = [x["drift"] for x in rows if (x["gain"] or 0) < 140]
    warm = [x["drift"] for x in rows if (x["air"] or 0) >= 22]
    cool = [x["drift"] for x in rows if x["air"] is not None and x["air"] < 22]
    if hilly and flat:
        out.append(f"- 140 m of climbing or more: median {st.median(hilly):+.1f} bpm ({len(hilly)} runs); less: {st.median(flat):+.1f} bpm ({len(flat)}).")
    if warm and cool:
        out.append(f"- 22 °C or warmer at the start: median {st.median(warm):+.1f} bpm ({len(warm)} runs); cooler: {st.median(cool):+.1f} bpm ({len(cool)}).")
    return "\n".join(out), rows


# ---------- 3. running dynamics ----------

def dynamics(runs, wins, climbs):
    R = runs_by_stem(runs)
    by = {}
    for w in wins:
        if w["gct"] and w["cad"] and w["speed"] > 2:
            by.setdefault(w["stem"], []).append(w)
    out = ["### Running-dynamics fatigue signature", "",
           "Ground contact time (GCT), vertical oscillation (VO), cadence and step length late in a run against early on. "
           "GCT shortens with speed, so each run gets its own GCT-against-speed line and the late change is the "
           "residual at equal speed.", ""]
    def resid(ws, key):
        X = [[1, w["speed"]] for w in ws]
        b = ols(X, [w[key] for w in ws])
        return [w[key] - (b[0] + b[1] * w["speed"]) for w in ws]
    def sig(stem, early=(1.5, 4.0), late_km=2.0):
        ws = sorted(by.get(stem, []), key=lambda w: w["d_km"])
        if len(ws) < 8:
            return None
        end = ws[-1]["d_km"]
        res = {k: resid(ws, k) for k in ("gct", "vo", "cad", "step")}
        e = [i for i, w in enumerate(ws) if early[0] <= w["d_km"] < early[1]]
        l = [i for i, w in enumerate(ws) if w["d_km"] >= end - late_km]  # noqa: E741
        if not e or not l:
            return None
        sp = st.mean(ws[i]["speed"] for i in l) / st.mean(ws[i]["speed"] for i in e) - 1
        return {k: st.mean(res[k][i] for i in l) - st.mean(res[k][i] for i in e) for k in res} | {"speed": sp}
    out += ["Races: change from km 1.5–4 to the last 2 km, at equal speed.", "",
            "| Race | Speed | GCT | VO | Cadence | Step length |", "| --- | --- | --- | --- | --- | --- |"]
    race_rows = []
    for r in sorted((r for r in runs if r["race"] and r["km"] >= 9), key=lambda r: r["date"]):
        s = sig(r["stem"])
        if not s:
            continue
        race_rows.append((r, s))
        out.append(f"| {ddmm(r['date'])} {r['name'].split(' - ', 1)[-1][:22]} | {100 * s['speed']:+.0f} % | "
                   f"{s['gct']:+.0f} ms | {s['vo']:+.1f} mm | {s['cad']:+.1f} spm | {s['step']:+.0f} mm |")
    longs = []
    for r in runs:
        if r["race"] or r["km"] < LONG_KM:
            continue
        s = sig(r["stem"], late_km=3.0)
        if s:
            longs.append((r, s))
    if longs:
        g = [s["gct"] for _, s in longs]
        out += ["", f"Long runs (12 km or more, {len(longs)}): GCT at equal speed changes by a median {st.median(g):+.1f} ms "
                f"in the last 3 km; {sum(1 for x in g if x > 5)} runs rise by more than 5 ms."]
        for y in sorted({r['date'][:4] for r, _ in longs}):
            v = [s["gct"] for r, s in longs if r["date"].startswith(y)]
            out.append(f"- {y}: median {st.median(v):+.1f} ms over {len(v)} runs.")
    # after hard climbs: 1 km after vs 1 km before, same speed residual
    after = []
    for c in climbs:
        if c["warmup"] or not c["hr_max_lt"] or c["hr_max_lt"] < 0.97:
            continue
        ws = sorted(by.get(c["stem"], []), key=lambda w: w["d_km"])
        if len(ws) < 8:
            continue
        res = resid(ws, "gct")
        end_km = c["start_km"] + c["len"] / 1000
        bef = [res[i] for i, w in enumerate(ws) if c["start_km"] - 1.0 <= w["d_km"] < c["start_km"] - 0.0001 and w["grade"] < 0.02]
        aft = [res[i] for i, w in enumerate(ws) if end_km <= w["d_km"] < end_km + 1.0 and w["grade"] < 0.02]
        if bef and aft:
            after.append((st.mean(aft) - st.mean(bef), c["blown"]))
    if after:
        bl = [a for a, b in after if b]
        ok = [a for a, b in after if not b]
        out += ["", f"After climbs at 97 % LT or more ({len(after)} with flat ground either side): GCT at equal speed "
                f"changes by a median {st.median([a for a, _ in after]):+.1f} ms in the km after"
                + (f"; {st.median(bl):+.1f} ms where the climb was flagged as a blow-up ({len(bl)}), {st.median(ok):+.1f} ms where not ({len(ok)})." if bl and ok else ".")]
    return "\n".join(out), race_rows


# ---------- 4. fitness: VO2max and LT HR ----------

def vdot(dist_m, secs):
    """Daniels and Gilbert VDOT from a race result."""
    t = secs / 60
    v = dist_m / t
    vo2 = -4.60 + 0.182258 * v + 0.000104 * v * v
    pct = 0.8 + 0.1894393 * math.exp(-0.012778 * t) + 0.2989558 * math.exp(-0.1932605 * t)
    return vo2 / pct


def fitness(runs, _w, _c):
    out = ["### VO2max and LT HR against races", "",
           "Garmin's VO2max and lactate threshold HR as the watch stored them in each run, by month (last value), and "
           "each race's VDOT (Daniels' fitness score from the result, on the same scale as VO2max).", "",
           "| Month | VO2max | LT HR | Runs |", "| --- | --- | --- | --- |"]
    by = {}
    for r in sorted(runs, key=lambda r: r["date"]):
        by.setdefault(r["date"][:7], []).append(r)
    for mth, rs in by.items():
        v = [r["vo2max"] for r in rs if r["vo2max"]]
        lt = [r["lthr"] for r in rs if r["lthr"]]
        out.append(f"| {mth[5:]}.{mth[:4]} | {v[-1] if v else ''} | {lt[-1] if lt else ''} | {len(rs)} |")
    out += ["", "| Race | Time | VDOT from result | Watch VO2max | Gap | Avg HR / LT HR |", "| --- | --- | --- | --- | --- | --- |"]
    rows = []
    for r in sorted((r for r in runs if r["race"] and r["km"] >= 9), key=lambda r: r["date"]):
        vd = vdot(10000, (r["dur_s"] or 0) * 10 / r["km"])  # scaled to 10 km
        rows.append((r, vd))
        out.append(f"| {ddmm(r['date'])} {r['name'].split(' - ', 1)[-1][:22]} | {ra.hms(r['dur_s'])} | {vd:.1f} | "
                   f"{r['vo2max']} | {vd - (r['vo2max'] or 0):+.1f} | {r['avg_hr']:.0f} / {r['lthr']} = {r['avg_hr'] / r['lthr']:.2f} |")
    if rows:
        g = [vd - r["vo2max"] for r, vd in rows if r["vo2max"]]
        out += ["", f"Your 10K results sit a median {st.median(g):+.1f} points from the watch's VO2max "
                f"(range {min(g):+.1f} to {max(g):+.1f}). A race time predicted from the watch alone is off by that much."]
        # what VO2max predicts: invert VDOT for 10 km
        cur = next((r for r in sorted(runs, key=lambda r: r["date"], reverse=True) if r["vo2max"]), None)
        if cur:
            target = cur["vo2max"] + st.median(g)
            lo, hi = 1800, 4200
            for _ in range(50):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if vdot(10000, mid) > target else (lo, mid)
            out.append(f"Current watch VO2max {cur['vo2max']} ({ddmm(cur['date'])}) plus your usual gap gives a 10K of about {ra.hms(mid)} on a flat, cool course.")
    return "\n".join(out), rows


# ---------- 5. climb-effort tracker ----------

def climbtrack(runs, _w, climbs):
    cl = [c for c in climbs if not c["warmup"] and c["hr_max_lt"] and c["kind"] != "race"]
    def planned(c):
        return c["step"] in ("work", "active")
    out = ["### Climb-effort tracker", "",
           "Climbs reaching 95 % of LT HR or more, outside races and the first km. Planned = inside a work step of the "
           "coach's workout (target faster than the warm-up band). Added = in a warm-up, cool-down, easy step or a run "
           "without a workout. Climbs in the recovery between reps are counted apart: there HR is often still high from "
           "the rep before.", "",
           "| Where in the run | Climbs | Hard (≥ 95 % LT) | Hard, planned | Hard, added | Share added |",
           "| --- | --- | --- | --- | --- | --- |"]
    groups = {"warm-up and cool-down": ("warmup", "cooldown"), "easy steps and free runs": ("easy", "free", None),
              "recovery between reps": ("recovery", "rest"), "work steps": ("work", "active")}
    for k, steps in groups.items():
        v = [c for c in cl if c["step"] in steps]
        h = [c for c in v if c["hr_max_lt"] >= 0.95]
        p = [c for c in h if planned(c)]
        out.append(f"| {k} | {len(v)} | {len(h)} | {len(p)} | {len(h) - len(p)} | {100 * (len(h) - len(p)) / max(1, len(v)):.0f} % |")
    out += ["", "Added hard climbs per month (and the minutes spent on them), last 12 months with any:", "", "| Month | Added hard climbs | Minutes |",
            "| --- | --- | --- |"]
    by = {}
    for c in cl:
        if c["hr_max_lt"] >= 0.95 and c["step"] in ("warmup", "cooldown", "easy", "free", None):
            m = c["date"][:7]
            n, s = by.get(m, (0, 0))
            by[m] = (n + 1, s + c["time_s"])
    for m in sorted(by)[-12:]:
        out.append(f"| {m[5:]}.{m[:4]} | {by[m][0]} | {by[m][1] / 60:.0f} |")
    # next-48h quality after long runs with added hard climbs
    return "\n".join(out), None


# ---------- 6. readiness ----------

def readiness(runs, wins, _c):
    """Session quality = HR in work stretches against what the heat model expects (speed, weather, minute of the run),
    with fitness held at its 3-week-block level: lower = better than your current form."""
    R, use, sun_ok = model_rows(runs, wins)
    b, blk, shared = fit_model(R, use, sun_ok)
    res = {}
    for w in use:
        if w["kind"] != "work":
            continue
        res.setdefault(w["stem"], []).append(w["hr"] - blk[_block(R[w["stem"]])] - sum(a * c for a, c in zip(b, shared(w))))
    rows = []
    for stem, v in res.items():
        if len(v) < 3 or abs(st.median(v)) > 20:  # a dropped or wild HR signal, not a good or bad day
            continue
        rows.append((st.median(v), R[stem]))
    rows.sort(key=lambda x: x[0])
    q = max(1, len(rows) // 5)
    best, worst = rows[:q], rows[-q:]
    def summ(grp, key, f=lambda x: x):
        v = [f(r) for _, r in grp if f(r) is not None]
        return (st.median(v), len(v)) if v else (None, 0)
    items = [("HRV vs own 7-day average", lambda r: (r["hrv"] / r["hrv7"] - 1) * 100 if r["hrv"] and r["hrv7"] else None, "%+.0f %%"),
             ("Resting HR", lambda r: r["rhr"], "%.0f"),
             ("Sleep, hours", lambda r: r["sleep_h"], "%.1f"),
             ("Sleep score", lambda r: r["sleep_score"], "%.0f"),
             ("Body Battery at the start", lambda r: r["bb"], "%.0f"),
             ("Training load, 7 days before", lambda r: r["load7"], "%.0f"),
             ("Acute:chronic load (7 d / 28 d x 4)", lambda r: r["load7"] / (r["load28"] / 4) if r["load28"] else None, "%.2f")]
    out = ["### Load and readiness before your best and worst sessions", "",
           f"Session quality = average HR in the work stretches against what the heat model expects for that speed, "
           f"weather and minute of the run, at your fitness of the same 3 weeks (lower = better). {len(rows)} quality "
           f"sessions; best and worst fifth ({q} each) compared.", "",
           "| Before the session | Best fifth | Worst fifth |", "| --- | --- | --- |"]
    for lab, f, fmt in items:
        a, na = summ(best, lab, f)
        c, nc = summ(worst, lab, f)
        out.append(f"| {lab} | {'' if a is None else fmt % a} ({na}) | {'' if c is None else fmt % c} ({nc}) |")
    out += ["", f"Best: " + ", ".join(f"{ddmm(r['date'])} {r['name'].split(' - ', 1)[-1][:16]} ({v:+.1f} bpm)" for v, r in best[:5]),
            "", f"Worst: " + ", ".join(f"{ddmm(r['date'])} {r['name'].split(' - ', 1)[-1][:16]} ({v:+.1f} bpm)" for v, r in worst[-5:])]
    return "\n".join(out), rows


NOTE = pathlib.Path(__file__).resolve().parent.parent / "2-Areas" / "running" / "analysis" / "running-trends.md"
START, END = "<!-- trends:start (written by scripts/trends.py; do not edit by hand) -->", "<!-- trends:end -->"


def write_note(runs, wins, climbs):
    """Replace the generated part of running-trends.md (between the markers) and its updated: date."""
    fns = (heat, durability, dynamics, fitness, climbtrack, readiness)
    parts = [re.sub(r"^### ", "## ", f(runs, wins, climbs)[0], flags=re.M) for f in fns]
    t = NOTE.read_text()
    a, b = t.index(START) + len(START), t.index(END)
    t = t[:a] + "\n" + "\n\n".join(parts) + "\n" + t[b:]
    t = re.sub(r"^updated: .*$", f"updated: {dt.date.today().isoformat()}", t, count=1, flags=re.M)
    NOTE.write_text(t)
    print(f"Wrote {NOTE}")


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "all"
    if cmd == "build":
        return build()
    if cmd == "note":
        return write_note(*data())
    runs, wins, climbs = data()
    fns = {"heat": heat, "durability": durability, "dynamics": dynamics, "fitness": fitness, "climbs": climbtrack,
           "readiness": readiness}
    for k in (fns if cmd == "all" else [cmd]):
        print(fns[k](runs, wins, climbs)[0])
        print()


if __name__ == "__main__":
    main(sys.argv)
