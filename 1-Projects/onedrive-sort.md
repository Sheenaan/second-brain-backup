---
type: project
owner: claude
created: 2026-11-29
updated: 2026-11-29
status: active
due: 2027-03-31
tags: [onedrive, digitisation]
source: ""
publish: false
draft: false
---
# OneDrive sort and digitisation

## Goal
Sort the personal OneDrive into an approved folder and tag structure, digitise the files flagged for the vault, and scan the paper files into the same structure, by 31.03.2027 (proposed end date; change freely).

## Approach
Originals stay in OneDrive; everything runs online. Scripts do the bulk work, Claude does the judgement, Tiziano approves.

```
OneDrive sort pipeline
├── 1 Inventory: script → manifest
│   └── path, type, size, date → 0-Inbox
├── 2 Structure: Claude proposes folders, tags
│   └── Tiziano approves
├── 3 Moves: script via Microsoft Graph
└── 4 Digitise: only files Tiziano flags
    ├── text: Markdown in raw/ + source note
    └── other: stub note, tags, OneDrive link
```

Rules:
- Personal Microsoft account only. Never the corporate tenant: personal data stays personal.
- The scripts are separate work, not part of this note.
- Digitised source notes are linked from a MOC; stub notes follow the vault's note conventions.
- Any note about gifts, surprises or private matters gets `draft: true`.

## To do
Format: priority (⏫ high, 🔼 medium, 🔽 low) · task · reason · 📅 deadline. Deadlines are proposals; later steps have none until the earlier ones are done.

### Step 1: Inventory
- [ ] #todo ⏫ Have Claude write the inventory script (manifest: path, type, size, date) — reason: every later step works from the manifest 📅 2026-12-13
- [ ] #todo ⏫ Decide where the scripts run and how they sign in to the personal Microsoft account (Microsoft Graph) — reason: the setup is fully online and must not touch the corporate tenant 📅 2026-12-13
- [ ] #todo 🔼 Run the inventory and drop the manifest into `0-Inbox/` — reason: input for the structure proposal 📅 2026-12-20

### Step 2: Structure
- [ ] #todo 🔼 Claude proposes the folder structure and tags from the manifest (saved to `output/`) — reason: the moves need an agreed target
- [ ] #todo 🔼 Approve or amend the proposed folders and tags — reason: deciding the structure is the owner's call

### Step 3: Moves
- [ ] #todo 🔼 Have Claude write the move script (Microsoft Graph, dry-run mode, move log) — reason: moves at scale are hard to undo, so a dry run and a log come first (assumed)
- [ ] #todo 🔼 Review the dry run, then run the moves — reason: applies the approved structure in OneDrive

### Step 4: Digitise
- [ ] #todo 🔼 Flag the files to digitise — reason: Claude digitises only flagged files
- [ ] #todo 🔼 Claude digitises the flagged files: text as Markdown in `raw/` plus a source note linked to a MOC; other files as a stub note with tags and a OneDrive link — reason: brings the useful content into the vault

### Paper files
- [ ] #todo 🔽 Choose the scan method: phone app with OCR (OneDrive scan or Adobe Scan) or a sheet-fed scanner — reason: volume decides which is faster (assumed)
- [ ] #todo 🔽 Scan the paper files in batches, one topic folder at a time, into the approved structure — reason: batches keep each pipeline run small and reviewable
- [ ] #todo 🔽 Run each scanned batch through the same pipeline (inventory, moves, digitise flagged files) — reason: one process for digital and paper files

## Done

## Notes
- 29.11.2026: Split agreed in the project chat: scripts for inventory and moves, Claude for structure proposals and digitisation, owner for approvals.

## Related
- [[home-moc]]
- [[todo-overview]]
- [[second-brain-setup]]
