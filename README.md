# Second brain: setup guide

Private Markdown vault, fully online. Stored in a private GitHub repository, read as a private website (Quartz on Cloudflare Workers, behind Cloudflare Access), maintained by Claude according to `CLAUDE.md`. Nothing is installed or stored on your devices. Cost: CHF 0.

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

## 6. Private website (Quartz on Cloudflare Workers)
The same notes as a website, with graph view, backlinks and search, readable in any browser. Login-protected by Cloudflare Access, free up to 50 users.

What is on the site: everything except `raw/`, `templates/`, `.obsidian/`, `CLAUDE.md`, `README.md`, `log.md` and `2-Areas/tasks-overview.md` (works only in the Obsidian app). Exclusions live in `site/build.sh`; deployment settings in `wrangler.jsonc`. The build writes the finished site to `dist/` and deletes its build tools. Images in `raw/attachments/` are therefore not shown on the site.

### 6.1 Deploy on Cloudflare Workers
1. Create a free Cloudflare account at dash.cloudflare.com.
2. *Workers & Pages* → *Create application* → *Import a repository* (Continue with GitHub) → grant access to `second-brain` only → select it.
3. Settings on the setup screen:
   - Project name: `second-brain` (must match `name` in `wrangler.jsonc`)
   - Build command: `bash site/build.sh`
   - Deploy command: `npx wrangler deploy` (the default)
   - Non-production branch deploy command: `npx wrangler versions upload` (the default)
   - Path / root directory: `/` (the default)
   - Production branch: `main`
   - API token: let Cloudflare create one (the default)
   - If you ended up in a **Pages** project instead: build command `bash site/build.sh`, build output directory `dist`.
4. *Deploy*. The first build takes 2–3 minutes. Every push to `main` rebuilds the site.
5. The address is shown on the Worker's overview: https://second-brain.tt-testa.workers.dev (already set as `baseUrl` in `site/quartz.config.ts`).

### 6.2 Make it private with Cloudflare Access
Do this straight after the first deploy; until then the site is public.
1. If prompted, set up Zero Trust: choose a team name and the *Free* plan. Cloudflare may ask for a payment method even for the free plan; nothing is charged.
2. *Workers & Pages* → `second-brain` → *Access* tab (older dashboards: *Settings* → *Domains & Routes* → *Enable Cloudflare Access*).
3. *Protect this Worker behind Access* → choose **All traffic** (not "Previews only", which leaves the main address public).
4. Authentication policy: allow your own email address only. If only "Cloudflare account" or "Email domain" is offered, pick "Cloudflare account", apply, then open the application under *Zero Trust* → *Access* → *Applications* and change the policy's *Include* rule to *Emails* → your address.
5. *Apply Access*.
   - Enable the email-code login, otherwise only Cloudflare-account sign-in is offered: *Zero Trust* → *Integrations* → *Identity providers* (older: *Settings* → *Authentication*) → *Add new* → **One-time PIN**. Then *Access controls* → *Applications* → **second-brain - Cloudflare Workers** → *Login methods* → tick **One-time PIN** → *Save*.
6. Test in a private browser window: you should see the Cloudflare email-code login, not your notes.

### 6.2b Optional: Google login
1. console.cloud.google.com → create project `second-brain-login`.
2. *APIs & Services* → *Credentials* → *Configure consent screen* → *Get started*: app name `Second brain`, support email = your Gmail, Audience **External**, contact email, agree → *Create*.
3. *Audience*: add your Gmail address(es) under *Test users* (or *Publish app*; basic sign-in scopes need no Google review).
4. *Create OAuth client* → type **Web application**:
   - Authorized JavaScript origins: `https://curly-hill-e172.cloudflareaccess.com`
   - Authorized redirect URIs: `https://curly-hill-e172.cloudflareaccess.com/cdn-cgi/access/callback`
5. Copy the Client ID and Client secret (treat the secret like a password).
6. Cloudflare → *Zero Trust* → *Integrations* → *Identity providers* → *Add new* → **Google**: Client ID into *App ID*, secret into *Client secret*, enable **PKCE** → *Save* → *Test*.
7. Application **second-brain - Cloudflare Workers** → *Login methods* → tick **Google** → *Save*. The `Owner emails` policy still decides who gets in.

### 6.2c D&D vault on the site
`2-Areas/dnd-vault/` is filled at build time with the latest `main` of `Sheenaan/TST-goes-DND` (`site/build.sh`). It is not a submodule, because Cloudflare's clone step fails on private submodules. The build needs a read-only token:
1. github.com → *Settings* → *Developer settings* → *Fine-grained tokens* → *Generate new token*: name `second-brain-site`, expiry 1 year, *Only select repositories* → `TST-goes-DND`, permission *Contents: Read-only* (GitHub saves a token without it and gives no warning, but the build then fails with 403).
2. Cloudflare → Worker `second-brain` → *Settings* → *Build* → *Variables and secrets* → add **secret** `DND_REPO_TOKEN` = the token. Retry the latest build.
3. Rebuild when the D&D repo changes: Worker → *Settings* → *Build* → *Deploy Hooks* → create one for `main`, copy the URL. In `TST-goes-DND` → *Settings* → *Secrets and variables* → *Actions* → new secret `SECOND_BRAIN_DEPLOY_HOOK` = that URL. The workflow `.github/workflows/rebuild-second-brain.yml` in that repo then triggers a rebuild on every push to `main`.
Renew the token before it expires; the build log warns when the D&D vault is missing.

### 6.3 Local preview (optional)
`bash site/build.sh --serve`, then open http://localhost:8080. Requires Node 22 or later.

## 7. Optional: Obsidian app
Not needed. If you ever want an offline editor, install Obsidian, clone the repository (GitHub Desktop: *File → Clone repository*), open the folder as a vault, and install the Obsidian Git and Tasks plugins. The `.obsidian/` settings and `2-Areas/tasks-overview.md` are already prepared for it.
