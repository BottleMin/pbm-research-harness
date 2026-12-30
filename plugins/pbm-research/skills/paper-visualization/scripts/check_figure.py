"""
check_figure.py — pre-submission checks for a figure PDF/PNG or research MP4.

    python check_figure.py figures/ablation.png --venue icml --span column
    python check_figure.py figures/*.pdf --venue cvpr --span full
    python check_figure.py figures/comparison.mp4

PNG checks decode the pixels, reject uniform output on white, and compare the print resolution
and the designed width (pixels / stored dpi) with the venue. Text shrinks with the figure.
Verify the plotted values against the source separately.

PDF checks:
  * printed width vs. the venue's column/text width -> the scale LaTeX will apply.
    Every font size below is reported *after* that scale, because that is what readers see.
  * smallest / median text size in pt (needs pdfplumber, falls back to pdftotext -bbox).
    < 6 pt is unreadable in print; aim for 7–9 pt (caption text is 9 pt in most templates).
  * fonts: all embedded, and no Type 3 fonts (some camera-ready checkers reject them,
    and they render poorly). Fix with rcParams pdf.fonttype = 42 (figstyle.setup does it).
  * raster images inside the PDF and their effective DPI at printed size
    (a plot that is entirely one raster image was probably saved as PNG->PDF).
  * file size (big PDFs slow down reviewers' viewers and can hit upload limits).

Exit code is 1 if any check FAILs, so it can sit in a Makefile.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from venue_specs import VENUES, width as venue_width  # noqa: E402  (no matplotlib needed)

OK, WARN, FAIL, SKIP = "OK  ", "WARN", "FAIL", "SKIP"


def _run(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if result.returncode:
        raise ValueError(f"{cmd[0]} exited {result.returncode}: {result.stderr.strip()}")
    return result.stdout


def _table(cmd, header):
    # Poppler prints column names and a separator even when there are no rows.
    lines = _run(cmd).splitlines()
    if len(lines) < 2 or not lines[0].startswith(header) or not lines[1].startswith("---"):
        raise ValueError(f"{cmd[0]} returned an invalid table")
    return [line.split() for line in lines[2:] if line.strip()]


def page_size_in(pdf):
    try:
        import pypdf
        box = pypdf.PdfReader(pdf).pages[0].mediabox
        return float(box.width) / 72, float(box.height) / 72
    except ImportError:
        pass
    if shutil.which("pdfinfo"):
        m = re.search(r"Page size:\s+([\d.]+) x ([\d.]+) pts", _run(["pdfinfo", pdf]))
        if m:
            return float(m.group(1)) / 72, float(m.group(2)) / 72
    # last resort: read the MediaBox straight from the file
    m = re.search(rb"/MediaBox\s*\[\s*([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)",
                  open(pdf, "rb").read())
    if m:
        x0, y0, x1, y1 = (float(v) for v in m.groups())
        return (x1 - x0) / 72, (y1 - y0) / 72
    return None, None


def text_sizes(pdf):
    try:
        import pdfplumber
        with pdfplumber.open(pdf) as doc:
            # pdfplumber's "size" is the bbox height, which is wrong for rotated text
            # (y-axis labels); use the bbox width for non-upright glyphs instead.
            sizes = [round(ch["size"] if ch.get("upright", True) else ch["x1"] - ch["x0"], 2)
                     for ch in doc.pages[0].chars if ch["text"].strip() and ch["text"] not in ".,:;'`-"]
        return sizes, "pdfplumber"
    except ImportError:
        pass
    if shutil.which("pdftotext"):
        out = _run(["pdftotext", "-bbox", pdf, "-"])
        hs = [float(m.group(2)) - float(m.group(1))
              for m in re.finditer(r'yMin="([\d.]+)"[^>]*yMax="([\d.]+)"', out)]
        return [h / 1.15 for h in hs], "pdftotext-bbox (approx.)"
    return [], None


def _pypdf_walk(pdf):
    """Yield (kind, obj) for fonts and image XObjects on page 1, including nested forms."""
    import pypdf
    page = pypdf.PdfReader(pdf).pages[0]
    seen = set()

    def walk(res):
        if res is None:
            return
        res = res.get_object()
        for _, f in (res.get("/Font") or {}).items():
            yield "font", f.get_object()
        for _, x in (res.get("/XObject") or {}).items():
            x = x.get_object()
            if id(x) in seen:
                continue
            seen.add(id(x))
            if x.get("/Subtype") == "/Image":
                yield "image", x
            elif x.get("/Subtype") == "/Form":
                yield from walk(x.get("/Resources"))

    yield from walk(page.get("/Resources"))


def fonts(pdf):
    """List fonts as {name, type, emb}. Uses poppler's pdffonts, else pypdf. None = can't check."""
    if shutil.which("pdffonts"):
        rows = []
        for parts in _table(["pdffonts", pdf], "name"):
            if len(parts) < 7 or parts[-5] not in ("yes", "no"):
                raise ValueError("pdffonts returned an invalid font row")
            emb = parts[-5]
            rows.append({"name": parts[0], "type": " ".join(parts[1:3]) if parts[1] == "Type" else parts[1],
                         "emb": emb})
        return rows
    try:
        rows = []
        for kind, f in _pypdf_walk(pdf):
            if kind != "font":
                continue
            sub = str(f.get("/Subtype", "?")).lstrip("/")
            desc = f.get("/FontDescriptor")
            if sub == "Type0" and f.get("/DescendantFonts"):
                desc = f["/DescendantFonts"][0].get_object().get("/FontDescriptor")
            desc = desc.get_object() if desc is not None else {}
            emb = "yes" if sub == "Type3" or any(k in desc for k in ("/FontFile", "/FontFile2", "/FontFile3")) else "no"
            rows.append({"name": str(f.get("/BaseFont", "?")).lstrip("/"),
                         "type": "Type 3" if sub == "Type3" else sub, "emb": emb})
        return rows
    except ImportError:
        pass
    raw = open(pdf, "rb").read()   # last resort: can still catch Type 3
    if b"/Type3" in raw:
        return [{"name": "?", "type": "Type 3", "emb": "?"}]
    return None


def images(pdf):
    """List raster images as {w, h, xppi, yppi}; ppi is None without poppler. None = can't check."""
    if shutil.which("pdfimages"):
        imgs = []
        for p in _table(["pdfimages", "-list", pdf], "page"):
            if len(p) < 15:
                raise ValueError("pdfimages returned an invalid image row")
            if p[2] == "image":
                # The object ID takes two fields for references and one for [inline].
                imgs.append({"w": int(p[3]), "h": int(p[4]), "xppi": float(p[-4]), "yppi": float(p[-3])})
        return imgs
    try:
        return [{"w": int(x["/Width"]), "h": int(x["/Height"]), "xppi": None, "yppi": None}
                for kind, x in _pypdf_walk(pdf) if kind == "image"]
    except ImportError:
        return None


