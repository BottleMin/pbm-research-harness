"""Check the rendered style and VS Code media format, including failure paths."""
import json
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import matplotlib as mpl
from matplotlib import font_manager as fm
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/pbm-research/skills/paper-visualization/scripts"
with patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
    import check_figure
    import figstyle
    import paper_style as paper
    import render


class PaperStyle(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        for key in ("PAPER_STRICT_FONT", "PAPER_FONT_DIR"):
            os.environ.pop(key, None)
        rc = mpl.rc_context()
        rc.__enter__()
        self.addCleanup(rc.__exit__, None, None, None)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def test_missing_family_never_substitutes_another_serif(self):
        # Keep real substitute faces in the registry to catch accidental fallback.
        available = [entry for entry in fm.fontManager.ttflist if entry.name != "STIXGeneral"]
        with patch.object(fm.fontManager, "ttflist", available):
            fm.fontManager._findfont_cached.cache_clear()
            self.addCleanup(fm.fontManager._findfont_cached.cache_clear)
            for apply in (paper.configure, lambda: paper.configure(video=True), figstyle.setup):
                with self.subTest(path=apply), self.assertRaisesRegex(RuntimeError, "STIXGeneral.*Matplotlib"):
                    apply()

    def test_invalid_font_directory_is_actionable(self):
        os.environ["PAPER_FONT_DIR"] = str(self.root / "missing")
        for apply in (lambda: paper.configure(font="Custom"), lambda: figstyle.setup(family="Custom")):
            with self.subTest(path=apply), self.assertRaisesRegex(FileNotFoundError, "PAPER_FONT_DIR"):
                apply()

    def test_font_from_explicit_path_and_shared_defaults(self):
        # A redistributable font lets this exercise actual font registration on Linux CI.
        family = "DejaVu Serif"
        filename = Path(fm.findfont(fm.FontProperties(family=[family]), fallback_to_default=False))
        folder = self.root / "project fonts"
        folder.mkdir()
        copy = folder / "font.ttf"
        shutil.copyfile(filename, copy)
        (folder / "another.ttf").write_bytes(b"unreadable font")
        os.environ["PAPER_FONT_DIR"] = str(folder)
        manager = fm.fontManager
        before = list(manager.ttflist)
        try:
            manager.ttflist[:] = [e for e in before if e.name != family]
            manager._findfont_cached.cache_clear()
            for apply in (lambda: paper.configure(font=family),
                          lambda: paper.configure(video=True, font=family),
                          lambda: figstyle.setup(family=family)):
                mpl.rcParams.update({"axes.titleweight": "heavy", "font.family": "monospace"})
                apply()
                self.assertEqual(Path(fm.findfont(fm.FontProperties())), copy)
                self.assertEqual(mpl.rcParams["axes.titleweight"], "normal")
                self.assertEqual(mpl.rcParams["font.size"], 8)
                self.assertEqual(mpl.rcParams["xtick.labelsize"], 7)
            self.assertEqual(sum(Path(e.fname) == copy for e in manager.ttflist), 1)
        finally:
            manager.ttflist[:] = before
            manager._findfont_cached.cache_clear()

    def test_defaults_work_with_only_matplotlib_fonts(self):
        # Exclude all OS fonts, including duplicate STIX faces on macOS.
        folder = Path(mpl.get_data_path()) / "fonts" / "ttf"
        bundled = [e for e in fm.fontManager.ttflist if Path(e.fname).parent == folder]
        os.environ["PAPER_FONT_DIR"] = str(self.root / "stale")
        with patch.object(fm.fontManager, "ttflist", bundled):
            fm.fontManager._findfont_cached.cache_clear()
            self.addCleanup(fm.fontManager._findfont_cached.cache_clear)
            for apply in (paper.configure, lambda: paper.configure(video=True), figstyle.setup):
                apply()
                self.assertEqual(mpl.rcParams["font.family"], ["STIXGeneral"])
                self.assertEqual(mpl.rcParams["mathtext.fontset"], "stix")
                for style in ("normal", "italic"):
                    for weight in ("normal", "bold"):
                        props = fm.FontProperties(style=style, weight=weight)
                        path = Path(fm.findfont(props, fallback_to_default=False))
                        self.assertEqual(path.parent, folder)
                        self.assertEqual(fm.get_font(str(path)).family_name, "STIXGeneral")

    def test_presets_share_the_project_font_and_video_reserves_controls(self):
        paper.configure(video=True)
        self.assertGreaterEqual(mpl.rcParams["figure.subplot.bottom"], .2)
        spec = self.root / "plot.json"
        panel = dict(kind="line", xlabel="X", ylabel="Y",
                     series=[dict(name="A", x=[0, 1], y=[1, 2])])
        for style in ("paper", "classic", "scaling"):
            spec.write_text(json.dumps(dict(style=style, panels=[panel])))
            render.render(spec, self.root / style)
            self.assertEqual(mpl.rcParams["font.family"], ["STIXGeneral"])

    def test_close_numbers_must_be_readable_in_png_and_when_revealed(self):
        fig = Figure(figsize=(4, 2))
        FigureCanvasAgg(fig)
        ax = fig.subplots()
        ax.text(.50, .50, "0.71")
        new = ax.text(.51, .50, "0.73")
        with self.assertRaisesRegex(ValueError, "overlap"):
            paper.save(fig, self.root / "labels")
        self.assertFalse((self.root / "labels.png").exists())
        new.set_visible(False)
        paper.save(fig, self.root / "labels")
        if shutil.which("ffmpeg"):
            video = self.root / "previous.mp4"
            video.write_bytes(b"previous")
            with self.assertRaisesRegex(ValueError, "overlap"):
                paper.movie(fig, lambda i: new.set_visible(i > 0), range(2), video, width=320, height=160)
            self.assertEqual(video.read_bytes(), b"previous")

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_preview_decodes_h264_but_rejects_mpeg4_part2_and_bad_files(self):
        fig = Figure(figsize=(4, 2))
        FigureCanvasAgg(fig)
        ax = fig.subplots()
        ax.set(xlim=(0, 5), ylim=(0, 5))
        marker, = ax.plot([], [], "o")
        video = self.root / "preview.mp4"
        paper.movie(fig, lambda i: marker.set_data([i], [i]), range(4), video, fps=2, width=320, height=160)
        data = video.read_bytes()
        self.assertLess(data.index(b"moov"), data.index(b"mdat"))
        result = check_figure.check_mp4(video)
        self.assertEqual([level for level, _ in result], [check_figure.OK], result)
        self.assertIn("4 frames", result[0][1])
        bad = self.root / "unsupported.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-c:v", "mpeg4", str(bad)], check=True)
        self.assertIn(check_figure.FAIL, [level for level, _ in check_figure.check_mp4(bad)])
        bad.write_bytes(data[:96])
        self.assertIn(check_figure.FAIL, [level for level, _ in check_figure.check_mp4(bad)])
