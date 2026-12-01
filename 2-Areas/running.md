---
type: area
owner: claude
created: 2026-11-29
updated: 2026-12-01
tags: [running]
source: "[[copilot-running-chat-2026-10-29]]"
publish: false
draft: false
---
# Running

Ongoing training, nutrition, supplements and gear. Based in Zurich.

## Current state (as of 29.11.2026)
- Nitrate supplement of choice: Beet It Sport Nitrate 400 from nutri-direct.ch (see [[dietary-nitrate]]).
- Purchase status: unknown.
- Target (from the anchoring chat, 01.11.2026): a 10 km race, plus race-tempo blocks within long runs. Race calendar: [[race-plan-2027]], 10 races from NightRun Zürich (13.03.2027) to THE ZRH 10K (13.11.2027, estimate). Baseline: week 1 test in [[running-anchoring-plan]].
- Main obstacle: stitch (ETAP) at race tempo, which sometimes makes you want to quit. See [[running-anchoring-plan]].

## Races
- [[race-plan-2027|Race plan 2027]]: dates, distances, places, start times, registration notes.

## Run data
- Garmin → Intervals.icu (free) → daily GitHub Actions batch (04:15) → `0-Inbox/garmin-runs-<date>.md` → Claude files each run into the Run log in [[running-anchoring-log]]. Includes running dynamics: ground contact time and balance, vertical oscillation, vertical ratio, step length, cadence (Intervals.icu stores them from Garmin FIT files since 31.08.2026).
- Older history: Garmin full data export, imported into Intervals.icu, then one manual sync run with a backfill date.

## Mental training
- [[running-anchoring-plan|Anchoring plan: focus and pain tolerance]]: Lock-in and Push anchors, stitch prevention and protocol, the urge to quit, 8-week build, race day. Open questions, decisions and its to-dos live there.
- [[running-anchoring-log|Stitch log and session log]]

## To do
Format: priority (⏫ high, 🔼 medium, 🔽 low) · task · reason · 📅 deadline.

- [ ] #todo 🔼 Confirm whether the 1-pack or 3-pack of Beet It Nitrate 400 was ordered (or order it) — reason: purchase status unknown since 29.10.2026; 3 packs cut the dose cost from ≈ CHF 3.26 to ≈ CHF 2.62 📅 2026-12-06
- [ ] #todo 🔼 Re-verify nutri-direct.ch price and stock before ordering — reason: prices date from 29.10.2026, now older than 30 days 📅 2026-12-06
- [ ] #todo 🔼 Define the nitrate dosing protocol: amount, timing before sessions, loading period — reason: not covered in the original discussion 📅 2026-12-13
- [ ] #todo 🔽 Record training goals, target races and current baseline — reason: needed before any training or pacing advice; goal is now known (10 km), races now in [[race-plan-2027]]; baseline = week 1 test in [[running-anchoring-plan]] 📅 2026-12-20
- [ ] #todo ⏫ Set up Intervals.icu: create the account, connect Garmin Connect, generate the API key and save it as repository secret `INTERVALS_API_KEY` in Sheenaan/second-brain — reason: week 1 runs from 07.12. should sync automatically 📅 2026-12-06
- [ ] #todo 🔼 Import Garmin history: request the Garmin data export, paste its download link into Intervals.icu "Import All Garmin Data", then run the "Intervals.icu sync" workflow with a backfill date — reason: past runs give the baseline for running dynamics 📅 2026-12-13

## Decisions
- 01.12.2026: Garmin runs reach the vault via Intervals.icu and a daily GitHub Actions batch into `0-Inbox/` (owner: fully online, batch, as simple as possible). Replaced: Strava (no running dynamics); live connector for Claude.
- 29.11.2026: Running is handled only in this vault with Claude; Copilot no longer used. Replaced: Copilot chat with its own decision log.
- 29.10.2026: Beet It Sport Nitrate 400 from nutri-direct.ch as cheapest reliable nitrate source shipping to Zurich (≈ CHF 2.62–3.26 per 400 mg dose). Replaced: none.

## Rejected options
- eBay.ch Beet It listings: seller and storage conditions unknown.
- Beet It UK direct: shipping, customs and VAT likely cancel the unit-price saving (not verified).
- Sponser Red Beet Vinitrox: nitrate mg not stated; extra ingredients.
- Beet Shot: nitrate mg not stated; ≈ CHF 5 per dose.
- Biotta beetroot juice: out of the picture (owner, 29.11.2026); nitrate content unknown.

## Done

## Related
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