def _scale_result(w, h, target, scale, venue, span):
    status = OK if 0.97 <= scale <= 1.03 else (WARN if 0.85 <= scale <= 1.15 else FAIL)
    return status, (f"size {w:.2f} x {h:.2f} in; {venue} {span} width = {target:.2f} in "
                    f"-> LaTeX scales by {scale:.2f}"
                    + ("" if status == OK else "  (re-create the figure at the target width "
                                               "instead of letting LaTeX rescale it)"))


def check_pdf(pdf, venue, span, min_pt, scale_override=None):
    res = []
    try:
        w, h = page_size_in(pdf)
        sizes, how = text_sizes(pdf)
        fl = fonts(pdf)
        imgs = images(pdf)
    except Exception as error:  # Each optional PDF parser raises its own types for damaged files.
        return [(FAIL, f"PDF inspection failed: {type(error).__name__}: {error}")]

    target = venue_width(venue, span) if venue else None
    scale = 1.0
    if w and target:
        scale = scale_override or target / w
        res.append(_scale_result(w, h, target, scale, venue, span))
    elif w:
        res.append((OK, f"size {w:.2f} x {h:.2f} in"))

    else:
        res.append((SKIP, "Page size unavailable. Check PDF dimensions manually."))

    if sizes:
        eff = sorted(s * scale for s in sizes)
        smin, smed = eff[0], statistics.median(eff)
        if smin >= min_pt:
            status, note = OK, ""
        elif smed >= min_pt:
            status, note = WARN, (f"; a few glyphs are at {smin:.1f} pt — usually exponents/sub-"
                                  "scripts (e.g. 10^3 tick labels) or tiny annotations; "
                                  "prefer plain tick labels or larger annotation text")
        else:
            status, note = FAIL, "; main labels are too small — raise font sizes or shrink the figure less"
        res.append((status, f"text size at print: min {smin:.1f} pt, median {smed:.1f} pt "
                            f"[{how}] (target >= {min_pt} pt, ideally 7–9 pt){note}"))
        if smed > 11:
            res.append((WARN, f"median text {smed:.1f} pt is larger than the 10 pt body text; "
                              "figure text usually sits at 7–9 pt"))
    elif how is None:
        res.append((SKIP, "text-size check skipped: needs `pip install pdfplumber` or poppler (pdftotext)"))
    else:
        res.append((WARN, "no vector text found — labels may be rasterized (PNG pasted into PDF?)"))

    if fl is None:
        res.append((SKIP, "font check skipped: needs poppler (pdffonts) or `pip install pypdf`"))
    else:
        t3 = [f for f in fl if "Type 3" in f["type"]]
        notemb = [f for f in fl if f["emb"] == "no"]
        if t3:
            res.append((FAIL, f"Type 3 fonts: {', '.join(f['name'] for f in t3)} -> set pdf.fonttype=42"))
        if notemb:
            res.append((FAIL, f"fonts not embedded: {', '.join(f['name'] for f in notemb)}"))
        if fl and not t3 and not notemb:
            res.append((OK, f"fonts embedded, no Type 3 "
                            f"({', '.join(sorted({f['name'].split('+')[-1] for f in fl}))})"))

    if imgs is None:
        res.append((SKIP, "raster-image check skipped: needs poppler (pdfimages) or `pip install pypdf`"))
    elif imgs:
        if imgs[0]["xppi"] is None:
            res.append((OK, f"{len(imgs)} raster image(s) (effective ppi needs poppler's pdfimages)"))
        else:
            ppi = min(min(i["xppi"], i["yppi"]) / scale for i in imgs)
            res.append((WARN if ppi < 200 else OK, f"{len(imgs)} raster image(s); lowest effective ppi {ppi:.0f}"
                        + (" (< 200 ppi looks soft in print; fine if that is the images' native resolution, "
                           "otherwise raise dpi or use higher-resolution sources)" if ppi < 200 else "")))
        if len(imgs) == 1 and how and not sizes:
            res.append((WARN, "One raster image and no detected text. Confirm that any plot lines and labels remain vector."))

    mb = os.path.getsize(pdf) / 1e6
    res.append((OK if mb < 3 else WARN, f"file size {mb:.2f} MB" + ("" if mb < 3 else
               " (large: lower dpi in image grids, or rasterize=True only on dense scatter layers)")))
    return res


