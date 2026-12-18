import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).with_name("wave_edges.py")

class WaveEdgesTests(unittest.TestCase):
    def run_cli(self, csv, threshold="0.5"):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.csv"
            path.write_text(csv, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(CLI), str(path), "--time", "t",
                 "--signal", "v", "--threshold", threshold],
                capture_output=True, text=True,
            )

    def test_interpolation_and_frequency(self):
        result = self.run_cli("t,v\n0,0\n1,1\n2,0\n3,1\n4,0\n6,1\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output["rising_edges_s"], [0.5, 2.5, 5.0])
        self.assertEqual(output["periods_s"], [2.0, 2.5])
        self.assertAlmostEqual(output["mean_frequency_hz"], 2/4.5)

    def test_exact_threshold_plateau_not_duplicated(self):
        result = self.run_cli("t,v\n0,0.5\n1,0.5\n2,0\n3,0.5\n4,0.5\n5,1\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output["rising_edges_s"], [3.0])
        self.assertIsNone(output["mean_frequency_hz"])

    def test_two_edges_only_yield_one_cycle(self):
        result = self.run_cli("t,v\n0,0\n1,1\n2,0\n3,1\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output["cycle_frequencies_hz"], [0.5])
        self.assertIsNone(output["mean_frequency_hz"])

    def test_threshold_touch_does_not_count(self):
        result = self.run_cli("t,v\n0,0\n1,0.5\n2,0\n3,0.5\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["rising_edges_s"], [])

    def test_invalid_data(self):
        for csv in ("t,t,v\n0,0,0\n1,1,1\n", "t,q\n0,0\n1,1\n",
                    "t,v\n0,0\n0,1\n", "t,v\n1,0\n0,1\n",
                    "t,v\n0,0\n1,nan\n", "t,v\n0,0\n1,1,1\n",
                    "t,v\n0,0\n", 't,v\n0,0\n1,"1\n'):
            with self.subTest(csv=csv):
                result = self.run_cli(csv)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertFalse(result.stdout)
                self.assertIn("error:", result.stderr)

    def test_nonfinite_threshold(self):
        result = self.run_cli("t,v\n0,0\n1,1\n", "inf")
        self.assertEqual(result.returncode, 2)

if __name__ == "__main__":
    unittest.main()
