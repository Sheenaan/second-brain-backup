"""Four SVG charts for the running notes, from the trend analyses (owner's choice 01.12.2026).

  python scripts/trends.py build      (once, decodes every run)
  python scripts/charts.py            writes 2-Areas/running/analysis/charts/*.svg

1. heat-grid.svg       extra HR at minute 45 by air temperature and dew point, with your races marked
2. race-strips.svg     every 10K: km-by-km pace against the race average, and HR as % of LT, climbs shaded
3. fitness-timeline.svg  watch VO2max by month with each race's VDOT; LT HR below
4. climb-map.svg       every climb outside races: gradient against HR peak (% of LT), planned / added / recovery

Plain SVG with light and dark colours (follows the reader's system setting); each mark has a <title> tooltip.
"""
import datetime as dt
import html
import pathlib
import statistics as st
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_analysis as ra  # noqa: E402
import trends as T  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent.parent / "2-Areas" / "running" / "analysis" / "charts"
FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'
STYLE = """<style>
svg{--surface:#ffffff;--ink:#191919;--ink2:#666666;--grid:#e7e7e7;--axis:#c2c2c2;--s1:#257de0;--s2:#f47230;--s3:#00b894;
--shade:#f2f2f2;--q1:#cce3fd;--q2:#9dc8f7;--q3:#6aabf1;--q4:#338ced;--q5:#2370cd;--q6:#1757ac;--q7:#0e3d7e;--onq:#191919;--onq2:#ffffff}
@media (prefers-color-scheme: dark){svg{--surface:#191919;--ink:#efefef;--ink2:#9c9c9c;--grid:#303030;--axis:#474747;
--s1:#338ced;--s2:#e76624;--s3:#00a888;--shade:#262626;--q1:#0e3d7e;--q2:#0f4a96;--q3:#1757ac;--q4:#1b64be;--q5:#2370cd;
--q6:#338ced;--q7:#84b9f3;--onq:#efefef;--onq2:#191919}}
text{font-family:%s;fill:var(--ink)} .t2{fill:var(--ink2)} .ttl{font-size:15px;font-weight:600} .sub{font-size:12px}
.tick{font-size:11px;fill:var(--ink2);font-variant-numeric:tabular-nums} .lab{font-size:11px}
.grid{stroke:var(--grid);stroke-width:1} .axis{stroke:var(--axis);stroke-width:1}
</style>""" % FONT


def svg(w, h, body, title, desc):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-labelledby="t d"><title id="t">{html.escape(title)}</title><desc id="d">{html.escape(desc)}</desc>'
            f'{STYLE}<rect width="{w}" height="{h}" fill="var(--surface)"/>{body}</svg>\n')


def esc(s):
    return html.escape(str(s))


def scale(d0, d1, r0, r1):
    return lambda v: r0 + (v - d0) / (d1 - d0) * (r1 - r0)


def header(title, sub, w=None):
    return (f'<text x="16" y="26" class="ttl">{esc(title)}</text>'
            f'<text x="16" y="45" class="sub t2">{esc(sub)}</text>')


def legend(items, x, y):
    out, cx = [], x
    for label, colour, shape in items:
        if shape == "line":
            out.append(f'<line x1="{cx}" y1="{y - 4}" x2="{cx + 16}" y2="{y - 4}" stroke="{colour}" stroke-width="2"/>')
        elif shape == "hollow":
            out.append(f'<circle cx="{cx + 6}" cy="{y - 4}" r="5" fill="var(--surface)" stroke="{colour}" stroke-width="2"/>')
        else:
            out.append(f'<circle cx="{cx + 6}" cy="{y - 4}" r="5" fill="{colour}"/>')
        out.append(f'<text x="{cx + 22}" y="{y}" class="lab t2">{esc(label)}</text>')
        cx += 30 + 6.5 * len(label)
    return "".join(out)


# ---------- 1. heat grid ----------

