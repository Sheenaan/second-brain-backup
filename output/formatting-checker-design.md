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

Proposed design for a script that checks the vault against the CLAUDE.md "Text formatting" rules (02.12.2026). *Not built.* Written down so the blind structural-change verifier (CLAUDE.md Routine 5) can test it before the owner decides whether to build.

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
- **Dry-run review by Claude:** the vault has `88` notes outside `raw/` and the D&D vault, about `375 KB`; a full diff read is about `50,000`–`100,000` tokens. Review by the owner on GitHub costs no tokens.
- **Sonnet rewrite of the three largest notes:** about `73 KB` in and out, roughly `40,000`–`50,000` tokens.

## What breaks (known risks)

- **Wrong wrapping:** numbers inside code blocks, tables, frontmatter, wikilinks or link text, dates (`02.12.2026`) and headings could be wrapped in backticks by mistake.
- **`owner: me` notes:** `5` notes. Hard rule 1 forbids body changes, so `fix` must skip them.
- **Generated content:** `running-trends.md` between the `trends:start` and `trends:end` markers is rewritten by `scripts/trends.py` every Monday; `output/vault-health.md` by `scripts/vault_lint.py`. Fixes there are overwritten unless the generators change.
- **Status counter:** `site/plugins/statusCounter.ts` counts checkboxes and top-level items under `## Decisions` and `## Open questions`; rewrites that split or merge list items change the counts.
- **Commit loop or conflicts:** a check that commits on every push races other writers (Garmin sync, vault lint, threads committing to `main`).

## Sources

- CLAUDE.md, "Note conventions" and "Text formatting" (02.12.2026).
- Coordinator's proposal in the project chat, 02.12.2026.

## Related

- [[vault-health]]
- [[home-moc]]
