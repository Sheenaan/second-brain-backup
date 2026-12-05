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
# Phone capture (Android)

How to save a thought or a shared link from your Android phone into `0-Inbox/` in two taps, without opening a Claude thread. Written 05.12.2026; **not set up yet**. Photos are handled separately (step 6). Anything marked *unconfirmed* was not verifiable from the documentation.

## Why
Capture must take seconds, or notes never get written. Claude files the inbox at the next "ingest".

## How it works
- **App:** *HTTP Shortcuts* (Play Store id `ch.rmy.android.http_shortcuts`, MIT licence, source on GitHub `Waboodoo/HTTP-Shortcuts`). It is maintained: latest release `v4.9.0` (17 October; year not shown on the page), about 3,500 commits. It sends HTTP requests from a home-screen button or the share menu.
- **Alternative:** none better found for this purpose. Tasker also works but costs money and is harder to configure (*not researched in detail*).
- **Flow:** you type a note, or share text or a link from any app. The app sends one request to GitHub, which creates `0-Inbox/YYYY-MM-DD-HHmmss-capture.md`.
- **Seconds in the name:** with `HHmm`, a second capture within the same minute fails, because GitHub then expects the old file's `sha`. `HHmmss` avoids this.
- **Body:** plain text, no frontmatter. Ingest adds frontmatter when it files the note.

## The GitHub request
Source: GitHub REST documentation, "Create or update file contents".

**Request**
- Method and URL: `PUT https://api.github.com/repos/Sheenaan/second-brain/contents/0-Inbox/2026-12-05-141502-capture.md`
- Header `Authorization`: `Bearer <token>`
- Header `Accept`: `application/vnd.github+json`
- Header `X-GitHub-Api-Version`: `2022-11-28`
- Body type: JSON.

**Body**
```json
{"message": "Capture from phone", "content": "<base64 of the note text>", "branch": "main"}
```

**Response**
- `201`: file created.
- `422`: validation failed; for an existing file name, `sha` is missing.
- `404`: wrong URL, or the token cannot see the repository.
- `409`: conflict, for example parallel writes.

## Steps (about 15 minutes)
1. **Token**
   - github.com → *Settings* → *Developer settings* → *Fine-grained tokens* → *Generate new token*.
   - Name `phone-capture`, expiry one year, *Only select repositories* → `second-brain`, permission *Contents: Read and write*. Nothing else.
   - Copy it once. **Never write it in a note or a Claude thread.** Add a to-do to renew it before expiry.
2. **Install** *HTTP Shortcuts* from the Play Store.
3. **Variables** (app menu → *Variables* → *+*)
   - `token`: type *Static*, tick *secret* (the app marks it as secret; where it stores the value is *unconfirmed*, assume on the phone only). Paste the token as the value.
   - `note`: type *Text input*. In its advanced settings tick **Allow Receiving Value from Share Dialog** and choose *text* (a shared link arrives as text).
   - `stamp`: type *Timestamp*, local time, format `yyyy-MM-dd-HHmmss`.
   - `payload`: type *Static*, empty value. The script fills it.
4. **Shortcut** `Capture to vault` (*Regular HTTP shortcut*)
   - *Method*: `PUT`. *URL*: `https://api.github.com/repos/Sheenaan/second-brain/contents/0-Inbox/{stamp}-capture.md` (insert `stamp` with the `{ }` button).
   - *Headers*: the three above, with `Bearer ` followed by the `token` variable.
   - *Request Body Type*: *Custom text*, content type `application/json`, text `{"message":"Capture from phone","content":"{payload}","branch":"main"}`.
   - *Scripting* → *Run before execution*: `setVariable('payload', base64encode(getVariable('note')));`
   - *Scripting* → *Run on success*: `showToast('Saved to inbox');`
   - *Scripting* → *Run on failure*: `showToast('NOT saved: ' + (response ? response.statusCode : 'no network'));`
   - Place the shortcut on the home screen (long-press the home screen → *Widgets* → *HTTP Shortcuts*).
5. **Test**
   - Run it and type `test capture`.
   - Open github.com/Sheenaan/second-brain/tree/main/0-Inbox: the file `…-capture.md` appears within seconds, and its text reads `test capture`.
   - Say "ingest" in a Claude thread, or delete the test file.
6. **Photos:** the app's *File (Picker)* body sends the raw file, but GitHub needs base64 inside JSON, so photos *do not work with this recipe* (a script reading the file and encoding it might, *unconfirmed*). Use the GitHub Android app instead: open the repository on github.com in the phone's browser → `raw/attachments/` → *Add file* → *Upload files*.

## What happens on a failed request
- **Nothing is saved**, and the text is gone once the dialog closes.
- The failure toast shows the status code. `401`: token wrong or expired. `404`: URL typo, or token not scoped to `second-brain`. `422`: a file with that name exists (two captures in one second). No network: no toast status.
- **Habit:** copy long notes before sending, and check for the "Saved" toast.
- The app does not retry on its own (*unconfirmed*).

## Risks
- **Token on the phone:** it can write to this repository only. Revoke it on github.com if the phone is lost.
- **Non-ASCII text:** whether `base64encode` keeps umlauts and accents intact is *unconfirmed*. The test should include a word such as `Zürich`; check the file on GitHub.
- **Variable order:** whether the script runs before the body resolves `{payload}` is *unconfirmed*. A failed test with an empty note points to this; the fix is to move the script to the app's global scripting or use a *Scripting shortcut* with the full request in code.

## Open questions
- Does your test show the right characters for `Zürich`, and does the file land in `0-Inbox/`? Report the result and I adjust the recipe.

## Sources
- GitHub REST documentation, "Create or update file contents" (endpoint, `content`, `branch`, `sha`, token permission, codes)
- HTTP Shortcuts documentation: variables, advanced features (sharing), scripting (`setVariable`, `base64encode`, `response.statusCode`, `showToast`); GitHub releases page
- Replaces the iPhone version of this note (05.12.2026)

## Related
- [[second-brain-explained]]
- [[home-moc]]
