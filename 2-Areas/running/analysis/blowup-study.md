---
type: area
owner: claude
created: 2026-12-01
updated: 2026-12-02
tags: []
source: "raw/running/garmin/"
publish: false
draft: false
---
# Blow-up study

What comes before a blow-up in your runs. It covers all `351` Garmin runs (12.07.2024–29.11.2026). The rules drawn from it are in [[climb-pacing-rules]].

**History**
- First done on 01.12.2026 with the watch's temperature.
- Redone the same evening with real weather (Open-Meteo: air, dew point, sun) and readiness (sleep, HRV, Body Battery, training load).
- Redone again on 01.12.2026 with the Aarau run of 27.04.2025 added as a race (the watch had not flagged it) and with finding 1 on a fixed definition.
- On 02.12.2026 a review of recovery after reps and climbs was added (finding 8), to test your sense that you push too hard and then recover too slowly.
- It is redone on request ("redo blow-up study").

## Findings
1. **A fast start tends to go with a late fade, but the evidence is thin and not robust.**
   - **Circular measures:** the earlier version compared km 1 with the whole rest of the race; the next used the second-half split (second-half pace divided by first-half pace). Both are partly circular.
   - Km 1 sits inside the first half, the denominator of that split, so a km 1 that is `7 %` fast lowers the first-half pace by about `1.5 %` and raises the split by the same amount without any slowdown. At Kressbronn that arithmetic is all of the `+1.7 %`.
   - **Clean measure:** the fade, i.e. pace over km 6–10 against km 2–5, which excludes km 1.
   - **Fade by race:** Andezeno `+5.6 %`, Lenzburg `+4.7 %`, Zürich 2025 `+0.4 %`, Rotseelauf `+0.4 %`, Kressbronn `+0.1 %`, Aarau `−0.1 %`, Südwestzipfel 2025 `−1.3 %`, Südwestzipfel 2026 `−3.4 %`.
   - **Correlation:** km 1 against km 2–5 and the fade are correlated (Spearman `ρ = −0.64`: the faster the start, the larger the fade), but with 8 races that is *not* distinguishable from chance (exact two-sided `p = 0.096`).
   - **Robustness:** the direction is stable across other outcomes (raw-pace fade, pace over the last 3 km against km 2–5: `ρ` `−0.45` to `−0.76`), the p-value is not (`0.04` to `0.27`).
   - The effect weakens with a different baseline (km 2–3: `ρ = −0.52`, `p = 0.20`). The km 2–5 baseline was fixed *after* the half-split result.
   - Against the half split, whose first half contains km 1, the same test gives `ρ = −0.86`, `p = 0.011`, which is the circular version.
   - Only two races faded clearly: Lenzburg started fast (`−7.4 %`); Andezeno started level (`0.0 %`).
   - **Rival explanation:** heat. Air temperature at the start against the fade gives `ρ = +0.87` (`p = 0.007`), stronger than km 1, and air temperature also tracks km 1 (`ρ = −0.83`), so the two cannot be separated (finding 5).
2. **Early heart rate shows no detectable link to the fade.**
   - Early HR (first `2 km`, `%` of LT HR) against the fade gives `ρ = +0.19`, `p = 0.67` over the 8 10Ks.
   - Of the five races at `94–95 %`, two faded (Andezeno, Lenzburg) and three did not (Zürich 2025, Kressbronn, Aarau); of the three at `90–92 %`, none did.
   - Counting the half split instead gives "4 of 5 slowed", but two of those four (Zürich 2025 and Kressbronn) are the arithmetic effect described under finding 1; Andezeno and Lenzburg are real slowdowns.
   - With only 8 races the test has almost no power, and the sign depends on the definition (raw-pace fade: `ρ = +0.55`, `p = 0.17`).
   - The three races at `90–92 %` were also the coolest.
   - Aarau (`95 %`, even) is the clearest case against a rule that high early HR leads to a fade.
   - The two 5K efforts at `93–97 %` also stayed even.
