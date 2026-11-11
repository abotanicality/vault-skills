#!/usr/bin/env python3
"""Stop hook for Claude Code: asks the agent to rewrite a reply that breaks hard writing rules.

Reads the hook JSON on stdin. Checks the last assistant message outside code
blocks for em dashes and a few stock phrases. On a hit it prints a block
decision, so the agent rewrites the reply once. It never blocks twice in a row.
"""
import json
import re
import sys

BANNED = [
    "—",
    "i hope this helps",
    "great question",
    "it is important to note",
    "it's important to note",
    "in order to",
    "delve",
]


def last_assistant_text(data):
    text = data.get("last_assistant_message")
    if isinstance(text, str) and text:
        return text
    path = data.get("transcript_path")
    if not path:
        return ""
    last = ""
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                msg = row.get("message") or {}
                if msg.get("role") != "assistant":
                    continue
                content = msg.get("content")
                if isinstance(content, str):
                    parts = [content]
                else:
                    parts = [c.get("text", "") for c in content or [] if c.get("type") == "text"]
                joined = "\n".join(p for p in parts if p)
                if joined:
                    last = joined
    except OSError:
        return ""
    return last


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    if data.get("stop_hook_active"):
        return 0
    text = last_assistant_text(data)
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", "", text)
    lower = text.lower()
    hits = [b for b in BANNED if b in lower]
    if not hits:
        return 0
    shown = ["em dash" if h == "—" else repr(h) for h in hits]
    reason = (
        "Your last reply breaks my writing rules: " + ", ".join(shown)
        + ". Rewrite it without them, keeping the same content."
    )
    print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
