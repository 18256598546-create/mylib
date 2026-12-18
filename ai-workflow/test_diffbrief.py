import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().with_name("diffbrief.py")


class DiffBriefTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.repo), *args], check=True,
                       capture_output=True)

    def run_cli(self, directory=None):
        return subprocess.run([sys.executable, str(CLI), "--repo",
                               str(directory or self.repo)], capture_output=True,
                              text=True, encoding="utf-8")

    def put(self, name, data):
        (self.repo / name).write_text(data, encoding="utf-8")

    def bootstrap(self):
        self.git("init", "-q")
        self.put("tracked.txt", "example")
        self.git("add", "--", "tracked.txt")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgSign=false", "commit", "-qm", "initial")

    def test_clean(self):
        self.bootstrap()
        self.assertIn("No changes", self.run_cli().stdout)

    def test_mixed_and_private_body(self):
        self.bootstrap()
        self.put("tracked.txt", "staged")
        self.git("add", "--", "tracked.txt")
        self.put("tracked.txt", "PRIVATE_BODY_abc123")
        self.put("new.txt", "PRIVATE_BODY_abc123")
        idx = self.repo / ".git" / "index"
        before = idx.stat().st_mtime_ns, idx.read_bytes()
        result = self.run_cli()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(2, result.stdout.count("tracked.txt"))
        self.assertIn("new.txt", result.stdout)
        self.assertNotIn("PRIVATE_BODY_abc123", result.stdout)
        self.assertEqual(before, (idx.stat().st_mtime_ns, idx.read_bytes()))

    def test_rename_and_subdirectory(self):
        self.bootstrap()
        (self.repo / "sub").mkdir()
        self.git("mv", "tracked.txt", "renamed.txt")
        result = self.run_cli(self.repo / "sub")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("tracked.txt", result.stdout)
        self.assertIn("renamed.txt", result.stdout)
        self.assertIn("Renamed", result.stdout)

    @unittest.skipIf(os.name == "nt", "control characters are invalid in Windows paths")
    def test_markdown_and_controls(self):
        self.bootstrap()
        self.put("test`<x>[y]\n\x1b", "")
        result = self.run_cli()
        self.assertEqual(0, result.returncode, result.stderr)
        for raw in ("<x>", "[y]", "\x1b"):
            self.assertNotIn(raw, result.stdout)
        self.assertIn(r"\n", result.stdout)
        self.assertIn(r"\x1b", result.stdout)

    def test_non_repo_error(self):
        result = self.run_cli()
        self.assertNotEqual(0, result.returncode)
        self.assertEqual("", result.stdout)
        self.assertIn("Git status failed", result.stderr)


if __name__ == "__main__":
    unittest.main()
