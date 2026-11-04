#!/usr/bin/env python3
"""Mechanical checks for harvest-skills. Prints JSON; never prints secret values.

Usage:
    preflight.py candidates --vault CLONE --root DIR [--root DIR ...]
    preflight.py clone --path CLONE
    preflight.py scan SKILL_DIR
    preflight.py hash SKILL_DIR
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

REMOTE_HINT = "vault-skills"
SKIP_PARTS = {".git", "__pycache__", ".DS_Store"}
SECRET_PATTERNS = {
    "api-key": re.compile(r"\b(sk|pk|ghp|gho|xox[abp]|AKIA)[-_A-Za-z0-9]{16,}"),
    "bearer-token": re.compile(r"(?i)bearer\s+[A-Za-z0-9._~+/=-]{20,}"),
    "assignment": re.compile(r"(?i)\b(api[_-]?key|secret|token|password|passwd)\b\s*[:=]\s*['\"]?[^\s'\"]{8,}"),
    "private-key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "email": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    "home-path": re.compile(r"(/Users/[^/\s]+|/home/[^/\s]+|C:\\Users\\[^\\\s]+)"),
}


def skill_files(skill_dir):
    return sorted(p for p in skill_dir.rglob("*")
                  if p.is_file() and not SKIP_PARTS & set(p.relative_to(skill_dir).parts))


def content_hash(skill_dir):
    digest = hashlib.sha256()
    for path in skill_files(skill_dir):
        digest.update(str(path.relative_to(skill_dir)).encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def vault_skills(vault):
    found = {}
    for skill_file in (vault / "plugins").glob("*/skills/*/SKILL.md"):
        found[skill_file.parent.name] = content_hash(skill_file.parent)
    return found


def declined_hashes(vault):
    found = {}
    for record in (vault / "plugins" / "wilco-curate" / "declined").glob("*.md"):
        match = re.search(r"^hash:\s*([0-9a-f]{64})", record.read_text(encoding="utf-8"), re.M)
        if match:
            found[record.stem] = match.group(1)
    return found


def cmd_candidates(args):
    vault = Path(args.vault).expanduser()
    in_vault, declined = vault_skills(vault), declined_hashes(vault)
    out = []
    for root in args.root:
        for skill_file in sorted(Path(root).expanduser().glob("*/SKILL.md")):
            name, digest = skill_file.parent.name, content_hash(skill_file.parent)
            if declined.get(name) == digest:
                status = "declined"
            elif name in in_vault:
                status = "in-vault" if in_vault[name] == digest else "changed"
            else:
                status = "new"
            out.append({"name": name, "path": str(skill_file.parent), "hash": digest, "status": status})
    return {"candidates": out}


def git(clone, *argv):
    return subprocess.run(["git", "-C", str(clone), *argv], capture_output=True, text=True)


def cmd_clone(args):
    clone = Path(args.path).expanduser()
    if not (clone / ".git").exists():
        return {"ok": False, "problem": f"{clone} is not a git clone"}
    remote = git(clone, "remote", "get-url", "origin").stdout.strip()
    if REMOTE_HINT not in remote:
        return {"ok": False, "problem": f"origin is '{remote}', expected the vault-skills remote"}
    if git(clone, "status", "--porcelain").stdout.strip():
        return {"ok": False, "problem": "clone has uncommitted changes"}
    branch = git(clone, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if branch != "main":
        return {"ok": False, "problem": f"clone is on '{branch}', expected main"}
    pulled = git(clone, "pull", "--ff-only", "origin", "main")
    if pulled.returncode:
        return {"ok": False, "problem": "fast-forward failed: " + pulled.stderr.strip()}
    return {"ok": True, "head": git(clone, "rev-parse", "--short", "HEAD").stdout.strip()}


def cmd_scan(args):
    skill_dir = Path(args.skill_dir).expanduser()
    findings = []
    for path in skill_files(skill_dir):
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            findings.append({"file": str(path.relative_to(skill_dir)), "line": 0, "kind": "binary-file"})
            continue
        for number, line in enumerate(lines, 1):
            for kind, pattern in SECRET_PATTERNS.items():
                if pattern.search(line):
                    findings.append({"file": str(path.relative_to(skill_dir)), "line": number, "kind": kind})
    return {"clean": not findings, "findings": findings}


def cmd_hash(args):
    return {"hash": content_hash(Path(args.skill_dir).expanduser())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    cand = sub.add_parser("candidates")
    cand.add_argument("--vault", required=True)
    cand.add_argument("--root", action="append", required=True)
    cand.set_defaults(run=cmd_candidates)
    clone = sub.add_parser("clone")
    clone.add_argument("--path", required=True)
    clone.set_defaults(run=cmd_clone)
    scan = sub.add_parser("scan")
    scan.add_argument("skill_dir")
    scan.set_defaults(run=cmd_scan)
    digest = sub.add_parser("hash")
    digest.add_argument("skill_dir")
    digest.set_defaults(run=cmd_hash)
    args = parser.parse_args()
    result = args.run(args)
    print(json.dumps(result, indent=2))
    return 0 if result.get("ok", True) else 1


if __name__ == "__main__":
    sys.exit(main())
