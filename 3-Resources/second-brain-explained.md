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

A guide for someone who has never seen this system: what it is, why it exists, how notes are organised, how new material gets in, how the Claude project runs it and how the pieces are built. No prior knowledge needed. Written 05.12.2026.

**In 30 seconds**
- It is a private website made of linked notes: running logs, recipes, game guides, health records, a D&D campaign.
- **You** hand over material; **Claude**, an AI assistant, files, summarises and links it.
- **Everything is online:** the notes live in a GitHub repository, the website runs on Cloudflare, and nothing is installed on your own devices.

## 1. What it is and why it exists
A **second brain** is a personal collection of notes that remembers things for you. Instead of searching old chats, e-mails and photos, you put information in once and find it again later.

**The problem it solves.** Information gets scattered: a recipe card in a drawer, a training plan in a chat, a game guide in a browser tab. Here each item becomes one short page, and pages link to each other.

This one is a **wiki**: many short pages, each about one thing, joined by links. *Example:* the running part of the vault holds a training plan, a log of every run since 12.07.2024, and one analysis page per race, such as [[2026-05-30-lenzburg-10k]]. That race page links to the pacing rules ([[climb-pacing-rules]]) and to the run log ([[running-run-log]]), so you can follow the trail in either direction.

**Who does what**
- **You** supply material (files, photos, thoughts, questions) and decide what matters now.
- **Claude** does the clerical work: it transcribes, summarises, files, links and keeps the indexes current. It never invents content.
- **The website** is where you read it all, in any browser, behind a login.

**What it is not.** It is not a chat history and not a public site. It does not decide what is important to you, and it does not move notes between active and archived without your say-so.

## 2. Key terms
**Notes and links**
- **Vault:** the whole collection of notes. Technically a folder of plain text files.
- **Note:** one page, with a small header (the *frontmatter*) giving its type, owner and dates. *Example:* [[bg3-wet-and-lightning]] is a `concept` note, owned by `claude`, created 29.11.2026.
- **Markdown:** a simple way to write formatted text in plain files, using symbols such as `#` for headings.
- **Wikilink:** a link between two notes, written with double square brackets around the note name.
- **Backlink:** the reverse view: on any page, a list of the pages that link to it.
- **MOC (map of content):** an index page for one topic. *Example:* [[bg3-moc]] lists every note about the game Baldur's Gate 3; [[home-moc]] is the master index of all MOCs.
- **Raw:** original files that are never edited. *Example:* the photo `raw/attachments/2026-12-05-pasta-frolla-card.jpg` of a recipe card stays as is; the typed recipe is [[pasta-frolla-tiziano-per-crostata]].
- **Owner (of a note):** `me` for notes you wrote, `claude` for notes Claude wrote. Claude never rewrites your notes; it may only add links at the bottom.

**Working with Claude**
- **Ingest:** the routine in which Claude processes new material into notes. You trigger it by saying "ingest".
- **Thread:** one conversation in the Claude project, usually for one piece of work.
- **Project:** the Claude workspace that holds the instructions, memory and threads (see section 6).

**Technical terms (needed only for sections 6 and 7)**
- **Repository (repo):** a folder whose every change is recorded. Here it is stored on **GitHub**.
- **Commit and push:** saving a change to the repository and sending it to GitHub.
- **Pull request:** a proposed change that someone reviews before it is merged. Used here only for structural changes.
- **GitHub Actions:** timers and scripts that run automatically on GitHub.
- **Quartz:** the free tool that turns the notes into a website.
- **Cloudflare:** the service that hosts the site and puts a login in front of it.

## 3. How notes are sorted
The top level follows **PARA**, a common method. The folder tells you how *actionable* a note is, not what it is about; the topic is a sub-folder.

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
- **2-Areas:** [[running]], [[health]] and [[dnd]]. They have no end date; each has its own folder with a hub note named after it.
- **3-Resources:** the wiki, such as [[bg3-moc]], [[cooking-moc]] and [[running-moc]], each with its topic's notes.
- **4-Archive:** finished or inactive notes; today it holds only the old Obsidian task page.

**Rules that keep it tidy**
- **Only you** decide what is active. Claude never moves notes in or out of Projects, Areas or Archive without your say-so.
- **Note types** live in the header, not in folders. *Examples:* concept ([[bg3-wet-and-lightning]]), recipe ([[pasta-frolla-tiziano-per-crostata]]), moc ([[bg3-moc]]), project ([[bg3-playthrough]]), area ([[health]]), source (a summary of an article or a batch of data), output (a report Claude wrote).
- **Folders grow with the content.** An area gets its own folder at 2 notes; a type sub-folder appears at 10 notes of one type. *Example:* the 10 BG3 guide notes sit in `bg3/guides/`.
- **Tags** add secondary topics, such as `cuisine/italian` on the pasta recipe. They never repeat the folder name.
- **Tasks** are checkboxes inside project or area notes, with a priority, reason and deadline. *Example:* `- [ ] #todo 🔽 Renew DND_REPO_TOKEN before it expires … 📅 2027-11-15` in [[second-brain-setup]]. The page [[todo-overview]] lists all open ones.
- **Private notes** (gifts, surprises) carry `draft: true` and are hidden from the site. *Example:* the decision log is hidden this way.

Other folders: `raw/` holds originals, `output/` holds reports and answers, `templates/` holds one blank layout per note type.

