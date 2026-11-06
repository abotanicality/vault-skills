#!/usr/bin/env python3
"""Block personal data from entering the vault. Prints file:line:kind, never the matched value.

Usage:
    python3 scripts/pii_check.py                 # every tracked and untracked-not-ignored file
    python3 scripts/pii_check.py --staged        # staged content only (pre-commit hook)
    python3 scripts/pii_check.py --message FILE  # a commit message file (commit-msg hook)
    python3 scripts/pii_check.py --history       # authors, committers, messages of commits reachable from HEAD
    python3 scripts/pii_check.py --history-all   # same, across every branch and tag (audit before going public)
    python3 scripts/pii_check.py --hash TERM     # print the denylist hash for TERM

Checks:
  * home-directory paths, emails, API keys, bearer tokens, private keys
  * a hashed denylist of personal tokens (scripts/pii-denylist.sha256)
  * an optional untracked plaintext denylist (.pii-denylist, one term per line)
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HASHLIST = ROOT / "scripts" / "pii-denylist.sha256"
LOCALLIST = ROOT / ".pii-denylist"

PLACEHOLDERS = {"x", "you", "me", "name", "user", "username", "your-name", "yourname",
                "example", "foo", "bar", "$user", "~", "runner", "root"}
ALLOWED_EMAIL_DOMAINS = ("example.com", "example.org", "anthropic.com", "users.noreply.github.com")
ALLOWED_EMAILS = {"noreply@github.com", "abotanicality@gmail.com"}

HOME_PATH = re.compile(r"(?:/Users/|/home/|[A-Za-z]:\\Users\\)([A-Za-z0-9._$~-]+)")
EMAIL = re.compile(r"\b[\w.+-]+@([\w-]+(?:\.[\w-]+)+)\b")
SECRETS = {
    "api-key": re.compile(r"\b(?:(?:sk|pk)[-_]|ghp|gho|ghs|github_pat|xox[abp]|AKIA)[-_A-Za-z0-9]{16,}"),
    "bearer-token": re.compile(r"(?i)bearer\s+[A-Za-z0-9._~+/=-]{20,}"),
    "secret-assignment": re.compile(r"(?i)\b(?:api[_-]?key|secret|token|password|passwd)\b\s*[:=]\s*['\"]?[A-Za-z0-9/+_=.-]{12,}"),
    "private-key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}
TOKEN_RUNS = (re.compile(r"[A-Za-z0-9_-]+"), re.compile(r"[A-Za-z0-9]+"))
# Files that legitimately hold hashes or detection regexes, not personal data.
SKIP_FILES = {"scripts/pii-denylist.sha256"}


def digest(term):
    return hashlib.sha256(term.strip().lower().encode()).hexdigest()


def load_hashes():
    if not HASHLIST.exists():
        return set()
    return {line.split("#")[0].strip() for line in HASHLIST.read_text().splitlines()
            if line.split("#")[0].strip() and not line.lstrip().startswith("#")}


def load_local_terms():
    if not LOCALLIST.exists():
        return []
    return [t.strip().lower() for t in LOCALLIST.read_text().splitlines()
            if t.strip() and not t.lstrip().startswith("#")]


def scan_text(text, hashes, local_terms):
    """Yield (line_number, kind) for each finding in text."""
    for number, line in enumerate(text.splitlines(), 1):
        for match in HOME_PATH.finditer(line):
            if match.group(1).lower() not in PLACEHOLDERS:
                yield number, "home-path"
        for match in EMAIL.finditer(line):
            domain = match.group(1).lower()
            if match.group(0).lower() in ALLOWED_EMAILS or domain.endswith(ALLOWED_EMAIL_DOMAINS):
                continue
            yield number, "email"
        for kind, pattern in SECRETS.items():
            if pattern.search(line):
                yield number, kind
        lowered = line.lower()
        tokens = {m.group(0).lower() for rx in TOKEN_RUNS for m in rx.finditer(line)}
        if any(digest(t) in hashes for t in tokens):
            yield number, "denylisted-term"
        if any(term in lowered for term in local_terms):
            yield number, "local-denylisted-term"


def git(*args, text=True):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=text, check=True).stdout


def is_binary(data):
    return b"\0" in data[:8192]


def scan_files(staged):
    hashes, local = load_hashes(), load_local_terms()
    if staged:
        names = [n for n in git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z").split("\0") if n]
    else:
        names = [n for n in git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0") if n]
    findings = []
    for name in names:
        if name in SKIP_FILES:
            continue
        for number, kind in scan_text(name, hashes, local):  # the path itself
            findings.append(f"{name}:path:{kind}")
        if staged:
            data = subprocess.run(["git", "-C", str(ROOT), "show", f":{name}"], capture_output=True).stdout
        else:
            path = ROOT / name
            if not path.is_file():
                continue
            data = path.read_bytes()
        if is_binary(data):
            continue
        for number, kind in scan_text(data.decode("utf-8", "replace"), hashes, local):
            findings.append(f"{name}:{number}:{kind}")
    return findings


def scan_message(path):
    hashes, local = load_hashes(), load_local_terms()
    lines = [l for l in Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
             if not l.startswith("#")]
    return [f"commit-message:{n}:{k}" for n, k in scan_text("\n".join(lines), hashes, local)]


def scan_history(everything=False):
    hashes, local = load_hashes(), load_local_terms()
    findings = []
    log = git("log", *(["--all"] if everything else []), "--format=%H%x1f%an%x1f%ae%x1f%cn%x1f%ce%x1f%B%x1e")
    for record in log.split("\x1e"):
        record = record.strip("\n")
        if not record:
            continue
        sha, an, ae, cn, ce, body = record.split("\x1f", 5)
        for label, value in (("author-name", an), ("author-email", ae), ("committer-name", cn),
                             ("committer-email", ce), ("message", body)):
            for _, kind in scan_text(value, hashes, local):
                findings.append(f"commit {sha[:8]}:{label}:{kind}")
    return findings


def main(argv):
    if argv[:1] == ["--hash"] and len(argv) == 2:
        print(digest(argv[1]))
        return 0
    if argv[:1] == ["--message"] and len(argv) == 2:
        findings = scan_message(argv[1])
    elif argv in (["--history"], ["--history-all"]):
        findings = scan_history(everything=argv == ["--history-all"])
    elif argv in ([], ["--staged"]):
        findings = scan_files(staged=argv == ["--staged"])
    else:
        print(__doc__)
        return 2
    for item in findings:
        print(f"pii: {item}")
    if findings:
        print(f"FAILED: {len(findings)} personal-data finding(s). Remove or generalise them "
              "(values are never printed). Use placeholders like /Users/you or you@example.com.")
        return 1
    print("OK: no personal data found")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
