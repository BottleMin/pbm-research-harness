"""Check the runner contract with a stand-in agent. No model calls."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import run as runner

# Follows only the documented contract: prompt on stdin, work in cwd, answer on stdout.
AGENT = """
import pathlib, re, subprocess, sys
prompt = sys.stdin.read()
folder = re.search(r"\\.pbm-\\w+", prompt).group()
key = pathlib.Path("key.txt").read_text()
pathlib.Path("copy.txt").write_text(key)
if "--no-shell" not in sys.argv:
    digest = subprocess.check_output([sys.executable, folder + "/scripts/probe.py"], text=True)
    pathlib.Path("result.txt").write_text(digest)
print(key)
"""


class Runner(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)

    def answer(self, code, skill, request="요청 원문"):
        return runner.run([sys.executable, "-c", code], request, self.work, runner.SKILLS / skill)

    def test_every_skill_reaches_the_agent_whole(self):
        for path in runner.SKILLS.glob("*/SKILL.md"):
            with self.subTest(path.parent.name):
                result = self.answer("import sys; sys.stdout.write(sys.stdin.read())", path.parent.name)
                self.assertIn(path.read_text(encoding="utf-8").split("---\n", 2)[2].strip(), result.stdout)
                self.assertIn((REPO / "AGENTS.md").read_text(encoding="utf-8").strip(), result.stdout)
                self.assertIn("<request>\n요청 원문\n</request>", result.stdout)
                self.assertEqual(list(self.work.iterdir()), [])

    def test_linked_files_exist_only_while_the_agent_runs(self):
        code = ("import pathlib, sys; sys.stdin.read(); root, = pathlib.Path().glob('.pbm-*'); "
                "print(*(p.relative_to(root).as_posix() for p in root.rglob('*')), sep='\\n')")
        for path in runner.SKILLS.glob("*/SKILL.md"):
            links = re.findall(r"\]\(([^)#:]+)\)", path.read_text(encoding="utf-8"))
            self.assertLessEqual(set(links), set(self.answer(code, path.parent.name).stdout.split("\n")))
        self.assertEqual(list(self.work.iterdir()), [])

    def test_check_separates_a_capable_agent_from_one_without_commands(self):
        with mock.patch.object(Path, "cwd", return_value=self.work), mock.patch("builtins.print") as out:
            self.assertTrue(runner.check([sys.executable, "-c", AGENT]))
            out.reset_mock()
            self.assertFalse(runner.check([sys.executable, "-c", AGENT, "--no-shell"]))
        self.assertEqual([c.args[0] for c in out.call_args_list if c.args[0].startswith("FAIL")],
                         ["FAIL run a skill script"])

    def test_command_line_passes_options_and_reports_failure(self):
        script = self.work / "run.py"
        for name in ("run.py", "AGENTS.md"):
            (self.work / name).write_text((REPO / name).read_text(encoding="utf-8"), encoding="utf-8")
        (self.work / "plugins").symlink_to(REPO / "plugins")
        code = "import sys; sys.stdin.read(); print(sys.argv[1:]); sys.exit('bad' in sys.argv)"
        (self.work / "agents.json").write_text(json.dumps(
            {"other": [sys.executable, "-c", code], "silent": [sys.executable, "-c", ""]}))

        def call(agent, *extra):
            return subprocess.run([sys.executable, str(script), "goal-md", "요청", "--agent", agent, *extra],
                                  cwd=self.work, capture_output=True, text=True)
        result = call("other", "--", "--model", "new")
        self.assertEqual((result.returncode, result.stdout.strip()), (0, "['--model', 'new']"))
        self.assertNotEqual(call("other", "--", "bad").returncode, 0)
        self.assertIn("no answer", call("silent").stderr)


if __name__ == "__main__":
    unittest.main()
