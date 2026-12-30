"""Verify inspection failures and the data visible in exported figures."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import warnings

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "plugins/pbm-research/skills/paper-visualization/scripts"
sys.path.insert(0, str(SCRIPTS))
import check_figure as fig
sys.path.remove(str(SCRIPTS))

FONT_HEADER = "name type encoding emb sub uni object ID\n---- ---- ---- --- --- --- -----\n"
IMAGE_HEADER = "page num type width height color comp bpc enc interp object ID x-ppi y-ppi size ratio\n-----------\n"


def setUpModule():
    # Layout tests must also run on hosts without proprietary fonts.
    from matplotlib import font_manager
    import paper_style
    if not any(f.name == paper_style.FAMILY for f in font_manager.fontManager.ttflist):
        family = patch.object(paper_style, "FAMILY", "DejaVu Serif")
        family.start()
        unittest.addModuleCleanup(family.stop)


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


    def test_damaged_pdf_fails_without_skipping_later_files(self):
        with tempfile.TemporaryDirectory(dir=REPO) as work:
            bad, good = Path(work) / "bad.pdf", Path(work) / "good.png"
            bad.write_bytes(b"not a pdf")
            image = Image.new("RGB", (32, 32), "white")
            image.putpixel((0, 0), (0, 0, 0))
            image.save(good)
            output = StringIO()
            with redirect_stdout(output), self.assertRaises(SystemExit) as result:
                fig.main([str(bad), str(good)])
        self.assertEqual(result.exception.code, 1)
        self.assertIn("[FAIL] PDF inspection failed", output.getvalue())
        self.assertIn("32 x 32 px", output.getvalue())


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
        for width in (2025, 1999):  # 2025 is 300 dpi at ICML's own 6.75 in
            with self.subTest(width=width):
                image = Image.new("RGBA", (width, 32), (0, 0, 0, 0))
                image.putpixel((width - 1, 31), (0, 0, 0, 255))
                image.save(self.path)
                report = self.inspect(0)
                self.assertEqual("[WARN]" in report, width < 2025)

    def test_png_designed_for_another_width_fails(self):
        image = Image.new("RGB", (3000, 1800), "white")
        image.putpixel((0, 0), (0, 0, 0))
        for dpi, code, expected in [(300, 1, "scales by 0.69"), (436.4, 0, "scales by 1.00"),
                                    (None, 0, "[SKIP]"), (72, 0, "[SKIP]")]:  # 72 is a screen default
            with self.subTest(dpi=dpi):
                image.save(self.path, **({"dpi": (dpi, dpi)} if dpi else {}))
                self.assertIn(expected, self.inspect(code))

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

    def test_saves_only_300_dpi_png(self):
        from matplotlib import pyplot as plt

        with tempfile.TemporaryDirectory(dir=REPO) as work, plt.rc_context():
            with patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
                import figstyle, image_grid, paper_style

            out = Path(work)
            fig = plt.figure(figsize=(2, 1))
            ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1), ylim=(0, 1))
            ax.plot([0, 1], [0, 1], color="red", linewidth=3)
            figstyle.save(fig, out / "plot")
            for option in ({"formats": ("pdf",)}, {"format": "pdf"}):
                with self.assertRaises(TypeError):
                    figstyle.save(fig, out / "other", **option)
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


class RenderedImages(unittest.TestCase):
    def setUp(self):
        with patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
            import render
        self.render = render
        folder = tempfile.TemporaryDirectory(dir=REPO)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def draw(self, **spec):
        from matplotlib import pyplot as plt
        path = self.root / "spec.json"
        path.write_text(json.dumps(spec))
        with plt.rc_context():
            self.render.render(path, self.root / "out")
        with Image.open(self.root / "out.png") as image:
            return np.asarray(image.convert("RGB")).astype(int)

    def test_thin_mask_lines_survive_shrinking(self):
        mask = np.zeros((512, 1024), np.uint8)
        mask[:, 50::100] = 255
        Image.fromarray(mask).save(self.root / "mask.png")
        Image.new("RGB", (1024, 512), (200, 200, 200)).save(self.root / "image.png")
        cell = {"image": "image.png", "mask": "mask.png"}
        pixels = self.draw(style="mask", columns=list("ABCDE"), rows=[{"cells": [cell] * 5}])
        row = pixels[pixels.shape[0] * 2 // 3]
        red = (row[:, 0] - row[:, 1] > 15).astype(int)
        self.assertEqual((np.diff(red) == 1).sum(), 10 * 5)

    def test_every_venue_sets_the_width_and_an_explicit_width_wins(self):
        panel = {"kind": "line", "xlabel": "x", "ylabel": "y", "series": [{"name": "Ours", "x": [1, 2], "y": [1, 2]}]}
        actual = {"icml": (3.25, 6.75), "aaai": (3.3, 7.0), "neurips": (5.5, 5.5), "eccv": (4.803, 4.803)}
        for venue, widths in actual.items():
            for span, printed in zip(("column", "full"), widths):
                self.assertAlmostEqual(fig.venue_width(venue, span) / printed, 1, delta=0.02)
        self.assertEqual(len({tuple(spec.values()) for spec in fig.VENUES.values()}), 3)
        for venue, spec in fig.VENUES.items():
            for size, span in (("single", "column"), ("double", "full")):
                with self.subTest(venue=venue, size=size):
                    pixels = self.draw(venue=venue, size=size, panels=[panel])
                    self.assertAlmostEqual(pixels.shape[1] / 300, spec[span], delta=0.01)
        self.assertEqual(self.draw(venue="another", width=4, panels=[panel]).shape[1], 1200)

    def test_ignored_or_hidden_values_are_errors(self):
        def panel(kind, series, **extra):
            return {"kind": kind, "xlabel": "x", "ylabel": "y", "series": [{"name": "Ours", **series}], **extra}
        line = {"x": [1, 2], "y": [1, 2]}
        bar = {"y": [60, 80]}
        self.draw(panels=[panel("line", line)])
        self.draw(panels=[panel("bar", bar, labels=["a", "b"], ylim=[0, 80])])
        for bad in (panel("line", {**line, "err": [1, 1], "interval": "std"}),
                    panel("bar", bar, labels=["a", "b"], ylim=[0, 50]),
                    panel("bar", {**bar, "err": [1, 1], "interval": "std"}, labels=["a", "b"], ylim=[0, 80]),
                    panel("bar", {**bar, "lo": [1, 1], "hi": [2, 2]}, labels=["a", "b"])):
            with self.subTest(bad), self.assertRaises(ValueError):
                self.draw(panels=[bad])

    def test_limits_cannot_hide_a_whole_series(self):
        from matplotlib import pyplot as plt

        panel = dict(xlabel="Step", ylabel="AP", xlim=[0, 2], ylim=[0, 1], ref=1,
                     series=[dict(name="A", x=[0, 1], y=[0.71, 0.65]),
                             dict(name="B", x=[0, 1], y=[80, 58])])
        for kind in ("scatter", "line"):
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, "B.*limits"):
                self.draw(panels=[dict(panel, kind=kind)])
            plt.close("all")
        self.assertFalse((self.root / "out.png").exists())

    def test_zoom_distinguishes_points_from_connecting_segments(self):
        from matplotlib import pyplot as plt

        panel = dict(xlabel="x", ylabel="y", xlim=[1, 3], ylim=[1, 3],
                     series=[dict(name="A", x=[0, 2], y=[2, 4])])
        # Each axis contains a coordinate, but neither pair is in the window.
        with self.assertRaisesRegex(ValueError, "A.*limits"):
            self.draw(panels=[dict(panel, kind="scatter")])
        plt.close("all")
        # A line can cross the entire viewport with both endpoints outside it.
        crossing = dict(name="A", x=[0, 4], y=[2, 2])
        pixels = self.draw(panels=[dict(panel, kind="line", series=[crossing])],
                           colors={"A": "#ff0000"}, legend=False)
        self.assertGreater((pixels == [255, 0, 0]).all(axis=2).sum(axis=1).max(), 100)
        self.draw(panels=[dict(panel, kind="scatter", series=[dict(crossing, x=[0, 1])])])

    def test_upper_limit_includes_visible_curve_and_ecdf_plateau(self):
        for kind, data in (("line", dict(x=[.5, 1], y=[1, 1])),
                           ("ecdf", dict(values=[.2, .3, .5]))):
            with self.subTest(kind=kind):
                panel = dict(kind=kind, xlabel="x", ylabel="y", xlim=[.6, .9], ylim=[0, 1],
                             series=[dict(name="A", **data)])
                pixels = self.draw(width=3.25, panels=[panel], legend=False, colors={"A": "#ff0000"})
                self.assertGreater((pixels == [255, 0, 0]).all(axis=2).sum(), 100)

    def test_log_scale_rejects_nonpositive_reference(self):
        panel = dict(kind="line", xlabel="x", ylabel="y", xlog=True,
                     series=[dict(name="A", x=[10, 100], y=[.5, .8])])
        for ref in (0, -1):
            with self.subTest(ref=ref), self.assertRaisesRegex(ValueError, "Log requires positive"):
                self.draw(panels=[dict(panel, ref=ref)])
        self.draw(panels=[dict(panel, ref=20)])

    def test_category_limits_must_include_entire_bars(self):
        from matplotlib import pyplot as plt
        panel = dict(kind="bar", xlabel="Method", ylabel="Score", labels=list("ABC"),
                     series=[dict(name="Ours", y=[1, 2, 3])])
        pixels = self.draw(panels=[dict(panel, xlim=[-.5, 2.5])], colors={"Ours": "#ff0000"})
        red = (pixels == [255, 0, 0]).all(axis=2).sum(axis=0) > 10
        self.assertEqual((np.diff(red.astype(int)) == 1).sum(), 3)
        grouped = dict(panel, series=panel["series"] + [dict(name="Other", y=[2, 3, 1])])
        for style, bad in (("paper", dict(panel, xlim=[-.5, 1.5])),
                           ("paper", dict(grouped, xlim=[-.35, 2.5])),
                           ("paper", dict(panel, kind="delta", ylim=[-.5, 2.35])),
                           ("signed", dict(panel, kind="delta", ylim=[0, 2]))):
            with self.subTest(style=style, panel=bad):
                try:
                    with self.assertRaisesRegex(ValueError, "lim cuts off a bar"):
                        self.draw(style=style, panels=[bad])
                finally:
                    plt.close("all")

    def test_gray_values_outside_the_range_are_reported(self):
        Image.new("L", (32, 32), 128).save(self.root / "gray.png")
        for limit, reported in ((255, False), (1, True)):
            with patch("sys.stderr", new_callable=StringIO) as stderr:
                self.draw(columns=["A"], gray_range=[0, limit], rows=[{"cells": ["gray.png"]}])
            self.assertEqual("outside gray_range" in stderr.getvalue(), reported)


class ImageGridInputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
            import image_grid
        cls.grid = image_grid

    def load(self, source):
        return np.asarray(self.grid._load(source))

    def test_slight_overshoot_does_not_darken_unit_range_images(self):
        unit = np.full((4, 4, 3), 0.5)
        over = unit.copy()
        over[0, 0] = 1.02
        with self.assertWarnsRegex(UserWarning, "clipped"):
            loaded = self.load(over)
        np.testing.assert_array_equal(loaded[1:], self.load(unit)[1:])
        self.assertEqual(loaded[0, 0, 0], 255)
        self.assertEqual(self.load(unit)[0, 0, 0], 128)

    def test_byte_range_floats_masks_and_invalid_values(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            self.assertEqual(self.load(np.array([[0., 100.], [200., 255.]])).tolist(), [[0, 100], [200, 255]])
            self.assertEqual(self.load(np.array([[False, True]])).tolist(), [[0, 255]])
            self.assertEqual(self.load(np.array([[0, 1]])).tolist(), [[0, 255]])
        with self.assertRaisesRegex(ValueError, "NaN"):
            self.load(np.array([[0.5, np.nan]]))

    def test_crop_labels_sit_above_their_own_crops_in_every_row(self):
        from matplotlib import pyplot as plt
        names = ["Bicubic", "Ours", "HR"]
        for boxes, headers in (([(.1, .1, .4, .15), (.1, .1, .1, .3)], 2), ([(.1, .1, .2, .2)] * 2, 1)):
            with self.subTest(boxes=boxes), plt.rc_context():
                rows = [[Image.new("RGB", (600, 400), "gray")] * 3] * 2
                chart = self.grid.make_crop_grid(rows, boxes, col_labels=names)
                labels = [t for t in chart.texts if t.get_text() in names]
                self.assertEqual(len(labels), headers * 3)
                crops = [ax.get_position() for i, ax in enumerate(chart.axes) if i % 4]
                for i, crop in enumerate(crops):
                    above = min((t for t in labels if t.get_position()[1] > crop.y1), key=lambda t: (
                        t.get_position()[1], abs(t.get_position()[0] - (crop.x0 + crop.x1) / 2)))
                    self.assertEqual(above.get_text(), names[i % 3])
                    self.assertAlmostEqual(above.get_position()[0], (crop.x0 + crop.x1) / 2, delta=0.005)
                plt.close(chart)

    def test_zoom_must_cover_a_pixel_after_alignment_and_rounding(self):
        from matplotlib import pyplot as plt
        rows = [[Image.new("L", (1000, 1000)), Image.new("L", (100, 100))]]
        for box in ((0, 0, .001, .2), (.3, .5, .2, .001)):
            for mode in ("inset", "below", "crop"):
                with self.subTest(mode=mode, box=box), self.assertRaisesRegex(ValueError, "pixel"):
                    if mode == "crop":
                        self.grid.make_crop_grid(rows, box)
                    else:
                        self.grid.make_grid(rows, zooms=box, zoom_mode=mode)
        # A single pixel at the far edge is a valid crop.
        plt.close(self.grid.make_crop_grid(rows, (.99, .99, .01, .01), dpi=30))

    def test_mismatched_labels_and_boxes_are_errors(self):
        rows = [[Image.new("RGB", (32, 32))] * 3]
        for bad in ({"col_labels": ["A", "B"]}, {"row_labels": ["1", "2"]}, {"zooms": (0.9, 0.1, 0.2, 0.2)},
                    {"zooms": (0.1, 0.1, 20, 20)}):
            with self.subTest(bad), self.assertRaises(ValueError):
                self.grid.make_grid(rows, **bad)
        with self.assertRaises(ValueError):
            self.grid.make_crop_grid(rows, (0, 0, .5, .5), cell_captions=[["1", "2"]])

    def test_thin_lines_survive_shrinking_and_portrait_images_keep_resolution(self):
        from matplotlib import pyplot as plt
        image = np.full((1024, 1024, 3), 200, np.uint8)
        image[:, 50::100] = (255, 0, 0)
        with tempfile.TemporaryDirectory(dir=REPO) as work, plt.rc_context():
            plt.close(self.grid.make_grid([[image] * 5], out=str(Path(work) / "grid")))
            with Image.open(Path(work) / "grid.png") as saved:
                row = np.asarray(saved.convert("RGB")).astype(int)[saved.height // 2]
        self.assertEqual((np.diff((row[:, 0] - row[:, 1] > 25).astype(int)) == 1).sum(), 10 * 5)
        self.assertEqual(self.grid._downsample(Image.new("L", (100, 400)), 100).size, (100, 400))

    def test_16_bit_png_keeps_gradation(self):
        with tempfile.TemporaryDirectory(dir=REPO) as work:
            path = Path(work) / "depth.png"
            Image.fromarray(np.array([[0, 257, 32896, 65535]], np.uint16)).save(path)
            self.assertEqual(self.load(path)[0].tolist(), [0, 1, 128, 255])

    def test_spec_accepts_zooms_on_any_row(self):
        from matplotlib import pyplot as plt
        with tempfile.TemporaryDirectory(dir=REPO) as work, plt.rc_context():
            folder = Path(work)
            Image.new("RGB", (32, 32), "blue").save(folder / "a.png")
            for zoomed in (0, 1):
                rows = [{"images": ["a.png"]}, {"images": ["a.png"]}]
                rows[zoomed]["zooms"] = [[0.1, 0.1, 0.3, 0.3]]
                spec = folder / "spec.json"
                spec.write_text(json.dumps({"rows": rows, "out": str(folder / "grid")}))
                self.grid.main(["--spec", str(spec)])
                # Two full images plus one inset. Only the zoomed row carries a box.
                chart = plt.gcf()
                self.assertEqual(len(chart.axes), 3)
                self.assertEqual(len(chart.axes[zoomed].patches), 1)
                plt.close(chart)
