import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from claimcheck.claim_ledger import validate_entries


class ClaimLedgerTest(unittest.TestCase):
    def setUp(self):
        self.entry = {
            "assertion": "成本降十分之一",
            "subject": "video-claim/abc123",
            "predicate": "cost-ratio",
            "object": "11.8x -> 1x",
            "boundary": "聚变惯性约束模拟",
            "scope": "2026-11-26",
            "verdict": "pending",
            "as_of": "unknown",
            "as_of_unknown_reason": "待取一手来源发布日期",
            "source": "video-share",
            "unresolved": "缺一手来源与倍率口径",
            "evidence": [],
            "fingerprint": "abc123",
        }

    def test_pending_entry_passes(self):
        self.assertEqual(validate_entries([self.entry]), [])

    def test_non_pending_without_source_fails(self):
        bad = dict(self.entry, verdict="verified", source="", as_of="2026-11-26")
        problems = validate_entries([bad])
        self.assertTrue(any("source" in p for p in problems))

    def test_verified_entry_with_source_passes(self):
        ok = dict(self.entry, verdict="verified", source="arxiv:2401.00001",
                  as_of="2026-11-26", as_of_unknown_reason="")
        self.assertEqual(validate_entries([ok]), [])

    def test_top_level_object_fails(self):
        problems = validate_entries({"assertion": "x"})
        self.assertTrue(any("array" in p for p in problems))

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as td:
            good = Path(td) / "good.json"
            bad = Path(td) / "bad.json"
            good.write_text(json.dumps([self.entry], ensure_ascii=False), encoding="utf-8")
            bad.write_text(json.dumps({}, ensure_ascii=False), encoding="utf-8")
            ok = subprocess.run(
                [sys.executable, "-m", "claimcheck.claim_ledger", str(good)],
                capture_output=True,
                text=True,
            )
            ng = subprocess.run(
                [sys.executable, "-m", "claimcheck.claim_ledger", str(bad)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(ok.returncode, 0)
            self.assertEqual(ng.returncode, 1)
            self.assertIn("OK:", ok.stdout)
            self.assertIn("FAIL:", ng.stdout)


if __name__ == "__main__":
    unittest.main()


def test_duplicate_fingerprint_is_reported():
    base = {
        "assertion": "x", "subject": "s", "predicate": "p", "object": "o",
        "boundary": "b", "scope": "sc", "verdict": "pending", "as_of": "unknown",
        "source": "src", "unresolved": "", "evidence": [], "fingerprint": "dup123",
    }
    problems = validate_entries([dict(base), dict(base)])
    assert any("duplicates $[0]" in problem for problem in problems)
