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
# Formatting checker: design for review

Proposed design for a script that checks the vault against the CLAUDE.md "Text formatting" rules (02.12.2026). **Not built: owner decided 02.12.2026 not to build it.** Written down so the blind structural-change verifier (CLAUDE.md Routine 5) can test it before the owner decides whether to build.

## Goal

- **Keep notes consistent with the formatting rules** without relying on Claude remembering them on every edit.
- **Make style changes cheap:** a new or changed rule is a config edit, not a script edit.
- **Catch new notes** as they are committed, not only at the monthly lint.

## Proposed design

**Rules in one config file**
- One file (e.g. `scripts/format_rules.yml` or `.json`) holds every rule as *pattern plus action*.
- Example rules: numbers with units, thresholds and file names in code style (`10 m`, `3 %`, `04:15`); no underline or HTML tags.
- Each rule is marked `mechanical` (safe to rewrite) or `judgment` (flag only).
- Out of scope: "no wikilinks in chat replies", because it applies to chat, not notes.

**Two modes**
- `check`: lists each note and line that breaks a rule. Changes nothing.
- `fix`: applies `mechanical` rules only. `judgment` rules (e.g. split a bullet over about `30` words, add bold labels to a dense list) are flagged, never rewritten.

**Trigger**
- A vault check on each commit to `main`, so new notes are caught.

**Rollout**
- First run is a dry run: `fix` writes a diff, the owner (or Claude) reviews it before anything is committed.
- The largest notes (`running-run-log.md`, `blowup-study.md`, `running-trends.md`) are rewritten separately by Sonnet, not by the script.

## Assumptions

1. The formatting rules split cleanly into mechanical ones (a regex can apply them safely) and judgment ones.
2. "Numbers with units, thresholds and file names in code style" can be detected by pattern with few false positives.
3. Regions that must not be rewritten can be detected and skipped: frontmatter, fenced code blocks, inline code, tables, wikilinks and Markdown links, HTML comments.
4. Style rules change often enough that a config file pays for itself over rules written in the script.
5. A per-commit check adds value beyond Claude applying the rules when it creates or edits a note (current CLAUDE.md rule).
6. The dry-run diff is small enough to review.

## Rejected alternatives (as proposed)

- **Rules hard-coded in the script:** every style change would need a script change and a pull request.
- **Fix mode for all rules:** judgment rules (splitting, grouping, bold labels) cannot be applied safely by pattern.
- **Claude reformats all notes by hand now:** token cost; CLAUDE.md already limits reformatting to notes Claude creates or edits.
- **Script rewrites the largest notes:** their structure (long tables, generated sections) needs judgment; Sonnet does them separately.

## Token-cost estimate

*Estimates at about 4 characters per token; not measured.*
- **Script runs:** `0` tokens. It is deterministic and runs in GitHub Actions.
- **Build:** about `40,000`–`70,000` tokens (config, script of roughly `200`–`300` lines, tests on sample notes, pull request).
- **Dry-run review by Claude:** the vault has `78` notes outside `raw/`, `templates/` and the D&D vault, about `330 KB` (corrected after verification; first figure `88` notes, `375 KB` included CLAUDE.md, log.md, README and templates); a full diff read is about `50,000`–`100,000` tokens. Review by the owner on GitHub costs no tokens.
- **Sonnet rewrite of the three largest notes:** about `73 KB` in and out, roughly `40,000`–`50,000` tokens.

## What breaks (known risks)

- **Wrong wrapping:** numbers inside code blocks, tables, frontmatter, wikilinks or link text, dates (`02.12.2026`) and headings could be wrapped in backticks by mistake.
- **`owner: me` notes:** `3` notes (corrected after verification; first figure `5` counted `templates/area.md` and `templates/project.md`). Hard rule 1 forbids body changes, so `fix` must skip them.
- **Generated content:** `running-trends.md` between the `trends:start` and `trends:end` markers is rewritten by `scripts/trends.py` every Monday; `output/vault-health.md` by `scripts/vault_lint.py`. Fixes there are overwritten unless the generators change.
- **Status counter:** `site/plugins/statusCounter.ts` counts checkboxes and top-level items under `## Decisions` and `## Open questions`; rewrites that split or merge list items change the counts.
- **Commit loop or conflicts:** a check that commits on every push races other writers (Garmin sync, vault lint, threads committing to `main`).

## Verification

*02.12.2026, blind structural-change check per Routine 5, model: Opus.* Not checked: false-positive rate of any regex (nothing built).
- **Verdict: build with changes.** Check-only inside `vault_lint.py`, no config file, no automatic fix.
- Goal 1 (consistency without memory): holds. Notes edited after 02.12.2026 still have unwrapped unit-numbers (e.g. `47` in `blowup-study.md`).
- Goal 2 (style changes as config edits): weak. Only about `2` rules are mechanical; no evidence rules change often.
- Goal 3 (catch new notes at commit): holds; `vault-lint.yml` already runs on every push.
- A1 (clean mechanical/judgment split): weak. "Thresholds", bold and italic need judgment.
- A2 (few false positives): weak. No measured rate; hard cases: decimals vs dates, paces vs times, ranges.
- A3 (protected regions skippable): holds; gaps: headings and wikilink display text.
- A4 (rules change often): weak. Ruleset is one day old.
- A5 (per-commit check adds value): holds.
- A6 (dry-run diff reviewable): weak. About `313` hits in prose and `235` in tables across `78` notes.
- Rejected, hard-coded rules: weak. A config edit is also a commit and escapes Routine 5.
- Rejected, fix all rules: holds. Rejected, Claude reformats all now: holds.
- Rejected, script rewrites largest notes: weak. List misses `bg3-playthrough.md` and `running-anchoring-plan.md`; the generated part of `running-trends.md` is overwritten weekly.
- Cost figures: build and diff estimates hold; note count and size were wrong (corrected above).
- Risk, `owner: me` count: wrong, `3` not `5` (corrected above).
- Risk, generated content: holds, understated. No generator emits code style, so the check flags them permanently.
- Risk, status counter: weak. Wrapping never splits list items; applies only to the Sonnet rewrites.
- Risk, commit loop: holds; `vault-lint.yml` already avoids it.
- **Missed risks:** templates carry `owner: me` (new area and project notes inherit it); no output channel named; automated fixes write no `log.md` line (hard rule 6); `raw/` and the D&D vault not explicitly excluded; racing the owner's github.com edits.
- **Weakest assumption:** A2 with A6. Test: run a candidate regex check-only, hand-label `50` hits, build only at precision `≥ 95 %` and fewer than about `150` hits outside tables.
- **Simpler option:** a check-only formatting section in `scripts/vault_lint.py`, counts per note in `vault-health.md`; Claude fixes flagged notes when it next edits them.

## Decisions

- 02.12.2026: **Don't build** (owner, decision card). It would cost about `15,000`–`70,000` tokens to build and save next to nothing, because Claude already formats notes when it writes or edits them. Kept: the CLAUDE.md formatting rule as it stands.

## Rejected options

- Check-only formatting section in `vault_lint.py`: verifier's simpler option; still a build cost for a cosmetic gap.
- Regex precision test first: only useful if a build is planned.
- Build as first designed: largest cost; fix path unproven.

## Sources

- Blind verifier report (Opus), 02.12.2026.
- CLAUDE.md, "Note conventions" and "Text formatting" (02.12.2026).
- Coordinator's proposal in the project chat, 02.12.2026.

## Related

- [[vault-health]]
- [[home-moc]]
