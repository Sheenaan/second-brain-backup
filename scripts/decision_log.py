#!/usr/bin/env python3
"""Decision-log topic filter: prints only the entries of output/decision-log.md
whose leading bracket tag matches one of the given topics.

Standard library only, deterministic, no model. Run from the repository root:
    python scripts/decision_log.py running garmin    # Decisions entries tagged [running] or [garmin]
    python scripts/decision_log.py running --open    # also the matching Open points
    python scripts/decision_log.py running --all     # also the matching Rejected options
    python scripts/decision_log.py --tags            # list the valid topic tags

Valid tags are read from the log's "Topic tags:" line, so the list has one home.
An unknown tag exits with code 2 and prints the valid ones.
vault_lint.py imports parse() and tags() from here for its decision-log checks.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "output" / "decision-log.md"

TAG_LINE_RE = re.compile(r"^Topic tags:(.*)$", re.M)
TAG_RE = re.compile(r"(?<!\[)\[([a-z0-9-]+)\](?!\])")  # not [[wikilinks]]
ENTRY_RE = re.compile(r"^- \[([a-z0-9-]+)\]")
SECTIONS = {"decisions": "## Decisions", "rejected": "## Rejected options", "open": "## Open points"}


def tags(text: str) -> list[str]:
    m = TAG_LINE_RE.search(text)
    return TAG_RE.findall(m.group(1).split(". ")[0]) if m else []  # tags end at the first full stop


def parse(text: str) -> dict[str, list[tuple[str | None, str]]]:
    """Return {section key: [(tag or None, entry text)]}. An entry is a top-level
    bullet plus any indented continuation lines."""
    out: dict[str, list[tuple[str | None, str]]] = {k: [] for k in SECTIONS}
    section = None
    for line in text.splitlines():
        if line.startswith("## "):
            section = next((k for k, h in SECTIONS.items() if line.strip() == h), None)
            continue
        if section is None:
            continue
        if line.startswith("- "):
            m = ENTRY_RE.match(line)
            out[section].append((m.group(1) if m else None, line))
        elif line.startswith((" ", "\t")) and line.strip() and out[section]:
            tag, body = out[section][-1]
            out[section][-1] = (tag, body + "\n" + line)
    return out


def main(argv: list[str]) -> int:
    text = LOG.read_text(encoding="utf-8")
    valid = tags(text)
    if "--tags" in argv:
        print(" ".join(valid))
        return 0
    wanted = [a.strip("[]").lower() for a in argv if not a.startswith("--")]
    if not wanted:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    unknown = [t for t in wanted if t not in valid]
    if unknown:
        print(f"Unknown tag(s): {', '.join(unknown)}. Valid: {' '.join(valid)}", file=sys.stderr)
        return 2
    keys = ["decisions"] + (["rejected"] if "--all" in argv else []) + (["open"] if "--open" in argv or "--all" in argv else [])
    entries = parse(text)
    for key in keys:
        hits = [body for tag, body in entries[key] if tag in wanted]
        print(f"{SECTIONS[key]} [{' '.join(wanted)}]: {len(hits)}")
        print("\n".join(hits) if hits else "(none)")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