def heat_grid(runs, wins, climbs):
    _, b = T.heat(runs, wins, climbs)
    s0 = 1000 / 300
    slope = b[0] + 2 * b[1] * s0
    def extra(air, td):
        return (b[2] * (max(0, td - 10) - max(0, T.REF[1] - 10)) + b[3] * (air - T.REF[0])
                + b[5] * (max(0, air - 15) - max(0, T.REF[0] - 15)) * 45 / 60)
    airs = list(range(0, 36, 5))
    tds = list(range(-5, 25, 5))
    W, H, L, R, TOP, BOT = 720, 470, 70, 150, 70, 60
    cw = (W - L - R) / len(airs)
    ch = (H - TOP - BOT) / len(tds)
    vals = [extra(a, d) for a in airs for d in tds if d <= a]
    lo, hi = 0.0, max(6.0, max(vals))
    steps = ["--q1", "--q2", "--q3", "--q4", "--q5", "--q6", "--q7"]
    body = [header("What weather costs you by minute 45",
                   f"Extra heart rate against a 15 °C day with dew point 8 °C, same pace; in the cell: s/km lost at equal HR (at 5:00/km)")]
    for i, a in enumerate(airs):
        for j, d in enumerate(tds):
            x, y = L + i * cw, TOP + (len(tds) - 1 - j) * ch
            if d > a:  # dew point cannot exceed air temperature
                body.append(f'<rect x="{x + 1}" y="{y + 1}" width="{cw - 2}" height="{ch - 2}" fill="var(--shade)" rx="2"/>')
                continue
            n_runs = sum(1 for r in runs if r["air"] is not None and r["td"] is not None
                         and abs(r["air"] - a) <= 2.5 and abs(r["td"] - d) <= 2.5)
            e = extra(a, d)
            if n_runs < 3:  # outside your data: the model extrapolates, so show the number without a fill
                secs = 1000 / (s0 - e / slope) - 300
                body.append(f'<rect x="{x + 1.5}" y="{y + 1.5}" width="{cw - 3}" height="{ch - 3}" fill="none" '
                            f'stroke="var(--axis)" stroke-dasharray="3 3" rx="2"><title>{a} °C, dew point {d} °C: '
                            f'{e:+.1f} bpm, {secs:+.0f} s/km (fewer than 3 of your runs here: extrapolated)</title></rect>')
                body.append(f'<text x="{x + cw / 2}" y="{y + ch / 2 + 4}" text-anchor="middle" class="lab t2">{secs:+.0f}</text>')
                continue
            k = min(len(steps) - 1, max(0, int((e - lo) / (hi - lo) * len(steps))))
            secs = 1000 / (s0 - e / slope) - 300
            ink = "var(--onq2)" if k >= 4 else "var(--onq)"
            body.append(f'<rect x="{x + 1}" y="{y + 1}" width="{cw - 2}" height="{ch - 2}" fill="var({steps[k]})" rx="2">'
                        f'<title>{a} °C, dew point {d} °C: {e:+.1f} bpm, {secs:+.0f} s/km</title></rect>')
            body.append(f'<text x="{x + cw / 2}" y="{y + ch / 2 + 4}" text-anchor="middle" class="lab" style="fill:{ink}">{secs:+.0f}</text>')
    for i, a in enumerate(airs):
        body.append(f'<text x="{L + i * cw + cw / 2}" y="{H - BOT + 18}" text-anchor="middle" class="tick">{a}</text>')
    body.append(f'<text x="{L + (W - L - R) / 2}" y="{H - BOT + 38}" text-anchor="middle" class="sub t2">Air temperature, °C</text>')
    for j, d in enumerate(tds):
        body.append(f'<text x="{L - 8}" y="{TOP + (len(tds) - 1 - j) * ch + ch / 2 + 4}" text-anchor="end" class="tick">{d}</text>')
    body.append(f'<text x="18" y="{TOP + (H - TOP - BOT) / 2}" class="sub t2" transform="rotate(-90 18 {TOP + (H - TOP - BOT) / 2})" text-anchor="middle">Dew point, °C</text>')
    # races
    xs = scale(-2.5, 37.5, L, W - R)
    ys = scale(-7.5, 27.5, H - BOT, TOP)
    for r in sorted((r for r in runs if r["race"] and r["km"] >= 9 and r["air"] is not None), key=lambda r: r["date"]):
        x, y = xs(r["air"]), ys(r["td"])
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="var(--s2)" stroke="var(--surface)" stroke-width="2">'
                    f'<title>{ra.ddmm(r["date"])} {esc(r["name"])}: {r["air"]:.0f} °C, dew point {r["td"]:.0f} °C</title></circle>')
    # legend ramp
    lx = W - R + 24
    body.append(f'<text x="{lx}" y="{TOP + 4}" class="lab t2">Extra HR</text>')
    for k, sname in enumerate(reversed(steps)):
        v = hi - (k + 0.5) * (hi - lo) / len(steps)
        body.append(f'<rect x="{lx}" y="{TOP + 14 + k * 22}" width="18" height="20" fill="var({sname})" rx="2"/>'
                    f'<text x="{lx + 26}" y="{TOP + 28 + k * 22}" class="tick">{v:.0f} bpm</text>')
    body.append(legend([("your 10Ks", "var(--s2)", "dot")], lx, TOP + 14 + len(steps) * 22 + 22))
    yy = TOP + 14 + len(steps) * 22 + 40
    body.append(f'<rect x="{lx}" y="{yy}" width="18" height="20" fill="none" stroke="var(--axis)" stroke-dasharray="3 3" rx="2"/>'
                f'<text x="{lx + 26}" y="{yy + 10}" class="tick">few runs:</text><text x="{lx + 26}" y="{yy + 23}" class="tick">extrapolated</text>')
    return svg(W, H, "".join(body), "Heat cost grid", "Extra heart rate at minute 45 by air temperature and dew point")


