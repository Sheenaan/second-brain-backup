# Second brain: setup guide

Private Markdown vault. Stored in a private GitHub repository, viewed in Obsidian, maintained by Claude Code according to `CLAUDE.md`. Cost: CHF 0.

## 1. One-time setup on your laptop
1. Install Obsidian (obsidian.md) and Git.
2. Clone the private repository: `git clone https://github.com/Sheenaan/second-brain.git`
3. Obsidian → *Open folder as vault* → select the cloned folder.
4. Settings → *Community plugins* → *Turn on community plugins* → install and enable:
   - **Obsidian Git** (Vinzent): set *Auto commit-and-sync interval* to 10 minutes and enable *Pull on startup*.
   - **Tasks** (Clare Macrae): powers `2-Areas/tasks-overview.md`.
5. Settings → *Core plugins*: enable **Templates** (folder already set to `templates/`).
6. Open `3-Resources/MOCs/home-moc.md` and pin it as your start page.

## 2. Phone (optional)
- Free: Obsidian mobile + Obsidian Git plugin. Works, but slow and occasionally conflicts.
- Paid: Obsidian Sync, USD 4 per month billed annually. Smoother. Keep GitHub as backup either way.

## 3. Working with Claude
- Desktop: run Claude Code in the vault folder. It reads `CLAUDE.md` automatically.
- Mobile/web: a Claude Code session on the GitHub repository; Obsidian picks up the changes on the next pull.
- Commands:

```
Commands to Claude
├── "ingest"        process 0-Inbox/ and raw/
├── "weekly review" list tasks, stale projects
├── "lint"          monthly health check
└── any question    answered from the vault
```

## 4. Your part of the routines
- Capture: drop anything into `0-Inbox/`, files into `raw/`.
- Weekly review (about 15 minutes): decide what moves to `1-Projects/`, `2-Areas/` or `4-Archive/`.
- Monthly: say "lint" and approve or reject the proposed fixes.

## 5. Recipe scans
Photograph flat, in daylight, cropped to the page, original file (no screenshot). Put images in `raw/attachments/` and say "ingest". Use Sonnet with extended thinking off for printed pages, Opus for handwriting.

## 6. Private website (Quartz on Cloudflare)
The same notes as a website, with graph view, backlinks and search, readable in any browser. Login-protected by Cloudflare Access, free up to 50 users.

What is on the site: everything except `raw/`, `templates/`, `.obsidian/`, `CLAUDE.md`, `README.md`, `log.md` and `2-Areas/tasks-overview.md` (Obsidian-only). Exclusions live in `site/build.sh`. Images in `raw/attachments/` are therefore not shown on the site.

### 6.1 Deploy on Cloudflare Pages
1. Create a free Cloudflare account at dash.cloudflare.com.
2. *Workers & Pages* → *Create* → *Pages* → *Connect to Git* → authorise GitHub and grant access to `second-brain` only.
3. Build settings:
   - Framework preset: *None*
   - Build command: `bash site/build.sh`
   - Build output directory: `.site-build/quartz/public`
   - Production branch: `main`
4. *Save and Deploy*. The first build takes about 2 minutes. Every push to `main` rebuilds the site.
5. Note the address Cloudflare assigns (e.g. `second-brain-abc.pages.dev`). Optional: add environment variable `SITE_BASE_URL` with that address (without `https://`) and redeploy.

### 6.2 Make it private with Cloudflare Access
Do this straight after the first deploy; until then the site is public.
1. Open *Zero Trust* in the dashboard, choose a team name and the *Free* plan. Cloudflare may ask for a payment method even for the free plan; nothing is charged.
2. Pages project → *Settings* → *General* → *Enable access policy*. This protects only preview links.
3. Click *Manage* on that policy → *Access* → *Applications* → your project → *Configure* → *Public hostname*: delete the `*` in *Subdomain* → *Save* (rename the application if you get an error).
4. Back in the Pages project, enable the access policy again. Two applications should now exist: `yourname.pages.dev` and `*.yourname.pages.dev`.
5. In each application's policy, set *Include* → *Emails* → your own address.
6. Test in a private browser window: you should see the Cloudflare email-code login, not your notes.

### 6.3 Local preview (optional)
`bash site/build.sh --serve`, then open http://localhost:8080. Requires Node 22 or later.
