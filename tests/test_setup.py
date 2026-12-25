"""Set up real agent CLIs in isolated homes. No login, model calls or GitHub access."""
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
        self.codex, self.claude = self.home / ".codex", self.home / ".claude"

    def setup(self, *agents, check=False, success=True, repo=REPO):
        """Run with only the named agents on PATH, as in a container that has just those."""
        tools = Path(tempfile.mkdtemp(dir=self.home))
        (tools / "python3").symlink_to(sys.executable)
        for name in agents:
            found = shutil.which(name)
            if not found:
                self.skipTest(f"{name} is not installed")
            (tools / name).symlink_to(Path(found).resolve())
        env = {"HOME": str(self.home), "PATH": f"{tools}:/usr/bin:/bin", "LANG": os.environ.get("LANG", "C.UTF-8")}
        result = subprocess.run(["bash", str(repo / "setup.sh"), *(["--check"] if check else [])],
                                env=env, capture_output=True, text=True, timeout=90)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_no_agent(self):
        self.assertIn("neither", self.setup(success=False))

    def test_claude_only(self):
        self.setup("claude", check=True, success=False)
        self.assertFalse((self.claude / "CLAUDE.md").exists())
        repo = self.home / "clone"
        shutil.copytree(REPO, repo, ignore=shutil.ignore_patterns(".git", "tmp*", "__pycache__"))
        self.setup("claude", repo=repo)
        shutil.rmtree(repo)
        self.assertIn("OK Claude plugin", self.setup("claude", check=True))
        self.assertFalse(self.codex.exists())
        self.assertEqual((self.claude / "pbm-research.md").read_bytes(), SHARED)
        self.assertEqual((self.claude / "CLAUDE.md").read_text(), "@pbm-research.md\n")
        self.assertNotRegex(self.setup("claude"), "UPDATED|BACKUP")

    def test_codex_only(self):
        self.setup("codex")
        self.setup("codex", check=True)
        self.assertFalse(self.claude.exists())
        self.assertEqual((self.codex / "AGENTS.md").read_bytes(), SHARED)

    def test_both_keep_personal_settings(self):
        self.codex.mkdir()
        self.claude.mkdir()
        (self.codex / "AGENTS.md").write_text("old rules\n")
        (self.claude / "CLAUDE.md").write_text("my rule\n@~/.codex/AGENTS.md\nlast rule")
        self.setup("codex", "claude")
        self.setup("codex", "claude", check=True)
        self.assertEqual((self.claude / "CLAUDE.md").read_text(), "my rule\n@pbm-research.md\nlast rule")
        self.assertEqual([p.read_text() for p in self.codex.glob("pbm-backup-*/AGENTS.md")], ["old rules\n"])
        self.assertEqual(len(list(self.claude.glob("pbm-backup-*/CLAUDE.md"))), 1)

    def test_changed_skill_is_detected_and_repaired(self):
        self.setup("claude")
        skill = self.claude / "pbm-research-source/plugins/pbm-research/skills/goal-md/SKILL.md"
        skill.write_text("changed")
        self.setup("claude", check=True, success=False)
        self.setup("claude")
        self.setup("claude", check=True)
        self.assertNotEqual(skill.read_text(), "changed")

    def test_one_failure_does_not_stop_the_other(self):
        self.codex.mkdir()
        (self.codex / "AGENTS.md").symlink_to(self.home / "elsewhere.md")
        output = self.setup("codex", "claude", success=False)
        self.assertIn("ERROR codex", output)
        self.assertIn("OK Claude plugin", output)


if __name__ == "__main__":
    unittest.main()
