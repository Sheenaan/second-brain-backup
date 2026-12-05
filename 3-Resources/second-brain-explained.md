---
type: concept
owner: claude
created: 2026-12-05
updated: 2026-12-05
tags: []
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

**A real example.** The running part of this vault holds a training plan, a log of every run since 12.07.2024, and one analysis page per race, such as [[2026-05-30-lenzburg-10k]]. The notes link to each other, so a race page points to the pacing rules ([[climb-pacing-rules]]) and the run log ([[running-run-log]]).

## 2. Key terms
- **Vault:** the whole collection of notes. Technically a folder of plain text files.
- **Note:** one page. It has a small header (the *frontmatter*) with its type, owner and dates. *Example:* [[bg3-wet-and-lightning]] is a `concept` note, owned by `claude`, created 29.11.2026.
- **Markdown:** a simple way to write formatted text in plain files.
- **Wikilink:** a link written `[[note-name]]`. It connects two notes.
- **MOC (map of content):** an index page for one topic. It lists the notes on that topic. *Example:* [[bg3-moc]] lists every note on the game Baldur's Gate 3; [[home-moc]] is the master index.
- **Backlink:** the reverse of a link: a list, on a page, of every page that points to it.
- **Raw:** original files you never edit (scans, PDFs, data exports). *Example:* the photo `raw/attachments/2026-12-05-pasta-frolla-card.jpg` of a recipe card, kept as is, while the typed recipe is [[pasta-frolla-tiziano-per-crostata]].
- **Owner:** each note is marked as written by `me` (you) or `claude`. Claude never rewrites your own notes; it may only add links at the bottom.

## 3. How information is sorted
The top level follows **PARA**, a common method. The folder tells you how *actionable* a note is.

```mermaid
flowchart TD
    V[Vault] --> I["0-Inbox<br/>new, unsorted"]
    V --> P["1-Projects<br/>goal and end date"]
    V --> A["2-Areas<br/>ongoing, no end date"]
    V --> R["3-Resources<br/>the wiki: topics and concepts"]
    V --> X["4-Archive<br/>finished or inactive"]
    I -- "ingest" --> A
    I -- "ingest" --> R
    P -- "when done, you decide" --> X
```

**Where real notes sit**
- **0-Inbox:** `garmin-runs-2026-12-03.md`, a batch of new runs waiting to be filed.
- **1-Projects:** [[bg3-playthrough]] (a game run with a goal) and [[second-brain-setup]] (this system, due 31.12.2026).
- **2-Areas:** [[running]], [[health]] and [[dnd]]. They have no end date, and each has its own folder with a hub note named after it.
- **3-Resources:** the wiki, such as [[bg3-moc]], [[cooking-moc]] and [[running-moc]], each with its topic's notes.
- **4-Archive:** finished or inactive notes; today it holds only the old Obsidian task page.

Rules that keep it tidy:
- **Only you** decide what is active. Claude never moves notes in or out of Projects, Areas or Archive without your say-so.
- **Resources** are grouped by topic, each with its own MOC.
- **Note types** live in the header, not in folders. *Examples:* concept ([[bg3-wet-and-lightning]]), recipe ([[pasta-frolla-tiziano-per-crostata]]), source (a summary of an article or batch of data), moc ([[bg3-moc]]), project ([[bg3-playthrough]]), area ([[health]]), output (a report Claude wrote).
- **Folders grow with the content.** An area gets its own folder at 2 notes; a type subfolder appears at 10 notes of one type. *Example:* the 10 BG3 guide notes sit in `bg3/guides/`.
- **Tags** add secondary topics, such as `cuisine/italian` on the pasta recipe. They never repeat the folder name.
- **Tasks** are checkboxes inside project or area notes. *Example:* `- [ ] #todo 🔽 Renew DND_REPO_TOKEN before it expires … 📅 2027-11-15` in [[second-brain-setup]]. The page [[todo-overview]] lists all open ones.
- **Private notes** (gifts, surprises) carry `draft: true` and are hidden from the site. *Example:* the decision log itself is hidden this way.

