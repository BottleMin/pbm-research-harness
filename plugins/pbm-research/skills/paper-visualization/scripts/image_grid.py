"""
image_grid.py — qualitative-comparison grids (Input | baselines ... | Ours | GT) for papers.

Handles the tedious parts that are easy to get wrong by hand:
  * every image in a row is aligned to the same size/aspect (center-crop + resize),
  * the figure is built at the venue's exact printed width with tight, uniform gaps,
  * zoom-in boxes are given in *normalized* coords so one box applies to every method,
    the crops are taken from full-resolution pixels and enlarged with nearest-neighbour
    (shows real pixels, no viewer-side blur),
  * method labels use the paper font, with "Ours" in bold,
  * images are downsampled to what the print resolution can show.

Python use
----------
    from image_grid import make_grid
    make_grid(
        rows=[["s1/input.png", "s1/edsr.png", "s1/ours.png", "s1/gt.png"],
              ["s2/input.png", "s2/edsr.png", "s2/ours.png", "s2/gt.png"]],
        col_labels=["Input", "EDSR", "Ours", "GT"],
        zooms=[[(0.55, 0.30, 0.2, 0.2)], [(0.1, 0.6, 0.25, 0.25)]],   # per row, list of boxes
        venue="cvpr", span="full", zoom_mode="below", out="figures/qualitative")

CLI use
-------
    # files laid out as results/<row>/<col>.png
    python image_grid.py --pattern "results/{row}/{col}.png" \
        --rows scene1 scene2 --cols input edsr swinir ours gt \
        --col-labels Input EDSR SwinIR Ours GT --ours Ours \
        --zoom 0.55,0.30,0.2,0.2 --zoom-mode inset --venue cvpr --span full \
        --out figures/qualitative

    # or everything in a JSON spec (see --help)
    python image_grid.py --spec grid.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import warnings
from typing import Sequence

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle as fs  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

BOX_COLORS = ["#D55E00", "#0072B2", "#E69F00", "#009E73"]  # Okabe–Ito, distinct per box


# ----------------------------------------------------------------------------- images
def _to_uint8(arr: np.ndarray) -> np.ndarray:
    """Convert [0, 1] or [0, 255] data to uint8 without letting slight overshoot pick the range."""
    if arr.dtype == np.uint8:
        return arr
    if not np.isfinite(arr).all():
        raise ValueError("image contains NaN or infinite values")
    low, high = float(arr.min()), float(arr.max())
    if arr.dtype.kind == "f":
        # Model outputs in [0, 1] often overshoot. A true 0-255 image never peaks at 2.
        limit = 1 if high <= 2 else 255
    elif arr.dtype == np.uint16 and high > 255:
        limit = 65535
    else:
        limit = 1 if high <= 1 else 255
    if low < 0 or high > limit:
        warnings.warn(f"image values [{low:g}, {high:g}] clipped to [0, {limit}]", stacklevel=3)
    return (np.clip(arr.astype(float) / limit, 0, 1) * 255).round().astype(np.uint8)


def _load(img) -> Image.Image:
    if isinstance(img, Image.Image):
        im = img
    elif isinstance(img, np.ndarray):
        im = Image.fromarray(_to_uint8(img))
    else:
        im = Image.open(img)
    if im.mode.startswith("I;16") or (im.mode == "I" and im.format == "PNG"):
        # 16-bit files use the full range. Pillow's RGB conversion would saturate them.
        im = Image.fromarray((np.asarray(im).astype(float) / 257).round().astype(np.uint8))
    elif im.mode in ("I", "F"):
        im = Image.fromarray(_to_uint8(np.asarray(im)))
    if im.mode not in ("RGB", "L"):
        im = im.convert("RGB")
    return im


def _fit(im: Image.Image, size: tuple[int, int], upscale: str = "nearest") -> Image.Image:
    """Center-crop to the target aspect, then resize to `size` (w, h).

    Images smaller than the target (e.g. the LR input) are enlarged with nearest-neighbour by
    default so the reader sees the actual input pixels; a smooth upscale would make LR look
    like the Bicubic baseline.
    """
    tw, th = size
    w, h = im.size
    target_ar, ar = tw / th, w / h
    if abs(ar - target_ar) > 1e-3:
        if ar > target_ar:  # too wide
            nw = int(round(h * target_ar)); x0 = (w - nw) // 2
            im = im.crop((x0, 0, x0 + nw, h))
        else:
            nh = int(round(w / target_ar)); y0 = (h - nh) // 2
            im = im.crop((0, y0, w, y0 + nh))
    if im.size != (tw, th):
        enlarging = im.size[0] < tw
        method = {"nearest": Image.NEAREST, "lanczos": Image.LANCZOS, "bicubic": Image.BICUBIC}[upscale]
        im = im.resize((tw, th), method if enlarging else Image.LANCZOS)
    return im


def _pixel_box(size, box):
    """Round both endpoints on the aligned reference grid before laying out the figure."""
    x, y, bw, bh = box
    w, h = size
    left, top = round(x * w), round(y * h)
    right, bottom = round((x + bw) * w), round((y + bh) * h)
    if right <= left or bottom <= top:
        raise ValueError(f"box {box} must cover at least one pixel on the {w}x{h} reference image")
    return left, top, right, bottom


def _enlarge(im: Image.Image, width_px: int, resample: str) -> Image.Image:
    method = {"nearest": Image.NEAREST, "lanczos": Image.LANCZOS, "bicubic": Image.BICUBIC}[resample]
    k = int(np.ceil(width_px / im.size[0]))
    return im.resize((im.size[0] * k, im.size[1] * k), method) if k > 1 else _downsample(im, width_px)


def _downsample(im: Image.Image, width_px: int) -> Image.Image:
    """Average down to the printed width. Dropping pixels instead would lose thin lines and defects."""
    if im.size[0] <= width_px:
        return im
    return im.resize((max(1, width_px), max(1, int(im.size[1] * width_px / im.size[0]))), Image.LANCZOS)


def _show(ax, im: Image.Image):
    arr = np.asarray(im)
    ax.imshow(arr, cmap="gray" if arr.ndim == 2 else None, interpolation="none",
              vmin=0, vmax=255)
    ax.set_axis_off()


# ----------------------------------------------------------------------------- layout
def _check_layout(rows, col_labels, row_labels, boxes):
    """Reject input that would silently put a label or box on the wrong image."""
    nc = len(rows[0])
    if any(len(r) != nc for r in rows):
        raise ValueError(f"every row needs the same number of images, got {[len(r) for r in rows]}")
    if col_labels and len(col_labels) != nc:
        raise ValueError(f"{len(col_labels)} column labels for {nc} columns")
    if row_labels and len(row_labels) != len(rows):
        raise ValueError(f"{len(row_labels)} row labels for {len(rows)} rows")
    for box in boxes:
        x, y, w, h = box
        if min(x, y) < 0 or min(w, h) <= 0 or max(x + w, y + h) > 1 + 1e-6:
            raise ValueError(f"box {box} must be (x, y, w, h) in fractions inside the image")


def make_grid(rows: Sequence[Sequence], col_labels: Sequence[str] | None = None,
              row_labels: Sequence[str] | None = None, zooms=None,
              venue: str = "cvpr", span="full", ours: str | Sequence[str] = "Ours",
              zoom_mode: str = "inset", zoom_frac: float = 0.42, zoom_corner: str = "auto",
              zoom_resample: str = "nearest", label_pos: str = "bottom", gap_pt: float = 1.5,
              ref_col: int | None = None, fontsize: float = 8, dpi: int = 300,
              box_lw: float = 0.8, upscale_resample: str = "nearest",
              out: str | None = None):
    """Build the grid and (optionally) save it. Returns the matplotlib Figure.

    rows       : list of rows; each row is a list of image paths / PIL images / arrays.
    zooms      : None, one list of boxes applied to every row, or one list of boxes per row.
                 A box is (x, y, w, h) in [0, 1] image fractions, origin top-left.
    zoom_mode  : 'inset' (enlarged crop in a corner of each image) or 'below'
                 (crops in a strip under each image; best for 2+ boxes or fine detail).
    ref_col    : column whose size all others are aligned to (default: last = usually GT).
    dpi        : print resolution of the embedded images and of the saved file.
    upscale_resample : how images smaller than the reference (LR inputs) are enlarged.
    """
    fs.setup(venue, fontsize=fontsize)
    nr, nc = len(rows), len(rows[0])
    ours_set = {ours} if isinstance(ours, str) else set(ours)
    ref_col = nc - 1 if ref_col is None else ref_col

    # normalise zooms to per-row lists
    if zooms is None:
        zooms = [[] for _ in range(nr)]
    elif len(zooms) and isinstance(zooms[0], (int, float)):
        zooms = [[tuple(zooms)] for _ in range(nr)]
    elif len(zooms) and len(zooms[0]) and all(isinstance(b, (int, float)) for b in zooms[0]):
        zooms = [list(map(tuple, zooms)) for _ in range(nr)]   # same boxes for all rows
    zooms = [[tuple(b) for b in rz] for rz in zooms]
    assert len(zooms) == nr, "zooms must be one list per row (or one list for all rows)"
    _check_layout(rows, col_labels, row_labels, [b for rz in zooms for b in rz])

    # ---------- geometry (inches)
    W = fs.width(venue, span)
    gap = gap_pt / 72
    lab_h = fontsize * 1.55 / 72 if col_labels else 0
    rlab_w = fontsize * 1.6 / 72 if row_labels else 0
    cw = (W - rlab_w - (nc - 1) * gap) / nc

    loaded, pixel_boxes = [], []
    row_h = []          # main image height per row
    strip_h = []        # zoom strip height per row (below mode)
    for r, row in enumerate(rows):
        ims = [_load(p) for p in row]
        ref = ims[ref_col]
        ims = [_fit(im, ref.size, upscale_resample) for im in ims]
        loaded.append(ims)
        pixel_boxes.append([_pixel_box(ref.size, box) for box in zooms[r]])
        ar = ref.size[1] / ref.size[0]
        row_h.append(cw * ar)
        if zoom_mode == "below" and zooms[r]:
            k = len(zooms[r])
            sub_w = (cw - (k - 1) * gap) / k
            # strip height = tallest crop at sub_w width
            hs = [sub_w * (y1 - y0) / (x1 - x0) for x0, y0, x1, y1 in pixel_boxes[r]]
            strip_h.append(max(hs))
        else:
            strip_h.append(0.0)

    H = sum(row_h) + sum(strip_h) + gap * sum(1 for s in strip_h if s) + gap * (nr - 1) + lab_h
    fig = plt.figure(figsize=(W, H))
    fig.set_layout_engine("none")  # axes are placed by hand

    def frac(x, y, w, h):  # inches from top-left -> figure fraction from bottom-left
        return [x / W, 1 - (y + h) / H, w / W, h / H]

    y = lab_h if label_pos == "top" else 0.0
    max_px = int(cw * dpi)
    for r in range(nr):
        for c in range(nc):
            x = rlab_w + c * (cw + gap)
            ax = fig.add_axes(frac(x, y, cw, row_h[r]))
            im = loaded[r][c]
            shown = _downsample(im, max_px)
            _show(ax, shown)
            # draw boxes (in pixel coords of the downsampled image)
            sw, sh = shown.size
            for k, b in enumerate(zooms[r]):
                col = BOX_COLORS[k % len(BOX_COLORS)]
                ax.add_patch(Rectangle((b[0] * sw - 0.5, b[1] * sh - 0.5), b[2] * sw, b[3] * sh,
                                       fill=False, ec=col, lw=box_lw))
            if zoom_mode == "inset" and zooms[r]:
                b = zooms[r][0]
                crop = im.crop(pixel_boxes[r][0])
                iw = cw * zoom_frac
                ih = iw * crop.size[1] / crop.size[0]
                if ih > row_h[r] * 0.6:  # keep inset reasonably sized
                    ih = row_h[r] * 0.6; iw = ih * crop.size[0] / crop.size[1]
                corner = zoom_corner
                if corner == "auto":  # corner farthest from the box, so the inset never hides it
                    cx, cy = b[0] + b[2] / 2, b[1] + b[3] / 2
                    corner = ("upper" if cy > 0.5 else "lower") + " " + ("left" if cx > 0.5 else "right")
                ix = x + (cw - iw if "right" in corner else 0)
                iy = y + (row_h[r] - ih if "lower" in corner else 0)
                iax = fig.add_axes(frac(ix, iy, iw, ih))
                _show(iax, _enlarge(crop, int(iw * dpi), zoom_resample))
                iax.set_axis_on(); iax.set_xticks([]); iax.set_yticks([]); iax.grid(False)
                for s in iax.spines.values():
                    s.set_visible(True); s.set_edgecolor(BOX_COLORS[0]); s.set_linewidth(box_lw * 1.25)
            elif zoom_mode == "below" and zooms[r]:
                k = len(zooms[r]); sub_w = (cw - (k - 1) * gap) / k
                for j, box in enumerate(pixel_boxes[r]):
                    crop = im.crop(box)
                    zax = fig.add_axes(frac(x + j * (sub_w + gap), y + row_h[r] + gap, sub_w, strip_h[r]))
                    _show(zax, _enlarge(crop, int(sub_w * dpi), zoom_resample))
                    zax.set_axis_on(); zax.set_xticks([]); zax.set_yticks([]); zax.grid(False)
                    for s in zax.spines.values():
                        s.set_visible(True); s.set_edgecolor(BOX_COLORS[j % len(BOX_COLORS)])
                        s.set_linewidth(box_lw * 1.25)
            if row_labels and c == 0:
                fig.text((rlab_w * 0.45) / W, 1 - (y + row_h[r] / 2) / H, row_labels[r],
                         rotation=90, ha="center", va="center", fontsize=fontsize)
        y += row_h[r] + (strip_h[r] + gap if strip_h[r] else 0) + gap

    if col_labels:
        ly = (lab_h * 0.5) if label_pos == "top" else (H - lab_h * 0.5)
        for c, lab in enumerate(col_labels):
            x = rlab_w + c * (cw + gap) + cw / 2
            fig.text(x / W, 1 - ly / H, lab, ha="center", va="center", fontsize=fontsize,
                     fontweight="bold" if lab in ours_set else "normal")

    if out:
        fs.save(fig, out, dpi=dpi)
    return fig


def make_crop_grid(rows: Sequence[Sequence], boxes, col_labels: Sequence[str] | None = None,
                   ref_col: int | None = None, ref_label: str | None = None,
                   row_labels: Sequence[str] | None = None, cell_captions=None,
                   venue: str = "cvpr", span="full", ours: str | Sequence[str] = "Ours",
                   zoom_resample: str = "nearest", gap_pt: float = 1.5, ref_gap_pt: float = 5,
                   fontsize: float = 8, dpi: int = 300, box_lw: float = 0.9,
                   box_color: str = BOX_COLORS[0], upscale_resample: str = "nearest",
                   out: str | None = None):
    """Compact 'reference + crops' layout, common in restoration/SR papers:

        [ full reference image with box ] | crop(method 1) | crop(method 2) | ... | crop(GT)

    One row per (sample, box). Every crop is the same region, enlarged; only the reference
    is shown whole, so many methods fit in little height. Use when the differences are in
    fine detail and there are 5+ methods; use make_grid when global structure differs.

    rows          : list of rows; each row lists every method's image (same order as col_labels).
    boxes         : one (x, y, w, h) per row (normalized, origin top-left), or one for all rows.
    ref_col       : which image to show whole on the left (default: last = GT/HR).
    ref_label     : label above the reference column (e.g. "HR"); None = no label.
    cell_captions : optional per-row lists of per-crop text (e.g. "28.41/0.871").
                    An entry may be (text, True) to render it bold (e.g. the best value).
    """
    fs.setup(venue, fontsize=fontsize)
    nr, nc = len(rows), len(rows[0])
    ours_set = {ours} if isinstance(ours, str) else set(ours)
    ref_col = nc - 1 if ref_col is None else ref_col
    if len(boxes) == 4 and isinstance(boxes[0], (int, float)):
        boxes = [tuple(boxes)] * nr
    assert len(boxes) == nr, "give one box per row, or one box for all rows"
    _check_layout(rows, col_labels, row_labels, boxes)
    if cell_captions and [len(r) for r in cell_captions] != [nc] * nr:
        raise ValueError(f"cell_captions must give {nc} captions for each of the {nr} rows")

    W = fs.width(venue, span)
    gap, rgap = gap_pt / 72, ref_gap_pt / 72
    lab_h = fontsize * 1.6 / 72 if (col_labels or ref_label) else 0
    cap_h = fontsize * 1.45 / 72 if cell_captions else 0
    rlab_w = fontsize * 1.6 / 72 if row_labels else 0

    loaded, geo, pixel_boxes = [], [], []
    for r, row in enumerate(rows):
        ims = [_load(p) for p in row]
        ref = ims[ref_col]
        ims = [_fit(im, ref.size, upscale_resample) for im in ims]
        loaded.append(ims)
        pixel_boxes.append(_pixel_box(ref.size, boxes[r]))
        x0, y0, x1, y1 = pixel_boxes[r]
        ar_ref = ref.size[0] / ref.size[1]                       # width / height
        ar_box = (x1 - x0) / (y1 - y0)
        # all cells share the row height h: solve W = rlab + h*ar_ref + rgap + nc*h*ar_box + (nc-1)*gap
        h = (W - rlab_w - rgap - (nc - 1) * gap) / (ar_ref + nc * ar_box)
        geo.append((h, h * ar_ref, h * ar_box))

    # Rows with different aspects put their columns at different x, so one header cannot label them all.
    starts = [[ref_w, *(ref_w + c * (crop_w + gap) for c in range(nc))] for _, ref_w, crop_w in geo]
    header_every_row = any(abs(a - b) > 1 / 72 for row in starts for a, b in zip(row, starts[0]))
    H = lab_h * (nr if header_every_row else 1) + sum(g[0] + cap_h for g in geo) + gap * (nr - 1)
    fig = plt.figure(figsize=(W, H))
    fig.set_layout_engine("none")

    def frac(x, y, w, h):
        return [x / W, 1 - (y + h) / H, w / W, h / H]

    y = 0.0
    for r in range(nr):
        h, ref_w, crop_w = geo[r]
        if lab_h and (r == 0 or header_every_row):
            ly = 1 - (y + lab_h * 0.5) / H
            if ref_label:
                fig.text((rlab_w + ref_w / 2) / W, ly, ref_label, ha="center", va="center")
            for c, lab in enumerate(col_labels or []):
                x = rlab_w + ref_w + rgap + c * (crop_w + gap) + crop_w / 2
                fig.text(x / W, ly, lab, ha="center", va="center",
                         fontweight="bold" if lab in ours_set else "normal")
            y += lab_h
        b = boxes[r]
        ref = loaded[r][ref_col]
        shown = _downsample(ref, int(ref_w * dpi))
        ax = fig.add_axes(frac(rlab_w, y, ref_w, h))
        _show(ax, shown)
        sw, sh = shown.size
        ax.add_patch(Rectangle((b[0] * sw - 0.5, b[1] * sh - 0.5), b[2] * sw, b[3] * sh,
                               fill=False, ec=box_color, lw=box_lw))
        x0 = rlab_w + ref_w + rgap
        for c in range(nc):
            x = x0 + c * (crop_w + gap)
            zax = fig.add_axes(frac(x, y, crop_w, h))
            _show(zax, _enlarge(loaded[r][c].crop(pixel_boxes[r]), int(crop_w * dpi), zoom_resample))
            if cell_captions:
                cap = cell_captions[r][c]
                txt, bold = (cap if isinstance(cap, tuple) else (cap, False))
                fig.text((x + crop_w / 2) / W, 1 - (y + h + cap_h * 0.5) / H, txt, ha="center",
                         va="center", fontsize=fontsize - 1, fontweight="bold" if bold else "normal")
        if row_labels:
            fig.text(rlab_w * 0.45 / W, 1 - (y + h / 2) / H, row_labels[r], rotation=90,
                     ha="center", va="center", fontsize=fontsize)
        y += h + cap_h + gap

    if out:
        fs.save(fig, out, dpi=dpi)
    return fig


# ----------------------------------------------------------------------------- CLI
def _parse_box(s: str):
    vals = [float(v) for v in s.split(",")]
    if len(vals) != 4:
        raise argparse.ArgumentTypeError("zoom box must be x,y,w,h (fractions)")
    return tuple(vals)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--spec", help="JSON with keys: rows (list of {images, label?, zooms?}), "
                   "col_labels, and any make_grid keyword (venue, span, ours, zoom_mode, out, ...)")
    p.add_argument("--pattern", help='path pattern with {row} and {col}, e.g. "res/{row}/{col}.png"')
    p.add_argument("--rows", nargs="+"); p.add_argument("--cols", nargs="+")
    p.add_argument("--col-labels", nargs="+"); p.add_argument("--row-labels", nargs="+")
    p.add_argument("--zoom", type=_parse_box, action="append",
                   help="x,y,w,h in [0,1]; repeat for several boxes (applied to every row)")
    p.add_argument("--zoom-mode", default="inset", choices=["inset", "below"])
    p.add_argument("--zoom-corner", default="auto", help="auto | lower right | upper left | ...")
    p.add_argument("--ours", nargs="+", default=["Ours"])
    p.add_argument("--venue", default="cvpr"); p.add_argument("--span", default="full")
    p.add_argument("--label-pos", default="bottom", choices=["top", "bottom"])
    p.add_argument("--fontsize", type=float, default=8)
    p.add_argument("--dpi", type=int, default=300)
    p.add_argument("--out", default="figures/qualitative")
    a = p.parse_args(argv)

    if a.spec:
        with open(a.spec, encoding="utf-8") as f:
            spec = json.load(f)
        base = os.path.dirname(os.path.abspath(a.spec))
        row_specs = spec.pop("rows")
        rows = [[os.path.join(base, im) for im in r["images"]] for r in row_specs]
        kw = dict(spec)
        if any("zooms" in r for r in row_specs):
            kw["zooms"] = [r.get("zooms", []) for r in row_specs]
        if any("label" in r for r in row_specs) and "row_labels" not in kw:
            kw["row_labels"] = [r.get("label", "") for r in row_specs]
        kw.setdefault("out", a.out)
        make_grid(rows, **kw)
        return

    if not (a.pattern and a.rows and a.cols):
        p.error("give --spec, or --pattern with --rows and --cols")
    rows = [[a.pattern.format(row=r, col=c) for c in a.cols] for r in a.rows]
    make_grid(rows, col_labels=a.col_labels or a.cols, row_labels=a.row_labels,
              zooms=a.zoom, venue=a.venue, span=float(a.span) if a.span not in ("full", "column") else a.span,
              ours=a.ours, zoom_mode=a.zoom_mode, zoom_corner=a.zoom_corner, label_pos=a.label_pos,
              fontsize=a.fontsize, dpi=a.dpi, out=a.out)


if __name__ == "__main__":
    main()