3. **On climbs, heart rate against threshold matters more than pace.**
   - **Rotseelauf** (29.08.2026, `105 m` gain): you ran the climbs faster than an even-effort model suggests, but your HR peaked at `96 %` of LT HR on the first climb and `97 %` on the second (race maximum `102 %`), and the race stayed even.
   - **Lenzburg:** the first climb, at km 1, took HR to `102 %` of LT HR, and you spent `16:34` of the race at or above threshold.
   - **Andezeno and Kressbronn:** the climbs came late (km `7.4` and `6.6`) and also went to `102–103 %`, but by then you were already above threshold from the fast early pace.
4. **In training, real blow-ups are rare.**
   - Most of your runs are structured workouts. A slowdown after a climb is usually the planned recovery.
   - Once those cases are removed, `13` of `265` climbs outside the warm-up show a blow-up.
   - Of the `42` climbs inside a steady stretch (same effort from `1 km` before to `2 km` after), `4` blew up.
   - Steeper climbs (`5 %` or more) went wrong more often: `3` of `11`, against `1` of `31` at `3–5 %`.
5. **Heat and the start cannot be separated; air temperature predicts the fade at least as well as km 1.**
   - Against the fade, air temperature at the start gives `ρ = +0.87` (exact `p = 0.007`); dew point `+0.54` (`p = 0.18`); elevation gain `+0.59` (`p = 0.13`); sleep `−0.48` (`p = 0.23`).
   - These tests used the same 8 races and were *not* chosen in advance.
   - With real weather, only Lenzburg was hot (`27.6–28.3 °C` air, sun `900 W/m²`); the other seven 10Ks were `13.7–20.5 °C`.
   - Humidity did not decide it either: the most humid race, the Rotseelauf (dew point `15.5 °C`), stayed even, while Zürich 2025 (dew point `10.3 °C`) slowed.
   - Three of the four slowed races had a fast start (Andezeno did not), so heat and start cannot be separated in 8 races.
   - Lenzburg was both the hottest race and the fastest start (`−10 %`).
6. **Heat shows only as a weak hint on climbs.**
   - None of the `12` steady climbs below `10 °C` blew up, against `4` of `30` at `10 °C` or more, and none of the `8` under weak sun (below `100 W/m²`).
   - By chance alone a split this lopsided comes up about one time in four (one-sided Fisher test, `p ≈ 0.25`), so it is *no evidence yet*.
   - Dew point showed no pattern (`1` blown climb in each band).
