"""Climb and hill-rep detection with grade-adjusted pace (GAP) from FIT record messages. Standard library only.

GAP uses the energy cost of running by gradient from Minetti et al. (2002), J Appl Physiol 93:1039-1046:
C(i) = 155.4i^5 - 30.4i^4 - 43.3i^3 + 46.3i^2 + 19.5i + 3.6 (J/kg/m), i = gradient as a fraction.
A stretch's flat-equivalent distance is its distance x C(i)/C(0); GAP = time / flat-equivalent distance.

Detection (version 3, 01.12.2026): altitude resampled every 10 m and smoothed over 30 m; stretches whose 50 m
gradient is at least 2.5 % are joined across gaps of up to 100 m that drop no more than 2 m, then trimmed to run
from their lowest to their highest point. A hill rep is shorter than 200 m, gains at least 5 m and averages at
least 6 %; a climb gains at least 10 m and averages at least 3 %.

Blow-up flags per climb: faded = GAP in the last third > 15 % slower than in the first third; slowed after = pace
in the 500 m after > 15 % slower than in the 500 m before (descents counted as flat in both); faded later = pace
over the 2 km after > 8 % slower than over the 1 km before (descents as flat); stopped = below 1.5 m/s for 10 s
in the climb or the 500 m after; over threshold = HR reached the lactate threshold HR the watch stored in the
file. Climbs starting in the first km are warm-up and get no flags. Flags that a planned change of effort in the
workout explains (e.g. a recovery lap after the climb) are cleared with the laps: see gate_flags.
"""

VERSION = 3          # bump when detection or flags change; raw files record it
STEP = 10.0          # resampling interval, m
SMOOTH = 30.0        # altitude smoothing window, m
GRADE_WIN = 50.0     # window for the local gradient, m
MASK_GRADE = 0.025   # stretches at least this steep form candidate climbs
MERGE_GAP = 100.0    # flatter gaps up to this length ...
MERGE_DROP = 2.0     # ... that drop no more than this do not end a climb
MIN_GRADE = 0.03     # a climb averages at least 3 % ...
MIN_GAIN = 10.0      # ... and gains at least 10 m
REP_MAX_LEN = 200.0  # a hill rep is shorter than 200 m ...
REP_MIN_GAIN = 5.0   # ... gains at least 5 m ...
REP_MIN_GRADE = 0.06 # ... at 6 % or more
AFTER = 500.0        # distance compared before and after the climb for slowed after
LATER_BEFORE = 1000.0  # faded later: 1 km before the climb ...
LATER_AFTER = 2000.0   # ... against the 2 km after it
LATER_FADE = 0.08      # more than 8 % slower counts as faded later
WARMUP = 1000.0      # climbs starting within the first km are warm-up, not flagged
FADE = 0.15          # more than 15 % slower counts as a fade or slowdown
STOP_SPEED = 1.5     # m/s; below this for STOP_SECS counts as a stop or walk
STOP_SECS = 10


def cost(i):
    i = max(-0.45, min(0.45, i))
    return 155.4 * i**5 - 30.4 * i**4 - 43.3 * i**3 + 46.3 * i**2 + 19.5 * i + 3.6


def _resample(records):
    pts = []
    for r in records:
        d = r.get("distance")
        a = r.get("enhanced_altitude", r.get("altitude"))
        t = r.get("timestamp")
        if d is None or a is None or t is None:
            continue
        pts.append((float(d), float(a), t.timestamp() if hasattr(t, "timestamp") else float(t),
                    r.get("heart_rate"), r.get("enhanced_speed", r.get("speed"))))
    if len(pts) < 10:
        return []
    out, j = [], 0
    d = pts[0][0]
    while d <= pts[-1][0]:
        while j < len(pts) - 2 and pts[j + 1][0] < d:
            j += 1
        (d0, a0, t0, h0, _), (d1, a1, t1, h1, _) = pts[j], pts[j + 1]
        f = 0 if d1 == d0 else (d - d0) / (d1 - d0)
        hr = h0 if h1 is None else (h1 if h0 is None else h0 + f * (h1 - h0))
        out.append([d, a0 + f * (a1 - a0), t0 + f * (t1 - t0), hr])
        d += STEP
    k = max(1, int(SMOOTH / STEP / 2))
    alts = [p[1] for p in out]
    for n, p in enumerate(out):
        win = alts[max(0, n - k): n + k + 1]
        p[1] = sum(win) / len(win)
    return out