# ---------- 2. race strips ----------

def race_strips(runs):
    races = sorted((r for r in runs if r["race"] and r["km"] >= 9), key=lambda r: r["date"])
    W, rowh, TOP, L = 720, 92, 86, 150
    pw = (W - L - 70) / 2
    H = TOP + rowh * len(races) + 40
    body = [header("Your 10Ks, km by km",
                   "Left: pace against the race average (up = faster). Right: HR as % of LT HR. Grey bands: climbs.")]
    body.append(f'<text x="{L}" y="{TOP - 12}" class="lab t2">Grade-adjusted pace vs race average</text>')
    body.append(f'<text x="{L + pw + 30}" y="{TOP - 12}" class="lab t2">Heart rate, % of LT HR</text>')
    for n, r in enumerate(races):
        d = ra.load(r["stem"])
        km = ra.per_km(d)
        g = [k["gap"] for k in km if k["gap"]]
        avg = st.mean(g)
        y0 = TOP + n * rowh
        h = rowh - 22
        body.append(f'<text x="16" y="{y0 + 24}" class="lab">{esc(ra.ddmm(r["date"]))}</text>'
                    f'<text x="16" y="{y0 + 40}" class="lab t2">{esc(r["name"].split(" - ", 1)[0][:20])}</text>'
                    f'<text x="16" y="{y0 + 56}" class="lab t2">{esc(ra.hms(r["dur_s"]))}{"  · carbon" if r["date"] >= "2026-10-11" else ""}</text>')
        xs = scale(0, 10.5, L, L + pw)
        xs2 = scale(0, 10.5, L + pw + 30, L + 2 * pw + 30)
        for c in d["climbs"]:
            a = c["start_km"]
            e = a + c["length_m"] / 1000
            for X in (xs, xs2):
                body.append(f'<rect x="{X(a):.1f}" y="{y0}" width="{max(1.5, X(e) - X(a)):.1f}" height="{h}" fill="var(--shade)">'
                            f'<title>Climb at km {a:.1f}: {c["gain_m"]} m at {c["grade_pct"]} %</title></rect>')
        # pace deviation bars
        ym = scale(-0.10, 0.10, y0 + h, y0)
        mid = ym(0)
        body.append(f'<line x1="{L}" y1="{mid}" x2="{L + pw}" y2="{mid}" class="axis"/>')
        bw = (xs(1) - xs(0)) - 2
        for k in km:
            if not k["gap"]:
                continue
            dev = max(-0.10, min(0.10, avg / k["gap"] - 1))
            x = xs(k["km"] - 1) + 1
            top, ht = (ym(dev), mid - ym(dev)) if dev >= 0 else (mid, ym(dev) - mid)
            colour = "var(--s1)" if dev >= 0 else "var(--s2)"
            body.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{max(1, ht):.1f}" fill="{colour}" rx="1">'
                        f'<title>km {k["km"]}: {ra.hms(k["gap"])}/km grade-adjusted, {100 * dev:+.0f} % against average</title></rect>')
        # HR line
        yh = scale(0.80, 1.06, y0 + h, y0)
        body.append(f'<line x1="{L + pw + 30}" y1="{yh(1.0):.1f}" x2="{L + 2 * pw + 30}" y2="{yh(1.0):.1f}" class="axis" stroke-dasharray="3 3"/>')
        body.append(f'<text x="{L + 2 * pw + 34}" y="{yh(1.0) + 4:.1f}" class="tick">LT</text>')
        pts = d["pts"]
        line = []
        hrs = [p[3] for p in pts]
        for i in range(0, len(pts), 10):
            near = sorted(h for h in hrs[max(0, i - 30):i + 31] if h)
            if near and pts[i][3] and abs(pts[i][3] / near[len(near) // 2] - 1) > 0.06:
                continue  # optical HR dropout, not a real change
            if pts[i][3] and d["lthr"]:
                line.append(f'{xs2(pts[i][0] / 1000):.1f},{yh(max(0.80, min(1.06, pts[i][3] / d["lthr"]))):.1f}')
        body.append(f'<polyline points="{" ".join(line)}" fill="none" stroke="var(--s1)" stroke-width="2" stroke-linejoin="round"/>')
        for k in km:
            if k["hr_lt"]:
                body.append(f'<rect x="{xs2(k["km"] - 1):.1f}" y="{y0}" width="{xs2(1) - xs2(0):.1f}" height="{h}" fill="transparent">'
                            f'<title>km {k["km"]}: HR {k["hr"]:.0f} = {100 * k["hr_lt"]:.0f} % of LT</title></rect>')
    yb = TOP + rowh * len(races) - 12
    for kmk in (0, 2, 4, 6, 8, 10):
        body.append(f'<text x="{scale(0, 10.5, L, L + pw)(kmk):.1f}" y="{yb}" text-anchor="middle" class="tick">{kmk}</text>')
        body.append(f'<text x="{scale(0, 10.5, L + pw + 30, L + 2 * pw + 30)(kmk):.1f}" y="{yb}" text-anchor="middle" class="tick">{kmk}</text>')
    body.append(legend([("faster than average", "var(--s1)", "dot"), ("slower", "var(--s2)", "dot"),
                        ("HR, % of LT", "var(--s1)", "line")], L, yb + 22))
    return svg(W, H, "".join(body), "Race strips", "Every 10K: pace against average and HR as % of LT HR, km by km")


# ---------- 3. fitness timeline ----------

def fitness_timeline(runs):
    rs = sorted((r for r in runs if r["vo2max"]), key=lambda r: r["date"])
    months = {}
    for r in rs:
        months[r["date"][:7]] = r
    t = lambda d: dt.date.fromisoformat(d).toordinal()  # noqa: E731
    t0, t1 = t(rs[0]["date"]), t(rs[-1]["date"]) + 10
    W, H, L, R = 720, 470, 60, 120
    xs = scale(t0, t1, L, W - R)
    top_y0, top_y1 = 70, 290
    ys = scale(34, 53, top_y1, top_y0)
    body = [header("Watch VO2max against what your races show",
                   "VO2max from each run (monthly), VDOT from each 10K result (same scale). LT HR below.")]
    for v in (35, 40, 45, 50):
        body.append(f'<line x1="{L}" y1="{ys(v):.1f}" x2="{W - R}" y2="{ys(v):.1f}" class="grid"/>'
                    f'<text x="{L - 8}" y="{ys(v) + 4:.1f}" text-anchor="end" class="tick">{v}</text>')
    pts = " ".join(f'{xs(t(r["date"])):.1f},{ys(r["vo2max"]):.1f}' for r in months.values())
    body.append(f'<polyline points="{pts}" fill="none" stroke="var(--s1)" stroke-width="2" stroke-linejoin="round"/>')
    for m, r in months.items():
        body.append(f'<circle cx="{xs(t(r["date"])):.1f}" cy="{ys(r["vo2max"]):.1f}" r="8" fill="transparent">'
                    f'<title>{m[5:]}.{m[:4]}: VO2max {r["vo2max"]}</title></circle>')
    last = list(months.values())[-1]
    body.append(f'<text x="{xs(t(last["date"])) + 8:.1f}" y="{ys(last["vo2max"]) + 4:.1f}" class="lab">Watch {last["vo2max"]}</text>')
    gaps = []
    for r in runs:
        if not (r["race"] and r["km"] >= 9):
            continue
        vd = T.vdot(10000, (r["dur_s"] or 0) * 10 / r["km"])
        gaps.append(vd - (r["vo2max"] or 0))
        x, y = xs(t(r["date"])), ys(vd)
        carbon = r["date"] >= "2026-10-11"
        fill = "var(--surface)" if carbon else "var(--s2)"
        body.append(f'<line x1="{x:.1f}" y1="{ys(r["vo2max"]):.1f}" x2="{x:.1f}" y2="{y:.1f}" class="grid" stroke-dasharray="2 3"/>')
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{fill}" stroke="var(--s2)" stroke-width="2">'
                    f'<title>{ra.ddmm(r["date"])} {esc(r["name"])}: {ra.hms(r["dur_s"])}, VDOT {vd:.1f}, watch {r["vo2max"]}, gap {vd - r["vo2max"]:+.1f}{" (carbon shoes)" if carbon else ""}</title></circle>')
        if carbon:
            body.append(f'<text x="{x + 9:.1f}" y="{y + 4:.1f}" class="lab t2">carbon</text>')
    body.append(f'<text x="{W - R + 8}" y="{ys(st.mean([v for v in (40,)])) :.1f}" class="lab t2">Races: median</text>'
                f'<text x="{W - R + 8}" y="{ys(40) + 15:.1f}" class="lab t2">{st.median(gaps):+.1f} points</text>')
    # LT HR panel
    b_y0, b_y1 = 330, 420
    yl = scale(164, 184, b_y1, b_y0)
    for v in (165, 175, 185):
        if 164 <= v <= 184:
            body.append(f'<line x1="{L}" y1="{yl(v):.1f}" x2="{W - R}" y2="{yl(v):.1f}" class="grid"/>'
                        f'<text x="{L - 8}" y="{yl(v) + 4:.1f}" text-anchor="end" class="tick">{v}</text>')
    lt = [(t(r["date"]), r["lthr"]) for r in months.values() if r["lthr"]]
    body.append('<polyline points="' + " ".join(f"{xs(a):.1f},{yl(v):.1f}" for a, v in lt) +
                '" fill="none" stroke="var(--s3)" stroke-width="2" stroke-linejoin="round"/>')
    body.append(f'<text x="{xs(lt[-1][0]) + 8:.1f}" y="{yl(lt[-1][1]) + 4:.1f}" class="lab">LT HR {lt[-1][1]}</text>')
    for a, v in lt:
        body.append(f'<circle cx="{xs(a):.1f}" cy="{yl(v):.1f}" r="8" fill="transparent"><title>LT HR {v}</title></circle>')
    body.append(f'<line x1="{L}" y1="{b_y1}" x2="{W - R}" y2="{b_y1}" class="axis"/>')
    d = dt.date.fromordinal(t0).replace(day=1)
    while d.toordinal() <= t1:
        if d.month in (1, 7):
            x = xs(d.toordinal())
            if x >= L:
                body.append(f'<text x="{x:.1f}" y="{b_y1 + 18}" text-anchor="middle" class="tick">{d.month:02d}.{d.year}</text>')
        d = (d + dt.timedelta(days=32)).replace(day=1)
    body.append(legend([("watch VO2max", "var(--s1)", "line"), ("10K VDOT", "var(--s2)", "dot"),
                        ("carbon shoes", "var(--s2)", "hollow"), ("LT HR", "var(--s3)", "line")], L, H - 12))
    return svg(W, H, "".join(body), "Fitness timeline", "Watch VO2max and LT HR over time with race VDOT")


# ---------- 4. climb map ----------

def climb_map(climbs):
    groups = [("planned (work step)", ("work", "active"), "var(--s1)"),
              ("added (warm-up, cool-down, easy)", ("warmup", "cooldown", "easy", "free", None), "var(--s2)"),
              ("in a recovery after a rep", ("recovery", "rest"), "var(--s3)")]
    cl = [c for c in climbs if c["kind"] != "race" and not c["warmup"] and c["hr_max_lt"] and c["len"]]
    W, H, L, R, TOP, BOT = 720, 450, 60, 30, 70, 70
    xs = scale(2, 12, L, W - R)
    ys = scale(0.70, 1.06, H - BOT, TOP)
    body = [header("How hard you take climbs in training",
                   f"{len(cl)} climbs outside races and the first km: gradient against peak HR. Cap 90 % of LT, race rule 97 %.")]
    for v in (0.75, 0.80, 0.85, 0.90, 0.95, 1.00, 1.05):
        body.append(f'<line x1="{L}" y1="{ys(v):.1f}" x2="{W - R}" y2="{ys(v):.1f}" class="grid"/>'
                    f'<text x="{L - 8}" y="{ys(v) + 4:.1f}" text-anchor="end" class="tick">{100 * v:.0f} %</text>')
    for v, lab in ((0.90, "cap for long and easy runs"), (0.97, "race rule")):
        body.append(f'<line x1="{L}" y1="{ys(v):.1f}" x2="{W - R}" y2="{ys(v):.1f}" class="axis" stroke-dasharray="4 3"/>'
                    f'<text x="{W - R - 4}" y="{ys(v) - 5:.1f}" text-anchor="end" class="lab t2">{lab}</text>')
    for g in (2, 4, 6, 8, 10, 12):
        body.append(f'<text x="{xs(g):.1f}" y="{H - BOT + 18}" text-anchor="middle" class="tick">{g} %</text>')
    body.append(f'<text x="{L + (W - L - R) / 2}" y="{H - BOT + 38}" text-anchor="middle" class="sub t2">Average gradient of the climb</text>')
    body.append(f'<line x1="{L}" y1="{H - BOT}" x2="{W - R}" y2="{H - BOT}" class="axis"/>')
    for label, steps, colour in groups:
        for c in cl:
            if c["step"] not in steps:
                continue
            g = min(12, max(2, 100 * c["gain"] / c["len"]))
            y = ys(max(0.70, min(1.06, c["hr_max_lt"])))
            body.append(f'<circle cx="{xs(g):.1f}" cy="{y:.1f}" r="4" fill="{colour}" fill-opacity="0.85" stroke="var(--surface)" stroke-width="1.5">'
                        f'<title>{ra.ddmm(c["date"])}: {c["gain"]} m at {g:.1f} %, peak {100 * c["hr_max_lt"]:.0f} % of LT, {label}</title></circle>')
    counts = {lab: sum(1 for c in cl if c["step"] in st_) for lab, st_, _ in groups}
    body.append(legend([(f"{lab} ({counts[lab]})", col, "dot") for lab, _, col in groups], L, H - 14))
    return svg(W, H, "".join(body), "Climb map", "Training climbs: gradient against peak HR as % of LT, by where they fell in the workout")


def main():
    runs, wins, climbs = T.data()
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("heat-grid.svg", lambda: heat_grid(runs, wins, climbs)), ("race-strips.svg", lambda: race_strips(runs)),
                     ("fitness-timeline.svg", lambda: fitness_timeline(runs)), ("climb-map.svg", lambda: climb_map(climbs))):
        (OUT / name).write_text(fn())
        print(OUT / name)


if __name__ == "__main__":
    main()
