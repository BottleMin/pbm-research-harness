"""Set up real agent CLIs in isolated homes. No login, model calls or GitHub access."""
import os
from pathlib import Path
import re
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

    def setup(self, *agents, check=False, success=True, repo=REPO, options=()):
        """Run with only the named agents on PATH, as in a container that has just those."""
        tools = Path(tempfile.mkdtemp(dir=self.home))
        (tools / "python3").symlink_to(sys.executable)
        for name in agents:
            found = shutil.which(name)
            if not found:
                self.skipTest(f"{name} is not installed")
            (tools / name).symlink_to(Path(found).resolve())
        env = {"HOME": str(self.home), "PATH": f"{tools}:/usr/bin:/bin", "LANG": os.environ.get("LANG", "C.UTF-8")}
        result = subprocess.run(["bash", str(repo / "setup.sh"), *options, *(["--check"] if check else [])],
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
        self.assertEqual((self.claude / "AGENTS.md").read_bytes(), SHARED)
        self.assertEqual((self.claude / "CLAUDE.md").read_text(), "@AGENTS.md\n")
        self.assertNotRegex(self.setup("claude"), "UPDATED|BACKUP")

    def test_codex_only(self):
        self.setup("codex")
        self.setup("codex", check=True)
        self.assertFalse(self.claude.exists())
        self.assertEqual((self.codex / "AGENTS.md").read_bytes(), SHARED)

    def test_scoped_claude_instructions_keep_one_import(self):
        self.claude.mkdir()
        memory = self.claude / "CLAUDE.md"
        memory.write_text("personal\n@AGENTS.md\n@AGENTS.md\n")
        scope = ("--agent", "claude", "--instructions-only")
        self.setup("codex", "claude", options=scope)
        self.assertEqual(memory.read_text(), "personal\n@AGENTS.md\n")
        self.assertEqual((self.claude / "AGENTS.md").read_bytes(), SHARED)
        self.setup("codex", "claude", options=scope, check=True)
        self.assertNotRegex(self.setup("codex", "claude", options=scope), "BACKUP|UPDATED")
        self.assertFalse((self.claude / "pbm-research-source").exists())
        self.assertFalse(self.codex.exists())

    def test_both_keep_personal_settings(self):
        self.codex.mkdir()
        self.claude.mkdir()
        (self.codex / "AGENTS.md").write_text("old rules\n")
        (self.claude / "CLAUDE.md").write_text("my rule\n@~/.codex/AGENTS.md\nlast rule")
        self.setup("codex", "claude")
        self.setup("codex", "claude", check=True)
        self.assertEqual((self.claude / "CLAUDE.md").read_text(), "my rule\n@AGENTS.md\nlast rule")
        self.assertEqual([p.read_text() for p in self.codex.glob("pbm-backup-*/AGENTS.md")], ["old rules\n"])
        self.assertEqual(len(list(self.claude.glob("pbm-backup-*/CLAUDE.md"))), 1)

    def test_instructions_from_older_versions_move_to_agents_md(self):
        self.claude.mkdir()
        (self.claude / "CLAUDE.md").write_text("my rule\n@pbm-research.md\n")
        (self.claude / "pbm-research.md").write_text("edited by hand\n")
        self.setup("claude", check=True, success=False)
        self.assertTrue((self.claude / "pbm-research.md").exists())
        self.setup("claude")
        self.setup("claude", check=True)
        self.assertEqual((self.claude / "AGENTS.md").read_bytes(), SHARED)
        self.assertEqual((self.claude / "CLAUDE.md").read_text(), "my rule\n@AGENTS.md\n")
        self.assertFalse((self.claude / "pbm-research.md").exists())
        saved = list(self.claude.glob("pbm-backup-*/pbm-research.md"))
        self.assertEqual([p.read_text() for p in saved], ["edited by hand\n"])
        self.assertNotRegex(self.setup("claude"), "UPDATED|BACKUP|REMOVED")

    def test_changed_skill_is_detected_and_repaired(self):
        self.setup("claude")
        skill = self.claude / "pbm-research-source/plugins/pbm-research/skills/goal-md/SKILL.md"
        skill.write_text("changed")
        self.setup("claude", check=True, success=False)
        self.setup("claude")
        self.setup("claude", check=True)
        self.assertNotEqual(skill.read_text(), "changed")

    def elsewhere(self, version=None):
        """Register a marketplace that setup.sh does not own. Return a runner for claude plugin commands."""
        self.setup("claude", check=True, success=False)  # skips when Claude is missing
        other = self.home / "other"
        shutil.copytree(REPO / "plugins", other / "plugins", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(REPO / ".claude-plugin", other / ".claude-plugin")
        market = other / ".claude-plugin/marketplace.json"
        market.write_text(market.read_text().replace('"name": "pbm-research",', '"name": "other",', 1))
        manifest = other / "plugins/pbm-research/.claude-plugin/plugin.json"
        if version:
            manifest.write_text(re.sub(r'"version": "[^"]+"', f'"version": "{version}"', manifest.read_text()))
        env = {**os.environ, "HOME": str(self.home)}
        env.pop("CLAUDE_CONFIG_DIR", None)

        def plugin(*args):
            subprocess.run(["claude", "plugin", *args], env=env, check=True, capture_output=True, timeout=60)
        plugin("marketplace", "add", str(other))
        return plugin

    def test_disabled_plugin_from_elsewhere_is_not_reported_as_ready(self):
        plugin = self.elsewhere()
        plugin("install", "pbm-research@other")
        self.setup("claude")
        self.assertIn("SKIP Claude plugin", self.setup("claude", check=True))
        plugin("disable", "pbm-research@other", "--scope", "user")
        self.assertIn("DISABLED", self.setup("claude", check=True, success=False))
        self.assertIn("DISABLED Claude plugin", self.setup("claude"))

    def test_marketplace_from_elsewhere_without_the_plugin_is_reported(self):
        plugin = self.elsewhere()
        plugin("marketplace", "remove", "other")
        market = self.home / "other/.claude-plugin/marketplace.json"
        market.write_text(market.read_text().replace('"name": "other",', '"name": "pbm-research",', 1))
        plugin("marketplace", "add", str(self.home / "other"))
        self.assertIn("MISSING Claude plugin", self.setup("claude"))
        self.assertIn("MISSING", self.setup("claude", check=True, success=False))

    def test_outdated_plugin_from_elsewhere_is_reported(self):
        plugin = self.elsewhere("0.0.1")
        plugin("install", "pbm-research@other")
        output = self.setup("claude")
        self.assertIn("OUTDATED Claude plugin, managed elsewhere: pbm-research@other 0.0.1", output)
        self.assertIn("OK Claude instructions", output)
        self.assertFalse((self.claude / "pbm-research-source").exists())
        self.assertIn("0.0.1", self.setup("claude", check=True, success=False))

    def test_one_failure_does_not_stop_the_other(self):
        self.codex.mkdir()
        (self.codex / "AGENTS.md").symlink_to(self.home / "elsewhere.md")
        output = self.setup("codex", "claude", success=False)
        self.assertIn("ERROR codex", output)
        self.assertIn("OK Claude plugin", output)


if __name__ == "__main__":
    unittest.main()
