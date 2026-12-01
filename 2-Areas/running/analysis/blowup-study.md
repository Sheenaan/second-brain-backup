---
type: area
owner: claude
created: 2026-12-01
updated: 2026-12-01
tags: []
source: "raw/running/garmin/"
publish: false
draft: false
---
# Blow-up study

What comes before a blow-up in your runs. It covers all 351 Garmin runs (12.07.2024–29.11.2026) and was done on 01.12.2026; it is redone on request ("refresh blow-up study"). The rules drawn from it are in [[climb-pacing-rules]].

## Findings
1. **Races are where you blow up, and the start decides it.** In 4 of your 7 10K races, km 1 was 3–10 % faster than the rest of the race (grade-adjusted). All 4 had a slower second half (+1 to +6 %) and spent 16–24 minutes at or above your lactate threshold HR. In the other 3, km 1 was even or slower, the second half was even or faster, and you spent under 15 minutes above threshold. Your best 10K (Südwestzipfel-Lauf 11.10.2026, 46:54) was one of these.
2. **Early heart rate predicts it.** In every 10K where your HR averaged 94 % or more of LT HR over the first 2 km, the second half was slower. At 90–92 % it was even or faster.
3. **On climbs, heart rate against threshold matters more than pace.** At the Rotseelauf (29.08.2026, 105 m gain) you ran the climbs faster than an even-effort model suggests, but your HR peaked at 96 % of LT HR and the race stayed even. At Lenzburg the first climb, at km 1, took HR to 102 % of LT HR, and you stayed at or above threshold for the rest of the race. At Andezeno and Kressbronn the climbs came late (km 7.4 and 6.6) and also went to 102–103 %, but by then you were already above threshold from the fast start.
4. **In training, real blow-ups are rare.** Most of your runs are structured workouts. A slowdown after a climb is usually the planned recovery, and once those cases are removed, 13 of 265 climbs outside the warm-up show a blow-up. Of the 42 climbs inside a steady stretch (same effort from 1 km before to 2 km after), 4 blew up. Steeper climbs (5 % or more) went wrong more often: 3 of 11, against 1 of 31 at 3–5 %.
5. **Heat is still unclear.** Lenzburg was the hottest race (watch 29–35 °C) and the worst. Real weather per run arrives with the next daily sync; this study will be redone with it.

How sure: 7 races and 42 steady climbs is a small sample. The start and early-HR pattern holds in all 7 races; the climb thresholds rest on 4 races. Treat the rules as working rules and check them in each race autopsy.

## Races
Grade-adjusted pace counts descents as flat. Temperatures are the watch's (it reads high on the wrist).

| Date | Race | Time | Gain m | Watch °C | Km 1 vs rest | 2nd half | HR km 0–2 % LT | At/above LT | First climb peak % LT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 02.08.2025 | 10K Andezeno | 51:15 | 56 | 23–26 | −3 % | +6 % | 94 % | 24:10 | 102 % |
| 06.09.2025 | 10K Zürich | 50:32 | 28 | 24–28 | −4 % | +1 % | 94 % | 23:54 | no climb |
| 12.10.2025 | Südwestzipfel-Lauf, Grenzach-Wyhlen | 49:59 | 36 | 19–26 | +7 % | −2 % | 92 % | 14:59 | no climb |
| 30.05.2026 | 10K Lenzburg | 55:37 | 136 | 29–35 | −10 % | +6 % | 94 % | 16:34 | 102 % |
| 29.08.2026 | Rotseelauf, Ebikon | 52:01 | 105 | 23–25 | 0 % | 0 % | 90 % | 0:27 | 96 % |
| 19.09.2026 | 10K Kressbronn | 49:20 | 55 | 23–29 | −7 % | +2 % | 95 % | 23:14 | 103 % |
| 11.10.2026 | Südwestzipfel-Lauf, Grenzach-Wyhlen | 46:54 | 41 | 17–22 | +4 % | −4 % | 90 % | 1:35 | no climb |

Two 5K efforts (09.02.2025, 19.07.2026) were even or negative splits at 93–97 % early HR; over 5 km a high early HR costs less.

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

How hard you pushed the climb compared with the km before made no clear difference (8–12 % blown in every band).

## To do
- [ ] #todo 🔽 Redo the study with real weather and readiness data — reason: both are backfilled by the next daily sync after the change is merged (assumed) 📅 2026-12-10

## Sources
- raw/running/garmin/ (run JSONs and original FIT files), analysed with `scripts/run_analysis.py study` on 01.12.2026
- [[running-run-log]]

## Related
- [[climb-pacing-rules]]
- [[running]]
- [[running-run-log]]
- [[running-moc]]
