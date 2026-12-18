import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).with_name("sweepdiff.py")


class SweepDiffTests(unittest.TestCase):
    def compare(self, baseline, candidate, *options):
        with tempfile.TemporaryDirectory() as tmp:
            files = [pathlib.Path(tmp) / name for name in ("base.csv", "new.csv")]
            for path, contents in zip(files, (baseline, candidate)):
                path.write_text(contents, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPT), *map(str, files), "--key", "corner",
                 "--key", "temp", "--value", "v", *options],
                capture_output=True, text=True,
            )

    def test_reordered_compound_keys_and_bom(self):
        r = self.compare("\ufeffcorner,temp,v\nTT,25,1.0\nSS,125,1.1\n",
                         "corner,temp,v\nSS,125,1.10\nTT,25,1\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("PASS", r.stdout)

    def test_absolute_tolerance_includes_boundary(self):
        r = self.compare("corner,temp,v\nTT,25,0\n", "corner,temp,v\nTT,25,1e-6\n",
                         "--abs-tol", "1e-6")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_relative_limit_is_baseline_referenced(self):
        r = self.compare("corner,temp,v\nTT,25,-100\n", "corner,temp,v\nTT,25,-111\n",
                         "--rel-tol", "0.1")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("TT", r.stdout)
        self.assertIn("out of tolerance: 1", r.stdout)

    def test_missing_and_extra_conditions_fail(self):
        r = self.compare("corner,temp,v\nTT,25,1\n", "corner,temp,v\nSS,25,1\n")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("missing: 1", r.stdout)
        self.assertIn("extra: 1", r.stdout)

    def test_duplicate_condition_is_invalid(self):
        r = self.compare("corner,temp,v\nTT,25,1\nTT,25,2\n", "corner,temp,v\nTT,25,1\n")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("duplicate key", r.stderr)

    def test_nonfinite_value_is_invalid(self):
        r = self.compare("corner,temp,v\nTT,25,NaN\n", "corner,temp,v\nTT,25,1\n")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("finite", r.stderr)

    def test_malformed_row_is_invalid(self):
        r = self.compare("corner,temp,v\nTT,25,1,extra\n", "corner,temp,v\nTT,25,1\n")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("expected 3", r.stderr)

    def test_negative_tolerance_is_invalid(self):
        r = self.compare("corner,temp,v\nTT,25,1\n", "corner,temp,v\nTT,25,1\n",
                         "--abs-tol", "-0.01")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("nonnegative", r.stderr)

    def test_report_limit_does_not_change_result(self):
        r = self.compare("corner,temp,v\nTT,25,1\nTT,26,1\n",
                         "corner,temp,v\nTT,25,2\nTT,26,2\n", "--limit", "0")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("out of tolerance: 2", r.stdout)
        self.assertIn("2 additional differences omitted", r.stdout)


if __name__ == "__main__":
    unittest.main()
