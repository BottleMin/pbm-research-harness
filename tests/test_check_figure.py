"""Verify inspection failures and the data visible in exported figures."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "plugins/pbm-research/skills/paper-visualization/scripts"
sys.path.insert(0, str(SCRIPTS))
import check_figure as fig
sys.path.remove(str(SCRIPTS))

FONT_HEADER = "name type encoding emb sub uni object ID\n---- ---- ---- --- --- --- -----\n"
IMAGE_HEADER = "page num type width height color comp bpc enc interp object ID x-ppi y-ppi size ratio\n-----------\n"


class FigureChecks(unittest.TestCase):
    def run_check(self, command):
        output = StringIO()
        with patch.object(fig, "page_size_in", return_value=(3.25, 2)), \
             patch.object(fig, "text_sizes", return_value=([8], "test")), \
             patch.object(fig.shutil, "which", return_value="available"), \
             patch.object(fig.subprocess, "run", side_effect=command), \
             patch.object(fig.os.path, "getsize", return_value=1000), \
             redirect_stdout(output), self.assertRaises(SystemExit) as result:
            fig.main(["figure.pdf"])
        return result.exception.code, output.getvalue()

    def test_nonzero_exit_reports_the_tool_and_diagnostic(self):
        for failing in ("pdffonts", "pdfimages"):
            with self.subTest(tool=failing):
                def command(cmd, **kwargs):
                    if cmd[0] == failing:
                        return subprocess.CompletedProcess(cmd, 1, "", "cannot read PDF")
                    return subprocess.CompletedProcess(cmd, 0, FONT_HEADER, "")
                code, report = self.run_check(command)
                self.assertEqual(code, 1)
                self.assertIn("[FAIL]", report)
                self.assertIn(failing, report)
                self.assertIn("cannot read PDF", report)

    def test_timeout_is_a_failure(self):
        code, report = self.run_check(subprocess.TimeoutExpired(["pdffonts"], 60))
        self.assertEqual(code, 1)
        self.assertIn("pdffonts", report)

    def test_empty_output_is_not_a_valid_empty_table(self):
        for output, expected in (("", 1), ("invalid output", 1), (FONT_HEADER, 0)):
            with self.subTest(output=output):
                def command(cmd, **kwargs):
                    data = output if cmd[0] == "pdffonts" else IMAGE_HEADER
                    return subprocess.CompletedProcess(cmd, 0, data, "")
                self.assertEqual(self.run_check(command)[0], expected)

    def test_inline_and_referenced_images_have_different_object_id_fields(self):
        rows = ("1 0 image 3 3 rgb 3 8 image no [inline] 72 144 0B 0.0%\n"
                "1 1 image 4 6 rgb 3 8 jpeg no 8 0 300 400 100B 10%\n")
        with patch.object(fig.shutil, "which", return_value="pdfimages"), \
             patch.object(fig, "_run", return_value=IMAGE_HEADER + rows):
            images = fig.images("figure.pdf")
        self.assertEqual([(im["xppi"], im["yppi"]) for im in images], [(72, 144), (300, 400)])


class PngChecks(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=REPO)
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "figure.png"

    def inspect(self, expected_code):
        output = StringIO()
        with redirect_stdout(output), self.assertRaises(SystemExit) as result:
            fig.main([str(self.path), "--venue", "icml", "--span", "full"])
        self.assertEqual(result.exception.code, expected_code, output.getvalue())
        return output.getvalue()

    def test_uniform_and_invisible_images_fail_at_full_resolution(self):
        hidden = Image.new("RGBA", (2025, 32), (0, 0, 0, 0))
        hidden.putpixel((0, 0), (255, 0, 0, 0))
        for image in (Image.new("RGB", hidden.size, "white"),
                      Image.new("L", hidden.size, 80), hidden):
            with self.subTest(mode=image.mode):
                image.save(self.path)
                self.assertIn("[FAIL]", self.inspect(1))

    def test_sparse_visible_content_and_resolution_boundary(self):
        for width in (2025, 2024):
            with self.subTest(width=width):
                image = Image.new("RGBA", (width, 32), (0, 0, 0, 0))
                image.putpixel((width - 1, 31), (0, 0, 0, 255))
                image.save(self.path)
                report = self.inspect(0)
                self.assertEqual("[WARN]" in report, width < 2025)

    def test_truncated_pixels_fail_despite_valid_dimensions(self):
        Image.new("RGB", (2025, 100), "white").save(self.path)
        data = self.path.read_bytes()
        self.path.write_bytes(data[:data.index(b"IDAT") + 12])
        with Image.open(self.path) as image:
            self.assertEqual(image.size, (2025, 100))
        self.assertIn("[FAIL] PNG inspection failed", self.inspect(1))

    def test_16_bit_grayscale_preserves_distinct_values_above_255(self):
        image = Image.new("I;16", (2025, 32), 1024)
        image.putpixel((0, 0), 2048)
        image.save(self.path)
        self.inspect(0)


class FigureOutput(unittest.TestCase):
    def assert_red_step(self, image, chart, x, y):
        # Matplotlib measures from the bottom left, PNG from the top left.
        px, py = chart.axes[0].transData.transform((x, y))
        col = round(px * image.width / chart.bbox.width)
        row = round((1 - py / chart.bbox.height) * image.height)
        region = image.crop((col - 3, row - 3, col + 4, row + 4))
        colors = region.convert("RGB").getcolors()
        self.assertIn((255, 0, 0), [color for _, color in colors],
                      f"Missing ECDF step at ({x}, {y})")

    def test_weighted_ecdf_in_exported_png(self):
        from matplotlib import pyplot as plt
        with patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
            import render

        with tempfile.TemporaryDirectory(dir=REPO) as work, plt.rc_context():
            # Duplicates at 2 contribute 3/8. Moving weight from 1 to 3
            # changes both plateaus without moving the axes or the jumps.
            for weights, expected in [([1, 2, 2, 3], (0.25, 0.625)),
                                      ([1, 1, 2, 4], (0.125, 0.5))]:
                with self.subTest(weights=weights):
                    series = dict(name="A", values=[2, 1, 2, 3], weights=weights)
                    panel = dict(kind="ecdf", xlabel="x", ylabel="F(x)", series=[series])
                    spec = render.resolve(dict(panels=[panel], colors={"A": "#ff0000"}))
                    chart = render.quantitative(spec, 3.25)
                    stem = Path(work) / f"ecdf-{weights[1]}"
                    try:
                        render.paper.save(chart, stem)
                        self.assertEqual(len(chart.axes), 1, "Missing ECDF panel")
                        lines = chart.axes[0].lines
                        self.assertEqual(len(lines), 1, "Expected one ECDF curve")
                        points = list(zip(*lines[0].get_data()))
                        with Image.open(stem.with_suffix(".png")) as image:
                            for x, y in zip((1.5, 2.5), expected):
                                observed = [v for u, v in points if u <= x]
                                self.assertTrue(observed, f"No ECDF data at x={x}")
                                self.assertEqual(observed[-1], y, f"Incorrect ECDF at x={x}")
                                self.assert_red_step(image, chart, x, y)
                    finally:
                        plt.close(chart)

    def test_default_saves_only_300_dpi_png(self):
        from matplotlib import pyplot as plt

        with tempfile.TemporaryDirectory(dir=REPO) as work, plt.rc_context():
            with patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
                import figstyle, image_grid, paper_style

            out = Path(work)
            fig = plt.figure(figsize=(2, 1))
            ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1), ylim=(0, 1))
            ax.plot([0, 1], [0, 1], color="red", linewidth=3)
            figstyle.save(fig, out / "plot")
            paper_style.save(fig, out / "paper")
            plt.close(fig)
            source = Image.new("RGB", (32, 16), "blue")
            source.paste("red", (0, 0, 16, 8))
            rows = [[source]]
            plt.close(image_grid.make_grid(rows, out=out / "grid"))
            plt.close(image_grid.make_crop_grid(rows, (0, 0, 0.5, 0.5), out=out / "crop"))
            files = list(out.iterdir())
            self.assertCountEqual([p.name for p in files], ["plot.png", "paper.png", "grid.png", "crop.png"])
            for path in files:
                with Image.open(path) as image:
                    self.assertEqual(image.format, "PNG")
                    self.assertEqual(tuple(map(round, image.info["dpi"])), (300, 300))
                    rgb = image.convert("RGB")
                    w, h = rgb.size
                    if path.stem in ("plot", "paper"):
                        self.assertEqual(rgb.getpixel((w // 4, 3 * h // 4)), (255, 0, 0))
                    else:
                        self.assertEqual(rgb.getpixel((w // 8, h // 4)), (255, 0, 0))
                        right = (255, 0, 0) if path.stem == "crop" else (0, 0, 255)
                        self.assertEqual(rgb.getpixel((3 * w // 4, 3 * h // 4)), right)
