# wilco-curate

Skills for keeping the vault current.

| Skill | Covers |
|---|---|
| `harvest-skills` | Review an agent's custom skills, propose a curated list, and after approval add them to the vault through a PR |
| `distill-skill` | Review the current session and, after approval, create a new skill or improve an existing one in a vault clone |

## Layout

`declined/<skill-name>.md` holds one record per skill I declined to add (content hash, date, agent, reason), so `harvest-skills` stops proposing it until its content changes. One file per skill keeps agents from editing the same file.

## Source

Both skills here are my own. `harvest-skills` collects skills that already exist on an agent; `distill-skill` writes or improves one from a session.
