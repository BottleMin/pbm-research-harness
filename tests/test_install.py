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
SKILLS = {"meeting-presentation", "paper-visualization", "pbm-research-clear",
          "pbm-research-doctor"}
MANUAL_ONLY = {"pbm-research-clear", "meeting-presentation"}
RETIRED = {"writing-style", "goal-md", "research-ideation", "pbm-research-update"}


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
        self.assertEqual({p.parent.name for p in self.skills.rglob("SKILL.md")}, SKILLS)
        for name in SKILLS:
            yaml = (self.skills / name / "agents/openai.yaml").read_text()
            self.assertIn("$pbm-research:" + name, yaml)
            policy = "false" if name in MANUAL_ONLY else "true"
            self.assertIn("allow_implicit_invocation: " + policy, yaml)
        self.assertFalse((self.agents / "interview-me").exists())
        prompt = self.command("codex", "debug", "prompt-input", "이번 주 랩미팅 PPT 만들어줘")
        names = re.findall(r"- pbm-research:([a-z-]+):", prompt)
        self.assertCountEqual(names, ["paper-visualization", "pbm-research-doctor"])

    def test_migrate_both_roots_without_touching_other_skills(self):
        other = [self.standalone(n) for n in ("interview-me", "research-project", "custom")]
        original = [(p.stat().st_ino, p.read_bytes()) for p in other]
        retired = RETIRED | {"research-partner", "codex-settings-update", "paper-writing", "project-management"}
        legacy = [self.standalone(n) for n in SKILLS | retired]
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

    def test_clear_backs_up_and_uninstalls_without_reinstalling(self):
        self.install("--clear")
        self.assertFalse(self.codex.exists())
        self.codex.mkdir()
        config = self.codex / "config.toml"
        config.write_text('model_reasoning_effort = "high"\n')
        unrelated = self.standalone("interview-me")
        original = unrelated.read_bytes()
        self.install()
        instructions = self.codex / "AGENTS.md"
        shutil.copy2(REPO / "AGENTS.md", instructions)
        self.install("--doctor")
        local = self.skills / "paper-visualization/SKILL.md"
        local.write_text("local changes")
        self.install("--clear")
        self.assertFalse(instructions.exists())
        self.assertFalse(self.cache.exists())
        self.assertFalse((self.codex / "pbm-research-source").exists())
        self.assertNotIn("pbm-research", config.read_text())
        self.assertIn('model_reasoning_effort = "high"', config.read_text())
        self.assertEqual(unrelated.read_bytes(), original)
        saved, = self.codex.glob("pbm-backup-*")
        self.assertEqual((saved / "AGENTS.md").read_bytes(), (REPO / "AGENTS.md").read_bytes())
        self.assertEqual((saved / "pbm-research" / local.relative_to(self.cache)).read_text(), "local changes")
        self.assertTrue((saved / "pbm-research-source/.agents/plugins/marketplace.json").is_file())
        self.assertNotIn("pbm-research:", self.command("codex", "debug", "prompt-input", "test"))
        self.assertNotIn("BACKUP", self.install("--clear"))
        self.assertEqual(list(self.codex.glob("pbm-backup-*")), [saved])
        self.install("--check", success=False)

    def test_clear_refuses_repository_instructions(self):
        self.install()
        path = self.codex / "AGENTS.md"
        os.link(REPO / "AGENTS.md", path)
        self.install("--clear", success=False)
        self.assertTrue(path.samefile(REPO / "AGENTS.md"))
        self.install("--check")

    def test_clear_preserves_personal_text_and_unrecognized_instructions(self):
        self.install()
        path = self.codex / "AGENTS.md"
        pbm = (REPO / "AGENTS.md").read_bytes().replace(b"\n", b"\r\n")
        original = b"personal\r\n" + pbm + b"another rule\r\n"
        path.write_bytes(original)
        self.install("--clear")
        self.assertEqual(path.read_bytes(), b"personal\r\nanother rule\r\n")
        self.assertEqual(next(self.codex.glob("pbm-backup-*/AGENTS.md")).read_bytes(), original)
        # A local edit must remain detectable even when the instructions are reworded.
        lines = pbm.splitlines(keepends=True)
        lines[len(lines) // 2] = b"edited " + lines[len(lines) // 2]
        edited = b"".join(lines)
        self.assertNotEqual(edited, pbm)
        for content in (pbm + pbm, b"unrelated", edited):
            path.write_bytes(content)
            self.assertIn("SKIP", self.install("--clear"))
            self.assertEqual(path.read_bytes(), content)

    def test_clear_plugin_only_and_reject_unsafe_paths(self):
        self.install()
        path = self.codex / "AGENTS.md"
        path.symlink_to(REPO / "AGENTS.md")
        self.install("--clear", success=False)
        self.install("--check")
        path.unlink()
        shutil.copy2(REPO / "AGENTS.md", path)
        index = self.codex / "pbm-research-source/.agents/plugins/marketplace.json"
        original = index.read_bytes()
        index.write_text('{"plugins": [{"name":"other"}]}')
        self.install("--clear", success=False)
        self.assertTrue(self.skills.exists())
        index.write_bytes(original)
        self.install("--clear-plugin")
        self.assertFalse(self.cache.exists())
        self.assertEqual(path.read_bytes(), (REPO / "AGENTS.md").read_bytes())

    def test_failed_clear_restores_files_before_touching_instructions(self):
        self.install()
        path = self.codex / "AGENTS.md"
        shutil.copy2(REPO / "AGENTS.md", path)
        wrapper = self.home / "codex"
        wrapper.write_text('#!/bin/sh\nif [ "$2" = remove ]; then exit 1; fi\nexec "' +
                           shutil.which("codex") + '" "$@"\n')
        wrapper.chmod(0o700)
        self.env["PATH"] = str(self.home) + os.pathsep + self.env["PATH"]
        self.install("--clear", success=False)
        self.install("--doctor")

    def test_reintroduced_duplicate_needs_no_plugin_reinstall(self):
        self.install()
        old = self.standalone("paper-visualization")
        self.install("--check", success=False)
        self.assertNotIn("INSTALLED", self.install())
        self.assertFalse(old.exists())
        self.install("--check")

    def test_git_update_and_scoped_checks(self):
        # Exercise the real marketplace upgrade against a local Git remote only.
        self.codex.mkdir()
        repo = self.home / "source"
        url = "https://github.com/BottleMin/pbm-research-harness.git"
        self.env.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0=f"url.{repo.as_uri()}.insteadOf",
                        GIT_CONFIG_VALUE_0=url, GIT_ALLOW_PROTOCOL="file")
        for directory in ("plugins", ".agents"):
            shutil.copytree(REPO / directory, repo / directory, ignore=shutil.ignore_patterns("__pycache__"))
        manifest = repo / "plugins/pbm-research/.codex-plugin/plugin.json"
        original = manifest.read_bytes()
        manifest.write_text(manifest.read_text().replace(self.version, "0.0.1"))
        self.command("git", "init", "-b", "main", str(repo))

        def commit():
            self.command("git", "-C", str(repo), "add", ".")
            self.command("git", "-C", str(repo), "-c", "user.name=Test", "-c", "user.email=test@example.org",
                         "commit", "-m", "test")

        def setup(*args, success=True):
            return self.command("bash", str(REPO / "setup.sh"), "--agent", "codex", *args, success=success)

        commit()
        self.command("codex", "plugin", "marketplace", "add", url, "--ref", "main")
        self.command("codex", "plugin", "add", "pbm-research@pbm-research-codex")
        target = self.codex / "AGENTS.md"
        target.write_text("previous")
        manifest.write_bytes(original)
        commit()
        setup("--check", success=False)
        self.assertFalse(self.skills.exists())
        self.assertEqual(target.read_text(), "previous")
        setup()
        self.install("--doctor")
        self.assertEqual(target.read_bytes(), (REPO / "AGENTS.md").read_bytes())
        self.assertEqual([p.read_text() for p in self.codex.glob("pbm-backup-*/AGENTS.md")], ["previous"])
        self.assertFalse((self.codex / "pbm-research-source").exists())
        self.assertCountEqual(self.home.rglob("AGENTS.md"), [target, *self.codex.glob("pbm-backup-*/AGENTS.md")])
        self.assertNotIn("BACKUP", setup())
        target.write_text("keep")
        setup("--plugin-only")
        self.assertEqual(target.read_text(), "keep")
        manifest.write_text(manifest.read_text().replace(self.version, "0.0.2"))
        commit()
        setup(success=False)
        self.assertEqual(target.read_text(), "keep")
        setup("--instructions-only")
        self.assertEqual(target.read_bytes(), (REPO / "AGENTS.md").read_bytes())
        self.install("--check", success=False)

    def test_scoped_setup_preserves_other_settings(self):
        def setup(*args, success=True):
            return self.command("bash", str(REPO / "setup.sh"), "--agent", "codex", *args, success=success)

        setup("--instructions-only")
        self.assertFalse(self.cache.exists())
        target = self.codex / "AGENTS.md"
        target.write_text("original")
        override = self.codex / "AGENTS.override.md"
        override.write_text("override")
        setup(success=False)
        self.assertEqual(target.read_text(), "original")
        self.assertFalse(self.cache.exists())
        setup("--plugin-only")
        self.install("--check")
        self.assertEqual(target.read_text(), "original")
        self.assertCountEqual(self.home.rglob("AGENTS.md"), [target, *self.codex.glob("pbm-backup-*/AGENTS.md")])

    def test_git_marketplace_is_verified_without_taking_ownership(self):
        # Seed Codex's Git snapshot offline. Let the real CLI install and enumerate it.
        root = self.codex / ".tmp/marketplaces/pbm-research-codex"
        for directory in ("plugins", ".agents"):
            shutil.copytree(REPO / directory, root / directory, ignore=shutil.ignore_patterns("__pycache__"))
        config = self.codex / "config.toml"
        config.write_text('[marketplaces.pbm-research-codex]\nsource_type = "git"\n'
                          'source = "https://github.com/BottleMin/pbm-research-harness.git"\nref = "main"\n')
        shutil.copy2(REPO / "AGENTS.md", self.codex)
        self.install("--check", success=False)
        self.command("codex", "plugin", "add", "pbm-research@pbm-research-codex")
        before = config.read_text()
        self.install("--check")
        self.install("--doctor")
        self.install(success=False)
        self.install("--clear-plugin", success=False)
        self.assertEqual(config.read_text(), before)
        self.assertFalse((self.codex / "pbm-research-source").exists())

        for path in (root / ".agents/plugins/marketplace.json",
                     root / "plugins/pbm-research/skills/paper-visualization/SKILL.md",
                     self.skills / "paper-visualization/SKILL.md"):
            original = path.read_bytes()
            path.write_bytes(original + b"\n")
            self.install("--check", success=False)
            self.assertEqual(path.read_bytes(), original + b"\n")
            path.write_bytes(original)
        self.install("--doctor")
        link = root / "plugins/pbm-research/ignored.pyc"
        link.symlink_to(self.home / "missing")
        self.install("--check", success=False)
        link.unlink()
        config.write_text(before.replace("enabled = true", "enabled = false"))
        self.install("--check", success=False)
        config.write_text(before.replace("BottleMin/", "another-owner/"))
        self.install("--check", success=False)

    def test_doctor_checks_both_targets_without_repairing_them(self):
        self.install("--doctor", success=False)
        self.assertFalse(self.codex.exists())
        self.install()
        instructions = self.codex / "AGENTS.md"
        self.assertIn("OK pbm-research@", self.install("--doctor", success=False))
        self.assertFalse(instructions.exists())
        instructions.write_text("custom instructions")
        self.install("--doctor", success=False)
        self.assertEqual(instructions.read_text(), "custom instructions")
        shutil.copy2(REPO / "AGENTS.md", instructions)
        self.install("--doctor")

        doctor = self.skills / "pbm-research-doctor/SKILL.md"
        doctor.write_text("outdated")
        self.assertIn("OK global instructions", self.install("--doctor", success=False))
        self.assertEqual(doctor.read_text(), "outdated")
        self.assertFalse(list(self.codex.glob("pbm-backup-*")))
        self.install()
        self.install("--doctor")

    def test_doctor_rejects_overrides_links_and_retired_updater(self):
        self.install()
        instructions = self.codex / "AGENTS.md"
        instructions.symlink_to(REPO / "AGENTS.md")
        self.install("--doctor", success=False)
        self.assertTrue(instructions.is_symlink())
        instructions.unlink()
        shutil.copy2(REPO / "AGENTS.md", instructions)
        override = self.codex / "AGENTS.override.md"
        override.write_text("different instructions")
        self.install("--doctor", success=False)
        override.unlink()
        old = self.standalone("codex-settings-update")
        self.install("--doctor", success=False)
        self.assertTrue(old.exists())
        self.install()
        self.assertFalse(old.exists())
        self.install("--doctor")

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

    def test_upgrade_archives_retired_skills_and_exposes_figure_tools(self):
        self.install()
        old = [self.standalone(name, "previous " + name, self.skills) for name in RETIRED]
        original = {p: p.read_bytes() for p in old}
        self.install("--check", success=False)
        self.assertEqual({p: p.read_bytes() for p in old}, original)

        self.install()
        self.install("--check")
        for path, data in original.items():
            self.assertFalse(path.exists())
            saved, = self.codex.glob("pbm-backup-*/pbm-research/*/skills/" + path.parent.name + "/SKILL.md")
            self.assertEqual(saved.read_bytes(), data)
        self.assertTrue((self.skills / "paper-visualization/scripts/check_figure.py").is_file())
        prompt = self.command("codex", "debug", "prompt-input", "실험 일지와 비교 그래프를 만들어줘")
        self.assertCountEqual(re.findall(r"- pbm-research:([a-z-]+):", prompt), SKILLS - MANUAL_ONLY)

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
        figure = bundle / "skills/paper-visualization/SKILL.md"
        figure.write_text(figure.read_text() + "\nnew version\n")
        self.install("--check", repo=repo, success=False)
        self.install(repo=repo)
        self.install("--check", repo=repo)
        self.assertNotIn("BACKUP", self.install(repo=repo))
        shutil.rmtree(repo)
        self.assertEqual(list(self.cache.iterdir()), [self.cache / "99.0.0"])
        self.assertIn("new version", (self.cache / "99.0.0/skills/paper-visualization/SKILL.md").read_text())
        prompt = self.command("codex", "debug", "prompt-input", "test")
        self.assertEqual(prompt.count("- pbm-research:paper-visualization:"), 1)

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
        self.install("--check", success=False)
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
        local = self.skills / "paper-visualization/SKILL.md"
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
