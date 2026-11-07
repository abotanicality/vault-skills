# Filing pages in gbrain

Load this before creating a page, choosing a slug, or when asked to tidy or
reorganise the brain. It is a convention, not something the server enforces,
so follow it by hand. Search is keyword-only when embeddings are off, so slugs,
titles and aliases are what make a page findable.

## Folders

Folders say what a page **is**, not what it is about. One level deep.

| Folder | Holds | Slug |
|---|---|---|
| `people/` | one page per person | `people/alice-example` |
| `companies/` | organisations | `companies/acme-example` |
| `projects/` | outcomes with an end state | `projects/okx-broker-program` |
| `areas/` | ongoing responsibilities with no end (finance, career, health) | `areas/personal-finance` |
| `meetings/` | one page per meeting or meeting prep | `meetings/2026-11-06-acme-intro` |
| `decisions/` | a choice: options, reason, review date | `decisions/2026-11-06-vendor-choice` |
| `concepts/` | the user's own ideas, frameworks, models | `concepts/<idea>` |
| `references/` | other people's material and external sources | `references/<source>` |
| `inbox/` | `capture` output awaiting triage; never a permanent home | set by `capture` |
| `sources/meetings/` | a redacted raw transcript, only if the user wants it kept | `sources/meetings/2026-11-06-acme-intro-transcript` |

Do not invent new top-level folders without asking. If nothing fits, use
`inbox/` or save a fact instead.

## Page types

`person`, `company`, `project`, `concept` and `note` exist in this brain today,
and `meeting` is the type that [meeting-capture.md](meeting-capture.md) writes.
The types `area`, `decision` and `reference` are unconfirmed. If
`schema_explain_type` or `get_active_schema_pack` is callable, the server's
schema wins: use its type and directory, and ask the user before using a type
it does not declare. If neither is callable, use the nearest type above
(`concept` for an idea or a reference) and keep the folder from the table.

## Rules

1. **Folder = type.** The page `type` must match its folder (`people/` is
   `person`, `companies/` is `company`, and so on). Listing by `type` and by
   `slug_prefix` then return the same pages, and a mismatch shows up as drift.
   Dates go in the slug only for `meetings/`, `decisions/` and
   `sources/meetings/`. Use the date of the event. If a meeting date is unknown,
   use the date the prep was written and say so on the page.
2. **Entity first.** One canonical page per person or company. Everything else
   links to it with `[[people/alice-example]]`. A name that appears once is a
   fact (`remember` with `entity`), not a page.
3. **State lives in frontmatter, not the path.** Use `status`
   (`active`, `waiting`, `done`, `archived`), `area` and `tags`. Never move or
   rename a page because its status changed.
4. **Stable slugs.** Lowercase, hyphenated, ASCII, no status words or version
   numbers. Put aliases and distinctive keywords in the title or aliases.
5. **Meetings go in `meetings/`.** The project or company page links to them.
   Do not file a meeting or prep note under `projects/`. A decision taken in a
   meeting stays in that page's Key Decisions section. Give it its own
   `decisions/` page only when it is consequential, will be revisited, or the
   user asks, and link the two pages both ways.
6. **Inbox is triaged weekly.** Promote each `inbox/` page to a typed folder or
   propose deleting it. Do it only when the user asks for a tidy-up.
7. **Page or fact.** A page is for something read whole or added to over time.
   A single statement is a fact. When in doubt, save a fact.
8. **Depth.** No subfolders until one folder passes about 30 pages, then ask.

## Example header

```yaml
---
type: project
title: OKX Broker Program (Questflow)
aliases: [Questflow broker deal]
status: active
area: career
tags: [crypto, partnerships]
---
```

Keep it to these fields. `status` takes `active`, `waiting`, `done` or
`archived`. The server adds its own trust and ingest fields; do not write them.

## Before you file

1. Check for an existing page first (`search`, `resolve_slugs`, `list_pages`).
2. Pick the folder from the table. Build the slug by rule 4.
3. Set `type` to match, plus `status` where it applies.
4. Follow [writing-pages.md](writing-pages.md) for the write itself.

## Tidying an existing brain

1. `list_pages` sorted by `slug`. Compare each page's folder and `type` with
   this table.
2. Report mismatches, test pages (`hello-*`, `test-note`) and misfiled pages
   (a meeting under `projects/`).
3. Fix a wrong `type` or frontmatter with `edit_page`. For a deletion or any
   change of slug, follow the bulk and destructive rule in `SKILL.md` §8: list
   exactly what changes and wait for an explicit yes. Whether this server can
   move a page is unconfirmed: check the exposed tools, and if there is no
   move, create the page at the new slug, update links, then soft-delete the
   old one.
