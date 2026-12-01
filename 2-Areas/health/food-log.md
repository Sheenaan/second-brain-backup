---
type: area
owner: claude
created: 2026-11-30
updated: 2026-12-01
tags: [food-log, nutrition]
source: ""
publish: false
draft: false
---
# Food log

Daily record of what you eat and drink. Scope for now: tracking only. Nutrition analysis follows later, when you decide; the dietary plan will be the reference for it.

## How to log
- Tell Claude what you ate (one new thread per day), with photos where useful. Claude writes one note per day in `2-Areas/health/food-log-days/` from `templates/food-log-day.md`.
- Breakfast is assumed to be the baseline below unless you say otherwise.
- Photos are saved unchanged to `raw/attachments/`; they are not shown on the site.

## Baseline breakfast (as of 30.11.2026)
- 1 cup fruit yogurt, Migros
- 6 biscuits, Denner
- 3 scoops marmalade, with the biscuits
- 1 glass orange juice, Migros

## Daily logs
- [[2026-12-01-food-log|01.12.2026]]
- [[2026-11-30-food-log|30.11.2026]]

## To do
Format: priority (⏫ high, 🔼 medium, 🔽 low) · task · reason · 📅 deadline.

- [ ] #todo 🔼 Upload the dietary plan — reason: reference for the later nutrition analysis
- [ ] #todo 🔼 Send a photo of the Migros fruit yogurt — reason: identify the exact product for the log (assumed)
- [ ] #todo 🔼 Send a photo of the Denner biscuits — reason: identify the exact product for the log (assumed)

## Open questions
- Orange juice to be replaced by a whole fruit ("transformed into a fruit"): which fruit and from when is not yet known; you will say when it happens. Until then the juice stays in the baseline.

## Decisions
- 30.11.2026: Food log as its own Area note with one note per day in `2-Areas/health/food-log-days/`; daily notes are `owner: claude` so Claude can add photos and corrections. Scope: tracking only, analysis later. Replaced: none.

- 01.12.2026: One new Claude thread per day for food logging, to keep each entry cheap. Replaced: one long thread.

- 01.12.2026: Food-log entries are committed straight to `main`, no pull request (owner). Replaced: one PR per entry.

## Done
- [x] #todo 🔼 Send a photo of the pear rolls — reason: identify the exact product for the log (assumed) ✅ 2026-11-30
- [x] #todo 🔼 Send a photo of lunch on 30.11.2026 — reason: record what lunch was (assumed) ✅ 2026-11-30

## Related
- [[2026-12-01-food-log]]
- [[2026-11-30-food-log]]
- [[health]]
- [[running]]
- [[home-moc]]
- [[todo-overview]]
