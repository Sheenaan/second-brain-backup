"""Climb detection and grade-adjusted pace (GAP) from FIT record messages. Standard library only.

GAP uses the energy cost of running by gradient from Minetti et al. (2002), J Appl Physiol 93:1039-1046:
C(i) = 155.4i^5 - 30.4i^4 - 43.3i^3 + 46.3i^2 + 19.5i + 3.6 (J/kg/m), i = gradient as a fraction.
A stretch's flat-equivalent distance is its distance x C(i)/C(0); GAP = time / flat-equivalent distance.
"""

STEP = 10.0          # resampling interval, m
SMOOTH = 50.0        # altitude smoothing window, m
GRADE_WIN = 100.0    # window for the local gradient, m
MIN_GRADE = 0.04     # a climb is at least 4 % ...
MIN_LEN = 300.0      # ... over at least 300 m
MERGE_GAP = 100.0    # flatter gaps shorter than this do not end a climb
AFTER = 500.0        # distance checked after the climb for a blow-up
FADE = 0.15          # GAP slower by more than 15 % counts as a fade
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


def _gap(pts, a, b):
    """GAP in s/km between resampled indices a and b."""
    eq = sum(STEP * cost((pts[n + 1][1] - pts[n][1]) / STEP) / cost(0) for n in range(a, b))
    return (pts[b][2] - pts[a][2]) / (eq / 1000) if eq > 0 else None


def find_climbs(records):
    pts = _resample(records)
    if not pts:
        return []
    w = int(GRADE_WIN / STEP)
    grade = [(pts[min(n + w, len(pts) - 1)][1] - pts[n][1]) / GRADE_WIN for n in range(len(pts))]
    segs, n = [], 0
    while n < len(pts) - w:
        if grade[n] >= MIN_GRADE:
            s = n
            while n < len(pts) - w and grade[n] >= MIN_GRADE:
                n += 1
            e = min(n + w, len(pts) - 1)
            if segs and pts[s][0] - pts[segs[-1][1]][0] <= MERGE_GAP:
                segs[-1][1] = e
            else:
                segs.append([s, e])
        n += 1
    climbs = []
    for s, e in segs:
        length = pts[e][0] - pts[s][0]
        gain = pts[e][1] - pts[s][1]
        if length < MIN_LEN or gain / length < MIN_GRADE:
            continue
        secs = pts[e][2] - pts[s][2]
        third = max(1, (e - s) // 3)
        g_first, g_last = _gap(pts, s, s + third), _gap(pts, e - third, e)
        a_end = min(len(pts) - 1, e + int(AFTER / STEP))
        g_after = _gap(pts, e, a_end) if a_end > e + 5 else None
        g_climb = _gap(pts, s, e)
        faded = bool(g_first and g_last and g_last > g_first * (1 + FADE))
        after = bool(g_climb and g_after and g_after > g_climb * (1 + FADE))
        stop = _stopped(records, pts[s][2], pts[a_end][2])
        hrs = [p[3] for p in pts[s:e + 1] if p[3] is not None]
        climbs.append({
            "start_km": round(pts[s][0] / 1000, 2), "length_m": round(length), "gain_m": round(gain),
            "grade_pct": round(100 * gain / length, 1), "time_s": round(secs),
            "pace_s_per_km": round(secs / (length / 1000)), "gap_s_per_km": round(g_climb) if g_climb else None,
            "gap_after_s_per_km": round(g_after) if g_after else None,
            "hr_start": round(hrs[0]) if hrs else None, "hr_end": round(hrs[-1]) if hrs else None,
            "hr_max": round(max(hrs)) if hrs else None,
            "faded_in_climb": faded, "slowed_after": after, "stopped_or_walked": stop,
        })
    return climbs
