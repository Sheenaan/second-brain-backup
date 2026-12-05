---
type: output
owner: claude
created: 2026-12-02
updated: 2026-12-02
tags: []
source: ""
publish: false
draft: false
---
# Warhammer 40k player profiling: design for review

Proposed structure for turning a Discord stream from an elite Warhammer 40k server (delivered by Apify), event reports and meta analyses into weighted player profiles and weighted advice. **Design only: nothing built, nothing ingested.** Fading is tied to meta and rules changes (owner, 02.12.2026); its thresholds, Apify details and the data-source permission are open and are decided separately.

## Goal

- **Profile every player:** Discord tag ↔ real name ↔ event results ↔ armies played ↔ what they say about the game.
- **Weight every player** from tournament results (quantitative) and the owner's judgement (qualitative), *per faction*, so that a player's advice on their own army counts more.
- **Compile advice** on faction, list archetype, deployment ("disposition") and matchups, each with a weight, its evidence and a confidence level.
- **Show gaps honestly:** cells with no or weak evidence are listed as gaps, never filled by inference.
- **Fade advice when the meta moves:** advice loses weight when its archetype stops being viable or a rules change touches what it depends on, not by calendar age.
- **Keep token cost low:** deterministic work in scripts, bulk tagging on the cheapest model.

## Requirements (owner, 02.12.2026)

- **Consent:** owner states (05.12.2026) that all members consent through the mandatory server sign-in waiver, re-forced for returning members. A script still skips messages from any member who opts out; opt-out is possible at any time.
- **Minimal member data (revised 05.12.2026):** the player name and the stable Discord `author.id`; no bio, avatar, banner, connected accounts or pronouns. The id is kept because members change names; each new name is added to the player's name history, not replacing the old one.
- **Real names** stay in `data/`, off the site.
- **Identity links:** a tag → person → results link counts only after manual confirmation.
- **Deletion on opt-out:** deferred until after the proof of concept, pending legal advice.
- **Ingestion lives in a separate repo** (owner, 05.12.2026: `Sheenaan/community-sentiment-ingestion`). This design covers nothing upstream of the files that reach `raw/warhammer/`; the handoff format (fields, one file per channel and day) is to be agreed with that repo. The consent filter and the field list below must be applied before files reach this vault.

**Handoff fields per message** (from the one-channel test of 05.12.2026, 550 messages; owner decisions of the same day)
- Kept: `id`, `channel_id`, `timestamp`, `content`, `author.id`, `author.username` (stable handle), `author.global_name` (display label), `mentions[]` reduced to `id`, `username` and `global_name`, and the reply reference (`message_reference.message_id`) *not yet seen in a sample; confirm on a reply message*.
- Dropped: all other fields, including everything else in `author` and in each mention.
- **Mentions are kept** (owner): they show who replies to whom and what members think of armies. All members consent.
- **Name history:** each distinct `username` / `global_name` per `author.id` is stored with the date first seen, taken from the message timestamp. `players.yaml` already holds `tags[]` with dates for this.
- **File order:** a page is written newest first by `backfill_history.py` and oldest first by `incremental_sync.py`; consumers must sort by `id`.

## Proposed design

### 1. Three layers, three places

```
raw/warhammer/                  immutable, not on site
├── discord/<channel>/YYYY-MM-DD.jsonl.gz
├── events/<event-slug>.json
├── meta/<source>-YYYY-MM-DD.<ext>
└── rules/<update>-YYYY-MM-DD.<ext>  official patch notes
data/warhammer/                 script state, not on site
├── players.yaml                identity map + owner scores
├── results.csv                 normalised game results
├── ratings.csv                 computed, per player×faction
├── triage/YYYY-MM-DD.jsonl     cheap-model tags per message
├── advice.jsonl                one record per claim
├── archetypes.yaml             archetype list + viability
└── rules-changes.yaml          one entry per rules update
3-Resources/warhammer-40k/      wiki, on site
├── warhammer-40k-moc.md
├── factions/<faction>.md       playstyle + advice tables
├── players/<player-id>.md      draft: true (off site)
├── advice-gaps.md              coverage matrix
└── <source notes>              event reports, meta analyses
```

