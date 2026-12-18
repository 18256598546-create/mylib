"""End-to-end tests using the public CLI only."""
import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).with_name("settle_meter.py")


class CLITests(unittest.TestCase):
    def run_trace(self, csv, *options):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "trace.csv"
            path.write_text(csv, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPT), str(path), "--target", "1",
                 "--tolerance", "0.125", *options], capture_output=True, text=True,
            )

    def test_last_excursion(self):
        source = "time,value\n0,0\n1,1\n2,1.25\n3,1\n4,1.125\n"
        for args, entry in [((), 3), (("--interpolate",), 2.5)]:
            with self.subTest(args=args):
                run = self.run_trace(source, *args)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertEqual(float(run.stdout.splitlines()[0].split(": ")[1]), entry)

    def test_already_inside_and_inclusive(self):
        run = self.run_trace("time,value\n2,0.875\n4,1.125\n", "--min-hold", "2")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("Settling time: 2", run.stdout)

    def test_ends_outside(self):
        run = self.run_trace("time,value\n0,1\n1,2\n")
        self.assertEqual(run.returncode, 1, run.stderr)
        self.assertIn("ends outside", run.stdout)

    def test_insufficient_hold(self):
        run = self.run_trace("time,value\n0,0\n1,1\n2,1\n", "--min-hold", "1.1")
        self.assertEqual(run.returncode, 1, run.stderr)
        self.assertIn("insufficient", run.stdout)

    def test_invalid_data(self):
        for trace in ["time,value\n", "time,value\n0,nan\n", "time,value\n0,1\n0,1\n",
                      "time,value\n1,1\n0,1\n", "time,value\n0\n",
                      "foo,bar\n0,1\n", "time,value\n0,1,2\n"]:
            with self.subTest(trace=trace):
                run = self.run_trace(trace)
                self.assertEqual(run.returncode, 2)
                self.assertIn("error:", run.stderr)
                self.assertNotIn("Traceback", run.stderr)
