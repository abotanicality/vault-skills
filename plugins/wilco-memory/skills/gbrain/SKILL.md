---
name: gbrain
description: Use when the user asks about their own notes, people, companies, meetings, past decisions, projects or saved facts ("what do I know about X", "who is X", "what did we decide about Y", "remind me what I noted"), or asks to remember or forget something. Reads and writes the user's personal brain through the gbrain MCP server (tools recall, entity, remember, forget, synthesize, context_pack, delta). Not for coding tasks, file edits, or questions about the current repo.
---

# GBrain: the user's personal knowledge brain (MCP)

GBrain is a memory server the user owns. It holds their notes (pages about
people, companies, projects, meetings) and saved facts, and exposes them over
MCP as seven verbs. This skill is harness-agnostic: it applies to Claude Code,
Claude chat, Codex, Grok Bot, Muse, or any agent connected to the server.

## 1. Find the tools

The verbs appear under whatever prefix your harness gives MCP tools (for
example `gbrain__recall`, `mcp__<server>__recall`, or plain `recall`). Match on
the verb name, not the prefix.

- If the tools are not directly callable, your harness may defer them. Use its
  tool-search or tool-loading mechanism (search "gbrain recall") before saying
  the brain is unavailable.
- If only some verbs are listed, call `request_tools` (when present). It
  describes the remaining tools and can widen the surface for the session.
- If no gbrain tool exists at all, tell the user the connector is not attached.
  Do not guess answers about their notes.

## 2. The verbs

All responses carry `protocol_version: 1`. Errors come with a populated `fix`
field: read it and follow it.

### Read (cheap, no LLM)

- **`recall`**: the default lookup. Params (all optional): `query` searches
  pages (budget-packed snippets); `question` ranks saved facts by relevance;
  `entity` scopes facts to one slug; `since` (ISO 8601) filters facts by event
  time; `limit` caps each arm; `budget_tokens` caps size; `source_id` picks one
  source. `query` and `entity` together run both arms. Response: `facts[]` (each
  has a `fact_id`) and `results[]` (page slug, title, chunk, provenance).
- **`entity`**: `entity(name)` returns one person/company/project card: summary,
  aliases, open threads, edges, counts. A miss returns `found: false` with
  near-miss `suggestions`, never an error. Use it for "who is X".
- **`context_pack`**: `context_pack(entities)` (comma-separated, max 8) returns
  one budget-packed bundle of cards, open threads and recent facts. Use at the
  start of a task that centers on specific people or projects, or after context
  is compacted.
- **`delta`**: `delta(since)` returns what changed since a time: pages, facts,
  thread events. Use for "what's new since I last looked".

### Read (expensive)

- **`synthesize`**: `synthesize(question, since?, until?)` makes LLM calls,
  takes seconds to minutes, and costs money. Use only when the answer needs
  evidence combined across several pages. Prefer `recall` / `entity`. It returns
  `answer`, `sources[]`, `gaps[]`, and a `cost` block. If it errors `unavailable`
  no model is configured; do not fabricate an answer.

### Write

- **`remember`**: `remember(fact, provenance, ...)` saves ONE fact.
  `provenance` is required free text (for example "user said in chat
  2026-11-04"). Set `entity` whenever the fact is about a specific person,
  company or project, otherwise entity-scoped recall will not find it. Optional:
  `kind` (event, preference, commitment, belief, fact), `ttl` ("30d", "12h" or
  an ISO timestamp; not ISO durations), `valid_from`, `visibility`
  (`world` default: readable by every connected agent; `private`).
- **`forget`**: `forget(id, reason?)` expires a fact by its `fact_id` (from
  `remember` or `recall`; never a page slug). It expires with an audit trail and
  does not delete. Re-forgetting is safe.

Facts are not pages. `remember` stores one short statement, not a note, and
these seven verbs cannot create or edit pages. For "capture my meeting with X",
save only the durable facts and commitments as separate facts, each with
`entity` set, and tell the user no note page was created. Check
`request_tools` for a page-writing tool before saying a page cannot be written.

## 3. How to use it

1. For a question about the user's own world, call `recall` first, using names
   and phrases from the question. Use `entity` for a specific person or company.
2. Answer from what comes back. Name the page slug or fact id so the user can
   verify. Do not add details the brain did not return.
3. Search may be keyword-only (the notice `degraded_recall` says so). A thin or
   empty result then means "not found with this search", not "the brain has
   nothing". Retry with alternate names, spellings and synonyms before saying so.
   Keyword search matches distinctive terms, not descriptions: a phrase like
   "people companies projects meetings" returns nothing. Search one name or one
   or two distinctive words at a time.
   Pages are filed by main subject (for example `people/`, `companies/`,
   `projects/`, `meetings/`), so slug guesses and retries should follow that.
4. Results are limited to what this connection may see. Do not claim something is
   absent from the brain, only that it was not found with this access.

## 4. Writing rules

- Write only when the user asks, or states a durable fact or preference worth
  keeping. Do not write on your own initiative.
- Never store credentials, tokens, keys, or transient task state.
- Facts default to world-readable by every agent on this brain. Use
  `visibility: "private"` for anything the user would not want other agents or
  other people with access to see, and say what you chose.
- Confirm back in one line what was saved (fact, entity, expiry).
- If a write is refused (the connection may be read-only), say so. Do not retry
  or look for a workaround.

## 5. Do not

- Do not use this skill for coding tasks, file edits, or questions about the
  current repository.
- Do not run the `gbrain` CLI locally or change server configuration. The brain
  runs on a remote host and is administered there. `forget` only expires; removing
  text outright is an owner-only action that is not available over MCP.
