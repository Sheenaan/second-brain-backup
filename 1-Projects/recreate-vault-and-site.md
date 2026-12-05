---
type: project
owner: claude
created: 2026-12-05
updated: 2026-12-05
status: active
due: 2026-12-31
tags: []
source: ""
publish: false
draft: false
---
# Re-create the vault, GitHub and Cloudflare setup

Detailed steps to rebuild the second-brain wiki, its GitHub repositories and the private Cloudflare site from nothing. Written 05.12.2026 from the repository, `README.md`, `site/build.sh` and the decision log. Part of [[recreate-claude-project]], which holds the order of work, the Claude project settings and the memory files.

**Legend:** *Manual* = needs Tiziano's login. *Claude* = a thread can do it. *Unconfirmed* = not checkable in the repositories. Never write secret values anywhere.

## 1. Backups first
The vault repository is the master copy (decision 29.11.2026). If it still exists, skip to section 4 and only re-link services.
1. Clone or download the latest `main` of `Sheenaan/second-brain` (*manual*, github.com → Code → Download ZIP, or press `.`).
2. Raw files and Garmin FIT files live in the repository (`raw/`), so one copy covers them.
3. The D&D vault is a separate repository (`Sheenaan/TST-goes-DND`); back it up the same way.

## 2. GitHub (manual, then Claude)
1. Create private repository `second-brain` under `Sheenaan`, default branch `main`. Push the saved contents.
2. Create (or keep) `Sheenaan/TST-goes-DND` (private) and `Sheenaan/Claude-setup` (public, holds `Preferences.md`).
3. Install the Claude GitHub App on all three repositories and connect GitHub to claude.ai (links in [[recreate-claude-project]], section 2).
4. Actions → enable workflows. Workflow permissions: *Read and write* (the sync, trends and lint workflows commit to `main` with the default token and declare `contents: write`).
5. Branch protection: none is documented. Direct commits to `main` are the rule; pull requests only for structural changes (*unconfirmed* whether any protection rule exists).
6. Create the private repository `Sheenaan/second-brain-backup` (monthly backup copy). Warhammer collection lives in `Sheenaan/community-sentiment-ingestion`, which is separate from this setup.
7. Actions secrets, names only: `GARMIN_PERSONAL_API_KEY` and `BACKUP_REPO_TOKEN` in `second-brain`; `SECOND_BRAIN_DEPLOY_HOOK` in `TST-goes-DND`. `BACKUP_REPO_TOKEN` is a fine-grained token for `second-brain-backup` only, *Contents: Read and write* and *Workflows: Read and write* (needed because `main` contains workflow files), one-year expiry.
8. **Verify:** Actions tab lists *Garmin sync*, *Running trends*, *Vault lint* and *Vault backup*; run *Vault lint* manually and see a commit "Vault lint: update vault-health report" (or no change).

## 3. If the vault must be rebuilt from scratch (Claude)
Only when no copy of the repository exists. Order:
1. Create the PARA folders `0-Inbox`, `1-Projects`, `2-Areas`, `3-Resources`, `4-Archive`, `raw/attachments`, `output`, `templates`.
2. Write `CLAUDE.md` first (hard rules, structure, routines 1–5, tasks, log format). Source: decision log entries and the project's earlier threads; this is the largest piece and is *not reproducible from this note*.
3. Write the eight templates, `log.md`, `README.md`, `3-Resources/home-moc.md`.
4. Add `site/`, `wrangler.jsonc`, `scripts/` and `.github/workflows/` from backup.
5. Content notes (running, health, BG3, cooking, reading, D&D hub) come back only from backup; they are not documented here.

## 4. Quartz site build (in the repository)
The build is `site/build.sh`; nothing else is needed.
- Quartz is fetched at the pinned commit `d25a6eab…` (Quartz 4.5.2) into `.site-build/`, so builds are reproducible. Node 22 (`.node-version`).
- It copies in `site/quartz.config.ts`, `site/quartz.layout.ts`, `site/custom.scss` and three own files: `statusCounter.ts`, `titleFromHeading.ts` (plugins) and `StatusBox.tsx` (component).
- It copies the vault into Quartz's content folder, leaving out `.git`, `site`, `scripts`, `.github`, `templates`, `CLAUDE.md`, `README.md`, `log.md`, `raw`, `.gitkeep`.
- D&D vault: if `2-Areas/dnd-vault/CLAUDE.md` is missing and `DND_REPO_TOKEN` is set, it clones `Sheenaan/TST-goes-DND` `main` there (shallow, read-only). Only game, player and session material is copied to the site; rulebooks, references, `private/`, raw transcripts, templates, scripts and PDFs are left out.
- The home page is `3-Resources/home-moc.md` with the title "Second brain".
- Output goes to `dist/` and the build tools are deleted. *Why:* Cloudflare rejects files over 25 MB, which `node_modules` caused on the first attempt (decision 29.11.2026).
- Site settings in `site/quartz.config.ts`: Lato font, `baseUrl` default `second-brain.tt-testa.workers.dev` (override with env var `SITE_BASE_URL`), `ignorePatterns` for `private`, `templates`, `.obsidian`, `raw`; notes with `draft: true` are removed from pages, search, graph and backlinks.
- **Verify (manual or Claude):** `bash site/build.sh` finishes with `Site built in dist/ (N files)`. Local preview: `bash site/build.sh --serve` (needs Node 22; not part of the online workflow).

