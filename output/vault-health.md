---
type: output
owner: claude
created: 2026-12-01
updated: 2026-12-01
tags: []
source: ""
publish: false
draft: false
---
# Vault health

Structure report written by `scripts/vault_lint.py` on every push to `main` and every Monday; last run 01.12.2026 16:29. It lists problems only and never changes a note. The monthly lint starts from it. Links to the D&D vault are not checked here.

Notes checked: 52 (35 in 3-Resources). Findings: 16.
Embedding-based clustering: deferred until 3-Resources passes 300 notes (265 to go).

## Summary
- Broken links: 6
- Duplicate file names: 0
- Orphan notes: 0
- Resource notes in no MOC: 0
- MOCs not reachable from home-moc: 0
- Frontmatter errors: 0
- Tags used only once: 8
- Tags that repeat their folder: 2
- MOCs over the size limit: 0
- Folders over the size limit: 0
- Projects not updated for 30 days: 0
- Still in the inbox: 0

## Broken links
- `2-Areas/running/running-anchoring-plan.md` → `[[food-log]]`
- `2-Areas/running/running-anchoring-plan.md` → `[[food-log]]`
- `2-Areas/running/running.md` → `[[food-log]]`
- `3-Resources/home-moc.md` → `[[vault-health]]`
- `3-Resources/running/exercise-related-transient-abdominal-pain.md` → `[[food-log]]`
- `3-Resources/running/running-moc.md` → `[[food-log]]`

## Tags used only once
- `contacts` in `2-Areas/health/health-contacts.md`
- `digitisation` in `1-Projects/onedrive-sort.md`
- `game/bg3` in `1-Projects/bg3-playthrough.md`
- `health` in `3-Resources/running/exercise-related-transient-abdominal-pain.md`
- `nitrate` in `3-Resources/running/dietary-nitrate.md`
- `onedrive` in `1-Projects/onedrive-sort.md`
- `supplements` in `3-Resources/running/dietary-nitrate.md`
- `work-pkm` in `output/work-pkm-handoff.md`

## Tags that repeat their folder
- `2-Areas/dnd/bloodaxe-mercenary-company.md`: tag `dnd` repeats its folder
- `2-Areas/dnd/kharn-character-draft.md`: tag `dnd` repeats its folder

## Related
- [[home-moc]]
