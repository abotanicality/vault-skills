---
name: harvest-skills
description: "Use when asked to review this agent's custom skills for the vault, or on a scheduled harvest run. Finds skills I customised on this agent that vault-skills lacks, proposes a curated add/adapt/skip list, and after my approval adds them through a PR. Works in the main agent; spawns no sub-agents. To write or improve a skill from a session, use distill-skill."
---

# Harvest skills

Share the skills that tailor this agent to me with my other agents, by adding them to `vault-skills`.

## Guardrail

A candidate moves through these states, in order:

`discovered` → `classified` → `approved` or `declined` → `cleaned` → `staged` → `PR opened`

- A **scheduled or unattended run stops at `classified`.** It prints the curated list and nothing else. It does not clone, write, branch, or push.
- Only a live reply from me ("approve", "add X") moves a candidate to `approved`. Never infer approval.
- Do not scan for secrets or clean anything before approval.

## 1. Discover

1. Work out where this agent keeps skills and plugins: user-level folders, project-level folders, and plugins installed from a local path.
2. Treat as custom only skills in those places. Exclude built-in or bundled skills and anything installed from a third-party marketplace. If a skill's origin is unclear, list it under "Unsure" and ask.
3. Locate the vault clone (see [workflow.md](workflow.md), "Find the clone"), then run:

```bash
python3 <this skill>/scripts/preflight.py candidates --vault <clone> --root <skills dir> [--root <another>]
```

It reports each skill as `new`, `changed` (same name as a vault skill, different content), `in-vault` (identical), or `declined` (same content as a declined record). Drop `in-vault` and `declined`.

## 2. Classify

For each remaining skill, read it and give one verdict with a one-line reason:

- **add**: portable and general, no overlap with a vault skill.
- **adapt**: useful, but needs edits first (agent-specific tool names, paths, overlap to merge). Say what.
- **skip**: agent-specific, personal-only, or duplicates a vault skill. Anything tied to one agent's tools or machine defaults to skip.

Print the list as a table: name, source path, verdict, reason, and suggested plugin. Then ask which to approve. End there unless I am live.

## 3. After approval

Follow [workflow.md](workflow.md). In short: ready the clone, branch `harvest/<agent>/<date>`, clean each approved skill, place it in the best-fit plugin, write `SOURCE.md`, follow `AGENTS.md`, push, open a PR.

For each skill I decline, write `plugins/wilco-curate/declined/<name>.md` in the same PR (`preflight.py hash <skill dir>` gives the hash).

## Rules

- Read `AGENTS.md` in the clone and follow it. Do not restate its rules here.
- Never push to `main`.
- If a step is blocked (no push access, no `gh`, dirty clone), say exactly what blocked it. Write nothing as a workaround.
- Never print secret values, only file and line.
