# Harvest workflow (after approval)

Load this only once I have approved skills in a live session.

## Find the clone

Remote: `https://github.com/abotanicality/vault-skills.git`.

1. Look for an existing working clone: a path this agent has configured or remembers, or a folder named `vault-skills` whose `origin` is the remote above.
2. If none exists, clone it to `~/vault-skills` and tell me.
3. Never use an installed marketplace or plugin copy as the workspace.

Then run `python3 <skill>/scripts/preflight.py clone --path <clone>`. It stops if the clone is dirty or not on `main`, otherwise fetches and fast-forwards to `origin/main`. If it reports a problem, tell me and stop.

## Branch and identify

- Branch: `harvest/<agent>/<YYYY-MM-DD>`, from the fresh `main`. `<agent>` is this agent's product name plus hostname, lowercased with hyphens.

## Clean each approved skill

Run `python3 <skill>/scripts/preflight.py scan <skill dir>`. It reports `file:line:kind` for secrets, tokens, emails, and absolute home paths, never the values.

- Remove or generalise each finding (for example replace `/Users/x/...` with a relative path).
- After placing the skill in the clone, run `python3 scripts/pii_check.py` there too. It also checks real names, handles and hostnames against the vault's denylist.
- If one cannot be cleaned automatically, stop and ask me.
- Record what was changed in `SOURCE.md`, without repeating values.

## Place and write

1. Pick the best-fit existing plugin and say why. If none fits, propose a new plugin and wait for my answer.
2. Copy the cleaned skill to `plugins/<plugin>/skills/<name>/`, applying any edits agreed under "adapt".
3. Write `SOURCE.md` next to `SKILL.md`: agent, original path, date, and a short list of adaptations and cleanups.
4. Do the housekeeping in `AGENTS.md` (version bump, plugin README, marketplace entry, `python3 scripts/validate.py --write-index`). Fix every error.

## Commit, push, PR

- Each commit message ends with `Harvested-From: <agent>@<host>:<original path>`.
- Push the branch and open a PR with `gh pr create` against `main`. The description lists each skill, its source agent and path, the verdict, and the edits made.
- Report the PR link. I review and merge it.