- **raw/** follows hard rule 2: Apify files, event reports and meta analyses are saved unchanged and never edited.
- **data/** is new: machine-readable state that scripts read and write and the owner edits (`players.yaml`). It must be excluded from the site in `site/quartz.config.ts` and `site/build.sh`, like `raw/`. *Structural change:* new top-level folder, site config, lint config.
- **3-Resources/warhammer-40k/** holds only rendered, readable notes. Faction notes (~25) and player notes justify the `factions/` and `players/` type subfolders under the ≥10-notes rule.
- **No note per advice item:** advice is a record in `advice.jsonl`, rendered as tables into faction notes. Thousands of one-line notes would swamp MOCs, the lint and the 300-note embedding trigger.

### 2. Note and record types

- **Player profile** (`type: player`, new, `draft: true`): Discord tag, aliases, factions played with game counts, rating per faction, last seen, links to the advice records they back. *Real name and owner scores stay in `players.yaml`*; profiles are hidden from the site because results can re-identify a tag (see Privacy).
- **Faction note** (`type: faction`, new): playstyle summary (model-written, cites records), advice tables by scope (archetype, deployment, matchups), gaps for that faction, current rules version.
- **Source note** (`type: source`, existing): one per event report or meta analysis.
- **Advice record** (JSONL, not a note): `id`, `faction`, `scope` (faction / archetype / deployment / matchup / mission), `target` (archetype name or opposing faction), `archetype_id`, `target_archetype_id` (matchups), `depends_on[]` (own *and* opponent's detachment, datasheets, rules or mission it relies on), `claim` (paraphrase, one sentence), `stance` (do / avoid / depends-on), `evidence[]` (source type, message or event id, player id, `observed_at`, `rules_version`), `support` (computed), `n_players`, `contradicted_by[]`, `confidence`.
- Two new `type:` values require `TYPES` in `scripts/vault_lint.py` and CLAUDE.md to be updated.

### 3. Identity mapping

- **Key:** a stable internal `player_id` (slug), never the Discord tag, because tags change.
- **Linking by script** on exact keys only: Discord user id (stable, from Apify), tournament-platform player id where event reports carry one.
- **Fuzzy matches** (tag ≈ name on a results list) are *proposed* by a model with the evidence and confirmed by the owner in `players.yaml`. Unconfirmed links never feed the weight.
- **Fields:** `discord_ids[]`, `tags[]` with dates, `real_name`, `platform_ids{}`, `factions` (derived), `owner_score{}`, `confirmed_by`, `confirmed_on`.

### 4. Weighting model

**Quantitative (Q), per player × faction**
- Preferred: a **Glicko-2 rating** from game-level results (round pairings in event reports). It adjusts for opponent strength and carries a rating deviation (RD) that grows with inactivity, which doubles as uncertainty.
- Faction-specific rating by **shrinkage:** `R_faction` is a separate Glicko-2 rating computed only from the player's games with that faction; `R_pf = w·R_faction + (1−w)·R_overall`, `w = n/(n+k)`, `n` = games with that faction, `k` to be set (e.g. `10`). A strong player on a new army is trusted partly, not fully. *Alternative to test:* weight by the two RDs instead of `n`, since RD already measures uncertainty.
- Fallback when only placings exist: percentile finish × field-strength factor (mean rating of the field). Flagged as lower confidence.

**Qualitative (S), set by the owner**
- Two or three dimensions on a 1–5 scale with written anchors (proposal: *rules accuracy*, *depth of reasoning*, *track record*). Optional per-faction override.
- Missing S = neutral (`3`), flagged; never invented.

**Combined player weight**
- `W_pf = α·pct(R_pf) + (1−α)·(S−1)/4`, both on 0–1; `α` set by the owner (proposal `0.6`).
- **Confidence is kept separate from weight:** a high weight with high RD or few games is shown as "strong but uncertain", not blended away.

**Advice support**
- `support = Σ W_pf(author, claim faction) × decay(evidence)`, summed over distinct players: each player counts once per claim (their most recent evidence), so one prolific poster cannot dominate.
- Contradicting evidence is decayed the same way, so fading alone never turns a record `contested`.
- Event reports and meta analyses enter as evidence with a fixed source weight set by the owner.
- **Confidence label** from rules, not judgement, checked in this order; the first match wins, so every record gets exactly one label:
  1. `gap`: no evidence.
  2. `contested`: weighted contradiction ≥ `70 %` of support.
  3. `high`: ≥ `3` distinct *qualified* players (W ≥ `0.6`, ≥ `10` games with that faction, Glicko RD ≤ `100`), or ≥ `2` qualified players plus a results-data match; counting only evidence with `decay` ≥ `0.5`, and the record not `review`, `stale` or `historical`.
  4. `moderate`: ≥ `2` distinct players of any weight, or `1` qualified player plus a results-data match; counting only evidence with `decay` ≥ `0.5`.
  5. `low`: everything else.
- Thresholds are proposals, to be tuned on real data.

### 5. Gaps

- `advice-gaps.md` holds a **coverage matrix** (faction × scope, and faction × faction for matchups) with each cell's best confidence level.
- Cells marked `gap` or `low` are listed explicitly. No model fills them.

### 6. Fading tied to meta and rules changes

**Principle**
- Advice fades when the **game it describes changes**, not because time passes. Two triggers: a **rules change** touching what the advice depends on, and its **archetype losing viability**.
- Stored records and evidence are never rewritten; fading is computed at scoring time from two registries.

**What each advice record carries**
- `archetype_id`, plus `target_archetype_id` for matchup advice, and `depends_on[]` covering *both* sides of a matchup.
- Empty `depends_on` defaults to the whole faction; no `archetype_id` means faction-wide advice, which takes the faction's meta factor.
- Sonnet proposes the tags at extraction; the script checks them against the registries.

**Archetype definition: start simple**
- Start with **archetype = faction + detachment**: public meta data reports at that level, and the results-only baseline already gives its viability.
- Add finer archetypes (e.g. by defining units) only where meta data or hand classification reports on them reliably.

**Registry 1: `rules-changes.yaml`**
- One entry per update: date, version, type (points / balance dataslate / codex / mission pack), affected factions, detachments and datasheets, and direction where clear (buff / nerf / mixed).
- Source: official patch notes, saved unchanged to `raw/warhammer/rules/`. Sonnet proposes the affected list; the owner confirms codex and dataslate entries.

**Signals that the meta moved** (in order of trust)
1. **Rules changes:** dated updates from the patch notes (Registry 1); flag affected advice automatically.
2. **Event results:** play share and win rate per archetype per period, by script from event reports and meta analyses.
3. **Top-table presence:** share of top-8 finishes, or of lists with 4+ wins, per archetype; catches a rising archetype before its overall win rate moves.
4. **Chat shift:** Haiku-tagged volume of archetype mentions from *all* players, not only high-weight ones. *Early warning only:* it can set an archetype to `provisional` or add a review flag, never change a status that signals 1–3 support.

**Registry 2: `archetypes.yaml`**
- One entry per archetype: faction, detachment, defining units, `aliases`, `renamed_to`, `split_into`, and a viability series per period (play share, win rate, results count).
- Rename or split: the script follows `renamed_to` / `split_into`, so old records inherit the successor's status instead of dying with the old id.
- Status per period: `viable`; `fringe` (low play share, few results); `provisional` (new, or touched by a rules change, and fewer than a set number of results since; full meta factor until data arrives); `dead` (enough results since the last relevant change and still no viability). Thresholds open.
- `provisional` stops the lag trap: a just-buffed or new archetype is never marked `dead` for lack of results.

**How the factors combine with evidence dates**
- **Which side of a change:** event evidence by its `rules_version` (events often lock older points); Discord evidence by `observed_at` against the change's effective date.
- **Rules factor:** evidence before a change whose affected list intersects `depends_on` gets a factor by change type: small for points, larger for dataslate, largest for codex or mission pack. Several changes multiply. Direction does not alter the factor: a buff also makes old advice uncertain.
- **Meta factor:** from the archetype's *current* status, and for matchups the lower of the two sides' factors.
- `decay(evidence) = rules_factor × meta_factor`. Factor values are open; no calendar half-life unless real data shows a need.

**Record state** (for display)
- `current`: no unconfirmed rules change.
- `review`: touched by a dataslate, codex or mission change with no qualified evidence since. *Points updates alone do not trigger `review`*, only the small rules factor, so each quarterly points cycle does not flood the matrix.
- Re-confirmation clears `review` only from a qualified player (W ≥ `0.6`) or results data.
- **Owner override:** you can confirm or reject any `review` or `stale` flag in `advice.jsonl` (`owner_status`, date); the override wins until the next relevant change. Flagged advice is never deleted.
- `stale`: archetype `fringe` or `dead`. `historical`: dead beyond a set window; kept, not shown in faction tables.

**Gaps:** the coverage matrix takes each cell's best label among `current` records only; cells with only `review`, `stale` or `historical` records show as gaps, so a rules change visibly opens them.

- Player weights fade separately through Glicko RD growth.

### 7. Script work vs model work

```
Scripts (deterministic)
├── fetch Apify dataset → raw/ (GitHub Action)
├── dedupe, rebuild reply threads
├── prefilter: bots, emoji, links-only, <20 chars
├── import event results → results.csv
├── identity linking on exact keys
├── ratings, weights, support, confidence
├── match rules changes, archetype status,
│   decay factors, coverage matrix
└── render faction/player notes from data/
Haiku (bulk, batched)
└── triage: relevant? faction, scope, archetype
Sonnet (small share)
├── extract claims + archetype, depends_on
├── propose archetype renames, splits
├── propose affected list from patch notes
├── merge near-duplicate claims
├── propose fuzzy identity links
└── faction playstyle summaries
Owner
├── confirm links, set S scores, α, thresholds
├── confirm codex and dataslate entries
└── approve finer archetypes in archetypes.yaml
```

### 8. Token-cost estimate (assumed volumes, to replace with real ones)

- **Assumption:** 25 faction channels, 40 messages each per day = `1,000` messages/day, ~`40` tokens each.
- **Prefilter** removes ~`50 %` (assumed): `500` messages to triage.
- **Haiku triage** in batches of `100`: ~`5,000` input + `1,000` output tokens per batch → ~`25,000` in / `5,000` out per day.
- **Sonnet extraction** on ~`15 %` of triaged messages with thread context: ~`75` messages, ~`15,000` in / `3,000` out per day.
- **Total** roughly `1.2 M` input and `0.25 M` output tokens per month, plus a one-off backfill of the channel history. *CHF not computed: price list not checked.* The Anthropic Message Batches API (asynchronous, discounted) fits this workload if it runs on the API rather than in Claude threads.
- **Lever:** run weekly, not daily; Sonnet only on threads Haiku marks relevant; summaries regenerated only for factions with new records.

### 9. Privacy and permissions

- **Data source permission first.** Most Apify Discord actors log in with a user token, which Discord's terms treat as a self-bot. Project rule: no Discord scrapers or self-bots; Discord ingestion goes through an admin-approved bot or manual flags. **Confirm the server admins approve the export before anything is ingested.**
- **Personal data:** real names linked to handles, results and opinions is profiling of identifiable people (Swiss FADP; GDPR for EU members). Keeping it strictly private and minimal is the safe default. *Not legal advice.*
- **Off the site:** `raw/`, `data/` (real names, owner scores) stay out of the site build. Player notes on the site show the Discord tag only. The GitHub repo (private) still holds everything.
- **Quotes:** advice records paraphrase; verbatim quotes stay in `raw/`.
- **Retention:** raw messages kept indefinitely unless the owner sets a limit (open question).

## Assumptions

- Apify delivers stable Discord user ids, message ids, timestamps, channel names and reply references.
- Event reports include round-by-round pairings for at least the larger events; otherwise only the placing fallback works.
- Rules updates can be mapped to detachments and datasheets from the patch notes. *Weakest assumption:* archetypes finer than faction + detachment can be defined stably; test by two people classifying lists from 2 recent dataslate cycles and comparing.
- One channel maps to one faction; cross-faction talk (matchups) is detectable from text.
- Tournament strength and owner judgement together predict advice quality better than message volume or reactions.
- Volumes are in the order of the estimate above; at 10× the cost and repo size need a rethink.

## Rejected alternatives (as proposed)

- **Results-only statistics, no profiling of individuals** (faction, archetype and matchup win rates from round pairings): *not rejected, adopted as the baseline.* It answers the faction and matchup questions with no personal data. Discord-weighted advice must beat it on held-out events to justify profiling; deployment and list-building nuance is what only the discussion can add.
- **Hand-curated list of about 20 top players** instead of profiling everyone: cheaper and less personal data, but misses strong niche-faction players. Keep as the fallback if the export is not approved for the whole server.

- **One note per advice item:** thousands of tiny notes, MOC and lint overload. Records + rendered tables instead.
- **Model-only pipeline** (model reads everything, writes profiles): high token cost, no reproducible scores.
- **Raw win rate or placings as Q:** ignores opponent strength and sample size; kept only as fallback.
- **Single global player weight:** ignores that expertise is faction-specific.
- **Reactions or message counts as a quality signal:** measures popularity, not accuracy.
- **Discord tag as key:** tags change.
- **Player name only, no id** (owner's first requirement, 02.12.2026): names change, so name changes could not be tracked; the stable `author.id` is kept (owner, 05.12.2026).
- **External database** (SQLite, hosted DB): breaks the browser-only, GitHub-as-store setup; the `data/` JSONL files diff and read on github.com (the gzipped raw files do not, but they are never read by hand). Revisit if volume exceeds the estimate by 10×.
- **Storing decayed scores:** a mechanism change would rewrite history; decay applied at read time instead.
- **Calendar half-life as the main fading** (owner, 02.12.2026): advice on a still-viable, unchanged archetype stays valid; an old date alone says little.
- **Dropping advice on a rules change:** a small points change often leaves advice intact; `review` plus re-confirmation is used instead.

## What breaks (known risks)

- **Site build:** `data/` must be excluded in `site/build.sh` (Quartz publishes non-Markdown files as downloadable assets, so `players.yaml` would otherwise reach the site).
- **Lint:** two new `type:` values in `TYPES`; `factions/` (~25 notes) and `players/` exceed `FOLDER_MAX_NOTES = 15`; the MOC exceeds `MOC_MAX_ENTRIES = 30` if it links every player. The MOC links faction notes and the gaps page only; the folder limit needs an exemption for generated folders.
- **Log (hard rule 6):** each script run that rewrites notes adds one summary line to `log.md` and an inbox note, as the Garmin pipeline does.
- 3-Resources passes the 300-note embedding trigger sooner because of player notes.
- **Repo size:** message text alone is ~`58 MB`/year at the assumed volume (`1,000` × ~`40` tokens × ~`4` bytes × `365`); with Apify's full message JSON (author object, embeds, reactions, typically `1–3 KB` per message, *not measured*) about `0.4–1 GB`/year uncompressed. Store only the fields the pipeline needs. Every site build clones it. Gzipped JSONL cuts this by roughly 5× (*typical for text, not measured*); backfill size is unknown. Measure one real export first; if it is near this range, put `raw/warhammer/discord/` in a separate private repo from the start.
- Generated notes are overwritten by scripts; an owner edit inside a generated section would be lost. Generated sections need start/end markers, like `running-trends.md`.

Falsifier: results-only statistics match or beat the Discord-weighted advice, which would make profiling individuals unnecessary: uncheckable before data; test on held-out events (weights from events before date T, advice scored on events after T, so the test is not circular).

## Verification

02.12.2026, *Opus 5.5*, blind (design, CLAUDE.md, site config, lint script only). Verdict: **sound with fixes**. Fixes applied the same day are marked *fixed*.
- `data/` exclusion needed: holds.
- New `type:` values need lint change: holds.
- Lint impact (folder and MOC limits): weak, *fixed* (What breaks).
- Script writes vs hard rule 6: weak, *fixed* (log line per run).
- JSONL readable on github.com: weak (raw is gzipped), *fixed*.
- Weighting assumption: weak, test was circular, *fixed* (held-out events).
- Apify ids and reply references: uncheckable until the actor is chosen.
- Simpler options not weighed: weak, *fixed* (results-only baseline adopted, curated list as fallback).
- Owner score on site profile: wrong, *fixed* (moved to `players.yaml`).
- Tag-only profiles as privacy safeguard: weak (re-identifiable via results), *fixed* (profiles `draft: true`).
- Self-bot rule not in CLAUDE.md: weak; it is a project decision in memory, not a vault rule. Discord terms forbid self-bots: holds.
- Hard rules 1–5: holds.
- `W_pf` formula: holds.
- Shrinkage ignores RD, `R_faction` undefined: weak, *fixed* (defined; RD weighting as alternative).
- Confidence separate from weight: wrong, *fixed* (`high` gated on games and RD).
- Confidence labels overlapping, not exhaustive: wrong, *fixed* (ordered, first match wins).
- Per-player cap redundant: weak, *fixed* (one count per player).
- Token estimate: holds; prompt overhead and backfill not counted: weak, open.
- Repo size: weak, *fixed* (`0.4–1 GB`/yr uncompressed, measure first).
- Batches API, Glicko-2 RD growth: holds.
- Falsifier: weak, *fixed* (results-only baseline as rival).
- *Not checked:* Apify actor behaviour, pricing pages, whether `ignorePatterns` matches a nested `data` folder.

### Verification of the fading revision

02.12.2026, *Opus 5.5*, blind (design and CLAUDE.md only). Verdict: **sound with fixes**; all fixes applied the same day.
- Read-time fading, records never rewritten: holds.
- Re-confirmation vs "most recent evidence per player": holds.
- Confidence labels ignored decay: wrong, *fixed* (decay ≥ `0.5` and state gate).
- Contradictions not decayed: weak, *fixed*.
- Archetype rename or split kills valid advice: wrong, *fixed* (`aliases`, `renamed_to`, `split_into`).
- `dead` on no results hits buffed and new archetypes: wrong, *fixed* (`provisional`).
- Matchup advice ignored the opponent side: wrong, *fixed* (`target_archetype_id`, both sides in `depends_on`).
- Faction-wide advice never faded: weak, *fixed* (defaults).
- Every points update floods `review`: weak, *fixed* (factor by change type; points alone do not trigger `review`).
- Dating evidence ambiguous: weak, *fixed* (`rules_version` for events).
- Low-weight post clears `review`: weak, *fixed* (qualified player or results).
- Coverage matrix and stale records: weak, *fixed*.
- Section 7 roles: weak, *fixed*. Patch notes not stored in `raw/`: *fixed*.
- Simpler option (faction + detachment): weak, *fixed* (adopted as the starting definition).
- *Not checked:* GW update cadence, meta-source granularity, factor values (open).

## Open questions

- Fading factor values per change type, the `fringe` / `dead` / `provisional` thresholds and the `historical` window: set them on first real data?
- Is the export approved by the server admins, and which Apify actor and auth method does it use?
- Which qualitative dimensions (proposal: rules accuracy, depth of reasoning, track record) and which `α` (proposal `0.6`)?
- Which event-result source: event reports only, or a tournament platform (e.g. Best Coast Pairings) export?
- Run the model steps in Claude threads (subscription) or in GitHub Actions on the Anthropic API (separate billing, needs a key)?
- Weekly or daily processing?
- Retention limit for raw Discord messages, and deletion on opt-out (after the proof of concept, pending legal advice)?

## Sources

- Owner's request in the project thread, 02.12.2026.
- `CLAUDE.md` (vault structure, hard rules, Routine 5), `site/quartz.config.ts`, `site/build.sh`, `scripts/vault_lint.py`.
- Glicko-2: Glickman, M. E., *Example of the Glicko-2 system* (2012).

## Related

- [[home-moc]]
- [[formatting-checker-design]]
