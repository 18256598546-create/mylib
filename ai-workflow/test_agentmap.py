from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name("agentmap.py")


class AgentMapTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.root = self.base / "root"
        (self.root / "src" / "sub").mkdir(parents=True)
        (self.root / "src" / "sub" / "module.py").touch()

    def run_cli(self, target, root=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(root or self.root), str(target)],
            capture_output=True, text=True,
        )

    def test_root_to_file_and_override(self):
        (self.root / "AGENTS.md").write_bytes(b"abc")
        (self.root / "src" / "AGENTS.md").write_bytes(b"hidden")
        (self.root / "src" / "AGENTS.override.md").write_bytes(b"\xff")
        (self.root / "src" / "sub" / "AGENTS.md").touch()
        result = self.run_cli("src/sub/module.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(),
                         ["3\tAGENTS.md", "1\tsrc/AGENTS.override.md", "0\tsrc/sub/AGENTS.md"])

    def test_directory_and_scope(self):
        (self.base / "AGENTS.md").touch()
        (self.root / "src" / "AGENTS.md").touch()
        (self.root / "src" / "sub" / "AGENTS.md").touch()
        result = self.run_cli("src")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "0\tsrc/AGENTS.md\n")

    def test_root_directory_and_empty_preview(self):
        result = self.run_cli(".")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_rejects_escape_absolute_missing_and_file_parent(self):
        for target in ("../", "src/../src", self.root / "src", "missing", "src/sub/module.py/file"):
            with self.subTest(target=target):
                result = self.run_cli(target)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stdout, "")

    def link(self, name, target, directory=False):
        try:
            name.symlink_to(target, target_is_directory=directory)
        except (NotImplementedError, OSError) as exc:
            self.skipTest(str(exc))

    def test_rejects_symlink_components_and_target(self):
        self.link(self.root / "linked", self.root / "src", True)
        self.link(self.root / "linked.py", self.root / "src" / "sub" / "module.py")
        for target in ("linked/sub", "linked.py"):
            with self.subTest(target=target):
                self.assertEqual(self.run_cli(target).returncode, 2)

    def test_rejects_symlink_root(self):
        alias = self.base / "alias"
        self.link(alias, self.root, True)
        self.assertEqual(self.run_cli(".", alias).returncode, 2)

    def test_does_not_follow_instruction_symlink(self):
        (self.root / "AGENTS.md").write_bytes(b"local")
        outsider = self.base / "shared.md"
        outsider.write_bytes(b"outside")
        self.link(self.root / "AGENTS.override.md", outsider)
        result = self.run_cli(".")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "5\tAGENTS.md\n")


if __name__ == "__main__":
    unittest.main()
