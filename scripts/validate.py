#!/usr/bin/env python3
"""Check the vault's marketplace, plugins, and skills against the rules in AGENTS.md.

Usage:
    python3 scripts/validate.py                 # check only
    python3 scripts/validate.py --write-index   # also regenerate the README index
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
CODEX_MARKETPLACE = ROOT / ".agents" / "plugins" / "marketplace.json"
README = ROOT / "README.md"
INDEX_START = "<!-- index:start -->"
INDEX_END = "<!-- index:end -->"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_NAME = 64
MAX_DESCRIPTION = 1024
MAX_SKILL_LINES = 500
PLUGIN_REQUIRED = ("name", "description", "version", "author")


def parse_frontmatter(text):
    """Return (fields, None) or (None, error). Handles plain, quoted and folded values."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, "first line must be '---'"
    if "---" not in lines[1:]:
        return None, "frontmatter is not closed with '---'"
    end = lines.index("---", 1)
    body = lines[1:end]
    fields = {}
    i = 0
    while i < len(body):
        match = re.match(r"^([A-Za-z][A-Za-z_-]*):\s*(.*)$", body[i])
        if not match:
            i += 1
            continue
        key, value = match.group(1), match.group(2).strip()
        i += 1
        if value in (">", "|", ">-", "|-", ""):
            parts = []
            while i < len(body) and body[i][:1] in (" ", "\t"):
                parts.append(body[i].strip())
                i += 1
            fields[key] = " ".join(parts)
        else:
            fields[key] = value.strip('"').strip("'")
    return fields, None


def check_skill(skill_file, errors, warnings):
    """Check one SKILL.md. Return (name, description) when it is readable, else None."""
    rel = skill_file.relative_to(ROOT)
    text = skill_file.read_text(encoding="utf-8")
    fields, problem = parse_frontmatter(text)
    if problem:
        errors.append(f"{rel}: {problem}")
        return None
    name = fields.get("name", "")
    description = fields.get("description", "")
    if name != skill_file.parent.name:
        errors.append(f"{rel}: name '{name}' must match the folder name '{skill_file.parent.name}'")
    if not NAME_RE.match(name) or len(name) > MAX_NAME:
        errors.append(f"{rel}: name must be lowercase letters, digits and single hyphens, at most {MAX_NAME} characters")
    if not description:
        errors.append(f"{rel}: description is required")
    elif len(description) > MAX_DESCRIPTION:
        errors.append(f"{rel}: description is {len(description)} characters, limit is {MAX_DESCRIPTION}")
    elif not re.match(r"^Use\b", description):
        warnings.append(f"{rel}: description should start with 'Use'")
    line_count = len(text.splitlines())
    if line_count > MAX_SKILL_LINES:
        errors.append(f"{rel}: {line_count} lines, limit is {MAX_SKILL_LINES}; move detail into a sibling file")
    return name, description


def load_json(path, errors):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{path.relative_to(ROOT)}: {exc}")
        return None


def check_plugin(plugin_dir, errors, warnings):
    """Check one plugin folder. Return the list of (skill, description) it contains."""
    rel = plugin_dir.relative_to(ROOT)
    manifest = load_json(plugin_dir / ".claude-plugin" / "plugin.json", errors)
    if manifest is not None:
        for key in PLUGIN_REQUIRED:
            if not manifest.get(key):
                errors.append(f"{rel}/.claude-plugin/plugin.json: '{key}' is required")
        if manifest.get("name") != plugin_dir.name:
            errors.append(f"{rel}: plugin.json name '{manifest.get('name')}' must match the folder name")
    codex_path = plugin_dir / ".codex-plugin" / "plugin.json"
    if not codex_path.exists():
        errors.append(f"{rel}: missing .codex-plugin/plugin.json, so Codex installs the skills individually")
    else:
        codex = load_json(codex_path, errors)
        if codex is not None and manifest is not None:
            for key in ("name", "version", "description"):
                if codex.get(key) != manifest.get(key):
                    errors.append(f"{rel}/.codex-plugin/plugin.json: '{key}' must match .claude-plugin/plugin.json")
            if codex.get("skills") != "./skills/":
                errors.append(f"{rel}/.codex-plugin/plugin.json: 'skills' must be \"./skills/\"")
    if not (plugin_dir / "README.md").exists():
        warnings.append(f"{rel}: no README.md")
    skills = []
    for skill_file in sorted((plugin_dir / "skills").glob("*/SKILL.md")):
        result = check_skill(skill_file, errors, warnings)
        if result:
            skills.append(result)
    if not skills:
        warnings.append(f"{rel}: no skills found under skills/")
    return skills


