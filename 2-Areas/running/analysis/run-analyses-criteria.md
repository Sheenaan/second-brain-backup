---
type: area
owner: claude
created: 2026-12-01
updated: 2026-12-01
tags: []
source: "[[claude-garmin-analysis-chat-2026-12-01]]"
publish: false
draft: false
---
# Run analyses criteria

What each analysis of your Garmin runs does, what it uses, when it runs and where its results go. Chosen and built on 01.12.2026 (see [[claude-garmin-analysis-chat-2026-12-01]]). The scripts are in `scripts/` in the repository.

## Data behind every analysis
- **Runs:** Garmin's original activity file (FIT) for every run since 12.07.2024. Each one holds second-by-second distance, altitude, speed and heart rate, the laps (with the workout's planned intensity: warm-up, active, recovery, rest, cool-down), running dynamics and the lactate threshold HR the watch had set.
- **Weather:** Open-Meteo historical data at the start and end of each run: temperature, feels-like, humidity, dew point, wind, rain. Location is rounded to about 1 km. If Open-Meteo cannot be reached, the watch temperature from the first and last minute is used instead; it reads high, because the sensor sits on the wrist.
- **Readiness:** sleep (duration and score), overnight HRV with its normal band, resting HR, Body Battery, stress and daily summaries, all from the Garmin API.
- **Threshold:** Garmin's lactate threshold HR only (your choice). See [[heart-rate-race-pacing]].
- **Daily sync** at 04:15 fetches new runs, fills any missing weather and readiness, and leaves an inbox note. The Monday ingest at 06:39 files it.

## 1. Climbs and hill reps (every run)
- **What:** finds every climb (at least 10 m gain at 3 % or more on average; dips under 2 m are ignored) and every short hill rep (under 200 m, at least 5 m gain, 6 % or more).
- **How:**
  - Altitude is resampled every 10 m and smoothed over 30 m.
  - Grade-adjusted pace (GAP) uses the Minetti 2002 energy-cost model. It overrates uphill effort, so read climb GAP as a relative measure.
  - Rep times come from your lap button when you pressed it.
- **Blow-up flags:**
  - Faded: last third of the climb more than 15 % slower than the first.
  - Slowed after: the 500 m after the climb more than 15 % slower than the 500 m before.
  - Faded later: the 2 km after more than 8 % slower than the km before.
  - Stopped/walked: below 1.5 m/s for 10 s.
- **Context:** "over LT" marks a climb where HR reached threshold. A flag counts only if the laps show no planned change of effort, such as a recovery lap, across its comparison window.
- **Where:** the Climb log and Hill-rep log in [[running-run-log]].
- **Limits:** climbs in the first km count as warm-up and get no flags. A barometric altitude glitch can create or hide a small climb.

## 2. Autopsy (every race automatically; any run on request)
- **What:** a one-page breakdown of a race or key session, to find the moment it turned and why.
- **Contents:**
  - Distance, time, gain, LT HR, weather and readiness.
  - Start: km 1 against the rest (grade-adjusted).
  - Half split.
  - HR lag (km 1 against km 2).
  - Early HR (km 0–2 as % of LT HR).
  - Time at or above LT HR and where it was first reached.
  - Turning point: the km after which every km stayed more than 5 % slower than km 0–2.
  - A check against each of your [[climb-pacing-rules]].
  - Every climb, and a km-by-km table.
- **When:** the daily sync adds one to the inbox note for any run whose name or Garmin event type marks it as a race. Ask "autopsy <date>" for any other run.
- **Where:** `races/<year>/` in this area; listed in [[races|Races]] and [[running-moc]].
- **Limits:** race detection relies on the run's name (e.g. "10K", "Lauf") or Garmin's "race" type. Pre-race shakeouts named "Pre-Gara" are excluded.

