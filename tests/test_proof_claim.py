import copy
import unittest

from claimcheck.proof_claim import LEVEL_NAMES, template, validate


def good_report():
    r = template()
    r["artifact"]["exists"] = True
    r["checks"].update(
        statement_faithful=True,
        no_escape_hatches=True,
        compiled=True,
        independent_recheck=True,
        aux_claims_checked=True,
        peer_reviewed=False,
    )
    r["evidence"].update(
        statement="s", escape_hatches="e", compile="c", independent="i", aux="a"
    )
    return r


class ProofClaimTest(unittest.TestCase):
    def test_full_but_unreviewed_is_level4(self):
        level, problems = validate(good_report())
        self.assertEqual(problems, [])
        self.assertEqual(level, 4)
        self.assertEqual(LEVEL_NAMES[level], "L4 已独立复核")

    def test_peer_reviewed_is_level5(self):
        r = good_report()
        r["checks"]["peer_reviewed"] = True
        level, problems = validate(r)
        self.assertEqual(problems, [])
        self.assertEqual(level, 5)

    def test_true_check_with_empty_evidence_is_invalid(self):
        r = good_report()
        r["evidence"]["compile"] = ""
        level, problems = validate(r)
        self.assertIsNone(level)
        self.assertTrue(any("evidence.compile" in p for p in problems))

    def test_false_statement_is_level0(self):
        r = good_report()
        r["checks"]["statement_faithful"] = False
        level, problems = validate(r)
        self.assertEqual(problems, [])
        self.assertEqual(level, 0)

    def test_without_compile_is_level2(self):
        r = copy.deepcopy(good_report())
        r["checks"]["compiled"] = False
        level, problems = validate(r)
        self.assertEqual(problems, [])
        self.assertEqual(level, 2)

    def test_missing_top_level_key_invalid(self):
        r = good_report()
        del r["evidence"]
        level, problems = validate(r)
        self.assertIsNone(level)
        self.assertTrue(any("missing top-level key" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
