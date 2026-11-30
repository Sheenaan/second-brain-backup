---
type: project
owner: claude
created: 2026-11-29
updated: 2026-11-30
status: active
due: 2026-12-31
tags: []
publish: false
draft: false
---
# Second brain setup

## Goal
Finish the setup of the private second-brain site and its D&D integration by 31.12.2026.

## To do
Format: priority (⏫ high, 🔼 medium, 🔽 low) · task · reason · 📅 deadline. Deadlines are proposals; change them freely.

- [ ] #todo 🔽 Find out why One-time PIN emails never arrive — reason: fallback login for devices without Google; optional 📅 2026-12-31
- [ ] #todo 🔽 Decide whether the "No due date" query in `2-Areas/tasks-overview.md` should exclude `#bg3` — reason: 163 BG3 items flood it; the note is yours, so Claude may not change it 📅 2026-12-31
- [ ] #todo 🔽 Renew `DND_REPO_TOKEN` before it expires — reason: the site build fails (403) when the token lapses 📅 2027-11-15

## Done
- [x] Clean-up: unused Workers & Pages project, old Access policies, Google test users ✅ 2026-11-30
- [x] Cloudflare deploy hook saved as Actions secret `SECOND_BRAIN_DEPLOY_HOOK` in TST-goes-DND; test run green ✅ 2026-11-30
- [x] Cloudflare build secret `DND_REPO_TOKEN` (token needs Contents: Read-only); D&D repo fetched at build time instead of as a submodule ✅ 2026-11-30
- [x] Vault, private GitHub repo, Quartz site on Cloudflare Workers, Access with Google login ✅ 2026-11-29
- [x] D&D repo as submodule, hub note, rebuild workflow (PR #15 merged) ✅ 2026-11-29
- [x] Pointer to the preferences added in Project settings → instructions ✅ 2026-11-29

## Related
- [[home-moc]]
- [[dnd]]
- [[todo-overview]]
- [[onedrive-sort]]
