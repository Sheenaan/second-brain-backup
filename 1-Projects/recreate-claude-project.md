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
# Re-create the Claude project

Step-by-step list for rebuilding the Claude project "PKM - Second Brain" and its vault from an empty claude.ai project. Written 05.12.2026 from the repositories, the project settings and the scheduled tasks.

*Scope:* this note holds the steps and the verbatim project instructions. The vault's own design is in [[second-brain-setup]] and `README.md`; the rules are in `CLAUDE.md`. Secret *values* are never stored anywhere in the vault: only names.

**Legend:** *Manual* = only Tiziano can do it (needs his login). *Claude* = a thread can do it. Anything marked *unconfirmed* could not be checked in the repositories.

## 1. Order of work
1. Repositories (manual)
2. Cloudflare Worker and Access (manual)
3. Google login (manual)
4. Secrets and deploy hooks (manual), including the backup repository and its token
5. Claude project: settings, instructions, repos (manual)
6. Memory files (Claude)
7. Scheduled tasks (Claude)
8. Optional pipelines: Garmin, Warhammer (manual key, then Claude)
9. Routines to start using (daily food thread, weekly review)

## 2. Repositories (manual)
Four GitHub repositories under the account `Sheenaan` belong to this setup; a fifth, `community-sentiment-ingestion`, is separate:

| Repository | Visibility | Holds |
| --- | --- | --- |
| `second-brain` | private | the vault (master copy), scripts, workflows, site build |
| `second-brain-backup` | private | monthly backup copy of `second-brain` (created 05.12.2026; the push needs `BACKUP_REPO_TOKEN`) |
| `community-sentiment-ingestion` | *unconfirmed* | Warhammer collection and cleansing, owned by Tiziano; outside the Claude project's three repositories |
| `Claude-setup` | public (decision log, 29.11.2026) | `Preferences.md`, Tiziano's standing preferences (source of truth) |
| `TST-goes-DND` | private | D&D campaign archive, its own `CLAUDE.md` and runbooks |

1. Create or restore each repository. If starting from nothing, recreate `second-brain` from its backup or clone; the structure is in section 5.
2. Install the Claude GitHub App on all three: github.com/apps/claude/installations/select_target.
3. Connect GitHub to claude.ai: claude.ai/connect-github.
4. **Verify:** the Claude project can list all three repositories (step 6.1).

## 3. Cloudflare Worker, Access and Google login (manual)
Full click-path with every setting: [[recreate-vault-and-site]] and `README.md` sections 6.1 to 6.2c. Summary:

1. Cloudflare account, *Workers & Pages* → import `second-brain` (production branch `main`, project name `second-brain`, build command `bash site/build.sh`, deploy command `npx wrangler deploy`). `wrangler.jsonc` serves `./dist`.
2. Site address: `https://second-brain.tt-testa.workers.dev` (also `baseUrl` in `site/quartz.config.ts`).
3. Zero Trust (Free plan) → Access application on the Worker, **All traffic**, policy *Include → Emails* = the owner's address (and any other person allowed in).
4. Google as identity provider: Google Cloud project, OAuth client, redirect URI `https://curly-hill-e172.cloudflareaccess.com/cdn-cgi/access/callback`, then enable Google under the application's *Login methods*. One-time PIN is *not* wanted.
5. **Verify:** open the address in a private window; it must show the Google login, then the notes. Without login, no notes.

## 4. Secrets and deploy hooks (manual)
Names only. Never write a value into a note, a thread or memory.

| Secret | Where it lives | Purpose | Notes |
| --- | --- | --- | --- |
| `DND_REPO_TOKEN` | Cloudflare Worker → Settings → Build → secret | read-only token to fetch `TST-goes-DND` at build | fine-grained, *Contents: Read-only*; expires 15.11.2027; renew before |
| `SECOND_BRAIN_DEPLOY_HOOK` | `TST-goes-DND` → Actions secrets | triggers a site rebuild on each push to its `main` | URL of a Cloudflare deploy hook for `main` |
| `GARMIN_PERSONAL_API_KEY` | `second-brain` → Actions secrets | daily Garmin sync | from Garmin Connect → Settings → Personal API key; renew before it expires |
| `BACKUP_REPO_TOKEN` | `second-brain` → Actions secrets | monthly backup push to the private repo `Sheenaan/second-brain-backup` | fine-grained, that repo only, *Contents: Read and write* and *Workflows: Read and write*; renew yearly; the push is skipped without it |
| `APIFY_TOKEN` | Actions secret in `community-sentiment-ingestion` (*assumed*) | Warhammer ingestion | design stage; see section 8 |

