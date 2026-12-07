---
type: area
owner: claude
created: 2026-12-01
updated: 2026-12-07
tags: []
source: "[[claude-garmin-analysis-chat-2026-12-01]]"
publish: false
draft: false
---
# Running trends

Six trend analyses over all `351` runs from 12.07.2024 to 29.11.2026, built on 01.12.2026 (your choice: "All six").

- Produced by `scripts/trends.py` and `scripts/charts.py`, rebuilt every Monday at `05:30` (your choice, 01.12.2026).
- What each analysis does is in [[run-analyses-criteria]].
- The summary below is written by Claude and updated in the Monday recap when a conclusion changes.
- Solar radiation is in the heat model since 01.12.2026.

## What the data shows
1. **Heat: dry heat costs you little over a 10K; humidity and duration cost more.**
   - A dew point of `20 °C` (Sicily) adds about `5 bpm` by minute 45, worth about `17 s/km` at equal HR.
   - `28 °C` with dry air (Lenzburg 30.05.2026) adds only about `0.5 bpm`.
   - Cold costs too: about `3 bpm` at `5 °C`.
   - Sun adds little: about `0.2 bpm` per `100 W/m²`, so full sun (about `800 W/m²`) is worth roughly `1.5 bpm`, and that effect is *uncertain* (its interval includes zero).
   - The watch does feel the sun: at the same air temperature it reads about `1.5 °C` warmer in strong sun (`600 W/m²` or more) and `0.5 °C` cooler under cloud.
   - The dew-point effect is *uncertain* (its interval includes zero); the heat-over-time effect is clearer.
   - Lenzburg's blow-up came from pacing more than from the heat ([[blowup-study]]).
   - **Takeaway:** check the dew point, not just the temperature, in the race forecast; from a dew point of `15 °C`, keep your HR targets and accept a slower pace (the heat grid below gives the `s/km`).
2. **Durability: your long runs drift a median of about `5 bpm` from the first to the last third, unchanged from 2024 to 2026.**
   - `10` of `17` drift more than `5 bpm`.
   - Neither climbing nor warm weather changes that much.
   - **Takeaway:** durability has not improved in two years; longer steady runs (`90` minutes or more) are the usual lever in coaching practice (*not* shown by your data); ask your coach, and recheck the drift after a block of them.
3. **Running dynamics: no fatigue signature.**
   - At equal speed, ground contact time does not rise late in races or long runs, nor after hard climbs (about `+1 ms`).
   - Your original view that dynamics would add little holds; they are not an early warning for you.
   - **Takeaway:** ignore ground contact time and vertical oscillation in races; watch HR and pace instead.
4. **VO2max and LT HR: the watch's VO2max overstates your race fitness by `8` to `11.5` points every time.**
   - Your 10K results convert to VDOT `36–43` against watch values of `47–51`; the VO2max field was checked against Garmin Connect by you on 01.12.2026.
   - With the usual gap, today's `48.7` means about `50:51` for a flat, cool 10K.
   - The LT HR jump to `182` in November came while VO2max fell, so treat it with care ([[heart-rate-race-pacing]]).
   - **Takeaway:** set race pace from your last race's VDOT, not from the watch's VO2max or race predictor, and use the lowest LT HR of the last 4 weeks.
5. **Climb effort: hard climbs you add yourself are rare.**
   - `23` of `82` climbs outside work steps and recoveries, about `2` a month and `5` minutes.
   - The exception was the Val Gardena trip (08.2026: `31` minutes).
   - So the uphill cap of [[uphill-effort-in-training]] matters mostly on mountain trips.
   - Measured against the `90 %` cap, though, `67` of those `82` added climbs went over it.
   - **Takeaway:** the cap means a real change of habit on long and easy runs: let the pace drop on every climb outside a work step.
6. **Readiness: sleep, HRV, resting HR and Body Battery do not separate your best from your worst quality sessions.**
   - The better sessions came after somewhat more training (acute:chronic load `1.00` against `0.82`): being in rhythm helps, and a low readiness number alone is no reason to skip a session.
   - *Small groups* (`11` sessions each).
   - **Takeaway:** don't skip or soften a quality session because of a low HRV or Body Battery alone; adjust only when you also feel off.

## Charts
Hover over a mark for its values. Rebuilt every Monday at `05:30` with the numbers below.