def _stopped(raw, t_from, t_to):
    run = 0
    for r in raw:
        t = r.get("timestamp")
        t = t.timestamp() if hasattr(t, "timestamp") else t
        if t is None or t < t_from or t > t_to:
            continue
        s = r.get("enhanced_speed", r.get("speed"))
        run = run + 1 if s is not None and s < STOP_SPEED else 0
        if run >= STOP_SECS:
            return True
    return False


def _gap(pts, a, b, downhill_as_flat=False):
    """GAP in s/km between resampled indices a and b. With downhill_as_flat, descents get no credit
    (Minetti's model makes descents look slow, because runners do not exploit the lower energy cost)."""
    def g(n):
        i = (pts[n + 1][1] - pts[n][1]) / STEP
        return max(i, 0.0) if downhill_as_flat else i
    eq = sum(STEP * cost(g(n)) / cost(0) for n in range(a, b))
    return (pts[b][2] - pts[a][2]) / (eq / 1000) if eq > 0 else None


def _segments(pts):
    """Uphill stretches as (start, end) indices, trimmed from lowest to highest point."""
    w = int(GRADE_WIN / STEP)
    n = len(pts)
    grade = [(pts[min(k + w, n - 1)][1] - pts[k][1]) / GRADE_WIN for k in range(n)]
    segs, k = [], 0
    while k < n - w:
        if grade[k] >= MASK_GRADE:
            s = k
            while k < n - w and grade[k] >= MASK_GRADE:
                k += 1
            e = min(k + w - 1, n - 1)
            if segs and s > segs[-1][1] and pts[s][0] - pts[segs[-1][1]][0] <= MERGE_GAP \
                    and min(p[1] for p in pts[segs[-1][1]:s + 1]) > pts[segs[-1][1]][1] - MERGE_DROP:
                segs[-1][1] = e
            elif segs and s <= segs[-1][1]:
                segs[-1][1] = max(segs[-1][1], e)
            else:
                segs.append([s, e])
        k += 1
    out = []
    for s, e in segs:
        e = max(range(s, e + 1), key=lambda j: pts[j][1])
        s = min(range(s, e + 1), key=lambda j: pts[j][1])
        if e > s:
            out.append((s, e))
    return out


def _hr(pts, s, e):
    hrs = [p[3] for p in pts[s:e + 1] if p[3] is not None]
    return (round(hrs[0]), round(hrs[-1]), round(max(hrs))) if hrs else (None, None, None)


def _idx(pts, dist):
    """Index of the resampled point at distance dist (clamped)."""
    return max(0, min(len(pts) - 1, int(round((dist - pts[0][0]) / STEP))))


