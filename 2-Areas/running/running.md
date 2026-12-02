---
type: area
owner: claude
created: 2026-11-29
updated: 2026-12-02
tags: []
source: "[[copilot-running-chat-2026-10-29]]"
publish: false
draft: false
---
# Running

Ongoing training, nutrition, supplements and gear. Based in Zurich.

Target: a 10 km race, plus race-tempo blocks within long runs (anchoring chat, 01.11.2026). Main obstacle: stitch (ETAP) at race tempo, which sometimes makes you want to quit; see [[running-anchoring-plan]]. Race calendar: [[race-plan-2027]], 10 races from NightRun Zürich (13.03.2027) to THE ZRH 10K (13.11.2027, estimate).

## Folders
- `races/`: [[races|Races]], plans and one analysis per race, by year, newest first.
- `analysis/`: [[run-analyses-criteria|Run analyses criteria]], [[running-trends|Running trends]] with its charts, [[blowup-study|Blow-up study]], [[hill-sprint-grade|Hill sprint grade]], [[climb-pacing-rules|Climb and race pacing rules]].
- `training/`: [[running-run-log|Run log]], [[running-anchoring-plan|Anchoring plan]] and [[running-anchoring-log|its log]], and the weekly recaps.

## Races
- [[race-plan-2027|Race plan 2027]]: dates, distances, places, start times, registration notes.

## Run data
**Pipeline**
- Garmin Connect Personal API (official, free, key-based; no password) → daily GitHub Actions batch (`04:15`) → `0-Inbox/garmin-runs-<date>.md` → Claude files each run into [[running-run-log]].
- *Running dynamics* come from Garmin's original FIT file: ground contact time and balance, vertical oscillation, vertical ratio, step length, cadence.

**Climbs and hill reps**
- The sync script finds every climb (≥ `10 m` gain at ≥ `3 %`, short dips allowed) and every short hill (under `200 m`, ≥ `6 %`).
- It computes grade-adjusted pace (GAP, Minetti 2002 energy-cost model), heart rate against the lactate threshold HR your watch stores, and **blow-up flags**: fade in the last third, slowdown in the 500 m after, fade over the 2 km after, stop or walk.
- Hill-rep sessions show how the reps held up from first to last.
- *Purpose:* hills are where you have historically quit. Holding tempo pace on `60 m` over `2 km` means roughly 5k-race effort.

**Weather and readiness**
- *Weather:* Open-Meteo's historical data at the start and end of every run (temperature, feels-like, humidity, dew point, wind; location rounded to about `1 km`), with the watch temperature as fallback.
- *Readiness:* sleep, HRV, Body Battery, stress and daily summaries from the same Garmin API.
- Both backfill the whole history on the first daily sync after 01.12.2026.

**Analysis** (what each one does: [[run-analyses-criteria]]; trends over all runs: [[running-trends]])
- [[climb-pacing-rules|Your pacing rules]], drawn from the [[blowup-study]].
- *Autopsy:* automatic for every race, or for any run on request ("autopsy <date>"). Filed in `races/<year>/` (all eight 10Ks since 04.2025, e.g. [[2026-05-30-lenzburg-10k|Lenzburg]] and your best, [[2026-10-11-suedwestzipfel-lauf|Südwestzipfel-Lauf 2026]]).
- *Pacing plans* for 2027 races, from your earlier runs of the course: [[rotseelauf-2027-pacing-plan|Rotseelauf]], [[suedwestzipfel-lauf-2027-pacing-plan|Südwestzipfel-Lauf]].

**RPE, stitch, eating and drinking**
- From the watch's post-run prompt and the activity notes in Garmin Connect (owner's choice; field names unverified until the first real run).
- Filed into the stitch and session logs at ingest.

**History**
- The first backfill (01.12.2026) returned `351` runs from 12.07.2024 to 29.11.2026, all with running dynamics (ground contact time, vertical oscillation, vertical ratio, step length, cadence). Ground contact time balance is *not* in any of them.
- Climbs and hill reps for these runs were recomputed from the kept original files (detection version 3, 01.12.2026).

## Weekly recaps
Every Monday at 06:39 the scheduled ingest files the past week's runs and writes a recap here, newest first.

- None yet (first on 07.12.2026, covering 30.11.–06.12.2026).

## Mental training
- [[running-anchoring-plan|Anchoring plan: focus and pain tolerance]]: Lock-in and Push anchors, stitch prevention and protocol, the urge to quit, 8-week build, race day. Open questions, decisions and its to-dos live there.
- [[running-anchoring-log|Stitch log and session log]]
- [[running-run-log|Run log, climb log and hill-rep log]]: every Garmin run since 12.07.2024, every climb where you blew up, and every hill-rep session

## To do
Format: priority (⏫ high, 🔼 medium, 🔽 low) · task · reason · 📅 deadline.

- [ ] #todo 🔼 Confirm whether the 1-pack or 3-pack of Beet It Nitrate 400 was ordered (or order it) — reason: purchase status unknown since 29.10.2026; 3 packs cut the dose cost from ≈ CHF 3.26 to ≈ CHF 2.62 📅 2026-12-06
- [ ] #todo 🔼 Re-verify nutri-direct.ch price and stock before ordering — reason: prices date from 29.10.2026, now older than 30 days 📅 2026-12-06
- [ ] #todo 🔼 Define the nitrate dosing protocol: amount, timing before sessions, loading period — reason: not covered in the original discussion 📅 2026-12-13
- [ ] #todo 🔽 Record training goals, target races and current baseline — reason: needed before any training or pacing advice; goal is now known (10 km), races now in [[race-plan-2027]]; baseline = week 1 test in [[running-anchoring-plan]] 📅 2026-12-20
- [ ] #todo 🔽 Renew the Garmin Personal API key and update the repository secret — reason: key expires after at most 1 year; Garmin emails a week before (assumed date, adjust to the key's real expiry) 📅 2027-11-24

