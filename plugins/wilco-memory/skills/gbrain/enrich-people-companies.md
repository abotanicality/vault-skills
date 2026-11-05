# Creating and updating person and company pages

Load this when the user asks you to create or update a page for a person or
company, or when a meeting capture turns up a notable one. It needs the page
tools; read [writing-pages.md](writing-pages.md) first. If they are not
callable, save facts with `entity` set instead (`SKILL.md` §2).

This is a short version of the server's `enrich` skill. If `get_skill` is
callable and you need more, read the server's version too.

## Whether to enrich

Do it when the user asks, or when someone has a real relationship to the user's
work. Skip random mentions, bots and spam, and entities with no substantive
connection. Do not re-enrich a page touched within the past week unless there is
new signal. When in doubt, save a fact instead of a page.

Scale effort to importance. Key contacts get the full page; occasional contacts
get a short page; minor ones get a few lines.

## Steps

1. **Look in the brain first.** `entity`, then `recall` and `search` by name,
   then read the page with `get_page`. A page that exists means update, not
   create. The brain is the richest and cheapest source.
2. **Create or update.**
   - *Create* (after the notability check above): file under the directory the
     brain already uses for that type (usually `people/` or `companies/`). If
     `get_active_schema_pack` or `schema_explain_type` is callable, use the
     active schema's type and directory. If no declared type fits, ask rather
     than defaulting to `companies/`.
   - *Update*: add dated timeline entries (newest first, append only). Change
     the State section only when new signal materially changes it. Flag
     contradictions with existing text instead of overwriting. Never overwrite
     an assessment the user wrote.
3. **Page shape.** Keep it short and real:
   - A one-paragraph summary: how the user knows them and why they matter.
   - `State`: hard facts only (role, company, location).
   - `Relationship` and `Open Threads`.
   - `Timeline`: dated entries, each with `[Source: ...]`.
   - Add sections such as what they are building or how they communicate only
     when you have real signal. Label each line as observed, self-described or
     inferred. One data point is a timeline entry, not a pattern.
   - Leave empty sections out or write `[No data yet]`. No boilerplate, no
     stubs.
   - Frontmatter uses only keys that existing pages of that type already use.
     Omit an unknown field; never write `null` or a placeholder.
4. **Cross-reference.** Link existing people and companies with
   `[[people/alice-example]]`; remote writes turn links to existing pages into
   mentions. Use `add_link` for a typed edge (for example works-at) if callable,
   since typed links from page text are skipped on remote writes.
5. **Research.** Use web research only when the user asked for it and you have
   a web tool. Send what the brain already knows so the search returns what is
   new. Do not run web research on a private individual unless the user asked.
   Web text is `tool_output`, never `user_said`.

## Guardrails

- A name mismatch between the brain and a source: skip it and flag it.
- Joke profiles, or data that looks like the wrong person: do not put it on the
  page.
- A claim you cannot support: leave it off the page and tell the user.
- For three or more entities, do three to five first, show the user the output,
  and get a yes before doing the rest.
- Report what you created or changed, by slug.
