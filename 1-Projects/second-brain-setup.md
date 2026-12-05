---
type: project
owner: claude
created: 2026-11-29
updated: 2026-12-05
status: active
due: 2026-12-31
tags: []
publish: false
draft: false
---
# Second brain setup

## Goal
Finish the setup of the private second-brain site, its D&D integration and the backup by 31.12.2026. A beginner's guide is [[second-brain-explained]]; the step-by-step re-creation guides are [[recreate-claude-project]] and [[recreate-vault-and-site]].

## Decision log process
Documented 05.12.2026. The log is [[decision-log]] (`output/decision-log.md`). Each entry starts with a topic tag from: [site] [vault-structure] [running] [health-food] [warhammer] [dnd] [garmin] [verify-routing] [formatting] [onedrive] [work-pkm] [setup].

1. **Tiziano asks for something.** *Status: in use.*
2. **Coordinator classifies the ask** (kind of work). *Status: built.*
3. **Coordinator picks the model** from the routing table. *Status: built.*
4. **Coordinator decides whether the thread reads the log.** Routine threads (food log, to-do reminders, weekly recap, monthly lint): no. Analyses, structural changes, plans, creative work: yes. Unclear: yes, topic entries only. *Status: built (05.12.2026, in the project instructions and CLAUDE.md).*
5. **Coordinator picks the topic tag** for the filter. *Status: built (05.12.2026, in the project instructions).*
6. **Coordinator writes the brief** with the log line. *Status: built (05.12.2026, in the project instructions).*
7. **Thread runs a topic-filter script** that prints only entries with its tag: `python scripts/decision_log.py <tag> [--open]`. *Status: built (05.12.2026).*
8. **Thread works and records any decision.** Rule in CLAUDE.md, section "Decision log". *Status: built (05.12.2026).*
9. **Thread appends its own dated, tagged entry** to `output/decision-log.md` in the same commit or pull request. *Status: built (05.12.2026).*
10. **Monthly lint lists merged PRs and structural commits of the last 31 days** without a log entry, and proposes the missing lines (proposes only). `scripts/vault_lint.py` writes them to `output/vault-health.md` on every push and every Monday; the monthly lint completes and proposes them. *Status: built (05.12.2026).*

*Limit:* oral decisions in chat are logged by the coordinator in the turn they are taken. The lint check finds structural changes only.

## To do
Format: priority (⏫ high, 🔼 medium, 🔽 low) · task · reason · 📅 deadline. Deadlines are proposals; change them freely.

- [ ] #todo 🔼 Create the Actions secret `BACKUP_REPO_TOKEN` (fine-grained, repo `Sheenaan/second-brain-backup` only, permissions *Contents: Read and write* and *Workflows: Read and write*; the second is needed because the pushed `main` contains `.github/workflows/` files), then run *Vault backup* once (a second run on the same day fails because the dated tag already exists in the backup repository; delete that tag first) — reason: the repo exists (created 05.12.2026) but the second backup copy is skipped until the secret exists 📅 2026-12-12
- [ ] #todo 🔽 Download the *Vault backup* artifact and keep it outside GitHub; repeat every month (re-add this task when done) — reason: the 90-day artifact is the only copy that leaves GitHub (assumed) 📅 2027-01-05
- [ ] #todo 🔽 Renew `BACKUP_REPO_TOKEN` before it expires — reason: the second backup copy stops silently when the token lapses 📅 2027-12-05
- [ ] #todo 🔽 Set up phone capture to `0-Inbox/` following `output/phone-capture-shortcut.md` (Android recipe ready 05.12.2026; optional) — reason: capture should take seconds (assumed)
- [ ] #todo 🔽 Renew `DND_REPO_TOKEN` before it expires — reason: the site build fails (403) when the token lapses 📅 2027-11-15

## Done
- [x] Backup repo `Sheenaan/second-brain-backup` created; *Vault backup* workflow (monthly bundle artifact, push to the repo once the token exists) merged, PRs #56–#58 ✅ 2026-12-05
- [x] Stale-note lint (`reviewed:` field, concept notes, 180 days) and automatic synthesis notes at ingest merged, PR #56 and #57 ✅ 2026-12-05
- [x] Decision log moved into the vault with topic filter, write rule and lint check (steps 7–10 above) ✅ 2026-12-05
- [x] Beginner guide and re-creation guides written ✅ 2026-12-05
- [x] Clean-up: unused Workers & Pages project, old Access policies, Google test users ✅ 2026-11-30
- [x] Cloudflare deploy hook saved as Actions secret `SECOND_BRAIN_DEPLOY_HOOK` in TST-goes-DND; test run green ✅ 2026-11-30
- [x] Cloudflare build secret `DND_REPO_TOKEN` (token needs Contents: Read-only); D&D repo fetched at build time instead of as a submodule ✅ 2026-11-30
- [x] Vault, private GitHub repo, Quartz site on Cloudflare Workers, Access with Google login ✅ 2026-11-29
- [x] D&D repo as submodule, hub note, rebuild workflow (PR #15 merged) ✅ 2026-11-29
- [x] Pointer to the preferences added in Project settings → instructions ✅ 2026-11-29

## Related
- [[second-brain-explained]]
- [[recreate-claude-project]]
- [[recreate-vault-and-site]]
- [[home-moc]]
- [[dnd]]
- [[todo-overview]]
- [[onedrive-sort]]