## 4. How information gets in (the ingestion pipeline)
New material goes through one pipeline, whether you hand it over or a script delivers it.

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
1. **Capture.** Put a file or thought into `0-Inbox/` or `raw/` on github.com, or attach it in a Claude thread. Files are saved unchanged.
2. **Ingest.** You say "ingest", or a schedule triggers it. Claude lists what is new.
3. **Process by type**
   - *Article, PDF, book, video:* a source note with a short summary and key claims, plus concept notes. *Example:* the guide [[gamestegy-storm-sorcerer-build]] produced the concept note [[bg3-wet-and-lightning]], which links back to it.
   - *Recipe:* copied faithfully into a recipe note. *Example:* the photo of a recipe card became [[pasta-frolla-tiziano-per-crostata]].
   - *Run data:* one row per run in [[running-run-log]], and a race analysis page for races. *Example:* [[2026-05-30-lenzburg-10k]] ends with a Takeaways section drawn from that run.
   - *Your own thought:* filed in the right place and marked as yours.
   - *A task or project idea:* not filed; Claude lists it for you to decide.
4. **Synthesise.** When 3 or more notes cover the same sub-theme, Claude writes one synthesis note that combines them, using only what those notes say.
5. **Link.** Each new note is added to a MOC and linked both ways with related notes.
6. **Log.** Every change adds one line to `log.md`.
7. **Report.** Claude tells you what was created, what changed and what is left for you.

**Automatic feeds**
- **Running data, nightly at 04:15:** a script pulls new runs from the watch maker's service, adds weather and recovery data, and drops a note such as `garmin-runs-2026-12-03.md` into the inbox. A weekly job on Mondays files them and writes a recap in `running-weekly/`.
- **Analysis, Mondays at 05:30:** a script recomputes the running trends in [[running-trends]] and four charts.
- **D&D campaign:** the campaign's own repository is pulled into the site each time it is built; see [[dnd]].
- **Warhammer community data (planned):** collection and cleansing run in a separate repository owned by Tiziano. This vault would receive only the cleansed files; the design is still open.

**Safety checks**
- **Verify:** for analyses and structural changes, a second, independent Claude tries to break the result and rates each claim *holds*, *weak* or *wrong*. *Example:* the study [[blowup-study]] was checked this way and two details were rated wrong.
- **Lint:** a script checks structure on every change and weekly (broken links, orphan notes, bad headers, concept notes not updated or reviewed for 180 days). The result is the page [[vault-health]]; Claude reviews it monthly and only proposes fixes.

## 5. Using it day to day
**Reading:** open the website. Use search, the graph view and the backlinks panel to move around.

**Writing:** open a thread in the Claude project and say what you want. Claude edits the repository and the site updates in about 2 minutes.

**Commands you can give**
- `ingest`: process the inbox and new raw files.
- `weekly review`: list open tasks, stale projects and inbox items.
- `lint`: run the monthly health check.
- `todo: <task>`: add a task to the right note.
- `verify`: have a second Claude check an analysis.
- A plain question: answered from the vault.

**Without Claude:** upload files on github.com into `raw/attachments/` or `0-Inbox/`, or edit a note with the pencil icon.

**Food log example:** the first food message of each day starts a new thread, which writes one page, such as `2026-12-05-food-log.md`, from a template.

## 6. How the Claude project is set up
The **Claude project** is the workspace where Claude maintains the vault.

**Parts**
- **Settings:** a name ("PKM - Second Brain"), a topic, three connected repositories and the project instructions.
- **Instructions:** standing rules, for example commit notes straight to `main`, use pull requests only for structural changes, and a table of which Claude model suits which task (a cheap model for small edits, a stronger one for analyses and structure).
- **Memory:** short files Claude reads at the start of each thread: your preferences (tone, language, answer shape, checking habits), standing rules and a pointer to the decision log.
- **Rulebook:** `CLAUDE.md` in the repository. It is the long version of the rules and is read before any change.
- **Decision log:** a hidden page in the vault, `decision-log`, with one tagged entry per decision: what was decided, what it replaced and what was rejected. A thread working on one topic reads only that topic's entries, and the lint lists structural changes that have no entry yet.
- **Threads:** each piece of work gets its own conversation. A coordinator thread talks to you and starts the others.
- **Scheduled tasks:** daily to-do reminder (07:30), weekly running recap (Mondays 06:39), monthly lint (1st, 07:41), plus review reminders for the model table.

## 7. The architecture
This section is for readers who want to know how the parts are built and connected.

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
    BK["repo second-brain-backup<br/>monthly copy"]
    CS["repo community-sentiment-ingestion<br/>Warhammer data, planned"]
    U -- "write via" --> CL
    CL -- "commits notes" --> REPO
    U -- "uploads" --> REPO
    GA --> ACT
    ACT -- "monthly push" --> BK
    CS -. "cleansed files, planned" .-> REPO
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
- **Cloudflare Workers:** hosts that website. **Cloudflare Access** puts a Google login in front of it, with a list of allowed people.
- **Claude:** the maintainer, working in threads inside one Claude project.
- **GitHub Actions:** timers that run the scripts (nightly sync, weekly trends, lint).

**Design choices made along the way**
- **Fully online:** nothing runs on your own computer; the desktop note app Obsidian was dropped.
- **Master copy in GitHub:** the website can be rebuilt from it at any time.
- **Backup:** once a month a workflow saves a full copy of the repository for 90 days and, once set up, pushes it to a second private repository.
- **Cost:** about CHF 0 for hosting, plus the Claude subscription.
- **Not built here:** a separate task-manager app. Chat-app collection (Warhammer) runs in its own repository, written and run by you; Claude reviews it but does not write or run it.

## 8. Where to go next
- Rebuild everything step by step: [[recreate-claude-project]] and [[recreate-vault-and-site]].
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