## 3. Blow-up study (on request: "refresh blow-up study")
- **What:** looks across all runs for what comes before a blow-up, to turn it into rules.
- **How:**
  - Races: start, half split, early HR, time above LT, first-climb peak HR, weather, readiness.
  - Steady climbs (the same planned effort from 1 km before to 2 km after): blow-up rate by HR peak as % of LT HR, by how hard you pushed the climb, and by grade.
- **Where:** [[blowup-study]]; the rules go into [[climb-pacing-rules]] only after you agree to them.
- **Limits:** 7 10K races and 42 steady climbs so far; the rules are working rules.

## 4. Race pacing plan (on request: "pacing plan <race> <goal time>")
- **What:** an even-effort plan for a race course, km by km, with HR caps from your rules. It is built from your earlier run of the same course and compared with what you ran then.
- **How:**
  - Each 10 m of course gets a time cost by grade: +3.3 % per 1 % uphill and −1.8 % per 1 % downhill, capped at 10 % faster than flat. The factors are calibrated on your Rotseelauf 2026 climbs.
  - The goal time is spread over the course in proportion.
  - HR caps use the latest LT HR.
- **Where:** [[rotseelauf-2027-pacing-plan]] and [[suedwestzipfel-lauf-2027-pacing-plan]] (both at your 2026 times until you give goals).
- **Limits:** it needs a watch file of the course. Courses you have not run (most of the 2027 calendar) would need a GPX file from the organiser.

## 5. Readiness context (inside autopsies and the study)
- **What:** whether sleep, HRV, resting HR, Body Battery or the past week's training load set up a good or bad race.
- **Where:** the readiness line of each autopsy; the study will compare it across races.
- **Limits:** one early counter-example: before your best 10K your HRV was 34 ms, below your normal 40–55 ms.

## Trend analyses (built 01.12.2026)
Results: [[running-trends]]. Script: `scripts/trends.py` (`build`, then `heat`, `durability`, `dynamics`, `fitness`, `climbs`, `readiness` or `all`). Running dynamics, VO2max, lactate threshold and health trends are back in scope since 01.12.2026 (you rolled back the earlier choice).
- Steady stretches: 500 m pieces from 1.5 km on, inside one lap, at even speed and close to the speed of the 500 m before, so HR has settled; speed is grade-adjusted with the linear model of the pacing plans.
- Heat cost: HR in those stretches explained by speed, minutes into the run, dew point, air temperature and heat building over time (and solar radiation once back-filled), with fitness held fixed within 3-week blocks so summer fitness cannot pass for heat tolerance. Gives extra bpm, and s/km at equal HR, for typical race days. Also the watch's excess over air temperature as a skin-heat signal.
- Long-run durability: in runs of 12 km or more, HR in the last third against the first third at equal grade-adjusted speed, net of weather and fitness.
- Running-dynamics fatigue signature: ground contact time, vertical oscillation, cadence and step length late in races and long runs and after hard climbs, against early on, at equal speed (each run gets its own contact-time-against-speed line).
- VO2max and LT HR against races: Garmin's own values from each run's file (VO2max decoded from an undocumented FIT message) by month, against each race's VDOT, plus a 10K estimate from today's VO2max and your usual gap.
- Climb-effort tracker: climbs reaching 95 % of LT HR, split into planned (inside a work step of the coach's workout), added (warm-up, cool-down, easy step, no workout) and recovery (HR still high from the rep).
- Load and readiness: each quality session scored by its HR against what the heat model expects; sleep, HRV, resting HR, Body Battery and training load before the best and worst fifth.

## Sources
- [[claude-garmin-analysis-chat-2026-12-01]]
- `scripts/climbs.py`, `scripts/run_analysis.py`, `scripts/weather.py`, `scripts/wellness.py`, `scripts/garmin_sync.py`

## Related
- [[running]]
- [[running-run-log]]
- [[blowup-study]]
- [[climb-pacing-rules]]
- [[heart-rate-race-pacing]]
- [[running-moc]]
- [[running-trends]]
