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

## 6. Later: private website (Quartz)
Not set up. If needed: Quartz built by Cloudflare Pages from this repository, protected by Cloudflare Access (free up to 50 users). Only notes with `publish: true` would be published.
