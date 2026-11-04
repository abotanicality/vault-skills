# Skill-writing practices

Apply these when drafting. The hard rules (names, 500-line limit, description limits, personal data, versioning) are in `AGENTS.md` in the vault clone; `scripts/validate.py` enforces them. Do not restate them in a skill.

## Content

- Write imperatives with the reason attached ("run X before Y, because Z"). A bare rule is followed worse than a justified one.
- Keep only what the agent would get wrong without the skill. Delete what it already does by default.
- Generalise from the session. State the rule, not the story: no "in this session", no names, no pasted output.
- Prefer one concrete example over a paragraph of description. Use placeholders such as `<vault>` and `you@example.com`.
- Give a "Use when" and a "Not when" case, so the skill does not load on near misses.

## Structure

- Put the core rules in `SKILL.md`. Move long reference into sibling files and link them, so they load only when needed.
- Add a script only if the step must be exact and repeatable. Otherwise prose is enough.
- One skill, one job. If a lesson spans two jobs, propose two skills.
- Do not make a skill spawn sub-agents unless its purpose requires it; if it does, say so in the description.

## Editing an existing skill

- Make the smallest change that encodes the lesson. Do not restructure what works.
- Check that the new rule does not contradict an existing one; resolve the conflict in the diff.
- Bump the version, since users only receive changes when it changes.