## 5. Cloudflare Worker (manual)
`wrangler.jsonc`: name `second-brain`, `compatibility_date` `2026-06-01`, assets directory `./dist`, `not_found_handling` `404-page`.
1. Cloudflare account (free). *Workers & Pages* → *Create* → *Import a repository* → GitHub → grant access to `second-brain` only.
2. Project name `second-brain` (must equal `name` in `wrangler.jsonc`). Build command `bash site/build.sh`. Deploy command `npx wrangler deploy`. Production branch `main`. Root `/`.
3. Add the build secret `DND_REPO_TOKEN` (section 7). Deploy.
4. Pages is *not* used: its flow needs a manual Access workaround for `pages.dev`, and a first attempt failed with "could not detect a directory containing static files" (decision 29.11.2026).
5. **Verify:** the Worker overview shows a green deployment; the address `https://second-brain.tt-testa.workers.dev` loads. *Known:* preview builds on non-production branches fail; ignore or disable them.

## 6. Access and Google login (manual)
Do this straight after the first deploy; until then the site is public.
1. Zero Trust, Free plan. Team name `curly-hill-e172`, so the login domain is `curly-hill-e172.cloudflareaccess.com`.
2. Worker `second-brain` → *Access* → protect with **All traffic**. Policy `Owner emails`: Include → Emails = the allowed addresses (the owner, and anyone he adds).
3. Google Cloud project `second-brain-login`; consent screen app name `Second brain`, audience External; add the allowed Gmail addresses as test users.
4. OAuth client, type Web application: origin `https://curly-hill-e172.cloudflareaccess.com`, redirect `https://curly-hill-e172.cloudflareaccess.com/cdn-cgi/access/callback`.
5. Cloudflare → *Integrations* → *Identity providers* → Google: Client ID, client secret, PKCE on. Application → *Login methods* → tick Google.
6. One-time PIN: not wanted (decision 30.11.2026).
7. **Verify:** private browser window shows the Google login; an address not on the policy is refused; after login the home page loads.

## 7. D&D vault on the site (manual)
1. GitHub → *Settings* → *Developer settings* → fine-grained token `second-brain-site`, one year, only `TST-goes-DND`, permission *Contents: Read-only* (without it the build fails with 403).
2. Cloudflare Worker → *Settings* → *Build* → variables and secrets → secret `DND_REPO_TOKEN`. Renew by 15.11.2027.
3. Cloudflare → *Build* → *Deploy Hooks* → create one for `main`. In `TST-goes-DND` → Actions secrets → `SECOND_BRAIN_DEPLOY_HOOK`. The workflow `rebuild-second-brain.yml` there calls it on each push to `main`.
4. **Verify:** build log shows `D&D vault fetched: <hash>`; run *Rebuild second-brain site* manually and read `Rebuild triggered.`

## 8. Domain, vault name and email (not decided)
The vault has no committed public name or domain (owner, 05.12.2026). The site runs on `second-brain.tt-testa.workers.dev` and the Worker is named `second-brain`.
- `cortex.testa.ink` with an email inlet through Cloudflare Email Routing was only a candidate in the decision log (30.11.2026); it was not bought and is *not* part of the setup.
- `neural.network` is a second candidate (owner, 05.12.2026). Whether he owns it, or which TLD it uses, is *unconfirmed*; it is not part of the setup either.
- If a name is chosen later:
  1. Buy the domain (manual) and add it to Cloudflare.
  2. Add a custom domain to the Worker and set `SITE_BASE_URL` to it so Quartz builds correct links. The team domain `curly-hill-e172.cloudflareaccess.com` stays, so the Google redirect needs no change.
  3. Email Routing is optional; nothing in the vault reads inbound email yet.
  4. **Verify:** the new domain loads behind the same Google login.

## 9. Backup copy (manual, then Claude)
The *Vault backup* workflow runs on the 2nd of each month (`0 3 2 * *` UTC) and can be started manually.
- It bundles the whole repository (`git bundle`) and keeps it as a 90-day artifact; download it to keep a copy outside GitHub.
- If `BACKUP_REPO_TOKEN` exists, it also pushes `main` and a dated tag `backup-YYYY-MM-DD` to `Sheenaan/second-brain-backup`. It never forces. Checkout runs with `persist-credentials: false`, otherwise the checkout token overrides the backup token.
- A second run on the same day fails, because the tag already exists; delete that tag in the backup repository first.
- **Verify:** run the workflow once; the backup repository shows the new commit and tag, and the run page lists the artifact.

## 10. Garmin and automation checks (manual, then Claude)
See [[recreate-claude-project]], section 8, for the key. After the first backfill run:
- `raw/running/garmin/` holds JSON per run, `raw/running/garmin/fit/` the original files; `0-Inbox/` holds `garmin-runs-<date>.md`.
- Backfill of about 351 runs worked on 01.12.2026; one-off `reclimb` recomputes climbs after a detection-version change.
- Weather per run comes from Open-Meteo, readiness data from Garmin; neither needs a secret.

## Open questions
- Is any GitHub branch protection set on `second-brain`? *Unconfirmed.*
- Has the first backup run to `second-brain-backup` succeeded? *Unconfirmed*: the token secret was not yet saved on 05.12.2026.
- Which vault name or domain, if any? Not decided; `cortex.testa.ink` and `neural.network` are candidates only.
- `CLAUDE.md` and the content notes cannot be rebuilt from this note; they depend on the repository backup.

## Sources
- `README.md`, `site/build.sh`, `site/quartz.config.ts`, `wrangler.jsonc`, `.github/workflows/` in `second-brain`
- `output/decision-log.md` (entries 29.11.2026 to 05.12.2026)
- `.github/workflows/rebuild-second-brain.yml` in `TST-goes-DND`

## Related
- [[recreate-claude-project]]
- [[second-brain-setup]]
- [[home-moc]]
