import shutil
import unittest

from claimcheck.dual_team_crosscheck import parse_sat_result, run_z3_smt2


class DualTeamCrosscheckTest(unittest.TestCase):
    def test_parse_sat_result(self):
        self.assertEqual(parse_sat_result("unsat\n"), "unsat")
        self.assertEqual(parse_sat_result("sat\n"), "sat")
        self.assertEqual(parse_sat_result("junk\n"), "unknown")

    @unittest.skipUnless(shutil.which("z3"), "z3 not installed")
    def test_negative_control_is_sat(self):
        script = """(set-logic QF_BV)
(declare-const x (_ BitVec 8))
(assert (= (bvlshr x (_ bv2 8)) (_ bv0 8)))
(assert (not (bvuge x (_ bv4 8))))
(check-sat)
"""
        self.assertEqual(run_z3_smt2(script), "sat")


if __name__ == "__main__":
    unittest.main()


class CrosscheckFailureModesTest(unittest.TestCase):
    """2026-12-04 五问实测：空目录曾直接 FileNotFoundError traceback，须是 FAIL。"""

    def test_missing_spec_is_fail_not_traceback(self):
        import tempfile
        from pathlib import Path
        from claimcheck.dual_team_crosscheck import crosscheck
        with tempfile.TemporaryDirectory() as d:
            report = crosscheck(Path(d))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("spec.txt", report["reason"])

    def test_missing_proofs_are_fail(self):
        import tempfile
        from pathlib import Path
        from claimcheck.dual_team_crosscheck import crosscheck
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "spec").mkdir()
            (root / "spec" / "spec.txt").write_text("spec")
            report = crosscheck(root)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertFalse(report["proofs_independent"])
