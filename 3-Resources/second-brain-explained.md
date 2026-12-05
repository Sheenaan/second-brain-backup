---
type: concept
owner: claude
created: 2026-12-05
updated: 2026-12-05
tags: [pkm]
source: ""
publish: false
draft: false
---
# The second brain explained

A beginner's guide to this second brain: what it is, how notes are sorted, how new material gets in, how the pieces fit together and how the Claude project behind it is set up. No prior knowledge needed. Written 05.12.2026.

## 1. What is a second brain?
A **second brain** is a personal collection of notes that remembers things for you. You put information in once; you find it again later without searching your memory or old chats.

This one is a **wiki**: many short pages that link to each other. Each page covers one thing, such as a running plan, a recipe or a game character. Links let you jump from one page to related ones.

**Who does what**
- **You** supply material (files, photos, thoughts, questions) and decide what matters now.
- **Claude** (an AI assistant) does the typing: it summarises, files, links and keeps the indexes up to date.
- **The website** is where you read it all. Nothing is installed on your devices.

## 2. Key terms
- **Vault:** the whole collection of notes. Technically a folder of plain text files.
- **Note:** one page. It has a small header (the *frontmatter*) with its type, owner and dates.
- **Markdown:** a simple way to write formatted text in plain files.
- **Wikilink:** a link written `[[note-name]]`. It connects two notes.
- **MOC (map of content):** an index page for one topic. It lists the notes on that topic. `home-moc` is the master index.
- **Backlink:** the reverse of a link: a list, on a page, of every page that points to it.
- **Raw:** original files you never edit (scans, PDFs, data exports).
- **Owner:** each note is marked as written by `me` (you) or `claude`. Claude never rewrites your own notes; it may only add links at the bottom.

## 3. How information is sorted
The top level follows **PARA**, a common method. The folder tells you how *actionable* a note is.

```
Vault
├── 0-Inbox      new, unsorted captures
├── 1-Projects   has a goal and an end date
├── 2-Areas      ongoing, no end date (health, running, D&D)
├── 3-Resources  the wiki: topics, concepts, recipes, sources
└── 4-Archive    finished or inactive
```

Rules that keep it tidy:
- **Only you** decide what is active. Claude never moves notes in or out of Projects, Areas or Archive without your say-so.
- **Resources** are grouped by topic (running, cooking, games, reading), each with its own MOC.
- **Note types** live in the header, not in folders: *concept* (one idea), *recipe*, *source* (a summary of an article, book, PDF or video), *moc*, *project*, *area*, *output*.
- **Tags** add secondary topics, such as `sport-psychology`. They never repeat the folder name.
- **Tasks** are checkboxes inside project or area notes, with a priority, a reason and a deadline. A page on the site lists all open ones.
- **Private notes** (gifts, surprises) are marked `draft: true` and are hidden from the site.

Other folders: `raw/` holds originals, `output/` holds answers and reports Claude produces, `templates/` holds blank note layouts.

## 4. How information gets in (the ingestion pipeline)
**Step by step**
1. **Capture.** Drop a file or thought into `0-Inbox/` or `raw/` on github.com, or attach it in a Claude thread. Files are saved unchanged.
2. **Ingest.** You say "ingest" (or a schedule triggers it). Claude lists what is new.
3. **Process by type**
   - *Article, PDF, book, video:* a source note with a short summary and key claims, plus concept notes for the important ideas.
   - *Recipe:* copied faithfully into a recipe note.
   - *Your own thought:* filed in the right place and marked as yours.
   - *A task or project idea:* not filed; Claude lists it for you to decide.
4. **Link.** Each new note is added to a MOC and linked both ways with related notes.
5. **Log.** Every change adds one line to `log.md`.
6. **Report.** Claude tells you what was created, what changed and what is left for you.

**Automatic feeds**
- **Running data:** every night a script pulls new runs from the watch maker's service, adds weather and recovery data, and drops a summary into the inbox. A weekly job then files them and writes a recap.
- **Analysis:** once a week a script recomputes running trends and four charts.
- **D&D campaign:** a separate repository with the game's notes is pulled into the site each time it is built.

**Safety checks**
- **Verify:** for analyses and structural changes, a second, independent Claude tries to break the result and rates each claim *holds*, *weak* or *wrong*.
- **Lint:** a script checks structure every Monday (broken links, orphan notes, bad headers); Claude reviews it monthly and only proposes fixes.

## 5. The architecture
```
You (browser)
├── read:    private website (Quartz on Cloudflare)
├── write:   Claude project threads
└── upload:  github.com

GitHub (private repository "second-brain")
├── notes and raw files
├── scripts and automation (GitHub Actions)
└── every push triggers a site rebuild

Cloudflare
├── Worker serves the built site
└── Access: Google login, allow-list of people
```

**Why these parts**
- **GitHub repository:** the single master copy, with full history. Free and private.
- **Quartz:** turns the notes into a website with search, graph and backlinks.
- **Cloudflare Workers:** hosts that website. **Cloudflare Access** puts a login in front of it.
- **Claude:** the maintainer, working in threads inside one Claude project.
- **GitHub Actions:** timers that run the scripts (nightly sync, weekly trends, lint).

**Design choices made along the way**
- **Fully online:** nothing runs on your own computer; the desktop note app Obsidian was dropped.
- **Master copy in GitHub:** the website can be rebuilt from it at any time.
- **Cost:** about CHF 0 for hosting, plus the Claude subscription.
- **Not built:** automatic scraping of chat apps; a separate task-manager app.

## 6. How the Claude project is set up
The **Claude project** is the workspace where you talk to Claude about the vault.

**Parts**
- **Settings:** a name, a topic, three connected repositories and project instructions.
- **Instructions:** standing rules, for example commit notes straight to `main`, use pull requests only for structural changes, and a table saying which Claude model suits which task (cheap for small edits, stronger for analyses and structure).
- **Memory:** short files Claude reads at the start of each thread: your preferences (tone, language, answer shape, checking habits), standing rules and a pointer to the decision log.
- **Rulebook:** `CLAUDE.md` in the repository. It is the long version of the rules, read before any change.
- **Decision log:** a page recording each decision, what it replaced and what was rejected.
- **Threads:** each piece of work gets its own conversation. A coordinator thread talks to you and starts the others. Food is logged in one new thread per day.
- **Scheduled tasks:** daily to-do reminder (07:30), weekly running recap (Mondays 06:39), monthly lint (1st, 07:41), plus review reminders for the model table.

## 7. Where to find the details
- How to rebuild everything, step by step: [[recreate-claude-project]] and [[recreate-vault-and-site]].
- The setup project and its open to-dos: [[second-brain-setup]].
- Health of the vault, updated automatically: [[vault-health]].
- All topics: [[home-moc]].

## Sources
- `CLAUDE.md`, `README.md`, `site/build.sh` and the workflows in the vault repository
- The decision log and the project settings as at 05.12.2026

## Related
- [[home-moc]]
- [[recreate-claude-project]]
- [[recreate-vault-and-site]]
- [[second-brain-setup]]
