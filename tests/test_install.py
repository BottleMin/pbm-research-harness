"""Run real Codex CLI installs with isolated homes. No model calls or GitHub access."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
BUNDLE = REPO / "plugins/pbm-research"
SKILLS = {"codex-settings-update", "goal-md", "meeting-presentation",
          "paper-visualization", "project-management", "writing-style"}


class Installation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=REPO)
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.agents = self.home / ".agents/skills"
        self.codex = self.home / "custom codex"
        self.cache = self.codex / "plugins/cache/pbm-research-codex/pbm-research"
        self.version = json.loads((BUNDLE / ".codex-plugin/plugin.json").read_text())["version"]
        self.skills = self.cache / self.version / "skills"
        self.env = dict(os.environ, HOME=str(self.home), CODEX_HOME=str(self.codex))

    def command(self, *args, success=True):
        result = subprocess.run(args, cwd=self.home, capture_output=True, text=True,
                                env=self.env, timeout=30)
        self.assertEqual(result.returncode == 0, success, result.stderr + result.stdout)
        return result.stdout

    def install(self, *args, success=True, repo=REPO):
        return self.command("bash", str(repo / "install.sh"), *args, success=success)

    def standalone(self, name, text="local", root=None):
        path = (root or self.agents) / name / "SKILL.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"---\nname: {name}\ndescription: Test\n---\n{text}")
        return path

    def test_fresh_repeat_and_policy(self):
        self.install("--check", success=False)
        self.assertFalse(self.codex.exists())
        self.install()
        self.install("--check")
        config = self.codex / "config.toml"
        before = config.read_bytes()
        self.assertNotIn("BACKUP", self.install())
        self.assertEqual(config.read_bytes(), before)
        self.assertEqual({p.name for p in self.skills.iterdir()}, SKILLS)
        for name in SKILLS:
            yaml = (self.skills / name / "agents/openai.yaml").read_text()
            self.assertIn("$pbm-research:" + name, yaml)
            policy = "false" if name == "project-management" else "true"
            self.assertIn("allow_implicit_invocation: " + policy, yaml)
        self.assertFalse((self.agents / "interview-me").exists())
        prompt = self.command("codex", "debug", "prompt-input", "일반 작업")
        names = re.findall(r"- pbm-research:([a-z-]+):", prompt)
        self.assertCountEqual(names, SKILLS - {"project-management"})

    def test_migrate_both_roots_without_touching_other_skills(self):
        other = [self.standalone(n) for n in ("interview-me", "research-project", "custom")]
        original = [(p.stat().st_ino, p.read_bytes()) for p in other]
        legacy = [self.standalone(n) for n in SKILLS | {"paper-writing"}]
        legacy.append(self.standalone("goal-md", "second copy", self.codex / "skills"))
        copies = [p.read_bytes() for p in legacy]
        self.install("--check", success=False)
        self.assertTrue(all(p.exists() for p in legacy))
        self.install()
        self.assertTrue(all(not p.exists() for p in legacy))
        saved = list(self.home.glob("*/pbm-backup-*/*/SKILL.md"))
        self.assertCountEqual([p.read_bytes() for p in saved], copies)
        self.install("--check")
        self.assertNotIn("BACKUP", self.install())
        self.assertEqual([(p.stat().st_ino, p.read_bytes()) for p in other], original)

    def test_reintroduced_duplicate_needs_no_plugin_reinstall(self):
        self.install()
        old = self.standalone("paper-visualization")
        self.install("--check", success=False)
        self.assertNotIn("INSTALLED", self.install())
        self.assertFalse(old.exists())
        self.install("--check")

    def test_bytecode_ignored_and_changed_file_backed_up(self):
        self.install()
        scripts = self.skills / "paper-visualization/scripts"
        self.env.pop("PYTHONPYCACHEPREFIX", None)
        self.env.pop("PYTHONDONTWRITEBYTECODE", None)
        self.command(sys.executable, "-c", f"import sys; sys.path.insert(0, {str(scripts)!r}); import venue_specs")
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
        saved = next(self.codex.glob("pbm-backup-*/pbm-research/*/skills/*/scripts/venue_specs.py"))
        self.assertEqual(saved.read_text(), "local changes")
        self.install("--check")

    def test_upgrade_from_new_checkout_survives_checkout_removal(self):
        self.install()
        repo = self.home / "new checkout"
        for directory in ("plugins", ".agents"):
            shutil.copytree(REPO / directory, repo / directory)
        for filename in ("install.sh", "install.py"):
            shutil.copy2(REPO / filename, repo)
        bundle = repo / "plugins/pbm-research"
        manifest = bundle / ".codex-plugin/plugin.json"
        manifest.write_text(json.dumps(dict(json.loads(manifest.read_text()), version="99.0.0")))
        goal = bundle / "skills/goal-md/SKILL.md"
        goal.write_text(goal.read_text() + "\nnew version\n")
        self.install("--check", repo=repo, success=False)
        self.install(repo=repo)
        self.install("--check", repo=repo)
        self.assertNotIn("BACKUP", self.install(repo=repo))
        shutil.rmtree(repo)
        self.assertEqual(list(self.cache.iterdir()), [self.cache / "99.0.0"])
        self.assertIn("new version", (self.cache / "99.0.0/skills/goal-md/SKILL.md").read_text())
        prompt = self.command("codex", "debug", "prompt-input", "test")
        self.assertEqual(prompt.count("- pbm-research:goal-md:"), 1)

    def test_links_block_migration_including_broken_cache_links(self):
        old = self.standalone("project-management")
        link = self.agents / "goal-md"
        link.symlink_to(self.home / "missing")
        self.install(success=False)
        self.assertTrue(link.is_symlink())
        link.unlink()
        cache = old.parent / "__pycache__"
        cache.mkdir()
        (cache / "missing.pyc").symlink_to(self.home / "missing")
        self.install(success=False)
        self.assertTrue(old.exists())
        self.assertFalse(self.cache.exists())

    def test_other_marketplace_location_is_not_overwritten(self):
        self.codex.mkdir()
        self.command("codex", "plugin", "marketplace", "add", str(REPO))
        self.command("codex", "plugin", "add", "pbm-research@pbm-research-codex")
        config = self.codex / "config.toml"
        before = config.read_bytes()
        self.install(success=False)
        self.assertEqual(config.read_bytes(), before)

    def test_plugin_registered_under_other_marketplace_is_not_duplicated(self):
        self.codex.mkdir()
        repo = self.home / "other"
        index = Path(".agents/plugins/marketplace.json")
        (repo / index).parent.mkdir(parents=True)
        (repo / index).write_text((REPO / index).read_text().replace("pbm-research-codex", "other"))
        shutil.copytree(REPO / "plugins", repo / "plugins")
        self.command("codex", "plugin", "marketplace", "add", str(repo))
        self.command("codex", "plugin", "add", "pbm-research@other")
        self.install(success=False)
        self.assertFalse(self.cache.exists())

    def test_default_home_and_unrelated_settings_survive(self):
        del self.env["CODEX_HOME"]
        config = self.home / ".codex/config.toml"
        config.parent.mkdir()
        config.write_text('model_reasoning_effort = "high"\n')
        self.install()
        self.install("--check")
        self.assertIn('model_reasoning_effort = "high"', config.read_text())
        self.assertTrue((config.parent / "pbm-research-source").is_dir())

    def test_failed_add_preserves_previous_plugin_and_legacy(self):
        self.install()
        old = self.standalone("goal-md")
        local = self.skills / "goal-md/SKILL.md"
        local.write_text("previous version")
        wrapper = self.home / "codex"
        wrapper.write_text('#!/bin/sh\nif [ "$2" = add ]; then exit 1; fi\nexec "' +
                           shutil.which("codex") + '" "$@"\n')
        wrapper.chmod(0o700)
        self.env["PATH"] = str(self.home) + os.pathsep + self.env["PATH"]
        self.install(success=False)
        self.assertEqual(local.read_text(), "previous version")
        self.assertTrue(old.exists())
        self.assertFalse(list(self.codex.glob("pbm-backup-*")))
