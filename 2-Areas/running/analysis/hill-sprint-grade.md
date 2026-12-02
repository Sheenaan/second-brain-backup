---
type: area
owner: claude
created: 2026-12-02
updated: 2026-12-02
tags: [hill-training]
source: "raw/running/garmin/"
publish: false
draft: false
---
# Hill sprint grade

How steep your uphill sprints (10–30 s reps) really are, against the coach's 6–8 %, and whether a steeper grade explains the fade over the repeats. Covers 15 hill sprint sessions from 10.01.2025 to 28.11.2026: 13 in Zurich, 1 in Sicily (San Vito Lo Capo, 12.06.2026, the only hill session of the 08.–19.06.2026 stay) and 1 in Andezeno. Done on 02.12.2026 with `scripts/run_analysis.py hillgrade`; it follows up finding 8 of the [[blowup-study]].

## Findings
1. **Your hill sprints run on 10–13 %, not 6–8 %.** Zurich: two hills, 12.6 % (hill A, 10 days, 53 reps) and 11.0 % (hill B, 8 days, 55 reps); 106 of 108 reps above 8 %, 101 above 10 %. The two reps at 6–8 % are both from 10.01.2025 (10 s reps, the noisiest day). Sicily: 9.7 % (9 reps, 9.0–10.2 %), all above 8 %. Andezeno: 12.0 %. Neither half of any rep is in the 6–8 % band: the lower and upper halves of the reps measure 9.0–13.1 % and 9.6–13.4 % (session medians), so there is no flatter start or top to use.
2. **The measurement error is far smaller than the gap.** Same hill, same day, grade varies by 0.6–0.7 percentage points between reps (pooled SD); across days by 0.6–0.9 points. The cautious cross-check, the net rise between lap start and end without correcting for the altimeter's lag, still gives 9.3–12.4 % for every 20–30 s session. Only the watch's own lap ascent reads lower (1.4–10.7 %), because it counts whole metres and lags; it is the figure Garmin Connect shows per lap, and it understates short climbs.
3. **At the plan's pace, the steeper hill makes each rep much harder than intended.** By the running cost model of Minetti et al. (2002), a metre at 11.9 % (Zurich) costs about 26 % more energy than at 7 %, the middle of the coach's band; Sicily at 9.7 % about 14 % more. The model is for steady running, so for sprints this is a rule of thumb, not a measurement. You still hit the pace target in 70 of 108 Zurich reps (33 slower, 5 faster) and 7 of 9 in Sicily.
4. **Steeper grade does slow each rep.** In the 5 sessions that used both Zurich hills, reps on the steeper hill (A, about 1.6 points steeper) were 1.7–7.2 % slower than reps of the same length on hill B. The cost model gives 7.1 % more energy per metre on hill A, so the slowdowns of 18.07.2025 (`4.3–6.1 %`) and 30.01.2026 (`7.2 %`) are what equal effort would produce; the three rows of 10.01.2025, 14.02.2025 and 05.04.2025 (`1.7–2.2 %`) are smaller. The order is mixed in: in 4 of these sessions the steep reps came first (rep 1, or reps 1–2), in one (18.07.2025) they came after the flatter ones.
5. **A grade that stays the same can still cause a fade, through fatigue that builds up over the reps; the data neither confirm nor rule this out.** *Corrected 02.12.2026 after your objection.* The first version said a constant grade "cannot by itself" make rep 3 slower than rep 1. That was wrong: a constant load above threshold builds fatigue rep after rep.
   - **Above threshold:** the first third of each step's reps ran at a median `124 %` of your threshold power (FTP) in hill sessions, against `82 %` in flat sprint sessions; `13 of 15` hill sessions were above FTP. *FTP is a 20–60 min measure, so sprints above it are normal; this alone does not show an excess load.* Garmin running power is a model and is short-sampled on 10–30 s reps.
   - **Like for like, lower effort faded as much:** flat sessions with 20–30 s fast reps (`4`) ran at `84 %` FTP and faded `−5.6 %` (median); hill sessions with reps of 16 s or more (`11`) ran at `141 %` and faded `−2.9 %` (checker's recount). *Against effort as the driver, but 4 flat sessions cannot settle it.*
   - **Across all sprint sessions:** power % FTP against fade gives ρ = `−0.30` (p = `0.038`, `47` sessions), but it is carried by 10 s strides (`25` of the `32` flat sessions) and partly circular (the first third is also the fade's baseline). Sessions with reps of 15 s or more: ρ = `+0.07` (`20`, checker).
   - **Between hill sessions:** effort did not track the fade (ρ = `+0.07`, p = `0.80`, `15`). Grade against fade: ρ = `−0.35` (p = `0.21`); leave-one-out `−0.54` to `−0.21`, always negative; steeper half `−4.7 %`, flatter half `+2.5 %` (medians); single-hill sessions ρ = `−0.38` (p = `0.28`, checker).
   - **Sicily:** the flattest hill (`9.7 %`), the highest effort (`158 %` FTP), `31 °C` (watch), third-largest fade (`−6.8 %`). *A single case, confounded with heat.*
   - **Rival, heat:** ρ = `−0.46` against the fade (p = `0.09`); it does not move with grade (ρ = `+0.17`), though two of the three warm sessions were on the steep hill A.
   - **Unexplained:** 28.11.2026 had the largest fade (`−14.7 %`) at one of the lowest efforts (`95 %` FTP), at `−1 °C`, with 10 reps of a fixed `80 m`.
   - **Rep-to-rep grade noise** explains about `0.3 %` of a rep's speed (checker's regression); reps per step did not track the fade (ρ = `−0.16`).
6. **Hill sprints fade more than flat sprints, but not clearly.** Median fade −2.9 % in hill sessions against +0.7 % in 32 flat sprint sessions with a pace target of 4:00/km or faster (permutation p = 0.19).

How sure: high for findings 1–2 (127 reps, error well below the gap; not checked against a terrain model). Low for 3 (the cost model is for steady running, and nothing in the data shows the coach's paces assumed 6–8 %) and 4 (5 sessions, 3 with a single steep rep, order confounded). Low for 5–6: 15 hill sessions, the tests were not set in advance (the power test was added after your objection), heat cannot be separated from grade in so few sessions, and the hill-against-flat effort result is confounded with session type (mostly 10 s strides on the flat) and partly circular.

Falsifier: steady above-threshold effort causing cumulative fade over the repeats, not grade: checked, uncheckable. Against it, flat sessions of 20–30 s reps at `84 %` FTP faded as much as hill sessions at `141 %` (`4` sessions), and effort did not track the fade between hill sessions (ρ = `+0.07`, `15`); neither result has the power to rule it out (finding 5).

## Sessions
Grade = slope of barometric altitude against watch distance inside the rep. Fade = last third of a step's reps against the first third (negative = slower). Air = mean of start and end (Sicily: watch temperature, see [[blowup-study]]).

| Date | Place | Session | Hill | Reps | Rep length | Grade % | SD between reps | Net rise, no lag % | Watch lap ascent % | Reps in pace band | Air °C | Fade % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10.01.2025 | Zurich | Allunghi in salita | A, B | 10 | 10 s | 8.9 | 2.4 | 4.6 | 1.4 | 1 of 10 | 2 | −4.4 |
| 14.02.2025 | Zurich | Salite Brevi | A, B | 10 | 15 s | 11.8 | 0.7 | 7.6 | 3.4 | 8 of 10 | −1 | +6.3 |
| 01.03.2025 | Zurich | Salite Miste | B | 6 | 20–30 s | 11.6 | 0.2 | 9.3 | 5.9 | 3 of 6 | 4 | +4.6 |
| 14.03.2025 | Zurich | Salite Miste | B | 6 | 20–30 s | 11.5 | 0.5 | 9.8 | 8.4 | 5 of 6 | 6 | +3.4 |
| 05.04.2025 | Zurich | Salite Medie | A, B | 6 | 30 s | 10.5 | 0.8 | 9.8 | 8.2 | 4 of 6 | 18 | +2.5 |
| 18.07.2025 | Zurich | Salite Miste | A, B | 9 | 20–30 s | 12.3 | 1.2 | 11.5 | 8.7 | 6 of 9 | 16 | −4.2 |
| 26.08.2025 | Zurich | Salite Medie | A | 8 | 30 s | 12.3 | 0.3 | 12.1 | 9.9 | 5 of 8 | 22 | −8.8 |
| 12.09.2025 | Zurich | Salite Miste | A | 9 | 20–30 s | 11.9 | 0.6 | 12.4 | 9.4 | 6 of 9 | 15 | −2.9 |
| 27.09.2025 | Zurich | Salite Medie | A | 8 | 30 s | 12.6 | 0.3 | 12.2 | 10.7 | 6 of 8 | 10 | +0.5 |
| 26.12.2025 | Andezeno | Allunghi in salita | C | 10 | 10 s | 12.0 | 0.7 | 9.4 | 7.8 | 7 of 10 | 7 | −5.3 |
| 30.01.2026 | Zurich | Salite Brevi | A, B | 10 | 15 s | 10.9 | 1.0 | 10.0 | 6.0 | 9 of 10 | 0 | +3.8 |
| 13.02.2026 | Zurich | Salite Miste | B | 9 | 20–30 s | 10.9 | 0.6 | 10.1 | 7.7 | 9 of 9 | 6 | −2.4 |
| 12.06.2026 | Sicily | Salite Miste | D | 9 | 20–30 s | 9.7 | 0.3 | 9.5 | 7.9 | 7 of 9 | 31 | −6.8 |
| 10.07.2026 | Zurich | Salite Miste | A | 7 | 20–30 s | 12.9 | 0.4 | 12.4 | 9.5 | 5 of 7 | 31 | −6.1 |
| 28.11.2026 | Zurich | Salite 80 | A | 10 | 16–21 s | 12.9 | 0.7 | 12.1 | 9.4 | 3 of 10 | −1 | −14.7 |

| Hill | Place | Days | Reps | Grade % | Day medians % | SD between days | SD between reps, same day |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | Zurich | 10 | 53 | 12.6 | 11.9–13.8 | 0.6 | 0.6 |
| B | Zurich | 8 | 55 | 11.0 | 8.7–11.7 | 0.9 | 0.7 |
| C | Andezeno | 1 | 10 | 12.0 | 12.0 | | 0.7 |
| D | Sicily | 1 | 9 | 9.7 | 9.7 | | 0.3 |

Hills A and B start about 55 m apart; they may be two stretches of the same road. The script prints the per-rep detail, the two-hill sessions and the 32 flat sessions.

## How the grade was measured
- Data: your Forerunner 265S records barometric altitude (0.2 m steps) and GPS distance once a second. A rep is an active lap of 8–35 s; a session counts as a hill sprint session when the median grade of its reps is 5 % or more (no session falls between 3.5 % and 8.9 %).
- Grade: a straight-line fit of altitude against distance over the rep, from 2 s after the lap start (to skip the standing start). The altimeter lags the climb by a few seconds; the script finds the lag (0–6 s) that best fits a straight line in each session (1–5 s found) and shifts the altitude by it. Cross-checks: net rise with and without the lag, and the watch's lap ascent.
- Uncertainty: the spread between reps on the same hill and day (0.6–0.7 points) and between days (0.6–0.9 points) is the measured error. Not measured: a GPS distance error that is the same on every rep (a 5 % overestimate of distance would make 12.0 % read as 11.4 %; this is a general figure, not checked here), and a terrain-model cross-check.
- Same hill = rep start points within 40 m. Fade = per step (same rep length), mean speed of the last third of its reps against the first third; with 2–3 reps per step that is the last rep against the first.
- Definitions changed after a first pass on the same data: the watch's lap ascent missed two hill sessions (10.01.2025, 14.02.2025), and a 3 % cut-off on measured grade let in two rolling flat sessions; the flat comparison was limited to reps with a pace target of 4:00/km or faster after a first pass included drills and circuits.

## What it means for you
- **The grade is not what the plan says; whether it drives the fade is open.** Your mechanism (reps above threshold, fatigue building up) is physiologically plausible, but in this data lower-effort flat reps of 20–30 s faded as much as the hill reps. *If the coach's paces assume 6–8 %, each rep costs more than planned* (inference from the cost model); that would fit the slow, walked recoveries in finding 8 of the [[blowup-study]].
- **Your planned 6–8 % session is the right test:** same workout and pace, and compare power % FTP, fade and recovery against hills A and B.
- The fade over the repeats tracks warm sessions at least as well as steep ones (*3 of 15 sessions at 22 °C or more; heat p = `0.09`*) (Sicily, 10.07.2026, 26.08.2025; the last two on the steep hill A), and the steepest Zurich hill also gave a session without fade (27.09.2025, +0.5 %, 10 °C). The three sessions at 22 °C or more all faded (−6.1 to −8.8 %), but so did the coldest recent one (28.11.2026, −14.7 %, 10 reps of 80 m).
- To run the session as written you need a stretch of about 130 m at 6–8 % (a 30 s rep covers 100–135 m). Within the reps neither Zurich hill nor the Sicily hill has one; the road above and below the reps was not measured.

## Verification
Second blind check of 02.12.2026 (Routine 5), after finding 5 was corrected: Claude Sonnet 5.5, a fresh agent without the thread. It ran `run_analysis.py hillgrade` (PR #54) and decoded the FIT files again with its own code. It replaces the first check of the same day, whose ratings on findings 1–4 and 6 stand (grade recomputed independently in 8 sessions, within about 1 point).

- Findings 1–2 (grade, measurement error): hold.
- Finding 3: numbers hold; "harder than intended" weak (steady-running model; the coach's assumption is unknown).
- Finding 4: wrong as written ("the other five rows"): there are 7 rows, three at `1.7–2.2 %`. Corrected. Interpretation weak (5 sessions, steep reps mostly first).
- Finding 5, above threshold (`124 %` against `82 %`, `13 of 15`): numbers hold; weak as evidence of excess load, because FTP is a 20–60 min measure. FTP drift does not distort it (watts give the same result).
- Finding 5, hill against flat: weak. 25 of 32 flat sessions are 10 s strides. Like for like (4 flat sessions of 20–30 s reps) lower effort faded as much. Added to the note.
- Finding 5, ρ `−0.30` across sprint sessions: weak; carried by strides and partly circular (shared first-third baseline); `+0.07` for reps of 15 s or more. Added.
- Finding 5, "power did not rise with grade, you set the effort": weak; the test cannot detect the expected effect (interval `−19` to `+17 W` per grade point). Removed.
- Finding 5, no dose-response between hill sessions, heat rival, 28.11.2026 unexplained: hold as hedged (low power).
- Finding 5, "Sicily fits effort, not grade": weak (single case, heat, contradicts the between-session result). Reworded.
- Finding 6 and "How sure": hold; the confound and circularity are now named.
- "What it means": bullet 1 weak (rewritten); bullet 3 (warm sessions) weak, 3 of 15 sessions; bullet 4 (130 m stretch) weak beyond the reps (reworded). To-dos hold.

Not checked: terrain model, constant GPS error, Garmin's power model, whether the flat sessions were truly flat, weather quality, Minetti coefficients, whether FTP is set or auto-detected.

## To do
- [ ] #todo 🔼 Tell the coach the hill sprints have run on 11–13 % in Zurich and about 10 % in Sicily, and ask whether to keep the hill and adjust the pace, or find a 6–8 % stretch — reason: the plan's pace on the steeper hill makes every rep harder than intended (assumed)
- [ ] #todo 🔼 Run the next hill sprint session on a 6–8 % stretch, then ask Claude to compare it with hills A and B (grade, fade over the repeats, recovery HR against LT HR, walked share of the recovery, anaerobic training effect) — reason: tests your idea that the steeper hill makes you do different work, stress more and fade

## Open questions
- A terrain-model check (swisstopo's 2 m height model for the two Zurich hills) would confirm the grade independently of the watch; it needs the hills' coordinates sent to swisstopo's public service.

## Sources
- raw/running/garmin/fit/ (original FIT files: records, laps, workout steps) and raw/running/garmin/weather/, analysed with `scripts/run_analysis.py hillgrade` on 02.12.2026
- Minetti A. E. et al. (2002), Energy cost of walking and running at extreme uphill and downhill slopes, J Appl Physiol 93:1039–1046 (cost model, as in `scripts/climbs.py`)
- Your question of 02.12.2026: uphill sprints should run on 6–8 %; your sense that the grade is steeper and explains the fade

## Related
- [[blowup-study]]
- [[climb-pacing-rules]]
- [[run-analyses-criteria]]
- [[running]]
- [[running-moc]]
