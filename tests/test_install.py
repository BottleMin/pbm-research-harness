"""Exercise install.sh without touching the real skill directories."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class Installation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=REPO)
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
        self.assertEqual((self.old / "SKILL.md").read_text(), "custom edits")
        self.assertTrue((self.new / "SKILL.md").is_file())
        updater = self.agents / "codex-settings-update/SKILL.md"
        self.assertEqual(updater.read_bytes(), (REPO / "skills/codex-settings-update/SKILL.md").read_bytes())
        self.install("--check")
        self.assertNotIn("BACKUP", self.install())

    def test_bytecode_does_not_trigger_reinstall_but_source_edits_do(self):
        self.install()
        scripts = self.agents / "paper-visualization/scripts"
        env = os.environ.copy()
        env.pop("PYTHONPYCACHEPREFIX", None)
        env.pop("PYTHONDONTWRITEBYTECODE", None)
        subprocess.run([sys.executable, "-c", "import venue_specs"],
                       cwd=scripts, env=env, check=True)
        cache = next((scripts / "__pycache__").glob("venue_specs.*.pyc"))
        (scripts / "old.pyc").touch()
        (scripts / "old.pyo").touch()
        self.install("--check")
        self.assertNotIn("BACKUP", self.install())
        self.assertTrue(cache.exists())

        source = scripts / "venue_specs.py"
        original = source.read_bytes()
        source.write_text("local changes")
        self.install("--check", success=False)
        self.assertIn("BACKUP", self.install())
        self.assertEqual(source.read_bytes(), original)
        self.install("--check")

    def test_internal_link_blocks_only_affected_skill(self):
        self.install("--project-only")
        local = self.new / "SKILL.md"
        local.write_text("keep this version")
        linked = self.new / "scripts/local"
        linked.symlink_to(local)
        self.install("--check", success=False)
        self.assertFalse((self.agents / "goal-md").exists())
        self.assertNotIn("BACKUP", self.install(success=False))
        self.assertTrue(linked.is_symlink())
        self.assertEqual(linked.read_text(), "keep this version")
        self.assertTrue((self.agents / "goal-md/SKILL.md").is_file())

    def test_broken_link_in_cache_is_not_ignored(self):
        self.install()
        cache = self.new / "scripts/__pycache__"
        cache.mkdir(exist_ok=True)
        link = cache / "missing.pyc"
        link.symlink_to(self.home / "missing")
        self.install("--check", success=False)
        self.assertNotIn("BACKUP", self.install("--project-only", success=False))
        self.assertTrue(link.is_symlink())

    def test_existing_codex_install_and_backup(self):
        updater = self.codex / "codex-settings-update"
        updater.mkdir(parents=True)
        (updater / "SKILL.md").write_text("old version")
        self.install()
        self.install("--check")
        self.assertFalse((self.agents / updater.name).exists())
        saved = list(self.codex.parent.glob("copy-codex-settings-update.*/previous/SKILL.md"))
        self.assertEqual([p.read_text() for p in saved], ["old version"])

    def test_project_only_ignores_other_names(self):
        self.codex.mkdir(parents=True)
        link = self.codex / self.old.name
        link.symlink_to(self.home / "missing")
        self.install("--project-only")
        self.assertTrue(link.is_symlink())
        self.assertEqual(list(self.agents.iterdir()), [self.new])

    def test_duplicate_installations_untouched(self):
        for root in (self.agents, self.codex):
            (root / self.new.name).mkdir(parents=True)
        self.install(success=False)
        self.assertEqual(list(self.agents.iterdir()), [self.new])

    def test_blocked_destination_preserves_old(self):
        self.old.mkdir(parents=True)
        (self.old / "SKILL.md").touch()
        self.new.symlink_to(self.home / "elsewhere")
        self.install("--project-only", success=False)
        self.assertTrue(self.old.exists())
