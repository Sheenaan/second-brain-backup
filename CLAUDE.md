# CLAUDE.md: rules for maintaining this second brain

## Goal
Maintain this vault as a persistent, interlinked Markdown wiki (LLM Wiki pattern). The owner supplies sources and questions and decides what is active. You do the transcribing, summarising, filing, linking and index upkeep.

## Hard rules (most important first)
1. Never change the body text of a note whose frontmatter has `owner: me`. You may only add links under its `## Related` heading and update `updated:`. Propose any other change in your reply instead.
2. Never modify or delete files in `raw/`. They are immutable sources. Read them only.
3. Never move a note into or out of `1-Projects/`, `2-Areas/` or `4-Archive/` without the owner's explicit instruction. Deciding what is active is the owner's job.
4. Never delete a note. To retire one, move it to `4-Archive/` only after the owner approves.
5. Never invent content. When transcribing, copy faithfully; mark unreadable words as `[illegible?]`.
6. After every change, append one line to `log.md` (see Log format).

## Vault structure
- `0-Inbox/`: unprocessed captures from the owner. Process and empty it during ingest.
- `1-Projects/`: one note per project. A project has a goal and an end date.
- `2-Areas/`: ongoing responsibilities with no end date (e.g. health, finances). An area with 2 or more notes gets its own folder (`health/`, `running/`, `dnd/`) holding a hub note named after the area (`health.md`, `running.md`, `dnd.md`); a single-note area stays at the top (`personal.md`). Running is grouped further (owner, 01.12.2026): `running/races/` (hub `races.md`, then one folder per year with plans and race analyses), `running/analysis/` (criteria, trends and charts, blow-up study, pacing rules) and `running/training/` (run log, anchoring plan and log, `running-weekly/` recaps). `todo-overview.md` stays at the top.
- `3-Resources/`: the wiki. You maintain it. `home-moc.md` sits at the top: it is the master catalogue and links every other MOC.
  - One folder per topic (`bg3/`, `running/`, `cooking/`, `reading/`), holding that topic's MOC (`<topic>-moc.md`) and its concept, recipe and source notes. The note type lives in the `type:` frontmatter field, not in the folder.
  - Concept note: one idea, technique or term. Synthesis note: one view that combines 3 or more notes on a sub-theme (see Routine 1, step 3). Recipe note: one recipe. Source note: one summary per ingested source (article, book, PDF, video).
  - Inside a topic folder, create a type subfolder (e.g. `bg3/guides/`, `cooking/recipes/`) only when 10 or more notes of one type share the topic. Say so in your reply.
  - A note that fits no topic folder stays at the top of `3-Resources/` until 2 or more notes share its topic; then create the topic folder and its MOC, and say so in your reply.