![[heat-grid.svg]]

**Takeaway:** up to about `25 °C` with a dew point under `10 °C` the weather costs you almost nothing.
- Humidity is what costs: from a dew point of `15 °C` you lose `7–11 s/km` at equal HR, and at `20 °C` `16–18 s/km`.
- Cold costs too (about `11 s/km` at `5 °C`).
- The grid leaves out sun, which adds only about `1.5 bpm` in full sun.
- On race morning, find the forecast's cell and lower your pace target by its number, or race on HR and let pace follow.
- All your 10Ks so far fell in the cheap zone, so heat explains none of them.

![[race-strips.svg]]

**Takeaway:** in the races that started with tall blue bars on km 1–2 (Lenzburg 30.05.2026, Kressbronn 19.09.2026), the bars turned orange later: you paid for the fast start.
- Your best race, the Südwestzipfel-Lauf 2026, starts orange and ends blue.
- After a fast km 1, HR crossed LT by km 1–2 (Lenzburg `1.2`, Andezeno `1.9`, Kressbronn `2.1`) and the second half faded.
- After an even or slow start it crossed at km `4` or later (Südwestzipfel-Lauf 2025 at `4.3`, 2026 at `6.3`, Rotseelauf only at the finish) and you held or sped up.
- **Run the first `2 km` slightly slower than your target average.**

![[fitness-timeline.svg]]

**Takeaway:** the orange race dots sit `8–11.5` points under the watch line every time, so the watch's VO2max and race predictor are too optimistic for you; your last race is the better guide.
- LT HR rose steadily from `166` to `175` over two years.
- The jump to `182` in November breaks that trend and is the number to doubt.

![[climb-map.svg]]

**Takeaway:** blue points (planned work steps) sit above `95 %` as intended.
- Orange points (added climbs on warm-ups, cool-downs and easy runs) mostly sit between `90 %` and `95 %`: `67` of `82` are above the `90 %` cap.
- Green points (climbs in recoveries) are often high because HR is still up from the rep.
- **Your target is to move the orange cloud under the `90 %` line.**

<!-- trends:start (written by scripts/trends.py; do not edit by hand) -->
## Heat cost model

Heart rate in 1022 steady 500 m stretches from 235 runs (races and recovery jogs left out), explained by grade-adjusted speed, minutes into the run, dew point above 10 °C, air temperature, and heat building up over time (°C above 15 x hours), plus solar radiation. Fitness is held constant within 3-week blocks, so the effect comes from day-to-day weather changes, not from being fitter in summer. 90 % intervals from resampling whole runs.

| Term | Effect | 90 % interval |
| --- | --- | --- |
| bpm per °C dew point above 10 | +0.44 | -0.06 to +1.04 |
| bpm per °C air (at the start) | -0.32 | -0.54 to -0.13 |
| bpm per minute running | +0.07 | +0.05 to +0.10 |
| extra bpm per hour per °C above 15 | +0.52 | +0.18 to +0.85 |
| bpm per 100 W/m² sun | +0.07 | -0.48 to +0.59 |

Extra heart rate at minute 45 (the end of a 10K) against a 15 °C day with dew point 8 °C, at the same pace, and what holding the same HR costs instead (at 5:00/km, 26 bpm per m/s):

| Day | Extra HR at 45 min | Same HR costs |
| --- | --- | --- |
| Cold: 5 °C, dew point 0 | +3.2 bpm | +11 s/km |
| Zurich summer evening: 20 °C, dew point 12 | +1.3 bpm | +4 s/km |
| Lenzburg 30.05.2026: 28 °C, dew point 8 | +1.0 bpm | +3 s/km |
| Sicily: 24 °C, dew point 20 | +5.1 bpm | +19 s/km |
| Hot and humid: 30 °C, dew point 20 | +5.5 bpm | +21 s/km |

Watch signal: after removing the effect of air temperature, the wrist reads +0.7 °C on daytime runs (10–17 h, 151 runs) and -0.5 °C on early or late runs (192).

## Long-run durability

Heart-rate drift in 17 long runs (12 km or more, races left out): average HR in the last third against the first third, at equal grade-adjusted speed, net of weather and of your fitness at the time (steady stretches only, work blocks included). Lower is more durable; a well-trained aerobic base drifts under about 5 bpm.

