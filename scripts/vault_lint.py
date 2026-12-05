#!/usr/bin/env python3
"""Vault structure lint: writes output/vault-health.md.

Standard library only. Run from the repository root:
    python scripts/vault_lint.py            # write the report
    python scripts/vault_lint.py --stdout   # print it instead

Checks (thresholds below): broken wikilinks, orphans, resource notes in no MOC,
MOCs missing from home-moc, frontmatter errors, single-use tags, tags that repeat
their folder, MOCs over 30 entries, folders over 15 notes at one level, stale
projects, concept notes not updated or reviewed for 180 days, inbox items, the 3-Resources size that triggers embedding-based
clustering, and the decision log: entries without a valid topic tag and date, and
merged PRs or direct structural commits of the last 31 days that no entry names
(with a proposed line each; the log itself is never edited). It never changes a note; Claude's monthly lint starts from the report.
"""
from __future__ import annotations

import datetime as dt
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

import decision_log  # scripts/decision_log.py: topic filter, shared parser

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "output" / "vault-health.md"

MOC_MAX_ENTRIES = 30
FOLDER_MAX_NOTES = 15
SERIES_FOLDER_MAX_NOTES = 100  # folders of dated notes (food log days, weekly recaps)
STALE_PROJECT_DAYS = 30
STALE_RESOURCE_DAYS = 180  # concept notes and notes with `reviewed:`: `reviewed:` if present, else `updated:`
EMBEDDING_TRIGGER_NOTES = 300
DECISION_WINDOW_DAYS = 31  # the monthly lint sees the whole previous month

# Structural paths (project rule: scripts, workflows, CLAUDE.md, templates; folder moves are
# detected as renames to another folder; site config added because it changes only on the
# owner's instruction).
STRUCTURAL = ("scripts/", ".github/workflows/", "CLAUDE.md", "templates/", "site/", "wrangler.jsonc")
# Path prefix -> topic tag, for the proposed log line only (first match per file, majority wins).
TAG_GUESS = [
    ("scripts/garmin_sync", "garmin"), ("scripts/climbs", "garmin"), ("scripts/weather", "garmin"),
    ("scripts/wellness", "garmin"), (".github/workflows/garmin", "garmin"),
    ("scripts/run_analysis", "running"), ("scripts/trends", "running"), ("scripts/charts", "running"),
    (".github/workflows/running", "running"), ("2-Areas/running", "running"),
    ("site/", "site"), ("wrangler.jsonc", "site"),
    ("2-Areas/health", "health-food"), ("2-Areas/dnd", "dnd"), ("1-Projects/onedrive", "onedrive"),
    ("output/warhammer", "warhammer"), ("output/work-pkm", "work-pkm"),
    ("scripts/", "vault-structure"), (".github/", "vault-structure"), ("CLAUDE.md", "vault-structure"),
    ("templates/", "vault-structure"),
]

SKIP_DIRS = {".git", ".github", "raw", "templates", "site", "scripts", "node_modules", "dist"}
SKIP_PATHS = {"2-Areas/dnd-vault"}
SKIP_FILES = {"CLAUDE.md", "README.md", "log.md"}
EXTERNAL_PREFIXES = ("2-Areas/dnd-vault/",)  # fetched at build time; not checked here
TOP_FOLDERS = {"0-Inbox", "1-Projects", "2-Areas", "3-Resources", "4-Archive", "output"}