## Decisions
- 01.12.2026: Running area grouped into `races/` (hub `races`, one folder per year), `analysis/` (criteria, trends and charts, blow-up study, pacing rules) and `training/` (run log, anchoring plan and log, weekly recaps); run-analyses renamed [[run-analyses-criteria]] (owner: "re org and group running topics"). Replaced: flat folder with `autopsies/`.
- 01.12.2026: Running trends and their four charts rebuild weekly, Monday 05:30, by GitHub Actions (free); Claude updates the summary in [[running-trends]] in the Monday recap only when a conclusion changes (owner). Replaced: on request only.
- 01.12.2026: Build all six trend analyses: heat cost incl. sun, long-run durability, running-dynamics fatigue signature, VO2max and LT HR against races, climb-effort tracker, load and readiness (owner: "All six"); results in [[running-trends]]. Replaced: proposals pending (same day).
- 01.12.2026: Running dynamics, VO2max, lactate threshold and health trends are back in scope for analysis (owner: "roll back my choices of items not analysed"); new analyses proposed in [[run-analyses-criteria]]. Replaced: no running-dynamics trend analysis; VO2max, LT and health left to the coach's tracker (same day).
- 01.12.2026: Build all four analyses: blow-up study with personal pacing rules, race and session autopsies, readiness data (sleep, HRV, Body Battery, stress), race-course pacing plans; weather from Open-Meteo at the start and end of each run, watch temperature as fallback (owner: "Build all", "sample also the end"). Climb blow-up flags now ignore planned changes of effort in workouts (88 flags became 13). Replaced: none.
- 01.12.2026: Climb detection version 3: climbs from 10 m gain at 3 % (was 300 m at 4 %, which caught only 28 % of the elevation gain and missed the hill sprints of 28.11.2026), hill reps under 200 m at 6 % or more with rep times from the laps, a 2 km "faded later" flag and an "over LT" marker from the watch's lactate threshold HR. Checked against the 28.11.2026 sprints (all 10 reps found) and the 30.05.2026 Lenzburg 10K (first climb flagged). Replaced: detection version 2 (same day).
- 01.12.2026: Ingest of synced runs runs weekly as a scheduled task on Mondays at 06:39 (owner: Mondays at 7), followed by a weekly recap note in `2-Areas/running/training/running-weekly/`. Replaced: ingest on demand only.
- 01.12.2026: RPE comes from the watch's post-run prompt; stitch and eating and drinking go into the activity notes in Garmin Connect right after the run (format: `stitch km5 right, 3 min, ran through | banana 60' before, 300 ml water 20' before | RPE half 6`). Replaced: capture method open. Rejected: Claude thread message (extra step).
- 01.12.2026: Processing of synced runs = run log, subjective data (RPE, stitch, eating and drinking) and a climb log with GAP; VO2max, lactate threshold and health stay with the coach's tracker; no running-dynamics trend analysis (owner: "D would not add much"). Replaced: processing open.
- 01.12.2026: Garmin runs reach the vault directly from the Garmin Connect Personal API (official key, free since 21.10.2026) via a daily GitHub Actions batch into `0-Inbox/` (owner: fully online, batch, simple, direct to Garmin). Replaced: Intervals.icu as intermediary (same day).
- 29.11.2026: Running is handled only in this vault with Claude; Copilot no longer used. Replaced: Copilot chat with its own decision log.
- 29.10.2026: Beet It Sport Nitrate 400 from nutri-direct.ch as cheapest reliable nitrate source shipping to Zurich (≈ CHF 2.62–3.26 per 400 mg dose). Replaced: none.

## Rejected options
- Intervals.icu as intermediary: it plans to block Garmin-sourced data in its API (staff, 09.10. and 22.10.2026); one more account for no gain now that Garmin offers personal keys.
- Unofficial Garmin libraries with email and password: against Garmin's terms, full-account credential, breaks with login changes.
- Strava: no running dynamics.
- eBay.ch Beet It listings: seller and storage conditions unknown.
- Beet It UK direct: shipping, customs and VAT likely cancel the unit-price saving (not verified).
- Sponser Red Beet Vinitrox: nitrate mg not stated; extra ingredients.
- Beet Shot: nitrate mg not stated; ≈ CHF 5 per dose.
- Biotta beetroot juice: out of the picture (owner, 29.11.2026); nitrate content unknown.

## Done
- [x] #todo ⏫ Create a Garmin Personal API key (1-year expiry) and save it as repository secret `GARMIN_PERSONAL_API_KEY` in Sheenaan/second-brain — reason: week 1 runs from 07.12. should sync automatically 📅 2026-12-06 ✅ 2026-12-01
- [x] #todo 🔼 Backfill Garmin history: run the "Garmin sync" workflow manually with a start date — reason: past runs give the baseline for running dynamics 📅 2026-12-13 ✅ 2026-12-01

## Related
- [[running-run-log]]
- [[running-moc]]
- [[race-plan-2027]]
- [[running-anchoring-plan]]
- [[running-anchoring-log]]
- [[claude-anchoring-chat-2026-11-01]]
- [[exercise-related-transient-abdominal-pain]]
- [[health]]
- [[food-log]]
- [[dietary-nitrate]]
- [[copilot-running-chat-2026-10-29]]
- [[home-moc]]
- [[todo-overview]]
