---
type: project
owner: claude
created: 2026-11-29
updated: 2026-11-29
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

- [ ] #todo ⏫ Add a fine-grained GitHub token (TST-goes-DND, Contents: Read-only) as Cloudflare build secret `DND_REPO_TOKEN`, then retry the build and check that it handles the private submodule — reason: without it the D&D pages are missing from the site; private-submodule handling is unverified 📅 2026-12-06
- [ ] #todo 🔼 Create a Cloudflare deploy hook for `main` and save its URL as Actions secret `SECOND_BRAIN_DEPLOY_HOOK` in TST-goes-DND — reason: D&D changes otherwise reach the site only at the next second-brain change 📅 2026-12-06
- [ ] #todo 🔼 Delete any unused project left under Workers & Pages from the first deploy attempt — reason: it may still serve an unprotected copy of the notes 📅 2026-12-06
- [ ] #todo 🔽 Remove the four old "Email domain" Access policies if still present — reason: they match nobody and clutter the policy list 📅 2026-12-13
- [ ] #todo 🔽 Google consent screen: add each new reader as a test user, or publish the app — reason: in Testing mode Google refuses anyone not listed 📅 2026-12-13
- [ ] #todo 🔽 Find out why One-time PIN emails never arrive — reason: fallback login for devices without Google; optional 📅 2026-12-31
- [ ] #todo 🔽 Decide whether the "No due date" query in `2-Areas/tasks-overview.md` should exclude `#bg3` — reason: 163 BG3 items flood it; the note is yours, so Claude may not change it 📅 2026-12-31
- [ ] #todo 🔽 Renew `DND_REPO_TOKEN` before it expires — reason: the build silently drops the D&D pages when the token lapses 📅 2027-11-15

## Done
- [x] Vault, private GitHub repo, Quartz site on Cloudflare Workers, Access with Google login ✅ 2026-11-29
- [x] D&D repo as submodule, hub note, rebuild workflow (PR #15 merged) ✅ 2026-11-29
- [x] Pointer to the preferences added in Project settings → instructions ✅ 2026-11-29

## Related
- [[home-moc]]
- [[dnd]]
- [[todo-overview]]
- [[onedrive-sort]]
