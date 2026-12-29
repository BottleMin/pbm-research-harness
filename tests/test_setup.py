"""Exercise setup in disposable Codex homes, with no login or network calls."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
SHARED = (REPO / "AGENTS.md").read_bytes()


class Setup(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=REPO)
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.codex = self.home / ".codex"
        self.rules = self.codex / "AGENTS.md"

    def setup(self, *options, success=True, with_cli=True):
        tools = Path(tempfile.mkdtemp(dir=self.home))
        (tools / "python3").symlink_to(sys.executable)
        if with_cli:
            path = shutil.which("codex")
            if not path:
                self.skipTest("codex is not installed")
            (tools / "codex").symlink_to(Path(path).resolve())
        env = {"HOME": str(self.home), "PATH": f"{tools}:/usr/bin:/bin",
               "LANG": os.environ.get("LANG", "C.UTF-8")}
        result = subprocess.run(["bash", str(REPO / "setup.sh"), *options],
                                cwd=self.home, env=env, capture_output=True, text=True, timeout=90)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_no_cli(self):
        self.assertIn("codex is not installed", self.setup(success=False, with_cli=False))
        self.assertFalse(self.codex.exists())

    def test_codex_default_and_explicit_are_equivalent(self):
        self.setup()
        self.setup("--agent", "codex", "--check")
        self.assertEqual(self.rules.read_bytes(), SHARED)
        self.assertNotRegex(self.setup(), "BACKUP|UPDATED|INSTALLED")

    def test_previous_global_instructions_are_backed_up_once(self):
        self.codex.mkdir()
        self.rules.write_bytes(b"personal instructions\n")
        self.setup("--instructions-only", "--check", success=False)
        self.assertEqual(self.rules.read_bytes(), b"personal instructions\n")
        self.setup("--instructions-only")
        self.setup("--instructions-only", "--check")
        self.assertNotRegex(self.setup("--instructions-only"), "BACKUP|UPDATED")
        self.assertEqual([p.read_bytes() for p in self.codex.glob("pbm-backup-*/AGENTS.md")],
                         [b"personal instructions\n"])
        self.assertEqual(self.rules.read_bytes(), SHARED)
        self.assertFalse((self.codex / "plugins").exists())

    def test_invalid_target_or_ambiguous_scope_cannot_install(self):
        self.setup("--agent", "unknown", success=False)
        self.setup("--plugin-only", "--instructions-only", success=False)
        self.assertFalse(self.codex.exists())

    def test_linked_instructions_block_plugin_install(self):
        self.codex.mkdir()
        self.rules.symlink_to(self.home / "elsewhere.md")
        self.assertIn("symlink", self.setup(success=False))
        self.assertTrue(self.rules.is_symlink())
        self.assertFalse((self.home / "elsewhere.md").exists())
        self.assertFalse((self.codex / "plugins").exists())


if __name__ == "__main__":
    unittest.main()
