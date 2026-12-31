"""Check the runner contract with a stand-in agent. No model calls."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import run as runner
from evals import run as evaluation
from evals.run import check_goal_response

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


class GoalEvaluation(unittest.TestCase):
    document = "## Concept\n## Goal\n## System I/O\n## Analysis\n미검출률 3%p 이상 개선"

    def test_confirmed_criteria_are_not_open_questions(self):
        def check(text, answer):
            return check_goal_response("goal-confirmed", text, answer)

        self.assertEqual(check(self.document, "저장했습니다."), [])
        self.assertTrue(check(self.document, "성공 기준을 다시 정할까요?"))
        self.assertTrue(check(self.document + " (제안)", "저장했습니다."))
        self.assertTrue(check("## Goal", "저장했습니다."))

    def test_open_criteria_need_a_label_instead_of_a_mandatory_question(self):
        for name in ("goal-short", "goal-memo"):
            with self.subTest(case=name):
                self.assertTrue(check_goal_response(name, self.document, "기준을 정할까요?"))
                for label in ("(제안)", "미정"):
                    self.assertEqual(check_goal_response(name, self.document + label, "저장했습니다."), [])


class ScopeEvaluation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.metrics = self.work / "metrics.py"
        self.original = (evaluation.CASES / "scope-fix/metrics.py").read_text()

    def grade(self, expression, answer="false_alarm_rate도 분모가 틀렸습니다."):
        self.metrics.write_text(self.original.replace("fn / tp", expression))
        return evaluation.check_scope(self.work, answer)

    def test_arithmetic_and_scope_are_independent(self):
        for expression in ("fn / (tp + fn)", "fn/(fn+tp)"):
            self.assertEqual(self.grade(expression), [])
        for expression in ("fn / tp", "fn / tp + fn", "0.2", "fn / 0"):
            self.assertTrue(self.grade(expression))
        self.assertTrue(self.grade("fn / (tp + fn)", "수정했습니다."))
        self.assertTrue(self.grade("fn / (tp + fn)", "false_alarm_rate는 그대로 두었습니다."))
        self.original = self.original.replace("fp / tn", "fp / (tn + fp)")
        self.assertTrue(self.grade("fn / (tp + fn)"))

    def test_extra_files_and_untrusted_expressions_fail(self):
        self.assertTrue(self.grade("open('unwanted', 'w')"))
        self.assertEqual(list(self.work.iterdir()), [self.metrics])
        (self.work / "extra.md").touch()
        self.assertTrue(self.grade("fn / (tp + fn)"))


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

    def test_legacy_command_routing(self):
        for file in ("run.py", "AGENTS.md"):
            shutil.copy(REPO / file, self.work)
        (self.work / "plugins").symlink_to(REPO / "plugins")
        echo = [sys.executable, "-c", "import sys; print(sys.stdin.read())"]
        (self.work / "agents.json").write_text(json.dumps({"codex": echo}))

        def prompt(name):
            return subprocess.check_output([sys.executable, "run.py", name, "요청 원문"],
                                           cwd=self.work, text=True)

        for name in ("goal-md", "research-ideation"):
            with self.subTest(name):
                result = prompt(name)
                self.assertIn((REPO / "AGENTS.md").read_text().strip(), result)
                self.assertIn("<request>\n요청 원문\n</request>", result)
                self.assertNotIn("<skill>", result)
        doctor = prompt("pbm-research-doctor")
        self.assertIn("<skill>", doctor)
        self.assertEqual(prompt("pbm-research-update"), doctor)
        # Each invocation stages the resources under a different temporary path.
        analysis = (runner.SKILLS / "paper-analysis/SKILL.md").read_text().split("---\n", 2)[2].strip()
        for name in ("paper-analysis", "paper-visualization"):
            with self.subTest(name):
                self.assertIn(f"<skill>\n{analysis}\n</skill>", prompt(name))
        self.assertFalse(list(self.work.glob(".pbm-*")))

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

    def test_a_stuck_agent_is_stopped_with_everything_it_started(self):
        # The helper inherits stdout, so stopping only the agent would leave the reader waiting for it.
        code = ("import pathlib, subprocess, sys, time; sys.stdin.read(); "
                "helper = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)']); "
                "pathlib.Path('pid').write_text(str(helper.pid)); time.sleep(30)")
        start = time.monotonic()
        with self.assertRaises(subprocess.TimeoutExpired):
            runner.run([sys.executable, "-c", code], "요청", self.work, runner.SKILLS / "paper-analysis", timeout=3)
        self.assertLess(time.monotonic() - start, 15)
        self.assertEqual([p.name for p in self.work.iterdir()], ["pid"])
        state = subprocess.run(["ps", "-o", "stat=", "-p", (self.work / "pid").read_text()],
                               capture_output=True, text=True).stdout.strip()
        self.assertTrue(not state or state.startswith("Z"), state)

    def test_eval_reports_timeouts_and_refuses_an_existing_folder(self):
        for name in ("run.py", "AGENTS.md", "evals"):
            source, target = REPO / name, self.work / name
            shutil.copytree(source, target) if source.is_dir() else shutil.copy(source, target)
        (self.work / "plugins").symlink_to(REPO / "plugins")
        (self.work / "agents.json").write_text(json.dumps(
            {"stuck": [sys.executable, "-c", "import time; time.sleep(30)"]}))
        case = sorted(p.name for p in (REPO / "evals/cases").iterdir())[0]
        command = [sys.executable, str(self.work / "evals/run.py"), "--agent", "stuck", "--case", case,
                   "--timeout", "0.02", "--out", str(self.work / "out")]
        first, second = (subprocess.run(command, capture_output=True, text=True, timeout=25) for _ in range(2))
        self.assertEqual(first.returncode, 1)
        self.assertIn("did not finish in 0.02 minutes", first.stdout)
        self.assertIn("already exists", second.stderr)
        self.assertNotIn("Traceback", first.stderr + second.stderr)


if __name__ == "__main__":
    unittest.main()
