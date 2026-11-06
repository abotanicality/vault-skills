#!/usr/bin/env python3
"""Tests for pii_check.py. Run: python3 scripts/test_pii_check.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pii_check as pc  # noqa: E402

HASHES = {pc.digest("secretname")}


def kinds(text, local=()):
    return {kind for _, kind in pc.scan_text(text, HASHES, list(local))}


class ScanTests(unittest.TestCase):
    def test_home_paths_flagged(self):
        self.assertIn("home-path", kinds("cd /Users/" + "jdoe/code"))
        self.assertIn("home-path", kinds("cd /home/" + "jdoe/code"))
        self.assertIn("home-path", kinds("C:\\Users\\" + "jdoe\\code"))

    def test_placeholder_paths_allowed(self):
        self.assertEqual(kinds("replace /Users/x/... and /home/you/bin and ~/vault-skills"), set())

    def test_emails(self):
        self.assertIn("email", kinds("mail jdoe@" + "gmail.com"))
        self.assertEqual(kinds("a@example.com noreply@anthropic.com bot@users.noreply.github.com"), set())
        self.assertEqual(kinds("owner abotanicality@gmail.com"), set())
        self.assertIn("email", kinds("other@" + "gmail.com"))

    def test_secrets(self):
        self.assertIn("api-key", kinds("key ghp_" + "a" * 30))
        self.assertIn("api-key", kinds("key sk-" + "a" * 20))
        self.assertIn("api-key", kinds("key sk_live_" + "a" * 20))
        self.assertIn("api-key", kinds("key pk_live_" + "a" * 20))
        self.assertNotIn("api-key", kinds("a skill-versus-memory criterion"))
        self.assertIn("private-key", kinds("-----BEGIN RSA " + "PRIVATE KEY-----"))
        self.assertIn("secret-assignment", kinds("pass" + "word = hunter2hunter2"))

    def test_hashed_denylist_matches_whole_tokens_case_insensitively(self):
        self.assertIn("denylisted-term", kinds("Hello SecretName!"))
        self.assertIn("denylisted-term", kinds("github.com/secretname/repo"))
        self.assertEqual(kinds("secretnames are fine"), set())

    def test_local_plaintext_denylist(self):
        self.assertIn("local-denylisted-term", kinds("my street is Foo Road", local=["foo road"]))

    def test_findings_never_contain_values(self):
        out = list(pc.scan_text("secretname jdoe@" + "gmail.com", HASHES, []))
        self.assertTrue(all(isinstance(n, int) and isinstance(k, str) for n, k in out))


if __name__ == "__main__":
    unittest.main()
