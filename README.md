# Second brain: setup guide

Private Markdown vault, fully online. Stored in a private GitHub repository, read as a private website (Quartz on Cloudflare Pages, behind Cloudflare Access), maintained by Claude according to `CLAUDE.md`. Nothing is installed or stored on your devices. Cost: CHF 0.

```
Fully online setup
├── Store: GitHub repo (private)
├── Read: website, any browser
│   └── graph, backlinks, search
├── Write: Claude, in a project thread
└── Manual edits: GitHub in the browser
```

## 1. One-time setup
Only the website needs setting up: sections 6.1 and 6.2 below. Then test it (6.2, step 6).

## 2. Working with Claude
Open a thread in the Claude project and give an instruction. Claude edits the repository and pushes; the website rebuilds in about 2 minutes.

```
Commands to Claude
├── "ingest"        process 0-Inbox/ and raw/
├── "weekly review" list tasks, stale projects
├── "lint"          monthly health check
├── "add a note …"  dictate; filed as owner: me
└── any question    answered from the vault
```

## 3. Capturing and editing without Claude
- Upload files (scans, PDFs): github.com/Sheenaan/second-brain → open `raw/attachments/` or `0-Inbox/` → *Add file* → *Upload files* → *Commit changes*. Works in a phone browser.
- Edit a note: open it on github.com → pencil icon → *Commit changes*.
- Larger edits: press `.` on the repository page to open github.dev, a full editor in the browser.
- Or attach the files to a message in a Claude thread and say "ingest"; Claude commits them for you.

## 4. Your part of the routines
- Capture: put anything into `0-Inbox/`, files into `raw/`, or hand them to Claude.
- Weekly review (about 15 minutes): say "weekly review", then decide what moves to `1-Projects/`, `2-Areas/` or `4-Archive/`.
- Monthly: say "lint" and approve or reject the proposed fixes.

## 5. Recipe scans
Photograph flat, in daylight, cropped to the page, original file (no screenshot). Upload to `raw/attachments/` or attach them in a Claude thread, and say "ingest". Use Sonnet with extended thinking off for printed pages, Opus for handwriting.

## 6. Private website (Quartz on Cloudflare)
The same notes as a website, with graph view, backlinks and search, readable in any browser. Login-protected by Cloudflare Access, free up to 50 users.

What is on the site: everything except `raw/`, `templates/`, `.obsidian/`, `CLAUDE.md`, `README.md`, `log.md` and `2-Areas/tasks-overview.md` (works only in the Obsidian app). Exclusions live in `site/build.sh`. Images in `raw/attachments/` are therefore not shown on the site.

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

## 7. Optional: Obsidian app
Not needed. If you ever want an offline editor, install Obsidian, clone the repository (GitHub Desktop: *File → Clone repository*), open the folder as a vault, and install the Obsidian Git and Tasks plugins. The `.obsidian/` settings and `2-Areas/tasks-overview.md` are already prepared for it.
