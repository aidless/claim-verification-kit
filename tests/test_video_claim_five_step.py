import unittest

from claimcheck.video_five_step import (
    aweme_id_from_location,
    extract_claims,
    ledger_skeleton,
    make_worksheet,
    split_ratio,
)


class VideoClaimFiveStepTest(unittest.TestCase):
    def test_aweme_id_from_location(self):
        location = (
            "https://www.iesdouyin.com/share/video/7711664311705308458/"
            "?region=CN&mid=7711664311705308458"
        )
        self.assertEqual(aweme_id_from_location(location), "7711664311705308458")

    def test_extract_claims_picks_ratio_sentence(self):
        transcript = (
            "0.00 模拟成本能降到原来十分之一。\n"
            "7.32 前提是,算法的足够高效,才能在早期硬件上跑。\n"
            "10.78 能把未来的模拟成本,最多降到原来的约十分之一。\n"
            "17.52 评论扣智能体,或人类?\n"
        )
        claims = extract_claims(transcript)
        self.assertEqual(len(claims), 2)
        self.assertIn("十分之一", claims[0])

    def test_split_ratio_reports_factor_and_saving(self):
        factor, saved_pct = split_ratio(5650, 4338)
        self.assertAlmostEqual(factor, 1.3024, places=3)
        self.assertAlmostEqual(saved_pct, 23.23, places=1)
        self.assertEqual(split_ratio(10, 1), (10.0, 90.0))

    def test_worksheet_has_five_steps_and_evidence_slots(self):
        sheet = make_worksheet("7711664311705308458", ["成本降十分之一"])
        for heading in ("步骤1", "步骤2", "步骤3", "步骤4", "步骤5"):
            self.assertIn(heading, sheet)
        self.assertIn("7711664311705308458", sheet)
        self.assertIn("成本降十分之一", sheet)
        self.assertIn("一手来源URL", sheet)
        self.assertIn("boundary", sheet)

    def test_ledger_skeleton_is_pending_with_unresolved(self):
        entry = ledger_skeleton("成本降十分之一")
        self.assertEqual(entry["verdict"], "pending")
        self.assertTrue(entry["unresolved"])
        self.assertIn("boundary", entry)
        self.assertEqual(entry["as_of"], "unknown")
        self.assertTrue(entry["as_of_unknown_reason"])


if __name__ == "__main__":
    unittest.main()
