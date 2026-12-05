---
type: output
owner: claude
created: 2026-12-01
updated: 2026-12-05
tags: []
source: ""
publish: false
draft: false
---
# Vault health

Structure report written by `scripts/vault_lint.py` on every push to `main` and every Monday; last run 05.12.2026 11:32. It lists problems only and never changes a note. The monthly lint starts from it. Links to the D&D vault are not checked here.

Notes checked: 86 (41 in 3-Resources). Findings: 45.
Embedding-based clustering: deferred until 3-Resources passes 300 notes (259 to go).

## Summary
- Broken links: 0
- Duplicate file names: 0
- Orphan notes: 0
- Resource notes in no MOC: 3
- MOCs not reachable from home-moc: 0
- Frontmatter errors: 0
- Tags used only once: 13
- Tags that repeat their folder: 0
- MOCs over the size limit: 0
- Folders over the size limit: 0
- Projects not updated for 30 days: 0
- Still in the inbox: 1
- Decision-log entries without a valid tag or date: 0
- PRs and structural commits of the last 31 days with no decision-log entry (proposals only; Claude appends approved lines): 28

## Resource notes in no MOC
- output/decision-log.md
- output/formatting-checker-design.md
- output/warhammer-player-profiling-design.md

## Tags used only once
- `contacts` in `2-Areas/health/health-contacts.md`
- `course/dessert` in `3-Resources/cooking/pasta-frolla-tiziano-per-crostata.md`
- `cuisine/italian` in `3-Resources/cooking/pasta-frolla-tiziano-per-crostata.md`
- `digitisation` in `1-Projects/onedrive-sort.md`
- `game/bg3` in `1-Projects/bg3-playthrough.md`
- `hill-training` in `2-Areas/running/analysis/hill-sprint-grade.md`
- `nitrate` in `3-Resources/running/dietary-nitrate.md`
- `nutrition` in `2-Areas/health/food-log.md`
- `onedrive` in `1-Projects/onedrive-sort.md`
- `pkm` in `3-Resources/second-brain-explained.md`
- `running` in `0-Inbox/garmin-runs-2026-12-03.md`
- `supplements` in `3-Resources/running/dietary-nitrate.md`
- `work-pkm` in `output/work-pkm-handoff.md`

## Still in the inbox
- 0-Inbox/garmin-runs-2026-12-03.md