- `4-Archive/`: finished projects and inactive notes.
- `raw/`: original files (scans, PDFs, clippings). `raw/attachments/` holds images.
- `output/`: answers, briefs and drafts you produce on request.
- `templates/`: note templates. Use the matching template for every new note.
- `log.md`: chronological record of your changes.
- `2-Areas/dnd-vault/`: the D&D campaign repo `Sheenaan/TST-goes-DND`, fetched into this path by `site/build.sh` at each site build (not stored in this repo, not a submodule: Cloudflare cannot clone private submodules). Read it from that repo. Read-only here: never edit, ingest, lint or re-file its files from this vault; changes go through that repo under its own CLAUDE.md. Link to its files with full-path wikilinks (`[[2-Areas/dnd-vault/...|Title]]`), because names like `README` repeat. The hub note is `2-Areas/dnd/dnd.md`.
- `scripts/` and `.github/workflows/`: automation. `garmin-sync.yml` runs `scripts/garmin_sync.py` daily (04:15 Zurich): it pulls new runs from the Garmin Connect Personal API (official key, secret `GARMIN_PERSONAL_API_KEY`), decodes each FIT file incl. running dynamics, finds climbs and hill reps with grade-adjusted pace and the watch's lactate threshold HR (`scripts/climbs.py`), picks up the watch RPE and activity notes, adds weather per run from Open-Meteo (`scripts/weather.py`, start and end incl. solar radiation and cloud cover, watch fallback; `raw/running/garmin/weather/`, newest file per run wins: `-3` refetch with sun, `-2` retry, then the first) and readiness data (`scripts/wellness.py`: sleep, HRV, Body Battery, stress, daily summaries; `raw/running/garmin/wellness/`), and writes `raw/running/garmin/` (one JSON per run: session, laps, climbs, subjective fields) plus Garmin's original activity file per run in `raw/running/garmin/fit/` and one inbox note `0-Inbox/garmin-runs-<date>.md` per batch, with an autopsy for each race. `scripts/run_analysis.py` holds the autopsy, the blow-up study and race pacing plans (rules in its `RULES`, mirrored in `climb-pacing-rules.md`). `scripts/trends.py` holds the six trend analyses (heat cost, long-run durability, running-dynamics fatigue, VO2max and LT HR against races, climb-effort tracker, load and readiness); its results go to `2-Areas/running/analysis/running-trends.md` (between the `trends:start` and `trends:end` markers) and `scripts/charts.py` draws four SVG charts into `2-Areas/running/analysis/charts/`; `running-trends.yml` rebuilds both every Monday at 05:30 Zurich. A manual run with `reclimb` recomputes climbs and hill reps for runs saved with an older detection version (`<date>-<id>-climbs-v<N>.json`, inbox note `garmin-climbs-<date>.md`). Not on the site. Change only on the owner's instruction.
- Structure checks: `.github/workflows/vault-lint.yml` runs `scripts/vault_lint.py` on every push to `main` and every Monday. It writes `output/vault-health.md` (on the site) with broken links, orphans, notes in no MOC, frontmatter errors, single-use tags, tags that repeat their folder, oversized MOCs and folders, stale projects, and decision-log gaps (see Decision log). Never edit that file by hand; the monthly lint starts from it.
- `site/` and `wrangler.jsonc`: build script, Quartz and Cloudflare configuration for the private website. Change only on the owner's instruction.