Other folders: `raw/` holds originals, `output/` holds answers and reports, `templates/` holds blank note layouts (one per note type).

## 4. How information gets in (the ingestion pipeline)

```mermaid
flowchart LR
    C["Capture<br/>file or thought"] --> IN["0-Inbox or raw"]
    W["Watch data<br/>every night, automatic"] --> IN
    IN --> G["'ingest'<br/>Claude lists what is new"]
    G --> T{"What is it?"}
    T -- "article, PDF, video" --> S["source note<br/>+ concept notes"]
    T -- "recipe" --> RC["recipe note"]
    T -- "run data" --> RL["run log and<br/>race analysis"]
    T -- "your own thought" --> M["filed as yours"]
    T -- "task idea" --> Q["listed for you<br/>to decide"]
    S --> L["link into a MOC<br/>and related notes"]
    RC --> L
    RL --> L
    M --> L
    L --> LG["log.md line"]
    LG --> RP["report to you"]
```

**Step by step**
1. **Capture.** Drop a file or thought into `0-Inbox/` or `raw/` on github.com, or attach it in a Claude thread. Files are saved unchanged.
2. **Ingest.** You say "ingest" (or a schedule triggers it). Claude lists what is new.
3. **Process by type**
   - *Article, PDF, book, video:* a source note with a short summary and key claims, plus concept notes. *Example:* the guide [[gamestegy-storm-sorcerer-build]] produced the concept note [[bg3-wet-and-lightning]], which links back to it.
   - *Recipe:* copied faithfully into a recipe note. *Example:* the photo of a recipe card became [[pasta-frolla-tiziano-per-crostata]].
   - *Run data:* one row per run in [[running-run-log]], and a race analysis page for races. *Example:* [[2026-05-30-lenzburg-10k]] ends with a Takeaways section drawn from that run.
   - *Your own thought:* filed in the right place and marked as yours.
   - *A task or project idea:* not filed; Claude lists it for you to decide.
4. **Link.** Each new note is added to a MOC and linked both ways with related notes.
5. **Log.** Every change adds one line to `log.md`.
6. **Report.** Claude tells you what was created, what changed and what is left for you.

**Automatic feeds**
- **Running data, nightly (04:15):** a script pulls new runs from the watch maker's service, adds weather and recovery data, and drops a note such as `garmin-runs-2026-12-03.md` into the inbox. A weekly job (Mondays) files them and writes a recap in `running-weekly/`.
- **Analysis, Mondays (05:30):** a script recomputes the running trends in [[running-trends]] and four charts.
- **D&D campaign:** the campaign's own repository is pulled into the site each time it is built; see [[dnd]].

**Safety checks**
- **Verify:** for analyses and structural changes, a second, independent Claude tries to break the result and rates each claim *holds*, *weak* or *wrong*. *Example:* the study [[blowup-study]] was checked this way and two details were rated wrong.
- **Lint:** a script checks structure on every change and weekly. The result is the page [[vault-health]]; Claude reviews it monthly and only proposes fixes.

## 5. The architecture

```mermaid
flowchart TD
    U["You<br/>browser or phone"]
    CL["Claude project<br/>threads and scheduled tasks"]
    subgraph GH["GitHub"]
      REPO["private repo<br/>second-brain"]
      ACT["Actions<br/>nightly sync, weekly trends, lint"]
      DND["repo TST-goes-DND<br/>D&D campaign"]
    end
    subgraph CF["Cloudflare"]
      BUILD["build<br/>Quartz"]
      WK["Worker<br/>serves the site"]
      AC["Access<br/>Google login"]
    end
    GA["Garmin service<br/>run data"]
    U -- "write via" --> CL
    CL -- "commits notes" --> REPO
    U -- "uploads" --> REPO
    GA --> ACT
    ACT -- "commits" --> REPO
    REPO -- "every push" --> BUILD
    DND -- "fetched at build" --> BUILD
    DND -- "deploy hook on push" --> BUILD
    BUILD --> WK
    U -- "reads" --> AC
    AC --> WK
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