| Date | Run | km | Climb m | Drift | Air / dew point °C |
| --- | --- | --- | --- | --- | --- |
| 26.07.2024 | Long Easy Run | 13.0 | 30 | +4.7 bpm | 26 / 15 |
| 09.08.2024 | Long Easy Run | 12.0 | 19 | +5.3 bpm | 24 / 15 |
| 06.07.2025 | Lipolitico 1/2 | 12.4 | 155 | +5.5 bpm | 22 / 6 |
| 08.08.2025 | Frazionato | 12.4 | 90 | +4.6 bpm | 28 / 14 |
| 14.09.2025 | Buildrun | 14.4 | 167 | -0.2 bpm | 19 / 11 |
| 05.10.2025 | SAM 15' | 12.9 | 173 | +7.7 bpm | 9 / 4 |
| 09.11.2025 | SAM 15' | 13.0 | 152 | +1.3 bpm | 8 / 6 |
| 15.02.2026 | Steady-State Variato | 12.9 | 144 | +5.7 bpm | 2 / -2 |
| 20.04.2026 | Lipolitico 1/2 | 12.1 | 137 | +3.2 bpm | 14 / 0 |
| 08.06.2026 | Temporun 45' | 13.0 | 124 | +7.7 bpm | 31 / 18 |
| 16.06.2026 | LT2 1500 | 12.9 | 88 | +5.2 bpm | 31 / 20 |
| 12.07.2026 | LT2 1500 | 12.7 | 140 | -4.2 bpm | 24 / 9 |
| 26.07.2026 | LIT | 12.9 | 148 | -1.4 bpm | 25 / 12 |
| 16.08.2026 | SWSP-LT2 | 13.8 | 162 | +8.1 bpm | 27 / 12 |
| 13.09.2026 | RG 2/3/2 | 13.8 | 184 | +5.7 bpm | 23 / 9 |
| 27.09.2026 | SWSP-LT2 | 14.0 | 166 | +5.0 bpm | 26 / 2 |
| 25.10.2026 | LT2-SWSP | 14.3 | 173 | +9.6 bpm | 8 / 7 |

- 2024: median +5.0 bpm over 2 runs.
- 2025: median +4.6 bpm over 5 runs.
- 2026: median +5.4 bpm over 10 runs.
- 140 m of climbing or more: median +5.5 bpm (11 runs); less: +4.9 bpm (6).
- 22 °C or warmer at the start: median +5.2 bpm (11 runs); cooler: +4.5 bpm (6).

## Running-dynamics fatigue signature

Ground contact time (GCT), vertical oscillation (VO), cadence and step length late in a run against early on. GCT shortens with speed, so each run gets its own GCT-against-speed line and the late change is the residual at equal speed.

Races: change from km 1.5–4 to the last 2 km, at equal speed.

| Race | Speed | GCT | VO | Cadence | Step length |
| --- | --- | --- | --- | --- | --- |
| 27.04.2025 Aarau Running | -1 % | -4 ms | -3.5 mm | +1.7 spm | -30 mm |
| 02.08.2025 10K Andezeno | -11 % | -1 ms | -0.1 mm | +0.2 spm | +5 mm |
| 06.09.2025 10K Zürich | -4 % | +1 ms | +0.3 mm | -0.1 spm | +0 mm |
| 12.10.2025 10K | +0 % | -3 ms | -1.9 mm | +0.9 spm | -12 mm |
| 30.05.2026 10K Lenzburg | +1 % | -4 ms | -3.0 mm | +1.0 spm | -1 mm |
| 29.08.2026 10K Lenzburg | +0 % | -3 ms | -1.2 mm | +0.8 spm | +1 mm |
| 19.09.2026 10K | -2 % | -1 ms | -1.6 mm | -0.4 spm | +15 mm |
| 11.10.2026 10K Greinzach-Wylen | +3 % | -4 ms | -3.5 mm | +1.3 spm | -14 mm |

Long runs (12 km or more, 41): GCT at equal speed changes by a median +0.2 ms in the last 3 km; 0 runs rise by more than 5 ms.
- 2024: median -2.2 ms over 3 runs.
- 2025: median +1.1 ms over 14 runs.
- 2026: median -0.9 ms over 24 runs.

