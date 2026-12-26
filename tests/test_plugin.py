"""Check that one skill tree works as a Claude and a Codex plugin without calling a model."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

REPO = Path(__file__).resolve().parents[1]
BUNDLE = REPO / "plugins/pbm-research"
RESEARCH = {"goal-md", "meeting-presentation", "paper-visualization", "research-ideation", "writing-style"}
SETTINGS = {"pbm-research-doctor", "pbm-research-update"}


class SharedPlugin(unittest.TestCase):
    def read(self, path):
        return json.loads((REPO / path).read_text())

    def test_manifests_agree(self):
        claude = self.read("plugins/pbm-research/.claude-plugin/plugin.json")
        codex = self.read("plugins/pbm-research/.codex-plugin/plugin.json")
        self.assertEqual((claude["name"], claude["version"]), (codex["name"], codex["version"]))
        entry, = self.read(".claude-plugin/marketplace.json")["plugins"]
        self.assertEqual((REPO / entry["source"]).resolve(), BUNDLE)
        self.assertNotIn("version", entry)

    def test_claude_sees_only_portable_skills(self):
        self.assertEqual({p.parent.name for p in (BUNDLE / "skills").glob("*/SKILL.md")}, RESEARCH | SETTINGS)
        for name in RESEARCH | SETTINGS:
            text = (BUNDLE / "skills" / name / "SKILL.md").read_text()
            header, body = text.split("---\n", 2)[1:]
            fields = {"name", "description"}
            if name == "meeting-presentation":
                fields.add("disable-model-invocation")
                self.assertIn("disable-model-invocation: true", header.splitlines())
            self.assertCountEqual(re.findall(r"^([\w-]+):", header, re.M), fields)
            if name in RESEARCH:  # Research must not depend on one agent. Settings differ by agent.
                self.assertIsNone(re.search(r"\b(codex|claude|chatgpt)\b", body, re.I), name)
            for link in re.findall(r"\]\(([^)#:]+)\)", body):
                self.assertTrue((BUNDLE / "skills" / name / link).is_file(), f"{name}: {link}")

    @unittest.skipUnless(shutil.which("claude"), "Claude Code is not installed")
    def test_claude_validates_marketplace_and_plugin(self):
        for path in (REPO, BUNDLE):
            result = subprocess.run(["claude", "plugin", "validate", "--strict", str(path)],
                                    capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(set(re.findall(r"skills: pbm-research:([\w-]+)", result.stdout)), RESEARCH | SETTINGS)


if __name__ == "__main__":
    unittest.main()