7. **Readiness did not separate good races from bad.**
   - **Kressbronn:** your best night before a race (`7.9 h` sleep, HRV `50 ms`; Body Battery `88`, second only to Lenzburg's `90`), and it still slowed after a fast start.
   - **Südwestzipfel-Lauf 2025:** followed `5.2 h` of sleep and stayed even.
   - **Andezeno:** followed your worst night (`4.8 h`, sleep score `53`) and slowed, but it also had a fast start.
   - **Training load** in the 7 days before ranged `366–607` with no pattern.
8. **Recovery after reps: no sign of a blow-out after hard reps; slow recoveries are a habit of hill sessions.**
   - **Hypothesis** (02.12.2026): after sprints and uphill efforts you push too hard, blow out, and recover too slowly.
   - **Sample:** `908` planned rep → recovery pairs in `118` sessions (08.01.2025–28.11.2026; both laps carry a pace target from the workout).
   - **Hill reps:** the recovery was slower than the slow end of the plan in `96` of `117` (`82 %`): median `10:19/km` against `7:27/km`, with `42 %` of the recovery time below `1.5 m/s` (walking or standing).
   - **Other reps:** after short flat reps (sprints, `30 s` or `200 m` or less) it was `17 %`, after longer intervals `7 %`.
   - **But** the slow hill recovery came after almost every rep, not after the hard ones: only `15` of `117` hill reps ran faster than plan and `4` reached LT HR, and the 4 sessions with both kinds of rep showed no difference (`−0.2 pp`).
   - **Short flat reps run faster than plan:** the recovery in the same session was `2.1 %` slower than after in-band reps (about `9 s/km`; `22` sessions, `14` slower, `p = 0.047`).
   - Yet HR at the end of the recovery was `0.9` points of LT HR lower, not higher.
   - The next rep was again over plan in `63 %` of cases and below plan in `14 %` (`11 %` after an in-band rep).
   - **Reps at LT HR:** not followed by slower recoveries (`15` sessions, `−1.3 pp`, `p = 0.36`).
   - **Steady climbs in continuous runs** (`42`): a higher HR peak did not slow the `500 m` after (`rho +0.02`) and only hinted at a slower `2 km` after (`rho +0.32`, `p = 0.06`, `37` climbs).
   - Details in "Recovery after reps and climbs" below.

**How sure**
- **Low** for findings 1–2 (8 10Ks; the p-value for finding 1 ranges from `0.04` to `0.27` across reasonable outcomes, and finding 2 has almost no power).
- **Low** for 3.
- **Speculative** for 5–7 (8 races, `42` steady climbs).
- **Finding 8:** moderate that over-paced reps do not wreck the recovery or the next rep on flat sessions (`40` short and `73` interval sessions); low for hill sessions (`4` comparable sessions, and `25 s` reps are too short for HR to show the effort).
- Treat the rules as working rules and check them in each race autopsy.

## Your accounts of the races
Your own words of 02.12.2026, copied as given. They are *not* data and no test above uses them; they add what the numbers cannot show.
- Andezeno (02.08.2025): killed by the uphill, but the second half felt blown up from pace.
- Kressbronn (19.09.2026): killed by the last uphill, but you felt quite bad around halfway, after the downhill, again from pace.
- Lenzburg (30.05.2026): really under the sun, and you felt it a lot.
- Sicily (San Vito Lo Capo, 08.–19.06.2026): a nightmare. The long run dropped in pace considerably because you ran over the cliffs from downwind to upwind, and there was a lot of sun.
- South Tyrol (Ortisei and Selva di Val Gardena, 03.–06.08.2026): full sun; you threw yourself into a fountain of cold water and it was still very hot.

**What this changes**
- Two accounts (Andezeno, Kressbronn) say the second half went wrong from the early pace, not only from the climb.
- Kressbronn's fade is `0.1 %` in the data and Andezeno's start was level, so these two accounts are *not* backed by the fade measure; they may describe how the race felt rather than a pace loss.
- Lenzburg's account fits the heat reading in finding 5 and does not remove the fast start.

**Sicily** (08.06.2026 is the long run you meant, `13.0 km` at `6:07/km`)
- The weather service gave `21 °C` and wind `13.6 km/h`, but you felt about `30 °C` all day.
- So the analyses now use the watch temperature as the air temperature for 08.–19.06.2026 (`31 → 30 °C` at the start and end of the long run; the watch reads a little high on the wrist).
- They keep the service's dew point (`18.3 °C`), sun and wind, which you accepted.
- The heat model in [[running-trends]] picks this up at the next rebuild.

**South Tyrol** (03.08.2026, no weather-service data for that day; 05.08.2026 from the service)
- Full sun, still very hot.
- Treat pace and HR there as heat-affected.

## Races
Grade-adjusted pace counts descents as flat.

- **Weather** at the start: Open-Meteo archive for the start point; sun = shortwave radiation.
- **Readiness** from your watch for the night before.

| Date | Race | Time | Gain m | Air °C | Dew point °C | Sun W/m² | Sleep h | HRV ms | Km 1 vs rest | Km 1 vs km 2–5 | 2nd half | Fade km 6–10 | HR km 0–2 % LT | At/above LT | First climb peak % LT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 27.04.2025 | 10K Aarau | 51:36 | 20 | 15.8 | 9.2 | 729 | 6.4 | 42 | +3 % | +3 % | −1 % | −0.1 % | 95 % | 13:36 | no climb |
| 02.08.2025 | 10K Andezeno | 51:15 | 56 | 19.5 | 14.9 | 281 | 4.8 | 35 | −3 % | 0 % | +6 % | +5.6 % | 94 % | 24:10 | 102 % |
| 06.09.2025 | 10K Zürich | 50:32 | 28 | 20.5 | 10.3 | 675 | 6.5 | 50 | −4 % | −3 % | +1 % | +0.4 % | 94 % | 23:54 | no climb |
| 12.10.2025 | Südwestzipfel-Lauf, Grenzach-Wyhlen | 49:59 | 36 | 14.2 | 8.5 | 456 | 5.2 | 41 | +7 % | +6 % | −2 % | −1.3 % | 92 % | 14:59 | no climb |
| 30.05.2026 | 10K Lenzburg | 55:37 | 136 | 27.6 | 8.1 | 900 | 5.7 | 43 | −10 % | −7 % | +6 % | +4.7 % | 94 % | 16:34 | 102 % |
| 29.08.2026 | Rotseelauf, Ebikon | 52:01 | 105 | 18.4 | 15.5 | 414 | 6.2 | 37 | 0 % | +1 % | 0 % | +0.4 % | 90 % | 0:27 | 96 % |
| 19.09.2026 | 10K Kressbronn | 49:20 | 55 | 18.9 | 12.6 | 618 | 7.9 | 50 | −7 % | −7 % | +2 % | +0.1 % | 95 % | 23:14 | 103 % |
| 11.10.2026 | Südwestzipfel-Lauf, Grenzach-Wyhlen | 46:54 | 41 | 13.7 | 7.5 | 414 | 6.6 | 34 | +4 % | +2 % | −4 % | −3.4 % | 90 % | 1:35 | no climb |

Two 5K efforts were even or negative splits at `93–97 %` early HR: 09.02.2025 (`2.0 °C`, `−4 %` second half) and 19.07.2026 (`18.8 °C`, `−1 %`). Over `5 km` a high early HR costs less.

## Steady climbs
`42` climbs with the same planned effort from `1 km` before to `2 km` after; `4` with a blow-up flag.

| HR peak % of LT HR | Climbs | Blown |
| --- | --- | --- |
| below 90 % | 4 | 0 |
| 90–95 % | 18 | 1 (6 %) |
| 95–100 % | 13 | 2 (15 %) |
| 100 % or more | 7 | 1 (14 %) |

| Grade | Climbs | Blown |
| --- | --- | --- |
| 3–5 % | 31 | 1 (3 %) |
| 5–6 % | 6 | 2 (33 %) |
| 6 % or more | 5 | 1 (20 %) |

| Air at the start | Climbs | Blown |
| --- | --- | --- |
| below 10 °C | 12 | 0 |
| 10–18 °C | 7 | 1 |
| 18–24 °C | 14 | 2 |
| 24 °C or more | 9 | 1 |

| Sun at the start | Climbs | Blown |
| --- | --- | --- |
| below 100 W/m² | 8 | 0 |
| 100–400 W/m² | 19 | 1 |
| 400–700 W/m² | 10 | 2 |
| 700 W/m² or more | 5 | 1 |

How hard you pushed the climb compared with the km before made no clear difference (`8–12 %` blown in every band).

**The 4 blown climbs**
- 11.04.2025 (`8.9 %`, `17.5 °C`)
- 14.09.2025 (`4.2 %`, `19.1 °C`)
- 30.05.2026 Lenzburg (`5.7 %`, `27.6 °C`)
- 29.08.2026 Rotseelauf (`5.1 %` at km `2.1`, `18.4 °C`; a `7.3 %` climb followed at km `3.1`, and the race still finished even)

## Recovery after reps and climbs
Added 02.12.2026 from `scripts/run_analysis.py recovery` (PR #49).

**Definitions**
- **Pair:** an active lap with a pace target followed by a recovery lap with a pace target.
- **Kind:** *hill* if most reps of that step climb `3 %` or more; *short* if `30 s` or `200 m` or less; else *interval*.
- **Over plan:** faster than the fast end of the rep's target.
- **At LT HR:** the rep's maximum HR reached the LT HR in the file.
- The definitions were fixed *after* a first exploratory pass on the same data, so they are not pre-registered.
- Three other measures were dropped there for measurement reasons (shared GPS lap boundary, shared denominator, regression to the mean; listed in PR #49).

**Same-session comparisons**
- Use one rep step of one session (same plan, day and course).
- Remove a linear trend over the rep number (fatigue, HR drift).
- Need `4` pairs.
- Test the per-session differences with a sign-flip test.

| Kind | Pairs | Sessions | Reps over plan | Reps at LT HR | Recovery slower than plan | Median recovery pace | Plan, slow end | Time below 1.5 m/s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hill | 117 | 16 | 15 | 4 | 96 (82 %) | 10:19 | 7:27 | 42 % |
| short | 442 | 40 | 216 | 19 | 74 (17 %) | 7:04 | 7:27 | 0 % |
| interval | 349 | 73 | 101 | 62 | 23 (7 %) | 6:50 | 7:32 | 0 % |

| Kind | Rep class | Measure | Sessions | Reps | Difference | p |
| --- | --- | --- | --- | --- | --- | --- |
| hill | over plan vs in band | recovery pace vs plan | 4 | 4 vs 21 | −0.2 pp | 0.62 |
| short | over plan vs in band | recovery pace vs plan | 22 | 100 vs 124 | −2.1 pp | 0.047 |
| short | over plan vs in band | HR at end of recovery, % LT | 22 | 100 vs 124 | −0.9 pp | 0.10 |
| interval | over plan vs in band | recovery pace vs plan | 7 | 22 vs 26 | 0.0 pp | 1.00 |
| all | over plan vs in band | recovery pace vs plan | 33 | 126 vs 171 | −1.4 pp | 0.054 |
| all | over plan vs in band | HR at end of recovery, % LT | 33 | 126 vs 171 | −0.6 pp | 0.13 |
| all | at LT HR vs below | recovery pace vs plan | 15 | 44 vs 90 | −1.3 pp | 0.36 |
| all | at LT HR vs below | HR at end of recovery, % LT | 15 | 44 vs 90 | +0.5 pp | 0.60 |

Negative pace difference = slower recovery. The script prints the remaining rows (hill and interval HR, short and interval at LT HR); all have `p` above `0.3`.

| This rep (short and interval) | Next rep over plan | In band | Below plan |
| --- | --- | --- | --- |
| over plan (219) | 63 % | 23 % | 14 % |
| in band (211) | 27 % | 62 % | 11 % |
| below plan (81) | 30 % | 35 % | 36 % |

**What it means for you**
- **The slow recovery you feel is real in hill sessions,** but the data ties it to the session type, not to how hard you ran the rep.
  - Two readings fit: you walk or stand on the way down (`42 %` of the time), or the plan's flat-jog recovery pace does not fit a jog back down a short steep hill.
  - The data cannot tell these apart, and it cannot rule out a blow-out on hills: `4` comparable sessions are too few, and HR lags 1–3 minutes, so a `25 s` rep barely moves it.
- **On flat sprints,** going over plan costs a slightly slower jog (about `9 s/km`), with no HR sign of a blow-out and no cost to the next rep.
  - A plausible reading is that you ease off on purpose after a fast rep.
- **On climbs in continuous runs,** only the `2 km` after hints at a cost of a high HR peak, which fits findings 3 and 4.
- **Not tested:**
  - GPS error at lap ends (about `5 m`, which on a `200 m` rep is `2.5 %`, the size of the sprint effect).
  - Recovery laps without a pace target (`778` standing "rest" laps).
  - Your RPE, which the watch rarely holds for these sessions.
  - Your race accounts (Andezeno, Kressbronn) describe a blow-out over a whole race, which this review of single reps does not measure.

## Verification
Blind check of 01.12.2026 (Routine 5) after the redo of 02.12.2026: Claude Sonnet 5.5, a fresh agent without the thread. Earlier checks (Sonnet and Opus, 01.12.2026) are replaced by this one; their ratings on findings 3–7 and the tables stand unless listed below.

- Race table, Aarau row, Start tests, per-race fade values: hold. The checker recomputed ρ and exact p with its own code (−0.64 / 0.096, +0.19 / 0.665, −0.86 / 0.011).
- Circularity of the half split: holds. Without km 1 in the first half, Kressbronn +1.7 % becomes +0.1 % and Zürich +1.1 % becomes +0.4 %.
- Finding 1 as first written ("no test below p = 0.05"): wrong, because the last-3-km outcome gives p = 0.037. Reworded to "not robust"; the p-value ranges from 0.04 to 0.27 across outcomes.
- Finding 1, fast start predicts fade: weak. The sign is stable but 8 races cannot settle it; the km 2–5 baseline was set after the half-split result, and km 2–3 weakens it (p = 0.20).
- Finding 2, "did not predict": weak. n = 8 has almost no power and the sign flips with the definition (raw fade ρ = +0.55). Reworded to "no detectable link".
- Finding 2, "three of those four are arithmetic": wrong; two are (Zürich, Kressbronn). Corrected.
- Finding 5, "weather does not explain": wrong as headlined. Air temperature against fade gives ρ = +0.87 (p = 0.007), stronger than km 1, and the two are confounded (ρ = −0.83). Headline corrected.
- Rule 2 (reworded as a precaution): holds. The 91 % cap sits in a gap in the data (92–94 %), so no data constrain it.
- Rule 1 evidence ("in every 10K where km 1 was faster than the rest, the second half was slower"): weak, because it uses the circular half split; with the fade only 2 of 4 fast starters faded. Reworded on 02.12.2026 at your instruction, as a precaution with the fade figures.
- Heat-driven alternative for finding 1: not excluded.

Not checked: finding 3, findings 4, 6 and 7, the wellness and weather raw files, your accounts, the 5K rows, the grade-adjustment model.


### Finding 8 (recovery review)
Blind check of 02.12.2026 (Routine 5): Claude Sonnet 5.5, a fresh agent without the thread. It ran `run_analysis.py recovery` from PR #49 and recounted the hill pairs from the FIT files itself. Every number in finding 8 and its section reproduces; no claim was rated wrong.

- Counts (908 pairs, 118 sessions, kind table, next-rep table): holds. Own recount: 96 hill recoveries slower than plan, as in the note.
- Hill recovery slower than plan in 96 of 117, median 10:19 against 7:27: holds.
- "42 % of the recovery time below 1.5 m/s": weak. It is the median per-pair share of watch samples, not pooled time.
- Slow hill recovery after easy reps too (15 over plan, 4 at LT HR): holds, but 8 of the 15 over-plan hill reps come from one session (01.08.2026).
- Hill over plan vs in band (−0.2 pp, 4 sessions): weak. 4 sessions cannot show an effect; it is not evidence of none.
- Short reps over plan, recovery 2.1 % slower (p = 0.047): weak. Unadjusted; it is the only one of about 26 tests below 0.05, and GPS lap-end error (about 2.5 % on a 200 m rep) is the same size.
- HR at end of recovery 0.9 points lower: holds as "no sign of a rise" (p = 0.10); weak as "lower".
- Next-rep table: holds as counts; only 511 pairs have a next rep in the same step, and consecutive reps are not independent, so no significance applies.
- At-LT reps not followed by slower recoveries (−1.3 pp, p = 0.36, 15 sessions): weak. The sign is slower and the test has low power; "no clear effect" is the safer reading.
- Steady climbs (rho +0.02; +0.32, p = 0.06): holds.
- How sure, definitions stated as post-exploration, "What it means" bullets: hold; "you ease off on purpose" is a labelled guess.
- Main conclusion: holds for flat sessions; untestable for hills, as the note says. Hill sessions are not uniform: 11 of 14 had 70 % or more slow recoveries, 3 did not (01.03.2025, 05.04.2025, 26.12.2025).

Not checked: HR lag at lap ends, the 778 rest laps without a target, downhill grade of hill recoveries, record-level GPS error, LT HR drift across the at-LT classes, rep-number effects beyond a linear trend, independence of the steady climbs.

## Done
- [x] #todo 🔽 Redo the study with real weather and readiness data — reason: both are backfilled by the next daily sync after the change is merged (assumed) 📅 2026-12-10 ✅ 2026-12-01

## Sources
- raw/running/garmin/ (run JSONs and original FIT files), analysed with `scripts/run_analysis.py study` on 01.12.2026, redone the same evening with real weather and readiness
- raw/running/garmin/weather/ (Open-Meteo, newest file per run) and raw/running/garmin/wellness/
- [[running-run-log]]
- `scripts/run_analysis.py recovery` (PR #49) on 02.12.2026: lap targets (workout steps), laps and records from raw/running/garmin/fit/

## Related
- [[climb-pacing-rules]]
- [[hill-sprint-grade]]
- [[running]]
- [[running-run-log]]
- [[running-moc]]