**Verify**
- `DND_REPO_TOKEN`: the build log prints `D&D vault fetched: <hash>`. A 403 or the warning `D&D vault not available` means the token is missing or lacks *Contents: Read-only*.
- `SECOND_BRAIN_DEPLOY_HOOK`: run *Rebuild second-brain site* manually in `TST-goes-DND` (workflow_dispatch); the log says `Rebuild triggered.`
- `GARMIN_PERSONAL_API_KEY`: run *Garmin sync* manually; see section 8.

## 5. The vault (Claude, after step 1 is in place)
Repository layout of `second-brain`:

```
second-brain
├── 0-Inbox/      unprocessed captures
├── 1-Projects/   goal and end date
├── 2-Areas/      ongoing (health, running, dnd, personal)
├── 3-Resources/  the wiki: topic folders and MOCs
├── 4-Archive/    finished or inactive
├── raw/          immutable sources, attachments, Garmin JSON/FIT
├── output/       answers, designs, vault-health.md
├── templates/    one per note type
├── scripts/      Garmin, weather, trends, charts, lint
├── site/         Quartz build, plugins, styles
├── .github/workflows/  garmin-sync, running-trends, vault-lint
├── CLAUDE.md     the rulebook
└── wrangler.jsonc
```

Key facts:
- `CLAUDE.md` is the vault's rulebook (hard rules, structure, routines 1–5, task and log formats). Restore it first; every thread reads it.
- Templates in `templates/`: `area`, `concept`, `food-log-day`, `moc`, `project`, `recipe`, `running-weekly-recap`, `source`.
- Decision log: `output/decision-log.md` (`draft: true`, off the site) holds one bullet per decision, tagged `[site]`, `[running]` and so on; `scripts/decision_log.py <tag> [--open]` prints one topic; `scripts/vault_lint.py` flags malformed entries and merged PRs without an entry. Rules: `CLAUDE.md`, section "Decision log".
- Workflows (all in `second-brain/.github/workflows/`):
  - *Garmin sync*: daily `15 3 * * *` UTC (04:15 Zurich in winter), commits runs to `0-Inbox/` and `raw/running/garmin/`.
  - *Running trends*: Mondays `30 4 * * 1` UTC (05:30 Zurich in winter), rebuilds `running-trends.md` and four SVG charts.
  - *Vault backup*: 2nd of each month `0 3 2 * *` UTC, bundles the repository as a 90-day artifact and, with `BACKUP_REPO_TOKEN`, pushes `main` and a dated tag to `Sheenaan/second-brain-backup` (PR #56 and #57, 05.12.2026).
  - *Vault lint*: every push to `main` and Mondays `0 5 * * 1` UTC, writes `output/vault-health.md`.
- `TST-goes-DND` has its own workflows: *Rebuild second-brain site*, *Check player area*, *Watch main*.
- D&D vault: `site/build.sh` clones `TST-goes-DND` `main` into `2-Areas/dnd-vault/` at build time (git-ignored, not a submodule, because Cloudflare cannot clone private submodules). Read-only from the vault. Hub note: `dnd.md`.
- Site: Quartz 4.5.2 pinned in `site/build.sh`; own plugins for the status box and title-from-heading; excluded from the site: `raw/`, `templates/`, `CLAUDE.md`, `README.md`, `log.md`, `scripts/`, `.github/`.
- Rules for the site and privacy: notes about gifts or surprises get `draft: true`.
- Direct commits to `main`; pull requests only for structural changes (see the instructions below).

- Other scripts to restore from backup: `garmin_sync.py`, `climbs.py`, `weather.py`, `wellness.py`, `run_analysis.py`, `trends.py`, `charts.py`, `vault_lint.py`, `decision_log.py`.

**Verify:** push a trivial note to `main`; the Worker rebuilds in about 2 minutes and the note appears on the site; *Vault lint* writes a fresh `output/vault-health.md`.

## 6. Claude project (manual, then Claude)
### 6.1 Project settings (manual)
1. Create a new project on claude.ai. Name: **PKM - Second Brain**. Topic: **Setting up and maintaining a PKM**. Visibility: private.
2. Add the three repositories above as project sources.
3. Turn memory on for the project.
4. Default model: *unconfirmed* (not readable from the repositories). The routing table below picks a model per thread; Sonnet is the usual default.
5. Paste the project instructions (verbatim text below) into the project settings → instructions.

**Project instructions (verbatim, as of 05.12.2026 10:02 UTC; only the decision-log paragraph changed that day):**

```text
Apply Tiziano's standing preferences to every reply, document and draft in this project. Read the memory files user-preferences-communication, user-preferences-answer-shape and user-preferences-verification before the first answer in each thread. Treat Preferences.md in the Sheenaan/Claude-setup repository as the source of truth; if it and memory differ, follow the repository file and update memory to match. Keep the decision log in the vault file output/decision-log.md in Sheenaan/second-brain (memory file decision-log holds only a pointer); update it in the turn each decision is taken, with a topic tag, and refresh it on "checkpoint". Threads that analyse, change structure, plan or do creative work read only the log entries for their topic; routine threads (food log, to-do reminders, weekly recap, monthly lint) do not read it. The coordinator decides this when it starts the thread and names the topic tag in the brief. Process: 1-Projects/second-brain-setup.md, section "Decision log process".

In Sheenaan/second-brain, commit notes and pages straight to main, with no pull request. Open a pull request only for structural changes: scripts, GitHub workflows, CLAUDE.md, templates and folder moves. Every time a thread opens a pull request, its report must state in one line why it counts as structural (which of those it is). If it can't say, commit to main instead. Bundle related structural changes into one pull request instead of several. Before pushing to main, pull the latest and retry if the push is refused.

Model routing (Tiziano, 01.12.2026). The coordinator picks the model for each new thread from this table, and always tells Tiziano which model it picked and why, in the acknowledgement:
- Haiku: template filling and small edits (food logs, reading-list links, contacts, to-dos), bulk file sorting, tagging and short summaries, to-do reminders.
- Sonnet: clear tasks with a quick check (site tweaks, imports, syncs, routine pages), parsing and categorising finance data, condensing raw dumps, and "verify" checks on analyses.
- Opus: analyses whose conclusions matter, structural changes (scripts, workflows, CLAUDE.md, folder design), plans, creative work, and "verify" checks on structural changes.
Threads may hand bulk sub-work to cheaper helper models. Every thread's final report must say which model did what (the thread itself, each helper, the verifier). Start cheap and step up one model when a check fails or the output is unclear, and say so. Deterministic work (totals, parsing, charts) goes into scripts. When a thread finishes, it notes in the decision log its model and any routing-miss signals: a verifier "wrong" rating, a step-up to a bigger model, Tiziano correcting or redoing the output, or a failed turn. Review this table with Tiziano every 4 weeks (next 29.12.2026) against those notes, and whenever a routing choice turned out wrong.
```

**Verify:** start a new thread and ask which preference files it read first; it must name the three.

### 6.2 Memory files (Claude)
Create these in the project memory (folder `/channel_private/`). One file per subject, each with front matter (`name`, `description`) and under 4 KB.

| File | Holds | How to rebuild |
| --- | --- | --- |
| `MEMORY.md` | index plus the standing rules in 6.3 | write from 6.3 |
| `user-preferences-communication` | tone, locale, voice, drafting rules, decision propagation, when to ask | copy from `Preferences.md` in `Claude-setup` |
| `user-preferences-answer-shape` | Minto/SCQA shape, visual cues, colour accents, tree views, model-suggestion table, sources | copy from `Preferences.md` |
| `user-preferences-verification` | falsifier and checks, recompute, accuracy | copy from `Preferences.md` |
| `decision-log` | pointer to `output/decision-log.md` in the vault (the full log lives there since 05.12.2026) | create a short pointer file; restore the log itself from the vault |
| `feedback-site-visibility-mentions` | do not remind Tiziano what other site users can see | from 6.3 |

Rules:
- `Preferences.md` in `Claude-setup` is the source of truth; memory is a copy. On a difference, repository wins and memory is updated.
- Each preference file starts with a line naming the repository commit it was copied from.
- Memory may also hold the `Model suggestions` rule noted as *memory only*; it is not yet in `Preferences.md` (*as of 05.12.2026*).

**Verify:** memory list shows the six files; the three preference files match `Preferences.md` section by section.

### 6.3 Standing rules for `MEMORY.md`
From the current index and vault notes:
- Preferences: read the three preference files before answering; the decision log is `output/decision-log.md` in the vault, and the memory file `decision-log` is only a pointer.
- The vault is the private repo `Sheenaan/second-brain` (master copy). Fully online and browser-only: no local clone, no local hosting.
- Site: Quartz on a Cloudflare Worker behind Access, Google login. No one-time PIN.
- Obsidian is out (30.11.2026): no Obsidian steps, plugins or queries.
- Warhammer ingestion code is written and run by Tiziano in the separate repo `Sheenaan/community-sentiment-ingestion` (decision log, 05.12.2026): Claude supports the GitHub flow setup and architecture and reviews scripts, and does not write or run the scraper. This replaces the earlier rule "no Discord scrapers or self-bots; manual flags or an admin-approved bot only"; the memory index may still hold the old wording (*unconfirmed*).
- Another person has access to the site; do not remind Tiziano of it. Exception: gift notes get `draft: true`.
- The D&D vault is fetched into `2-Areas/dnd-vault` at build time; the campaign is an Area.
- Token cost matters (01.12.2026): do not route new asks into long-running threads.
- Food logging: from 02.12.2026 one thread per day, titled "Log food DD.MM.YYYY" (details in section 9).
- Model routing: table in the project instructions; coordinator picks and states the model; review 29.12.2026; monthly spot checks of about 3 Haiku/Sonnet non-analysis threads. "Verify" = `CLAUDE.md` Routine 5.
- Pending: add "PKM creation and linked Claude project setup" as a project once the setup is final (this note is that project's core).
- Warhammer 40k profiling: design in `warhammer-player-profiling-design.md`. Claude builds only what reads the cleansed output in `second-brain` and reviews Tiziano's scripts (code-review style, no fixes).

## 7. Scheduled tasks (Claude)
Create in the project, in this order. Times are Europe/Zurich.

| Task | Schedule | What it does |
| --- | --- | --- |
| Daily to-do reminder | every day 07:30 | read-only: lists open `- [ ]` tasks overdue or due within 3 days; posts nothing if none; runs on Haiku in its own thread "Post daily to-do reminders" |
| Weekly running recap | Mondays 06:39 | `CLAUDE.md` Routine 4: ingest Garmin notes, write the weekly recap, commit to `main` |
| Monthly vault lint | 1st of month 07:41 | Routine 3: proposes fixes from `output/vault-health.md`, changes nothing |
| Review model routing rules | one-off 29.12.2026 08:00 UTC (09:00 Zurich) | 4-week review of the routing table against the decision-log notes |
| Monthly spot check | one-off 29.12.2026 08:00 UTC, re-scheduled each month | Sonnet re-checks about 3 random Haiku/Sonnet non-analysis threads |

Full prompts: copy from the existing tasks (visible in the project's scheduled tasks list). The three recurring prompts quote `CLAUDE.md` routines, so restore `CLAUDE.md` first.

*Unconfirmed:* the weekly recap prompt still names `2-Areas/running/running-weekly/`, while `CLAUDE.md` now puts recaps in `2-Areas/running/training/running-weekly/`. `CLAUDE.md` wins; update the task prompt.

**Verify:** the project's scheduled tasks list shows each task enabled with the next run time above.

## 8. Optional pipelines
**Garmin (manual key, then Claude)**
1. Garmin Connect → Settings → Personal API key; save as `GARMIN_PERSONAL_API_KEY` (section 4).
2. Run *Garmin sync* manually; leave `oldest` empty for 7 days or give `YYYY-MM-DD` to backfill.
3. **Verify:** a commit "Garmin sync: new runs to inbox", JSON files in `raw/running/garmin/`, and an inbox note `garmin-runs-<date>.md`. Ingest then follows `CLAUDE.md` Routine 1.

**Warhammer 40k profiling (design stage)**
- Design: `warhammer-player-profiling-design.md`. Collection and cleansing run in the separate repository `Sheenaan/community-sentiment-ingestion`; `second-brain` receives cleansed files in `raw/warhammer/` only. The scripts (`backfill.py` once, locally; `daily.py` in GitHub Actions) are Tiziano's own.
- Secrets (names only): `APIFY_TOKEN` and a Discord token, held in that repository (*assumed*; the exact secret names and location are *unconfirmed*). Nothing in `second-brain` uses them yet.
- The handoff format between the two repositories is still to be agreed, and the route (admin-approved bot or manual export) is open.

## 9. Routines Tiziano uses
- **Food log:** first food message of the day starts a thread "Log food DD.MM.YYYY". Instructions to it: follow `CLAUDE.md`; write `2-Areas/health/food-log-days/YYYY-MM-DD-food-log.md` from `templates/food-log-day.md`; assume the usual breakfast from `food-log.md` unless told otherwise; save photos unchanged to `raw/attachments/`; commit to `main`, no PR. Later messages that day go to the same thread.
- **Weekly review:** say "weekly review"; Claude lists open tasks, stale projects, inbox items and moves nothing.
- **Other commands:** "ingest", "lint", "verify", "checkpoint", "todo: <task>".
- **Uploads without Claude:** github.com → `raw/attachments/` or `0-Inbox/` → *Add file*; or press `.` for github.dev.

## 10. Coverage check (05.12.2026)
Checked against the decision log, `CLAUDE.md`, the workflows on `main` and the project settings, last on 05.12.2026 after PR #58. Covered here or in [[recreate-vault-and-site]]: repositories, site build, Worker, Access and Google login, D&D token and deploy hook, workflows, secrets, memory files, instructions, scheduled tasks, model routing and its review, verify routine, food-log thread, decision log, Garmin pipeline.

Not covered, by design:
- **Content notes** (running, health, BG3, cooking, reading): restore from backup.
- **`TST-goes-DND` internals**: its own `CLAUDE.md` and runbooks are set up in that repository, not here. Notion is out of scope for now (owner, 05.12.2026).
- **Open workflow-version changes** (for example a Node 24 update of the GitHub Actions): the update is pending; versions on `main` are `actions/checkout@v4`, `setup-python@v5` and `upload-artifact@v4`; PR #59 (open on 05.12.2026) moves them to `checkout@v5`, `setup-python@v6` and `upload-artifact@v6`, so update this line once it is merged.
- **Work PKM** (company Microsoft 365): a separate system; the brief is `work-pkm-handoff.md`.
- **OneDrive sort**: a project with its own note, `onedrive-sort.md`; no setup step is needed to re-create the project itself.
- **Warhammer pipeline**: design only, collection repository outside this vault.

Beginner overview of all of this: [[second-brain-explained]].

## 11. How to verify the whole rebuild
1. Site opens behind Google login and shows the home page.
2. D&D pages appear under `2-Areas/dnd-vault/`.
3. A new thread names the three preference files it read.
4. A test note pushed to `main` reaches the site.
5. Scheduled tasks list shows all five tasks.

## Open questions
- Which default model does the project use? *Unconfirmed*: not stored in any repository.
- Exact secret names and location for the Warhammer collection, and the handoff route to `second-brain`: *unconfirmed*, still open in the decision log.

## Sources
- `README.md`, `CLAUDE.md`, `site/build.sh`, `wrangler.jsonc` and `.github/workflows/` in `second-brain`
- Workflows and `CLAUDE.md` in `TST-goes-DND`; `Preferences.md` in `Claude-setup`
- Project instructions, project memory and scheduled tasks as at 05.12.2026

## Related
- [[second-brain-setup]]
- [[recreate-vault-and-site]]
- [[second-brain-explained]]
- [[home-moc]]
- [[dnd]]
- [[warhammer-player-profiling-design]]