def check_marketplace(errors):
    """Check that marketplace.json lists exactly the plugin folders on disk."""
    catalog = load_json(MARKETPLACE, errors)
    if catalog is None:
        return set()
    for key in ("name", "owner", "plugins"):
        if not catalog.get(key):
            errors.append(f".claude-plugin/marketplace.json: '{key}' is required")
    listed = set()
    for entry in catalog.get("plugins", []):
        entry_name = entry.get("name", "")
        source = entry.get("source", "")
        if not entry_name or not source:
            errors.append(f"marketplace entry needs 'name' and 'source': {entry}")
            continue
        if not isinstance(source, str) or not source.startswith("./") or ".." in source:
            errors.append(f"marketplace entry '{entry_name}': source must be a relative path like ./plugins/<name>")
            continue
        plugin_dir = (ROOT / source).resolve()
        if not plugin_dir.is_dir():
            errors.append(f"marketplace entry '{entry_name}': source {source} does not exist")
            continue
        if plugin_dir.name != entry_name:
            errors.append(f"marketplace entry '{entry_name}': folder name must match the entry name")
        listed.add(plugin_dir.name)
    return listed


def check_codex_marketplace(listed, errors):
    """Check that the Codex marketplace lists the same plugins as the Claude one."""
    catalog = load_json(CODEX_MARKETPLACE, errors)
    if catalog is None:
        return
    if not catalog.get("name"):
        errors.append(".agents/plugins/marketplace.json: 'name' is required")
    codex_listed = set()
    for entry in catalog.get("plugins", []):
        name = entry.get("name", "")
        source = entry.get("source") or {}
        path = source.get("path", "") if isinstance(source, dict) else ""
        if source.get("source") != "local" or not path.startswith("./") or ".." in path:
            errors.append(f"codex marketplace entry '{name}': source must be {{\"source\": \"local\", \"path\": \"./plugins/<name>\"}}")
            continue
        if not (ROOT / path).is_dir() or Path(path).name != name:
            errors.append(f"codex marketplace entry '{name}': path {path} must be the plugin folder")
            continue
        codex_listed.add(name)
    for name in sorted(listed ^ codex_listed):
        errors.append(f"plugin '{name}' is listed in only one of the Claude and Codex marketplaces")


def write_index(index_rows, errors):
    text = README.read_text(encoding="utf-8")
    if INDEX_START not in text or INDEX_END not in text:
        errors.append(f"README.md: add {INDEX_START} and {INDEX_END} markers to generate the index")
        return
    table = ["| Plugin | Skill | Use it when |", "| --- | --- | --- |"]
    for plugin, skill, description in index_rows:
        summary = description if len(description) <= 140 else description[:137].rstrip() + "..."
        table.append(f"| `{plugin}` | `{skill}` | {summary} |")
    head, rest = text.split(INDEX_START, 1)
    _, tail = rest.split(INDEX_END, 1)
    README.write_text(head + INDEX_START + "\n" + "\n".join(table) + "\n" + INDEX_END + tail, encoding="utf-8")


def run_claude_validate(errors):
    """Run the official validator when the claude CLI is installed."""
    if not shutil.which("claude"):
        print("note: claude CLI not found, skipping 'claude plugin validate'")
        return
    result = subprocess.run(["claude", "plugin", "validate", str(ROOT)], capture_output=True, text=True)
    if result.returncode != 0:
        errors.append("claude plugin validate failed:\n" + (result.stdout + result.stderr).strip())


def run_pii_check(errors):
    """Fail on personal data in any tracked or unignored file."""
    result = subprocess.run([sys.executable, str(ROOT / "scripts" / "pii_check.py")], capture_output=True, text=True)
    if result.returncode != 0:
        errors.append("personal data found:\n" + result.stdout.strip())


def main():
    errors, warnings = [], []
    run_pii_check(errors)
    listed = check_marketplace(errors)
    plugin_dirs = sorted(p.parent.parent for p in (ROOT / "plugins").glob("*/.claude-plugin/plugin.json"))
    check_codex_marketplace(listed, errors)
    unlisted = {p.name for p in plugin_dirs} - listed
    for name in sorted(unlisted):
        errors.append(f"plugins/{name} is not listed in .claude-plugin/marketplace.json")
    index_rows = []
    skill_count = 0
    for plugin_dir in plugin_dirs:
        for skill, description in check_plugin(plugin_dir, errors, warnings):
            index_rows.append((plugin_dir.name, skill, description))
            skill_count += 1
    run_claude_validate(errors)
    if "--write-index" in sys.argv and not errors:
        write_index(index_rows, errors)
    for line in warnings:
        print(f"warning: {line}")
    for line in errors:
        print(f"error: {line}")
    if errors:
        print(f"FAILED: {len(errors)} error(s)")
        return 1
    print(f"OK: {len(plugin_dirs)} plugin(s), {skill_count} skill(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