## PRs and structural commits of the last 31 days with no decision-log entry (proposals only; Claude appends approved lines)
- 02.12.2026 merged PR #54 (hillgrade: rep effort as power % FTP against fade). Proposed line: `- [running] 02.12.2026 hillgrade: rep effort as power % FTP against fade (PR #54). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 02.12.2026 merged PR #50 (Hill sprint grade: add hillgrade to run_analysis.py). Proposed line: `- [running] 02.12.2026 Hill sprint grade: add hillgrade to run_analysis.py (PR #50). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 02.12.2026 merged PR #49 (Add recovery review to run_analysis.py). Proposed line: `- [running] 02.12.2026 Add recovery review to run_analysis.py (PR #49). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 01.12.2026 merged PR #42 (Race analyses: no 'Autopsy' in titles, lists by year). Proposed line: `- [vault-structure] 01.12.2026 Race analyses: no 'Autopsy' in titles, lists by year (PR #42). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 01.12.2026 merged PR #41 (Autopsies: opening data as tables). Proposed line: `- [running] 01.12.2026 Autopsies: opening data as tables (PR #41). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 01.12.2026 merged PR #40 (Autopsies get a Takeaways section at ingest). Proposed line: `- [vault-structure] 01.12.2026 Autopsies get a Takeaways section at ingest (PR #40). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 01.12.2026 merged PR #39 (Site: scale desktop layout to 81 %). Proposed line: `- [site] 01.12.2026 Site: scale desktop layout to 81 % (PR #39). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 01.12.2026 merged PR #37 (Site: scale desktop layout to 90 %). Proposed line: `- [site] 01.12.2026 Site: scale desktop layout to 90 % (PR #37). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 01.12.2026 merged PR #38 (Weekly running trends and charts). Proposed line: `- [running] 01.12.2026 Weekly running trends and charts (PR #38). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 01.12.2026 merged PR #36 (Six trend analyses and sun data in the weather fetch). Proposed line: `- [garmin] 01.12.2026 Six trend analyses and sun data in the weather fetch (PR #36). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 01.12.2026 merged PR #35 (Site: capitalise Explorer folder names, readable names for BG3 and D&D). Proposed line: `- [site] 01.12.2026 Site: capitalise Explorer folder names, readable names for BG3 and D&D (PR #35). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 01.12.2026 merged PR #34 (Site: side-panel note links smaller than folders, normal weight). Proposed line: `- [site] 01.12.2026 Site: side-panel note links smaller than folders, normal weight (PR #34). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 01.12.2026 merged PR #33 (Site: smaller side-panel text on desktop). Proposed line: `- [site] 01.12.2026 Site: smaller side-panel text on desktop (PR #33). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 01.12.2026 merged PR #32 (Autopsy readiness line; sync push retry). Proposed line: `- [garmin] 01.12.2026 Autopsy readiness line; sync push retry (PR #32). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 01.12.2026 merged PR #30 (Race autopsies for all 10Ks; retry Open-Meteo timeouts). Proposed line: `- [running] 01.12.2026 Race autopsies for all 10Ks; retry Open-Meteo timeouts (PR #30). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 01.12.2026 merged PR #24 (Weekly running recap on Mondays). Proposed line: `- [running] 01.12.2026 Weekly running recap on Mondays (PR #24). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 01.12.2026 merged PR #18 (Garmin sync: make long backfills resumable). Proposed line: `- [garmin] 01.12.2026 Garmin sync: make long backfills resumable (PR #18). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 30.11.2026 merged PR #14 (Race plan 2027: registration to-dos with deadlines). Proposed line: `- [setup] 30.11.2026 Race plan 2027: registration to-dos with deadlines (PR #14). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 30.11.2026 merged PR #8 (Reading list: add second batch of links). Proposed line: `- [setup] 30.11.2026 Reading list: add second batch of links (PR #8). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 30.11.2026 merged PR #3 (Add reading list of web links). Proposed line: `- [setup] 30.11.2026 Add reading list of web links (PR #3). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 30.11.2026 merged PR #4 (Mark DND_REPO_TOKEN done; README notes the Contents permission). Proposed line: `- [setup] 30.11.2026 Mark DND_REPO_TOKEN done; README notes the Contents permission (PR #4). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 29.11.2026 direct structural commit `cde98b3` (Add personal to-do area note and 'todo:' command). Proposed line: `- [vault-structure] 29.11.2026 Add personal to-do area note and 'todo:' command (commit cde98b3). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 29.11.2026 direct structural commit `532cd1d` (Hide gift and private notes from the site with draft: true). Proposed line: `- [vault-structure] 29.11.2026 Hide gift and private notes from the site with draft: true (commit 532cd1d). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 29.11.2026 direct structural commit `a639b63` (Set site base URL to the Workers address). Proposed line: `- [site] 29.11.2026 Set site base URL to the Workers address (commit a639b63). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 29.11.2026 direct structural commit `aa00b59` (Build to dist/ and delete build tools after building). Proposed line: `- [site] 29.11.2026 Build to dist/ and delete build tools after building (commit aa00b59). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 29.11.2026 direct structural commit `9729286` (Deploy site via Cloudflare Workers static assets). Proposed line: `- [site] 29.11.2026 Deploy site via Cloudflare Workers static assets (commit 9729286). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 29.11.2026 direct structural commit `585d62d` (Add private Quartz site build for Cloudflare Pages). Proposed line: `- [site] 29.11.2026 Add private Quartz site build for Cloudflare Pages (commit 585d62d). Goal: …. Assumptions: …. Rejected: …. Model: ….`
- 29.11.2026 direct structural commit `a7f3602` (Initial vault scaffold: CLAUDE.md rules, PARA folders, MOCs, templates). Proposed line: `- [vault-structure] 29.11.2026 Initial vault scaffold: CLAUDE.md rules, PARA folders, MOCs, templates (commit a7f3602). Goal: …. Assumptions: …. Rejected: …. Model: ….`

## Related
- [[home-moc]]