def check_png(png, venue, span):
    from PIL import Image
    try:
        with Image.open(png, formats=["PNG"]) as im:
            width, height = im.size
            dpi = im.info.get("dpi", (0, 0))[0]
            im.load()
            # Transparent pixels may carry different RGB values but print identically.
            if "A" in im.getbands() or "transparency" in im.info:
                rgba = im.convert("RGBA")
                visible = Image.new("RGB", im.size, "white")
                visible.paste(rgba, mask=rgba.getchannel("A"))
            else:
                visible = im.convert("RGB") if im.mode == "P" else im
            extrema = visible.getextrema()
            if len(visible.getbands()) == 1:
                extrema = (extrema,)
            if all(low == high for low, high in extrema):
                return [(FAIL, "PNG is uniform on a white background. Check the rendered content.")]
    except (OSError, ValueError) as error:
        return [(FAIL, f"PNG inspection failed: {error}")]

    target = venue_width(venue, span) if venue else None
    res = [(OK, f"{width} x {height} px")]
    if target:
        ppi = width / target
        # Venues sharing a layout differ slightly in width, so allow the same 3% as the scale check.
        adequate = width >= int(0.97 * 300 * target)
        res.append((OK if adequate else WARN, f"{ppi:.2f} ppi at {target:.2f} in print width"
                    + ("" if adequate else " (prefer >= 300 ppi)")))
        if dpi > 97:  # 72 and 96 are screen defaults, not a designed print size.
            res.append(_scale_result(width / dpi, height / dpi, target, target * dpi / width, venue, span))
        else:
            res.append((SKIP, "no print dpi stored, so text size cannot be judged. View the PNG at the printed width"))
    return res


def check_mp4(path):
    """Check the PBM playback profile and decode the stream, not just the extension."""
    try:
        data = json.loads(_run([
            "ffprobe", "-v", "error", "-count_frames", "-of", "json", "-show_entries",
            "format=format_name:stream=codec_type,codec_name,codec_tag_string,pix_fmt,width,height,"
            "avg_frame_rate,duration,nb_frames,nb_read_frames", os.path.abspath(path),
        ]))
        if "mp4" not in data["format"]["format_name"].split(","):
            raise ValueError("Not an MP4 container")
        tracks = data["streams"]
        videos = [s for s in tracks if s["codec_type"] == "video"]
        if len(videos) != 1:
            raise ValueError("Expected one video track")
        v = videos[0]
        if (v["codec_name"], v["codec_tag_string"], v["pix_fmt"]) != ("h264", "avc1", "yuv420p"):
            raise ValueError("Use H.264 (avc1) with yuv420p for VS Code preview")
        if any(s["codec_type"] == "audio" and s["codec_name"] != "mp3" for s in tracks):
            raise ValueError("VS Code preview requires a supported audio track such as MP3")
        n = int(v["nb_read_frames"])
        if n < 1 or n != int(v.get("nb_frames", n)) or float(v["duration"]) <= 0:
            raise ValueError("Empty or incomplete video")
        return [(OK, f'H.264 avc1 yuv420p, {v["width"]} x {v["height"]}, '
                     f'{v["avg_frame_rate"]} fps, {n} frames, {v["duration"]} s')]
    except (OSError, KeyError, TypeError, ValueError, subprocess.TimeoutExpired) as error:
        return [(FAIL, f"MP4 inspection failed: {error}")]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+")
    p.add_argument("--venue", choices=sorted(VENUES))
    p.add_argument("--span", default="column", help="column | full | fraction of full width (e.g. 0.48)")
    p.add_argument("--min-pt", type=float, default=6.5)
    a = p.parse_args(argv)
    span = a.span if a.span in ("column", "full") else float(a.span)
    failed = False
    for f in a.files:
        print(f"\n== {f}")
        if f.lower().endswith(".mp4"):
            res = check_mp4(f)
        elif f.lower().endswith(".pdf"):
            res = check_pdf(f, a.venue, span, a.min_pt)
        else:
            res = check_png(f, a.venue, span)
        for status, msg in res:
            print(f"  [{status}] {msg}")
            failed |= status == FAIL
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
