"""Weather at the start and end of a run, from Open-Meteo (free, no key; owner's choice 01.12.2026).

Open-Meteo's historical archive (ERA5 reanalysis, hourly) covers the past with a delay of about five days; more recent
runs use its forecast API, which also serves the recent past. Solar radiation (shortwave and direct, W/m²) and cloud cover
were added on 01.12.2026; older files are refetched once into <stem>-3.json. Coordinates are rounded to 0.01° (about 1 km) before
they leave GitHub. If Open-Meteo cannot be reached, the watch's own temperature over the first and last minute is
kept instead (it reads high: the sensor sits on the wrist). Standard library only.
"""
import datetime as dt
import json
import time
import urllib.parse
import urllib.request

ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
FORECAST = "https://api.open-meteo.com/v1/forecast"
HOURLY = ["temperature_2m", "relative_humidity_2m", "dew_point_2m", "apparent_temperature", "wind_speed_10m",
          "precipitation", "shortwave_radiation", "direct_radiation", "cloud_cover"]  # sun added 01.12.2026
ARCHIVE_DELAY_DAYS = 6
SEMI = 180 / 2 ** 31  # FIT positions are semicircles


def _ts(t):
    return t.timestamp() if hasattr(t, "timestamp") else float(t)


def endpoints(records):
    """(lat, lon, unix time) of the first and last record with a position, or None."""
    pos = [r for r in records if r.get("position_lat") is not None and r.get("position_long") is not None
           and r.get("timestamp") is not None]
    if not pos:
        return None
    out = []
    for r in (pos[0], pos[-1]):
        lat, lon = r["position_lat"], r["position_long"]
        if abs(lat) > 180 or abs(lon) > 180:  # semicircles, not degrees
            lat, lon = lat * SEMI, lon * SEMI
        out.append((round(lat, 2), round(lon, 2), _ts(r["timestamp"])))
    return out


def watch_temps(records):
    """Watch temperature, mean over the first and last 60 s."""
    t = [(_ts(r["timestamp"]), r["temperature"]) for r in records
         if r.get("temperature") is not None and r.get("timestamp") is not None]
    if not t:
        return None
    t0, t1 = t[0][0], t[-1][0]
    first = [v for s, v in t if s - t0 <= 60]
    last = [v for s, v in t if t1 - s <= 60]
    return {"start_c": round(sum(first) / len(first), 1), "end_c": round(sum(last) / len(last), 1)}


def _query(lat, lon, day):
    recent = (dt.date.today() - day).days < ARCHIVE_DELAY_DAYS
    params = {"latitude": lat, "longitude": lon, "start_date": day.isoformat(), "end_date": day.isoformat(),
              "hourly": ",".join(HOURLY), "timezone": "UTC", "wind_speed_unit": "kmh"}
    url = (FORECAST if recent else ARCHIVE) + "?" + urllib.parse.urlencode(params)
    for attempt in range(3):  # the first backfill lost 48 of 351 runs to TLS handshake timeouts
        try:
            with urllib.request.urlopen(url, timeout=60) as resp:
                return json.load(resp), ("forecast" if recent else "archive")
        except Exception:
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))


def _at(data, unix):
    """Hourly values interpolated linearly to the given time."""
    h = data["hourly"]
    times = [dt.datetime.fromisoformat(x).replace(tzinfo=dt.timezone.utc).timestamp() for x in h["time"]]
    i = max(0, min(len(times) - 2, int((unix - times[0]) // 3600)))
    f = max(0.0, min(1.0, (unix - times[i]) / 3600))
    out = {}
    for k in HOURLY:
        a, b = h[k][i], h[k][i + 1]
        out[k] = None if a is None or b is None else round(a + f * (b - a), 1)
    return out


# Runs whose Open-Meteo air temperature the owner rejected (02.12.2026): 08.-19.06.2026 San Vito Lo Capo, where it felt
# about 30 °C all day against Open-Meteo's 21 °C. Analyses use the watch temperature as the air temperature and keep
# Open-Meteo's dew point, sun and wind. Feels-like and humidity no longer fit the temperature and are dropped.
WEATHER_REJECTED = ("2026-06-08", "2026-06-19")


def weather_file(folder, stem):
    """The run's newest weather file: <stem>-3.json (refetched with sun data), else <stem>-2.json (a retry after an
    Open-Meteo failure), else <stem>.json."""
    for name in (f"{stem}-3.json", f"{stem}-2.json", f"{stem}.json"):
        if (folder / name).exists():
            return folder / name
    return None


def analysis_weather(folder, stem):
    """The run's weather as a dict for analyses, or None. For runs the owner rejected, the watch temperature replaces
    Open-Meteo's air temperature. The sync keeps using weather_file, so it does not refetch."""
    wf = weather_file(folder, stem)
    if not wf:
        return None
    d = json.loads(wf.read_text())
    if WEATHER_REJECTED[0] <= stem[:10] <= WEATHER_REJECTED[1] and d.get("start") and d.get("watch"):
        for key, t in (("start", d["watch"].get("start_c")), ("end", d["watch"].get("end_c"))):
            if t is not None and d.get(key):
                d[key] = dict(d[key], temperature_2m=t, apparent_temperature=None, relative_humidity_2m=None)
        d["source"] = "Open-Meteo dew point, sun and wind; air temperature from the watch (owner, 02.12.2026)"
    return d


def failed(path):
    return "Open-Meteo failed" in json.loads(path.read_text()).get("source", "")


def has_sun(path):
    """True if the file has Open-Meteo sun data, or has no Open-Meteo data to add it to (no GPS)."""
    d = json.loads(path.read_text())
    if "no GPS" in d.get("source", ""):
        return True
    return "shortwave_radiation" in (d.get("start") or {})


def weather(records):
    """{"source", "start", "end", "watch"}; start/end hold Open-Meteo values at the run's start and end points."""
    out = {"watch": watch_temps(records)}
    ends = endpoints(records)
    if not ends:
        out["source"] = "watch only (no GPS)"
        return out
    try:
        cache = {}
        for name, (lat, lon, unix) in zip(("start", "end"), ends):
            day = dt.datetime.fromtimestamp(unix, dt.timezone.utc).date()
            if (lat, lon, day) not in cache:
                cache[(lat, lon, day)] = _query(lat, lon, day)
            data, src = cache[(lat, lon, day)]
            out[name] = dict(_at(data, unix), lat=lat, lon=lon,
                             time_utc=dt.datetime.fromtimestamp(unix, dt.timezone.utc).isoformat())
        out["source"] = f"Open-Meteo {src}"
    except Exception as exc:  # network or service trouble: keep the watch values
        out["source"] = f"watch only (Open-Meteo failed: {exc})"
    return out