After climbs at 97 % LT or more (75 with flat ground either side): GCT at equal speed changes by a median +1.0 ms in the km after; +2.0 ms where the climb was flagged as a blow-up (1), +1.0 ms where not (74).

## VO2max and LT HR against races

Garmin's VO2max and lactate threshold HR as the watch stored them in each run, by month (last value), and each race's VDOT (Daniels' fitness score from the result, on the same scale as VO2max).

| Month | VO2max | LT HR | Runs |
| --- | --- | --- | --- |
| 07.2024 | 46.5 | 170 | 8 |
| 08.2024 | 47.6 | 166 | 16 |
| 09.2024 | 46.0 | 166 | 1 |
| 10.2024 | 46.5 | 168 | 17 |
| 11.2024 | 46.1 | 169 | 3 |
| 12.2024 | 46.0 | 172 | 2 |
| 01.2025 | 46.3 | 171 | 16 |
| 02.2025 | 46.2 | 171 | 10 |
| 03.2025 | 46.2 | 171 | 13 |
| 04.2025 | 47.0 | 172 | 18 |
| 05.2025 | 48.4 | 170 | 16 |
| 06.2025 | 47.9 | 170 | 11 |
| 07.2025 | 48.4 | 170 | 18 |
| 08.2025 | 48.8 | 171 | 18 |
| 09.2025 | 49.1 | 171 | 17 |
| 10.2025 | 49.9 | 171 | 17 |
| 11.2025 | 49.9 | 173 | 9 |
| 12.2025 | 47.0 | 174 | 7 |
| 01.2026 | 47.3 | 174 | 8 |
| 02.2026 | 47.7 | 173 | 11 |
| 03.2026 | 48.4 | 174 | 13 |
| 04.2026 | 48.5 | 174 | 11 |
| 05.2026 | 46.9 | 175 | 8 |
| 06.2026 | 48.7 | 172 | 12 |
| 07.2026 | 48.5 | 173 | 16 |
| 08.2026 | 50.2 | 179 | 17 |
| 09.2026 | 51.3 | 175 | 17 |
| 10.2026 | 51.3 | 177 | 12 |
| 11.2026 | 48.7 | 182 | 9 |
| 12.2026 | 48.9 | 182 | 1 |

| Race | Time | VDOT from result | Watch VO2max | Gap | Avg HR / LT HR |
| --- | --- | --- | --- | --- | --- |
| 27.04.2025 Aarau Running | 51:31 | 39.2 | 46.8 | -7.6 | 168 / 171 = 0.98 |
| 02.08.2025 10K Andezeno | 51:14 | 38.9 | 48.4 | -9.5 | 167 / 170 = 0.98 |
| 06.09.2025 10K Zürich | 50:34 | 39.5 | 48.8 | -9.3 | 170 / 171 = 0.99 |
| 12.10.2025 10K | 50:10 | 40.1 | 49.5 | -9.4 | 166 / 171 = 0.97 |
| 30.05.2026 10K Lenzburg | 55:37 | 35.7 | 46.9 | -11.2 | 172 / 175 = 0.98 |
| 29.08.2026 10K Lenzburg | 52:04 | 38.7 | 50.2 | -11.5 | 169 / 179 = 0.94 |
| 19.09.2026 10K | 49:21 | 40.5 | 51.1 | -10.6 | 173 / 175 = 0.99 |
| 11.10.2026 10K Greinzach-Wylen | 46:56 | 43.4 | 51.4 | -8.0 | 167 / 176 = 0.95 |

Your 10K results sit a median -9.4 points from the watch's VO2max (range -11.5 to -7.6). A race time predicted from the watch alone is off by that much.
Current watch VO2max 48.9 (02.12.2026) plus your usual gap gives a 10K of about 50:35 on a flat, cool course.

## Climb-effort tracker

Climbs reaching 95 % of LT HR or more, outside races and the first km. Planned = inside a work step of the coach's workout (target faster than the warm-up band). Added = in a warm-up, cool-down, easy step or a run without a workout. Climbs in the recovery between reps are counted apart: there HR is often still high from the rep before.

| Where in the run | Climbs | Hard (≥ 95 % LT) | Hard, planned | Hard, added | Share added |
| --- | --- | --- | --- | --- | --- |
| warm-up and cool-down | 50 | 12 | 0 | 12 | 24 % |
| easy steps and free runs | 32 | 11 | 0 | 11 | 34 % |
| recovery between reps | 81 | 30 | 0 | 30 | 37 % |
| work steps | 93 | 69 | 69 | 0 | 0 % |

Added hard climbs per month (and the minutes spent on them), last 12 months with any:

| Month | Added hard climbs | Minutes |
| --- | --- | --- |
| 07.2024 | 2 | 5 |
| 04.2025 | 1 | 3 |
| 05.2025 | 2 | 6 |
| 06.2025 | 3 | 9 |
| 08.2025 | 2 | 5 |
| 09.2025 | 2 | 3 |
| 10.2025 | 1 | 3 |
| 02.2026 | 1 | 3 |
| 03.2026 | 1 | 3 |
| 04.2026 | 3 | 9 |
| 07.2026 | 2 | 7 |
| 08.2026 | 3 | 31 |

## Load and readiness before your best and worst sessions

Session quality = average HR in the work stretches against what the heat model expects for that speed, weather and minute of the run, at your fitness of the same 3 weeks (lower = better). 59 quality sessions; best and worst fifth (11 each) compared.

| Before the session | Best fifth | Worst fifth |
| --- | --- | --- |
| HRV vs own 7-day average | -6 % (11) | -10 % (11) |
| Resting HR | 53 (11) | 52 (11) |
| Sleep, hours | 5.7 (11) | 6.4 (11) |
| Sleep score | 67 (11) | 70 (11) |
| Body Battery at the start | 59 (3) | 65 (5) |
| Training load, 7 days before | 503 (11) | 459 (11) |
| Acute:chronic load (7 d / 28 d x 4) | 1.00 (11) | 0.89 (11) |

Best: 28.07.2025 RGF 20' (-5.3 bpm), 14.09.2025 Buildrun (-4.2 bpm), 22.03.2026 HIIT 2K (-3.5 bpm), 06.07.2025 Lipolitico 1/2 (-3.3 bpm), 16.08.2026 SWSP-LT2 (-3.1 bpm)

Worst: 10.05.2026 Lipolitico 1/3 (+5.0 bpm), 24.08.2025 RGF 20' (+5.4 bpm), 16.11.2025 RGF 30' (+6.7 bpm), 30.10.2024 Progression Run (+6.8 bpm), 05.07.2026 RGF 1.5/2.5/1.5 (+8.2 bpm)
<!-- trends:end -->

## To do

## Open questions
- **Do carbon shoes shrink the gap between race result and watch VO2max?**
  - Only the Südwestzipfel-Lauf of 11.10.2026 was run in carbon shoes (owner, 01.12.2026): gap `−8.0` against a median of `−10.0` for the six races without them.
  - One race, and also your coolest and best-prepared one, so the `2` points cannot yet be put down to the shoes.
  - From 11.10.2026 every race counts as a carbon-shoe race and every other run as normal shoes (owner, 01.12.2026); revisit once there are `3` carbon races.
- **Is the LT HR of `182` (11.2026) real, or a watch estimate to discount?** A lab or field test would settle it.

## Decisions
- 01.12.2026: Shoes: races from 11.10.2026 on are run in carbon shoes, all other runs in normal shoes; no shoe logging needed unless that changes (owner). Replaced: a to-do to note shoes per race.

## Done
- [x] #todo 🔼 Rerun the heat model with solar radiation once the sync has back-filled it — reason: sun was the open question from 01.12.2026 ✅ 2026-12-01
- [x] #todo 🔼 Record the shoes for every race so far — reason: carbon-shoe check ✅ 2026-12-01

## Sources
- `raw/running/garmin/` (runs, original FIT files, Open-Meteo weather, wellness), analysed on 01.12.2026 with `scripts/trends.py`.
- VDOT: Daniels and Gilbert formula (Daniels' Running Formula). Drift mark of about 5 bpm: common coaching rule of thumb, not a study result.

## Related
- [[running]]
- [[run-analyses-criteria]]
- [[running-moc]]
- [[heat-acclimatisation]]
- [[uphill-effort-in-training]]
- [[heart-rate-race-pacing]]
- [[blowup-study]]
- [[climb-pacing-rules]]