def analyse(records, lthr=None):
    """Climbs and hill reps of one run: {"version", "lthr", "climbs": [...], "reps": [...]}."""
    pts = _resample(records)
    out = {"version": VERSION, "lthr": lthr, "climbs": [], "reps": []}
    if not pts:
        return out
    for s, e in _segments(pts):
        length = pts[e][0] - pts[s][0]
        gain = pts[e][1] - pts[s][1]
        secs = pts[e][2] - pts[s][2]
        if length <= 0 or secs <= 0:
            continue
        hr_start, hr_end, hr_max = _hr(pts, s, e)
        g_climb = _gap(pts, s, e)
        base = {"start_km": round(pts[s][0] / 1000, 2), "length_m": round(length), "gain_m": round(gain),
                "grade_pct": round(100 * gain / length, 1), "time_s": round(secs),
                "pace_s_per_km": round(secs / (length / 1000)), "gap_s_per_km": round(g_climb) if g_climb else None,
                "hr_start": hr_start, "hr_end": hr_end, "hr_max": hr_max,
                "over_threshold": bool(lthr and hr_max and hr_max >= lthr)}
        if length < REP_MAX_LEN and gain >= REP_MIN_GAIN and gain / length >= REP_MIN_GRADE:
            out["reps"].append(base)
            base.update({"t_start": pts[s][2], "t_end": pts[e][2]})
            continue
        if gain < MIN_GAIN or gain / length < MIN_GRADE:
            continue
        third = max(1, (e - s) // 3)
        g_first, g_last = _gap(pts, s, s + third), _gap(pts, e - third, e)
        a_end = min(len(pts) - 1, e + int(AFTER / STEP))
        b_start = s - int(AFTER / STEP)
        g_after = _gap(pts, e, a_end, downhill_as_flat=True) if a_end > e + 5 else None
        g_before = _gap(pts, b_start, s, downhill_as_flat=True) if b_start >= 0 else None
        lb = _idx(pts, pts[s][0] - LATER_BEFORE)
        la = _idx(pts, pts[e][0] + LATER_AFTER)
        g_lb = _gap(pts, lb, s, downhill_as_flat=True) if s - lb >= int(500 / STEP) else None
        g_la = _gap(pts, e, la, downhill_as_flat=True) if la - e >= int(LATER_AFTER / STEP) - 1 else None
        warmup = pts[s][0] < WARMUP
        base.update({
            "gap_before_s_per_km": round(g_before) if g_before else None,
            "gap_after_s_per_km": round(g_after) if g_after else None,
            "pace_1km_before_s_per_km": round(g_lb) if g_lb else None,
            "pace_2km_after_s_per_km": round(g_la) if g_la else None,
            "warmup": warmup,
            "faded_in_climb": not warmup and bool(g_first and g_last and g_last > g_first * (1 + FADE)),
            "slowed_after": not warmup and bool(g_before and g_after and g_after > g_before * (1 + FADE)),
            "faded_later": not warmup and bool(g_lb and g_la and g_la > g_lb * (1 + LATER_FADE)),
            "stopped_or_walked": not warmup and _stopped(records, pts[s][2], pts[a_end][2]),
        })
        if warmup:
            base["over_threshold"] = False
        out["climbs"].append(base)
    return out


BLOWUP = ("faded_in_climb", "slowed_after", "faded_later", "stopped_or_walked")


def blown(c):
    """True if a climb carries any blow-up flag (over threshold alone is effort, not a blow-up)."""
    return any(c.get(k) for k in BLOWUP)


def snap_reps_to_laps(reps, laps):
    """Where a short lap (< 200 m) covers a hill rep, take the rep's time from the lap: the lap button marks the
    effort more precisely than the altitude profile. Grade stays from the profile."""
    for r in reps:
        t0, t1 = r.pop("t_start", None), r.pop("t_end", None)
        if t0 is None:
            continue
        for lap in laps:
            st, el, d = lap.get("start_time"), lap.get("total_elapsed_time"), lap.get("total_distance")
            st = st.timestamp() if hasattr(st, "timestamp") else st
            if not (st and el and d) or d >= REP_MAX_LEN:
                continue
            overlap = min(t1, st + el) - max(t0, st)
            if overlap > 0.5 * el:
                g = r["grade_pct"] / 100
                r.update({"lap_based": True, "time_s": round(el), "length_m": round(d),
                          "pace_s_per_km": round(el / (d / 1000)),
                          "gap_s_per_km": round(el / (d * cost(g) / cost(0) / 1000))})
                break
    return reps


def gate_flags(climbs, laps):
    """Clear blow-up flags that a planned change of effort explains. Laps carry the workout's intensity (warm-up,
    active, recovery, rest, cool-down); a slowdown into a planned recovery is not a blow-up. Each flag stands only if
    its whole comparison window lies in laps of one intensity that is not rest or recovery (faded: the climb lies in
    one lap). Sets "lap_context" to "steady" when the 1 km before to 2 km after lie in one intensity, else "changes"."""
    bounds, x = [], 0.0
    for lap in laps:
        d = lap.get("total_distance") or 0
        bounds.append((x, x + d, lap.get("intensity") or "active"))
        x += d
    if not bounds:
        return climbs

    def lapset(a, b):
        return [i for lo, hi, i in bounds if hi > a and lo < b]

    def steady(a, b):
        s = set(lapset(a, b))
        return len(s) == 1 and not s & {"rest", "recovery"}

    for c in climbs:
        s = c["start_km"] * 1000
        e = s + c["length_m"]
        c["lap_context"] = "steady" if steady(s - LATER_BEFORE, e + LATER_AFTER) else "changes"
        if c.get("faded_in_climb") and len(lapset(s, e)) != 1:
            c["faded_in_climb"] = False
        if c.get("slowed_after") and not steady(s - AFTER, e + AFTER):
            c["slowed_after"] = False
        if c.get("faded_later") and not steady(s - LATER_BEFORE, e + LATER_AFTER):
            c["faded_later"] = False
        if c.get("stopped_or_walked") and not steady(s, e + AFTER):
            c["stopped_or_walked"] = False
    return climbs


def find_climbs(records, lthr=None):
    return analyse(records, lthr)["climbs"]
