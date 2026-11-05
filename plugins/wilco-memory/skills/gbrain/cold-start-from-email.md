# Cold start: filling the brain from email and calendar

Load this only when the user explicitly asks to fill or bootstrap the brain from
their data ("import my email", "fill my brain from my calendar", "cold start").
Do not start it from a vague "get started" or "now what?".

This is the server's `cold-start` skill, reduced to what an MCP-only agent can
and should do. The full skill assumes the `gbrain` CLI on the brain host and
sequences several sources. Email and calendar are the heavy, sensitive part.

## What it does

It turns an empty brain into a useful one by importing existing data: markdown
notes, contacts, about 90 days of calendar, recent Gmail threads, chat exports.
The result is many new people, company and meeting pages.

## What you do and do not do

1. **Ask first, one source at a time.** Before each source, say what will be
   imported, roughly how much, whether any step costs money (model calls or paid
   enrichment), and that everything lands in a brain every connected agent can
   read. Wait for a yes per source. The user can stop after any source.
2. **Never hold credentials.** Do not ask the user to paste a Google password,
   OAuth token or API key into chat, and do not enter one yourself. Two safe
   routes keep the secret away from the agent:
   - the server's own Google connector, set up by the user on the brain host
     (`gbrain google setup`), which keeps tokens in its local vault; or
   - an offline export: Google Takeout, giving a contacts CSV, a calendar ICS
     and a Gmail mbox.
3. **You cannot run the import from an MCP-only session.** It needs the CLI on
   the brain host. Explain the two routes, give the user the exact command to
   run there, and stop. Do not try to work around this by reading mail through
   some other tool and writing it into the brain page by page.
4. **Suggested order if they go ahead:** existing markdown notes, contacts,
   calendar, recent email, then chat exports. Each step is useful alone.
5. **After the user says the import is done**, review it: call `delta` with the
   time the import began to list new pages and facts, spot-check a few with
   `get_page`, and report counts by type. Ask whether to exclude anything
   sensitive (a label, a sender, a thread) and tidy it with the destructive-change
   rule in `SKILL.md` §8.

## Cautions

- Email imports pull in private threads about other people. Say so before the
  user starts.
- Do not enrich the new people pages in bulk afterward. Follow the batch rule in
  [enrich-people-companies.md](enrich-people-companies.md): a few first, then
  ask.