REQUIRED_KEYS = ["type", "owner", "created", "updated", "tags"]
TYPES = {"concept", "recipe", "source", "moc", "project", "area", "output"}
OWNERS = {"claude", "me"}
HOME = "home-moc"

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DATED_NAME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")
LINK_RE = re.compile(r"!?\[\[([^\]|#]*)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
FENCE_RE = re.compile(r"^(```|~~~)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")


class Note:
    def __init__(self, path: Path):
        self.path = path
        self.rel = path.relative_to(ROOT).as_posix()
        self.name = path.stem
        text = path.read_text(encoding="utf-8")
        self.fm, self.fm_error, body = parse_frontmatter(text)
        self.body = body
        self.links = extract_links(body)

    @property
    def tags(self) -> list[str]:
        t = self.fm.get("tags", [])
        return t if isinstance(t, list) else []

    @property
    def folders(self) -> list[str]:
        return self.rel.split("/")[:-1]


def parse_frontmatter(text: str):
    if not text.startswith("---\n"):
        return {}, "no frontmatter", text
    end = text.find("\n---", 4)
    if end == -1:
        return {}, "frontmatter not closed", text
    fm: dict = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*?)\s*(#.*)?$", line)
        if not m:
            continue
        key, val = m.group(1), m.group(2)
        if val.startswith("[") and val.endswith("]"):
            fm[key] = [v.strip().strip("'\"") for v in val[1:-1].split(",") if v.strip()]
        else:
            fm[key] = val.strip("'\"")
    return fm, None, text[end + 4:]


def extract_links(body: str) -> list[str]:
    links, in_fence = [], False
    for line in body.splitlines():
        if FENCE_RE.match(line.strip()):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for m in LINK_RE.finditer(INLINE_CODE_RE.sub("", line)):
            target = m.group(1).strip()
            if target:
                links.append(target)
    return links


def collect_notes() -> list[Note]:
    notes = []
    for p in sorted(ROOT.rglob("*.md")):
        rel = p.relative_to(ROOT).as_posix()
        parts = rel.split("/")
        if parts[0] in SKIP_DIRS or rel in SKIP_FILES or any(rel.startswith(s + "/") for s in SKIP_PATHS):
            continue
        if len(parts) == 1:
            continue  # root files (CLAUDE.md, README.md, log.md)
        notes.append(Note(p))
    return notes


def section_items(body: str, stop_heading: str = "## Related") -> int:
    """Top-level list items outside the Related section."""
    count, in_related, in_fence = 0, False, False
    for line in body.splitlines():
        if FENCE_RE.match(line.strip()):
            in_fence = not in_fence
        if in_fence:
            continue
        if line.startswith("## "):
            in_related = line.strip() == stop_heading
        elif not in_related and re.match(r"^[-*] ", line):
            count += 1
    return count


def resolve(target: str, by_name: dict, by_rel: dict):
    t = target.removesuffix(".md")
    if t in by_rel:
        return by_rel[t]
    base = t.split("/")[-1]
    hits = by_name.get(base, [])
    if "/" in t:
        hits = [n for n in hits if n.rel.removesuffix(".md").endswith(t)]
    return hits[0] if len(hits) == 1 else (hits if hits else None)


ASSET_RE = re.compile(r"\.(svg|png|jpe?g|gif|webp|pdf)$", re.I)
ASSETS = {p.name for p in ROOT.rglob("*") if p.is_file() and ASSET_RE.search(p.name) and ".git" not in p.parts}


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def guess_tag(files: list[str], valid: list[str]) -> str:
    votes = Counter(next((t for p, t in TAG_GUESS if f.startswith(p)), None) for f in files)
    votes.pop(None, None)
    tag = votes.most_common(1)[0][0] if votes else "setup"
    return tag if tag in valid else "?"


def decision_log_checks(today: dt.date) -> tuple[list[str], list[str]]:
    """Return (malformed entries, unlogged PRs and structural commits)."""
    log = ROOT / "output" / "decision-log.md"
    if not log.exists():
        return [], ["`output/decision-log.md` not found"]
    text = log.read_text(encoding="utf-8")
    valid = decision_log.tags(text)
    malformed = []
    # Only line numbers go into the report: the log is draft (off the site), vault-health is on it.
    lines = text.splitlines()
    for key, entries in decision_log.parse(text).items():
        for tag, body in entries:
            first = body.splitlines()[0]
            where = f"{decision_log.SECTIONS[key]}, line {lines.index(first) + 1}"
            if tag not in valid:
                malformed.append(f"{where}: no valid topic tag")
            elif key == "decisions" and not re.match(r"^- \[[a-z0-9-]+\] \d{2}\.\d{2}\.\d{4}", first):
                malformed.append(f"{where}: no DD.MM.YYYY date after the tag")

    named_prs = set(re.findall(r"#(\d+)\b", text))
    since = (today - dt.timedelta(days=DECISION_WINDOW_DAYS)).isoformat()
    try:
        raw = git("log", "--first-parent", f"--since={since}", "--date=short",
                  "--format=%x1e%H%x1f%h%x1f%ad%x1f%P%x1f%s%x1f%b", "HEAD")
    except (OSError, subprocess.CalledProcessError) as e:
        return malformed, [f"git history not readable ({e.__class__.__name__}); check skipped"]
    unlogged = []
    for rec in raw.split("\x1e")[1:]:
        full, short, date, parents, subject, body = (rec.split("\x1f") + [""] * 6)[:6]
        day = dt.date.fromisoformat(date).strftime("%d.%m.%Y")
        merge = len(parents.split()) > 1
        # merge commit "Merge pull request #N", or squash/rebase merge "Title (#N)"
        pr = re.match(r"Merge pull request #(\d+)", subject) or re.search(r"\(#(\d+)\)$", subject)
        status = git("diff", "--name-status", "-M", f"{full}^1", full).splitlines() if merge else \
            git("show", "--name-status", "-M", "--format=", full).splitlines()
        files = [f for row in status for f in row.split("\t")[1:]]
        if pr:
            if pr.group(1) in named_prs:
                continue
            title = (body.strip().splitlines() or [subject])[0] if merge else re.sub(r"\s*\(#\d+\)$", "", subject)
            ref, what = f"PR #{pr.group(1)}", f"merged PR #{pr.group(1)} ({title})"
        elif merge:
            unlogged.append(f"{day} merge commit `{short[:7]}` not from a pull request ({subject}): check by hand")
            continue
        else:
            renames = [row.split("\t") for row in status if row.startswith("R")]
            moved = any(len(r) == 3 and r[1].rsplit("/", 1)[0] != r[2].rsplit("/", 1)[0] for r in renames)
            structural = any(f.startswith(STRUCTURAL) for f in files) or moved
            if not structural or short[:7] in text:
                continue
            title = subject
            ref, what = f"commit {short[:7]}", f"direct structural commit `{short[:7]}` ({subject})"
        tag = guess_tag(files, valid)
        unlogged.append(f"{day} {what}. Proposed line: `- [{tag}] {day} {title} ({ref}). "
                        f"Goal: …. Assumptions: …. Rejected: …. Model: ….`")
    return malformed, unlogged


def build_report(notes: list[Note]) -> tuple[str, str]:
    today = dt.datetime.now(ZoneInfo("Europe/Zurich"))
    by_name: dict[str, list[Note]] = defaultdict(list)
    for n in notes:
        by_name[n.name].append(n)
    by_rel = {n.rel.removesuffix(".md"): n for n in notes}

    broken, ambiguous = [], []
    incoming: dict[str, set] = defaultdict(set)
    linked_from_moc: set[str] = set()
    for n in notes:
        for t in n.links:
            if t.startswith(EXTERNAL_PREFIXES):
                continue
            r = resolve(t, by_name, by_rel)
            if r is None and ASSET_RE.search(t) and t.split("/")[-1] in ASSETS:
                continue  # an embedded chart or image that exists in the vault
            if r is None:
                broken.append(f"`{n.rel}` → `[[{t}]]`")
            elif isinstance(r, list):
                ambiguous.append(f"`{n.rel}` → `[[{t}]]` ({len(r)} notes share the name)")
            elif r is not n:
                incoming[r.rel].add(n.rel)
                if n.fm.get("type") == "moc":
                    linked_from_moc.add(r.rel)

    dup_names = [f"`{k}`: " + ", ".join(f"`{x.rel}`" for x in v) for k, v in by_name.items() if len(v) > 1]

    orphans = [n.rel for n in notes if not incoming[n.rel] and n.name != HOME and not n.rel.startswith(("0-Inbox/", "4-Archive/"))]

    no_moc = [n.rel for n in notes
              if n.rel.startswith(("3-Resources/", "output/")) and n.fm.get("type") != "moc"
              and n.rel not in linked_from_moc]
    # every MOC must be reachable from home-moc through a chain of MOCs
    home = by_name.get(HOME, [None])[0]
    reached, queue = set(), [home] if home else []
    while queue:
        moc = queue.pop()
        if moc.rel in reached:
            continue
        reached.add(moc.rel)
        for t in moc.links:
            r = resolve(t, by_name, by_rel)
            if isinstance(r, Note) and r.fm.get("type") == "moc":
                queue.append(r)
    mocs_not_home = [n.rel for n in notes if n.fm.get("type") == "moc" and n.rel not in reached]

    fm_errors = []
    for n in notes:
        if n.rel.startswith("0-Inbox/"):
            continue
        errs = [n.fm_error] if n.fm_error else []
        if not n.fm_error:
            errs += [f"missing `{k}`" for k in REQUIRED_KEYS if k not in n.fm]
            if n.fm.get("type") and n.fm["type"] not in TYPES:
                errs.append(f"type `{n.fm['type']}` not in {sorted(TYPES)}")
            if n.fm.get("owner") and n.fm["owner"] not in OWNERS:
                errs.append(f"owner `{n.fm['owner']}`")
            for k in ("created", "updated"):
                v = n.fm.get(k)
                if isinstance(v, str) and v and not DATE_RE.match(v):
                    errs.append(f"`{k}: {v}` not YYYY-MM-DD")
        if errs:
            fm_errors.append(f"`{n.rel}`: " + "; ".join(errs))

    tag_count = Counter(t for n in notes for t in n.tags)
    single_tags = sorted(f"`{t}` in `{n.rel}`" for n in notes for t in n.tags if tag_count[t] == 1)
    folder_tags = []
    for n in notes:
        folders = {f.lower() for f in n.folders if f not in TOP_FOLDERS}
        for t in n.tags:
            if t.lower() in folders or t.split("/")[0].lower() in folders and "/" not in t:
                folder_tags.append(f"`{n.rel}`: tag `{t}` repeats its folder")

    big_mocs = []
    for n in notes:
        if n.fm.get("type") == "moc":
            c = section_items(n.body)
            if c > MOC_MAX_ENTRIES:
                big_mocs.append(f"`{n.rel}`: {c} entries (limit {MOC_MAX_ENTRIES})")

    per_folder: dict[str, list[Note]] = defaultdict(list)
    for n in notes:
        per_folder["/".join(n.folders)].append(n)
    big_folders = []
    for folder, ns in sorted(per_folder.items()):
        series = all(DATED_NAME_RE.match(x.name) for x in ns)
        limit = SERIES_FOLDER_MAX_NOTES if series else FOLDER_MAX_NOTES
        if folder not in ("0-Inbox",) and len(ns) > limit:
            hint = "split by year" if series else "split by subtopic or type"
            big_folders.append(f"`{folder}/`: {len(ns)} notes (limit {limit}; {hint})")

    stale = []
    for n in notes:
        if n.rel.startswith("1-Projects/"):
            try:
                age = (today.date() - dt.date.fromisoformat(n.fm.get("updated", ""))).days
            except ValueError:
                continue
            if age > STALE_PROJECT_DAYS:
                stale.append(f"`{n.rel}`: updated {age} days ago")

    stale_resources = []
    for n in notes:
        if n.fm.get("type") in ("moc", "recipe", "source"):
            continue
        has_review = "reviewed" in n.fm
        # In scope: concept notes in 3-Resources, and any note (any folder) with a `reviewed:` field.
        if not has_review and not (n.rel.startswith("3-Resources/") and n.fm.get("type") == "concept"):
            continue
        key = "reviewed" if has_review else "updated"
        try:
            age = (today.date() - dt.date.fromisoformat(str(n.fm.get(key, "")))).days
        except ValueError:
            stale_resources.append(f"`{n.rel}`: `{key}:` is empty or not a YYYY-MM-DD date")
            continue
        if age > STALE_RESOURCE_DAYS:
            stale_resources.append(f"`{n.rel}`: `{key}:` {age} days ago")

    inbox = [n.rel for n in notes if n.rel.startswith("0-Inbox/")]
    resources = sum(1 for n in notes if n.rel.startswith("3-Resources/"))
    log_malformed, log_missing = decision_log_checks(today.date())

    sections = [
        ("Broken links", broken + ambiguous),
        ("Duplicate file names", dup_names),
        ("Orphan notes", orphans),
        ("Resource notes in no MOC", no_moc),
        ("MOCs not reachable from home-moc", mocs_not_home),
        ("Frontmatter errors", fm_errors),
        ("Tags used only once", single_tags),
        ("Tags that repeat their folder", folder_tags),
        ("MOCs over the size limit", big_mocs),
        ("Folders over the size limit", big_folders),
        (f"Projects not updated for {STALE_PROJECT_DAYS} days", stale),
        (f"Concept notes not updated or reviewed for {STALE_RESOURCE_DAYS} days", stale_resources),
        ("Still in the inbox", inbox),
        ("Decision-log entries without a valid tag or date", log_malformed),
        (f"PRs and structural commits of the last {DECISION_WINDOW_DAYS} days with no decision-log entry "
         "(proposals only; Claude appends approved lines)", log_missing),
    ]
    total = sum(len(items) for _, items in sections)

    lines = [
        f"Notes checked: {len(notes)} ({resources} in 3-Resources). Findings: {total}.",
        f"Embedding-based clustering: deferred until 3-Resources passes {EMBEDDING_TRIGGER_NOTES} notes"
        + (" — **threshold reached, propose adding it**." if resources > EMBEDDING_TRIGGER_NOTES
           else f" ({EMBEDDING_TRIGGER_NOTES - resources} to go)."),
        "",
        "## Summary",
    ]
    lines += [f"- {title}: {len(items)}" for title, items in sections]
    for title, items in sections:
        if items:
            lines += ["", f"## {title}"] + [f"- {x}" for x in items]
    findings = "\n".join(lines)

    stamp = today.strftime("%d.%m.%Y %H:%M")
    doc = f"""---
type: output
owner: claude
created: 2026-12-01
updated: {today.date().isoformat()}
tags: []
source: ""
publish: false
draft: false
---
# Vault health

Structure report written by `scripts/vault_lint.py` on every push to `main` and every Monday; last run {stamp}. It lists problems only and never changes a note. The monthly lint starts from it. Links to the D&D vault are not checked here.

{findings}

## Related
- [[{HOME}]]
"""
    return doc, findings


def main() -> int:
    doc, findings = build_report(collect_notes())
    if "--stdout" in sys.argv:
        print(doc)
        return 0
    if REPORT.exists():
        old = REPORT.read_text(encoding="utf-8")
        m = re.search(r"\n\n(Notes checked:.*?)\n\n## Related", old, re.S)
        if m and m.group(1) == findings:
            print("No change in findings; report left as is.")
            return 0
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text(doc, encoding="utf-8")
    print(findings)
    return 0


if __name__ == "__main__":
    sys.exit(main())
