# Capturing a meeting in gbrain

Load this when the user gives you a transcript, notes or a recording summary and
asks you to capture or ingest a meeting. It needs the page tools (`put_page`,
`edit_page`, `append_page`, `get_page`, `search`); read
[writing-pages.md](writing-pages.md) first for how to write safely. If the page
tools are not callable, follow `SKILL.md` §3 and save only separate facts.

This is a short version of the server's `meeting-ingestion` skill. If
`get_skill` is callable and you need exact frontmatter keys or the full
checklist, read the server's version too.

## Steps

1. **Normalize the input.** Note the title, date, attendees, the full
   transcript, and any recorder summary. The attendee list is the source's
   claim: invited is not the same as present. The recorder summary is a claim
   too, because speech-to-text and AI summaries both invent things. Never
   truncate a transcript, and never paraphrase inside a quote.
2. **Redact before keeping a transcript.** Scan for secret-shaped strings (API
   keys, tokens, long hex or base64 blobs) and private numbers, and replace them
   with labelled placeholders. Keep a raw transcript as its own page
   (`sources/meetings/YYYY-MM-DD-<slug>-transcript`) only if the user wants it,
   and link it from the meeting page.
3. **One page per real meeting.** If a recording holds two meetings, split it.
   Search for the same date and title first so you do not save a duplicate.
4. **Resolve speakers by evidence, never by guess.**
   - What the user says about who was in the room beats the recorder and the
     invite list.
   - When unsure, write `[Room]` or `UNKNOWN` and flag it.
   - Look each name up with `entity` or `search` and read the page before
     accepting it.
   - Speech-to-text garbles names: a near-miss spelling is probably the person
     already in the brain. Update that page and note the variant as an alias.
   - More speaker labels than attendees usually means one voice was split in
     two.
   - If a speaker's own words about their role contradict their page, the
     recorder named the wrong person.
5. **Verify claims before they touch any other page.** A role change,
   ownership ("her project"), a new company or product name, or a big event
   (raised, acquired, hired, left) needs the verbatim transcript line. Then
   check it against the brain with `recall`, `entity` or `get_page`: established
   truth wins by default, and a conflict goes to the user, not into a silent
   overwrite. If the transcript only supports an inference, record it as an
   uncertain note on the meeting page only. A claim that fails the check must
   not be copied to other pages. If a claim would surprise the user, ask.
6. **Write the meeting page** at `meetings/YYYY-MM-DD-<slug>`, type `meeting`,
   with the attendee slugs in frontmatter. Sections: Summary, Key Decisions,
   Action Items, Notable Quotes (verbatim, attributed), Discussion Notes. Each
   needs real content or an honest line such as "None: discussion only".
7. **Update the people and companies involved.** For each attendee and company
   discussed, find the page (`entity`, `search`). Add a dated timeline entry
   that points to the meeting page, and link back with `[[meetings/...]]`.
   Create a new page only for someone notable, following
   [enrich-people-companies.md](enrich-people-companies.md). Put the same event
   on every involved entity's timeline. Use `add_timeline_entry` if callable,
   otherwise `append_page` to the page's Timeline section.
8. **Check before saying done.** Re-read the saved page with `get_page`.
   Confirm each section has substance, every quote appears in the transcript,
   every linked slug exists, and every speaker is resolved or flagged. Report
   "ingested" only if all pass. Otherwise report "partly saved" and name what
   failed. Include the write receipt state (see `writing-pages.md`).

## Sensitive meetings

If the title or transcript points to legal, medical, privileged or deeply
personal content, keep the page minimal and factual, do not copy personal detail
to other pages, and ask the user before adding back-links.

## Failures

- A conflict with an existing page blocks ingestion: show both sources and wait
  for the user.
- `revision_conflict` on a person page: re-read and merge. Never overwrite from
  an old read.
- Links that fail after the page was saved: list them and fix the slugs.
