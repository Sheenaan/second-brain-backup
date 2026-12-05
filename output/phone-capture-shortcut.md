---
type: output
owner: claude
created: 2026-12-05
updated: 2026-12-05
tags: [capture]
source: ""
publish: false
draft: false
---
# Phone capture shortcut

How to save a thought, link or photo from your phone straight into `0-Inbox/` in two taps, without opening a Claude thread. Proposed 05.12.2026; **not set up yet**. Your phone's operating system is *unconfirmed*; the steps below assume an iPhone with the Shortcuts app.

## Why
Capture must take seconds, or notes never get written. The inbox is processed at the next "ingest".

## How it works
- A shortcut asks for text (or takes the shared item) and sends it to GitHub's file API.
- GitHub saves it as a new file `0-Inbox/YYYY-MM-DD-HHMM-capture.md`; the site rebuild ignores it until ingest turns it into a note.
- The shortcut needs a GitHub token. **Keep that token only in the shortcut, never in a note.**

## Steps (manual, about 15 minutes)
1. **Token:** github.com → *Settings* → *Developer settings* → *Fine-grained tokens* → new token `phone-capture`, one year, *Only select repositories* → `second-brain`, permission *Contents: Read and write*. Copy it once.
2. **Shortcut (iPhone):** Shortcuts app → new shortcut `Capture to vault`:
   - *Ask for Input* (text) or *Receive* from the share sheet.
   - *Current Date*, formatted `yyyy-MM-dd-HHmm`.
   - *Base64 Encode* the text.
   - *Get Contents of URL*: method `PUT`, URL `https://api.github.com/repos/Sheenaan/second-brain/contents/0-Inbox/<date>-capture.md`.
   - Headers: `Authorization: Bearer <token>`, `Accept: application/vnd.github+json`.
   - JSON body: `message` = `Capture`, `content` = the encoded text.
3. Add the shortcut to the home screen and the share sheet.
4. **Verify:** run it with the text "test"; the file appears in `0-Inbox/` on github.com within seconds. Delete it afterwards (or say "ingest").
5. Photos: the same API works with an image, but the GitHub mobile app's *Upload* to `raw/attachments/` is simpler for photos.

## Risks
- **Token on the phone:** it can write to the repository. Limit it to this repository, set a one-year expiry, and revoke it if the phone is lost.
- **Android:** use an HTTP-request app such as HTTP Shortcuts with the same call (*unconfirmed*).

## Open questions
- Which phone do you use? The steps change for Android.

## Sources
- GitHub REST documentation, "Create or update file contents"; comparison of second-brain methods, 05.12.2026

## Related
- [[second-brain-explained]]
- [[home-moc]]
