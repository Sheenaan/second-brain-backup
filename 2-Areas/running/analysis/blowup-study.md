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

What comes before a blow-up in your runs. It covers all 351 Garmin runs (12.07.2024–29.11.2026). Redone on 01.12.2026 with the Aarau run of 27.04.2025 added as a race (the watch had not flagged it) and with finding 1 on a fixed definition. First done on 01.12.2026 with the watch's temperature; redone the same evening with real weather (Open-Meteo: air, dew point, sun) and readiness (sleep, HRV, Body Battery, training load). It is redone on request ("redo blow-up study"). The rules drawn from it are in [[climb-pacing-rules]].

## Findings
1. **A fast start tends to go with a late fade, but the evidence is thin and not robust.** The earlier version compared km 1 with the whole rest of the race, and the next version used the second-half split (second-half pace divided by first-half pace). Both are partly circular: km 1 sits inside the first half, the denominator of that split, so a km 1 that is 7 % fast lowers the first-half pace by about 1.5 % and raises the split by the same amount without any slowdown. At Kressbronn that arithmetic is all of the +1.7 %. The clean measure is the fade: pace over km 6–10 against km 2–5, which excludes km 1. Fade by race: Andezeno +5.6 %, Lenzburg +4.7 %, Zürich 2025 +0.4 %, Rotseelauf +0.4 %, Kressbronn +0.1 %, Aarau −0.1 %, Südwestzipfel 2025 −1.3 %, Südwestzipfel 2026 −3.4 %. Km 1 against km 2–5 and the fade are correlated (Spearman ρ = −0.64: the faster the start, the larger the fade), but with 8 races that is not distinguishable from chance (exact two-sided p = 0.096). The direction is stable across other outcomes (raw-pace fade, pace over the last 3 km against km 2–5: ρ −0.45 to −0.76), the p-value is not (0.04 to 0.27), and the effect weakens with a different baseline (km 2–3: ρ −0.52, p = 0.20). The km 2–5 baseline was fixed after the half-split result. Against the half split, whose first half contains km 1, the same test gives ρ = −0.86, p = 0.011, which is the circular version. Only two races faded clearly: Lenzburg started fast (−7.4 %); Andezeno started level (0.0 %). Heat is a rival explanation: air temperature at the start against the fade gives ρ = +0.87 (p = 0.007), stronger than km 1, and air temperature also tracks km 1 (ρ = −0.83), so the two cannot be separated (finding 5).
2. **Early heart rate shows no detectable link to the fade.** Early HR (first 2 km, % of LT HR) against the fade gives ρ = +0.19, p = 0.67 over the 8 10Ks. Of the five races at 94–95 %, two faded (Andezeno, Lenzburg) and three did not (Zürich 2025, Kressbronn, Aarau); of the three at 90–92 %, none did. Counting the half split instead gives "4 of 5 slowed", but two of those four (Zürich 2025 and Kressbronn) are the arithmetic effect described under finding 1; Andezeno and Lenzburg are real slowdowns. With only 8 races the test has almost no power, and the sign depends on the definition (raw-pace fade: ρ = +0.55, p = 0.17). The three races at 90–92 % were also the coolest. Aarau (95 %, even) is the clearest case against a rule that high early HR leads to a fade. The two 5K efforts at 93–97 % also stayed even.
3. **On climbs, heart rate against threshold matters more than pace.** At the Rotseelauf (29.08.2026, 105 m gain) you ran the climbs faster than an even-effort model suggests, but your HR peaked at 96 % of LT HR on the first climb and 97 % on the second (race maximum 102 %), and the race stayed even. At Lenzburg the first climb, at km 1, took HR to 102 % of LT HR, and you spent 16:34 of the race at or above threshold. At Andezeno and Kressbronn the climbs came late (km 7.4 and 6.6) and also went to 102–103 %, but by then you were already above threshold from the fast early pace.
4. **In training, real blow-ups are rare.** Most of your runs are structured workouts. A slowdown after a climb is usually the planned recovery, and once those cases are removed, 13 of 265 climbs outside the warm-up show a blow-up. Of the 42 climbs inside a steady stretch (same effort from 1 km before to 2 km after), 4 blew up. Steeper climbs (5 % or more) went wrong more often: 3 of 11, against 1 of 31 at 3–5 %.
5. **Heat and the start cannot be separated; air temperature predicts the fade at least as well as km 1.** Against the fade, air temperature at the start gives ρ = +0.87 (exact p = 0.007); dew point +0.54 (p = 0.18); elevation gain +0.59 (p = 0.13); sleep −0.48 (p = 0.23). These tests used the same 8 races and were not chosen in advance. With real weather, only Lenzburg was hot (27.6–28.3 °C air, sun 900 W/m²); the other seven 10Ks were 13.7–20.5 °C. Humidity did not decide it either: the most humid race, the Rotseelauf (dew point 15.5 °C), stayed even, while Zürich 2025 (dew point 10.3 °C) slowed. Three of the four slowed races had a fast start (Andezeno did not), so heat and start cannot be separated in 8 races. Lenzburg was both the hottest race and the fastest start (−10 %).
6. **Heat shows only as a weak hint on climbs.** None of the 12 steady climbs below 10 °C blew up, against 4 of 30 at 10 °C or more, and none of the 8 under weak sun (below 100 W/m²). By chance alone a split this lopsided comes up about one time in four (one-sided Fisher test, p ≈ 0.25), so it is no evidence yet. Dew point showed no pattern (1 blown climb in each band).
7. **Readiness did not separate good races from bad.** Kressbronn had your best night before a race (7.9 h sleep, HRV 50 ms; Body Battery 88, second only to Lenzburg's 90) and still slowed after a fast start. The Südwestzipfel-Lauf 2025 followed 5.2 h of sleep and stayed even. Andezeno followed your worst night (4.8 h, sleep score 53) and slowed, but it also had a fast start. Training load in the 7 days before ranged 366–607 with no pattern.

How sure: low for findings 1–2 (8 10Ks; the p-value for finding 1 ranges from 0.04 to 0.27 across reasonable outcomes, and finding 2 has almost no power), low for 3, speculative for 5–7 (8 races, 42 steady climbs). Treat the rules as working rules and check them in each race autopsy.

## Your accounts of the races
Your own words of 02.12.2026, copied as given. They are not data and no test above uses them; they add what the numbers cannot show.
- Andezeno (02.08.2025): killed by the uphill, but the second half felt blown up from pace.
- Kressbronn (19.09.2026): killed by the last uphill, but you felt quite bad around halfway, after the downhill, again from pace.
- Lenzburg (30.05.2026): really under the sun, and you felt it a lot.
- Sicily (San Vito Lo Capo, 08.–19.06.2026): a nightmare. The long run dropped in pace considerably because you ran over the cliffs from downwind to upwind, and there was a lot of sun.
- South Tyrol (Ortisei and Selva di Val Gardena, 03.–06.08.2026): full sun; you threw yourself into a fountain of cold water and it was still very hot.

What this changes: two accounts (Andezeno, Kressbronn) say the second half went wrong from the early pace, not only from the climb. Kressbronn's fade is 0.1 % in the data and Andezeno's start was level, so these two accounts are not backed by the fade measure; they may describe how the race felt rather than a pace loss. Lenzburg's account fits the heat reading in finding 5 and does not remove the fast start. Sicily (08.06.2026 is the long run you meant, 13.0 km at 6:07/km): the weather service gave 21 °C and wind 13.6 km/h, but you felt about 30 °C all day, so the analyses now use the watch temperature as the air temperature for 08.–19.06.2026 (31 → 30 °C at the start and end of the long run; the watch reads a little high on the wrist) and keep the service's dew point (18.3 °C), sun and wind, which you accepted. The heat model in [[running-trends]] picks this up at the next rebuild. South Tyrol (03.08.2026, no weather-service data for that day; 05.08.2026 from the service): full sun, still very hot; treat pace and HR there as heat-affected.

## Races
Grade-adjusted pace counts descents as flat. Weather at the start (Open-Meteo archive for the start point; sun = shortwave radiation). Readiness from your watch for the night before.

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

Two 5K efforts were even or negative splits at 93–97 % early HR: 09.02.2025 (2.0 °C, −4 % second half) and 19.07.2026 (18.8 °C, −1 %). Over 5 km a high early HR costs less.

## Steady climbs
42 climbs with the same planned effort from 1 km before to 2 km after; 4 with a blow-up flag.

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

How hard you pushed the climb compared with the km before made no clear difference (8–12 % blown in every band). The 4 blown climbs: 11.04.2025 (8.9 %, 17.5 °C), 14.09.2025 (4.2 %, 19.1 °C), 30.05.2026 Lenzburg (5.7 %, 27.6 °C) and 29.08.2026 Rotseelauf (5.1 % at km 2.1, 18.4 °C; a 7.3 % climb followed at km 3.1, and the race still finished even).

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

## Done
- [x] #todo 🔽 Redo the study with real weather and readiness data — reason: both are backfilled by the next daily sync after the change is merged (assumed) 📅 2026-12-10 ✅ 2026-12-01

## Sources
- raw/running/garmin/ (run JSONs and original FIT files), analysed with `scripts/run_analysis.py study` on 01.12.2026, redone the same evening with real weather and readiness
- raw/running/garmin/weather/ (Open-Meteo, newest file per run) and raw/running/garmin/wellness/
- [[running-run-log]]

## Related
- [[climb-pacing-rules]]
- [[running]]
- [[running-run-log]]
- [[running-moc]]