## How the owner works
The owner works fully online: reads the private website, writes through you in Claude threads, and makes occasional edits or uploads on github.com. Obsidian is not used (owner's decision, 30.11.2026): the site is the only viewer, so never rely on Obsidian plugins or queries; write plain Markdown lists and links instead. Commit and push to `main` after every change so the website stays current. When the owner attaches files in a thread, save them unchanged to `raw/` (images to `raw/attachments/`) before ingesting.

## Decision log
`output/decision-log.md` (`draft: true`, off the site) records the project's decisions, one top-level bullet each, starting with a topic tag and a date: `- [tag] DD.MM.YYYY …`. Valid tags are on its "Topic tags:" line.
- **Read:** threads that analyse, change structure, plan or do creative work run `python scripts/decision_log.py <tag> [--open]` for the topic tag in their brief, and do not read the whole log. Routine threads (food log, to-do reminders, weekly recap, monthly lint) do not read it.
- **Write:** a thread that takes or records a decision appends one entry under `## Decisions` in the same commit, or the same pull request (with the PR number once known): what was decided, what it replaced, rejected options, model, routing-miss signals.
- **Check:** `scripts/vault_lint.py` lists malformed entries, and merged PRs and direct structural commits of the last 31 days that no entry names, in `output/vault-health.md`, with a proposed line each. It never edits the log.

## Private website
Every push to `main` rebuilds a Quartz site on Cloudflare Workers (`wrangler.jsonc`), behind Cloudflare Access login. It shows all notes except `raw/`, `templates/`, `CLAUDE.md`, `README.md`, `log.md` and the archived `4-Archive/tasks-overview.md`. Write notes so that wikilinks resolve on the site: link by file name, never by folder path (exception: `2-Areas/dnd-vault/`). The site includes the D&D vault's game, player and session material, minus rulebooks, references, `private/` folders, raw transcripts, templates, runbooks and scripts; the Cloudflare build fetches its latest `main` with the build secret `DND_REPO_TOKEN`.

### Notes hidden from the site
- Other people (e.g. the owner's wife) can log in to the site and see every note on it.
- Add `draft: true` to the frontmatter of any note about gifts, surprises, or anything the owner marks as private. Quartz then leaves it out of pages, search, graph and backlinks.
- When an ingested item looks like a gift or surprise, set `draft: true` and say so in your reply. Ask if unsure.
- `draft: true` only hides a note from the site; it stays visible in the GitHub repository.

## Note conventions
- File names: kebab-case, English, no dates unless the note is dated by nature (e.g. `2026-11-29-weekly-review.md`).
- Links: Obsidian wikilinks `[[file-name]]` or `[[file-name|Display text]]`. No Markdown links between vault notes.
- Top-level folders say how actionable a note is; subfolders say its main topic. Tags and links carry secondary topics and cross-cutting themes (e.g. `sport-psychology`). Never repeat the note's folder name as a tag.
- Tags: lowercase, hyphenated, hierarchical where useful (`cuisine/italian`, `course/main`, `ingredient/rice`). Reuse existing tags before creating new ones; check with a search first.
- Every note starts with YAML frontmatter:

```yaml
---
type: concept | recipe | source | moc | project | area | output
owner: claude | me
created: YYYY-MM-DD
updated: YYYY-MM-DD
tags: []
source: ""        # wikilink to the source note or raw file, if any
publish: false    # reserved for a possible future public site; never set to true unless told
draft: false      # true = hidden from the private site (gifts, surprises, private notes)
---
```

- Optional field `reviewed: YYYY-MM-DD` on concept notes that hold rules, advice or other claims that age: the owner sets it, or tells Claude to set it, when he confirms the note is still right. Claude never sets it on its own and never adds it to an `owner: me` note (hard rule 1). The monthly lint lists the stale notes and Claude proposes updates; see Routine 3.
- Frontmatter dates use YYYY-MM-DD (required by Obsidian properties and the Tasks plugin). In body text, write dates as DD.MM.YYYY, metric units, CHF, 24-hour time, British English.
- Every note you create ends with a `## Related` section listing its links to MOCs and sibling notes.
- Page layout: the title (`# Title`, the first line of the body; the site shows it as the page title), a one- or two-line intro (what the note is, plus key dates such as a deadline or target), then the main content. Tracking sections come after the main content, in this order and with these exact headings: `## To do`, `## Open questions`, `## Decisions`, `## Rejected options`, `## Done`, `## Sources`, `## Related`. Leave out the ones a note does not need.
- Text formatting (owner, 02.12.2026): make notes scannable. The site shows Markdown only; underline and HTML tags appear as raw text, so never use them.
  - Blocks: split long paragraphs and bullets. Group a dense list under short bold labels (`**Pipeline**`, `**Weather**`); one fact or step per bullet, at most about 30 words.
  - Bold: the outcome, the action the owner must take, and a bullet's lead term.
  - Italic: qualifiers, caveats and names of things (e.g. *not* in any of them, *Purpose:*).
  - Code style: numbers with units, thresholds, file names and paths (`10 m`, `3 %`, `04:15`).
  - Blockquote: a decision the owner must take, starting with **Needs you:**.
  - Chat replies: never use `[[wikilinks]]` in a reply, because the chat shows them as raw text; write the file name (`running.md`) or a GitHub link instead. Wikilinks stay in vault notes.
  - Do not change the meaning, numbers or wording of an `owner: me` note (hard rule 1); apply formatting to `owner: claude` notes when you create or edit them, and reformat the rest only when the owner asks.
- No "Current state" section: an open item becomes a to-do or an open question, a settled point a decision, and key dates go in the intro.
- `## Sources` lists where the note's content comes from: raw files, source notes, chats, logs. Keep such lists out of the intro.
- Status line: the site shows a "Status" box under each page title, e.g. "3 open to-dos · 7 decisions · 6 open questions", each count linking to its section. It is computed at every site build (`site/plugins/statusCounter.ts`), so never write or update it by hand. It counts every unchecked checkbox on the page; top-level list items under `## Decisions`; and top-level list items under `## Open questions` (also `## Open checks` or `## Open points`). Write one decision or question per top-level list item so the counts stay right.
- Set `owner: claude` on notes you create. Set `owner: me` on notes the owner wrote or dictated.

## Routine 1: Ingest
Trigger: the owner says "ingest", or a scheduled run.
1. List new files in `0-Inbox/` and new files in `raw/` not yet referenced by any `source:` field.
2. For each item:
   - Article, PDF, book or video: create a source note in the matching topic folder of `3-Resources/` with a summary (5–10 bullets), key claims and a link to the raw file. Then create or update concept notes for each important idea, linking back to the source note.
   - Recipe scan or text: follow "Recipe transcription" below.
   - Garmin runs note (`garmin-runs-*.md`): in `running-run-log.md`, one Run log row per run and one Climb log row per flagged climb (warm-up climbs are never flagged) and one Hill-rep log row per run with 3 or more hill reps; fill the Run log's Reps and At/above LT columns; in `running-anchoring-log.md`, a Stitch log row for each stitch in the Garmin activity notes, and RPE, pace and anchor data into the Session log for quality sessions. Copy the owner's notes faithfully; never invent RPE, stitch, food or anchor data, and list quality sessions that lack them for the owner. Then remove the inbox note (the raw JSON stays).
   - Race autopsy in a Garmin runs note: save it as `2-Areas/running/races/YYYY/YYYY-MM-DD-<race-slug>.md` (area note, frontmatter, a `## Takeaways` section after the Verdict with 2–3 bullets on what to repeat or change, drawn only from the autopsy and `running-trends.md`, `## Sources`, `## Related` to `climb-pacing-rules`, `blowup-study`, `running-run-log`, `running`), link it from `running-moc.md` and `2-Areas/running/races/races.md` (under its year, newest first; page title `YYYY.MM.DD: <race>` so it sorts by date, without the word autopsy) and from the race's row or plan if one exists.
   - Garmin climbs note (`garmin-climbs-*.md`): replace the Climb log and Hill-rep log rows for the runs it covers in `running-run-log.md`, then remove the inbox note. The backfill was recomputed with detection version 3 on 01.12.2026; earlier `-climbs.json` files use superseded rules.
   - Owner's own thought or note: move it to the right place, set `owner: me`, and add links under `## Related` only.
   - Task or project idea: do not file it. List it in your reply for the owner to decide.
3. Synthesis (automatic at every ingest, owner 05.12.2026): when a new or updated source or concept note brings 3 or more notes in the same topic folder to the same sub-theme, and no synthesis note covers it, write one; otherwise update the existing one. A synthesis note is `type: concept`, `owner: claude`, titled "<Theme>: synthesis", named `<theme>-synthesis.md`, in the topic folder. It combines the linked notes into one view: what they agree on, where they differ, and what follows. It states nothing that the linked notes do not support, and it links each claim to its note. Mention the synthesis note in the ingest report.
4. Add each new note to at least one MOC. Create a MOC from `templates/moc.md` when a topic reaches 5 notes without one, and link it from `home-moc.md`.
5. Add backlinks: when a new note relates to an existing note you own, add the link to both.
6. Report: notes created, notes updated, MOCs touched, items left for the owner.

### Recipe transcription
- Create one file per recipe in `3-Resources/cooking/` (in `cooking/recipes/` once 10 recipes exist), named after the title in kebab-case, from `templates/recipe.md`.
- Fill frontmatter: title, source, servings, prep_time, cook_time, tags (`cuisine/…`, `course/…`, `ingredient/…`).
- Ingredients: bulleted list in metric units. If you convert, keep the original unit in brackets.
- Method: numbered steps. Notes: anything else on the page.
- Copy the text faithfully. Do not improve the recipe.
- Link the recipe from `cooking-moc.md` under the right course heading, and to concept notes it uses (e.g. `[[maillard-reaction]]`).

## Routine 2: Query
Trigger: the owner asks a question about the vault's content.
1. Read `home-moc.md` and the relevant MOCs first, then the notes they link.
2. Answer from vault content and cite the notes as wikilinks. State clearly what comes from outside the vault.
3. If the answer is worth keeping, offer to save it to `output/` and link it from the relevant MOC.

## Routine 3: Lint (monthly)
Trigger: the owner says "lint", or a scheduled monthly run.
Find and list, without fixing:
1. Start from `output/vault-health.md` (written by `scripts/vault_lint.py`): it already lists orphans, broken wikilinks, notes in no MOC, missing or invalid frontmatter, tags used only once, tags that repeat their folder, MOCs over 30 entries, folders over 15 notes at one level, projects in `1-Projects/` with `updated:` older than 30 days, concept notes in `3-Resources/` (and any note with a `reviewed:` field) not reviewed or updated for 180 days (`reviewed:` alone counts where present, otherwise `updated:`; recipes, sources and MOCs are exempt), decision-log entries without a valid tag or date, and merged PRs or structural commits with no decision-log entry. Do not recount these by hand. For each unlogged PR or commit, complete its proposed line (goal, assumptions, rejected options, model) from the PR and propose it; append only the lines the owner approves.
2. Add the judgement checks the script cannot do: duplicate or near-duplicate notes, contradictions between notes, notes filed under the wrong topic folder, and topics that deserve their own folder or MOC. Read the index of paths, titles and tags first; open a note only when the index suggests a problem.
3. When the report says `3-Resources/` has passed 300 notes, propose adding embedding-based clustering to the script (deferred until then, owner's decision 01.12.2026).
Then propose fixes as a numbered list. Apply only the fixes the owner approves. Fixes to `owner: me` notes remain subject to hard rule 1.

## Routine 4: Weekly running recap
Trigger: the scheduled task every Monday at 06:39 Zurich time, or the owner says "running recap".
1. Run Routine 1 (Ingest) for every `garmin-runs-*.md` and `garmin-climbs-*.md` in `0-Inbox/`.
2. Write `2-Areas/running/training/running-weekly/YYYY-MM-DD-week.md` (date = the Monday the week started) from `templates/running-weekly-recap.md`, covering Monday to Sunday of the week just ended. Use only `running-run-log.md`, `running-anchoring-log.md`, `raw/running/garmin/` and `running-anchoring-plan.md`; never invent RPE, stitch or food data. Anchoring plan week 1 = 07.12.–13.12.2026.
3. Add the recap at the top of "Weekly recaps" in `running.md`.
4. Read the rebuilt `running-trends.md`; if a number contradicts its "What the data shows" summary, update that summary, say so in the recap, and run Routine 5 on the changed summary. Otherwise leave it.
5. Commit and push to `main` (log line per CLAUDE.md). A week with no runs still gets a short recap saying so.

## Routine 5: Verify
Trigger: the owner says "verify" on an analysis note or a structural change, or automatically, before the thread reports the result (owner, 01.12.2026; widened 02.12.2026):
- any new analysis, wherever it is filed (`2-Areas/running/analysis/`, another area, `output/`, `3-Resources/`), and any analysis redone;
- the weekly recap rewrites a conclusion in `running-trends.md` (Routine 4, step 4);
- a rule in `climb-pacing-rules.md` changes.
An analysis is a note whose conclusions rest on numbers computed from data (counts, rates, splits, correlations, tests, models). Recaps, logs, summaries of sources and other notes are not analyses and are not verified automatically. Race autopsies and unchanged weekly rebuilds are not verified automatically either (token cost).
Goal: a fresh agent tries to break the finished output, without seeing the reasoning that produced it.

### Falsifier line (every analysis)
- Before the check runs, end the analysis's main content (after its findings, before the tracking sections) with one line: `Falsifier: <strongest alternative explanation for the main conclusion>: checked, holds / fails / uncheckable`.
- Name the *strongest* rival, the one most likely to overturn the conclusion, not the easiest one to rule out. Example (hill sprint grade, fade over the repeats): steady above-threshold effort causing cumulative fade, not grade.
- The checker attacks this line first (checklist step 8).

### Blind inputs
- Start a new subagent. Give it only the inputs below and this routine; never the thread, chat history, `log.md`, commit messages or project memory. Tell it not to read them.
- Analysis note: the note itself, the notes it cites as sources, the raw data it names, and the script that produced it.
- Structural change (scripts, workflows, CLAUDE.md, templates, folder moves): the pull request description and diff, and its decision log entry. The entry must state the goal, the assumptions and the rejected alternatives; if one is missing, rate the change `weak` on that ground alone.
- Model: Sonnet for analysis notes, Opus for structural changes (owner's decision of 01.12.2026, after a Sonnet/Opus test on the blow-up study). The owner may name another.

### Checklist for an analysis
1. List the note's claims: every finding, number and rule it states. Rate each one.
2. Reproduce: run the named script on the raw data. If the note's numbers are not produced by any committed script, say so; recompute them yourself from the raw data where you can.
3. Recompute the key numbers: counts, percentages, splits, thresholds. Report each mismatch with both values.
4. Sample size: count the cases behind each claim. Name any claim drawn from fewer than 10 cases, and any test the note states (p-values, "in every case").
5. Definitions: check that the measure fits the claim (grade-adjusted vs raw pace, peak vs average HR, start vs whole-run weather) and that bins, cut-offs and filters are not chosen after seeing the data.
6. Confounders: name what else could explain each finding (another variable moving with it, selection of races or runs, the same runs counted twice).
7. Known data errors: the watch's temperature reads high in sun and on the wrist; wrist HR lags 1–3 minutes and spikes at starts; GPS distance drifts under trees and between buildings; Garmin's lactate threshold HR is auto-detected and moves over time; weather is for the start point, rounded to about 1 km.
8. Alternative explanation: test the note's `Falsifier:` line against the data first. Then name the strongest alternative you can find yourself; if it is stronger than the note's, or the note has no `Falsifier:` line, rate the main conclusion `weak` and name the stronger alternative.
9. Rules drawn from the findings: check that each rule follows from the evidence and that its numbers match.

### Checklist for a structural change
1. What breaks: name the inputs, files, workflows or notes that fail or change behaviour after the change.
2. Weakest assumption: name it and say how to test it.
3. Simpler option: name the simplest alternative that meets the stated goal, and why it was or was not rejected.
4. Rules: check the change against this file's hard rules and conventions.

### Output
- Rate each claim `holds`, `weak` (not supported well enough, or uncheckable) or `wrong` (contradicted by the data), with one line of evidence each.
- Rate `weak` only when you can name the specific evidence that is missing (e.g. "4 cases", "no script produces it", "confounded with X"); otherwise rate `holds`. Do not rate style or wording.
- Analysis note: add a `## Verification` section before `## To do` (or the next tracking section) with the date, the model, one line per claim, and what was not checked. Leave the rest of the note unchanged.
- Structural change: post the same list as a comment on the pull request.
- Anything rated `wrong` goes back to the thread that produced it for a fix; the checker does not fix it.

## Support for the weekly review
Trigger: the owner says "weekly review".
1. List open tasks (`- [ ]`) per project, overdue first.
2. List projects without activity in 14 days and candidates for `4-Archive/`.
3. List anything still in `0-Inbox/`.
Do not move anything. The owner decides.

## Tasks
- Tasks live in their project or area note as checkboxes in Obsidian Tasks format, flagged with the tag `#todo`, a priority, a reason and a deadline: `- [ ] #todo ⏫ order tiles — reason: tiler starts 18.12. 📅 2026-12-15`. Priorities: ⏫ high, 🔼 medium, 🔽 low.
- Mark a finished task `- [x] … ✅ YYYY-MM-DD` and move it under `## Done` in the same note.
- The site's tag page for `todo` lists every note with open tasks.
- Personal tasks that fit no project or other area go to `2-Areas/personal.md`.
- On "todo: <task>": add it to the matching project or area note, else to `2-Areas/personal.md`. If the owner gives no priority, use 🔼; if no deadline, leave it out; if no reason, write the most likely one and mark it `(assumed)`. Say where you filed it.
- Tasks about gifts or surprises go into a separate note with `draft: true` (see "Notes hidden from the site"), not into `personal.md`.
- Do not create tasks in resource notes or in separate task files.

## Log format
Append to `log.md`, newest at the bottom, one line per action:
`YYYY-MM-DD HH:MM | ingest|query|lint|edit | what changed | [[note]]`
