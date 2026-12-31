"""Verify the Codex bundle, marketplace and skill resources without a model call."""
import json
from pathlib import Path
import re
import unittest

import tiktoken

REPO = Path(__file__).resolve().parents[1]
BUNDLE = REPO / "plugins/pbm-research"


class CodexPlugin(unittest.TestCase):
    def test_instruction_budget(self):
        enc = tiktoken.get_encoding("o200k_base")
        instructions = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        base = len(enc.encode_ordinary(instructions))
        skills = (BUNDLE / "skills").rglob("SKILL.md")
        total = base + sum(len(enc.encode_ordinary(p.read_text(encoding="utf-8"))) for p in skills)
        self.assertLessEqual(base, 300)
        self.assertLessEqual(total, 2500)
        self.assertNotRegex(instructions, r"(?i)interview-me|reverse-interview|wait for confirmation")

    def test_no_automatic_hooks(self):
        plugin = json.loads((BUNDLE / ".codex-plugin/plugin.json").read_text())
        self.assertNotIn("hooks", plugin)
        self.assertFalse((BUNDLE / "hooks").exists())
        self.assertFalse(list(BUNDLE.rglob("hooks.json")))

    def test_manifests_agree(self):
        market = json.loads((REPO / ".agents/plugins/marketplace.json").read_text())
        entry, = market["plugins"]
        plugin = json.loads((BUNDLE / ".codex-plugin/plugin.json").read_text())
        self.assertEqual(market["name"], "pbm-research-codex")
        self.assertEqual(entry["name"], plugin["name"])
        self.assertEqual(plugin["name"], "pbm-research")
        self.assertEqual(entry["source"]["source"], "local")
        self.assertEqual((REPO / entry["source"]["path"]).resolve(), BUNDLE)
        self.assertEqual((BUNDLE / plugin["skills"]).resolve(), BUNDLE / "skills")
        self.assertRegex(plugin["version"], r"^\d+\.\d+\.\d+$")
        self.assertEqual(set(json.loads((REPO / "agents.json").read_text())), {"codex"})

    def test_codex_skills_are_discoverable_and_links_resolve(self):
        names = {"meeting-presentation", "paper-visualization",
                 "pbm-research-clear", "pbm-research-doctor"}
        files = list((BUNDLE / "skills").rglob("SKILL.md"))
        self.assertEqual({f.parent.relative_to(BUNDLE / "skills").as_posix() for f in files}, names)
        for f in files:
            with self.subTest(skill=f.parent.name):
                header, body = f.read_text().split("---\n", 2)[1:]
                self.assertCountEqual(re.findall(r"^([\w-]+):", header, re.M), ["name", "description"])
                self.assertIn(f"name: {f.parent.name}", header.splitlines())
                self.assertTrue((f.parent / "agents/openai.yaml").is_file())
                for link in re.findall(r"\]\(([^)#:]+)\)", body):
                    self.assertTrue((f.parent / link).is_file(), link)


if __name__ == "__main__":
    unittest.main()
