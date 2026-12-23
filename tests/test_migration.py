"""Exercise install.sh without touching the real skill directories."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class Migration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.agents = self.home / ".agents/skills"
        self.codex = self.home / "custom codex/skills"
        self.old = self.agents / "research-project"
        self.new = self.agents / "project-management"

    def install(self, *args, success=True):
        result = subprocess.run(
            ["bash", "install.sh", *args], cwd=REPO, capture_output=True, text=True,
            env=dict(os.environ, HOME=str(self.home), CODEX_HOME=str(self.codex.parent)),
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout

    def test_full_and_repeat(self):
        self.old.mkdir(parents=True)
        (self.old / "SKILL.md").write_text("custom edits")
        self.install("--check", success=False)
        self.assertTrue(self.old.exists())
        self.install()
        self.assertFalse(self.old.exists())
        self.assertTrue((self.new / "SKILL.md").is_file())
        saved = list(self.home.glob(".agents/legacy-skill.*/research-project/SKILL.md"))
        self.assertEqual([p.read_text() for p in saved], ["custom edits"])
        self.install("--check")
        self.assertNotIn("BACKUP", self.install())

    def test_codex_and_already_current(self):
        old = self.codex / "research-project"
        old.mkdir(parents=True)
        (old / "SKILL.md").touch()
        self.install("--project-only")
        self.assertFalse(old.exists())
        self.assertTrue((self.codex / "project-management/SKILL.md").is_file())
        self.assertFalse(self.agents.exists())
        self.agents.mkdir(parents=True)
        self.old.symlink_to(self.home / "missing")
        self.install("--project-only")
        self.assertFalse(self.old.is_symlink())
        self.assertFalse(self.new.exists())

    def test_blocked_destination_preserves_old(self):
        self.old.mkdir(parents=True)
        (self.old / "SKILL.md").touch()
        self.new.symlink_to(self.home / "elsewhere")
        self.install("--project-only", success=False)
        self.assertTrue(self.old.exists())
