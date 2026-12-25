"""
figstyle.py — matplotlib presets for AI-conference figures (CVPR/ICCV/ECCV/ICML/NeurIPS/ICLR).

Keep venue_specs.py beside this module when using it in a project.

Typical use
-----------
    import figstyle as fs
    fs.setup("cvpr")                               # fonts, sizes, line widths
    fig, ax = fs.figure("cvpr", span="column", aspect=0.62)
    colors = fs.method_colors(["DDPM", "DDIM", "Ours"], ours="Ours")
    ...
    fs.save(fig, "figures/ablation")               # -> ablation.png

Design choices (why):
- The figure is created at the *exact* printed width, so 8 pt in matplotlib is 8 pt in
  the paper. Scaling a 10-inch figure down to a 3.3-inch column is the #1 cause of
  unreadable plots.
- For optional PDF export, fonts are embedded as TrueType (Type 42). Type 3 fonts are rejected by some
  submission systems / camera-ready checkers and look bad when zoomed.
- The palette is Okabe–Ito (colorblind-safe). "Ours" gets the strongest color; baselines
  get calmer ones so the reader's eye lands on the contribution.
"""
from __future__ import annotations

import os
import warnings
from pathlib import Path
from typing import Iterable, Sequence

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager

import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from venue_specs import VENUES, venue_spec, width  # noqa: E402,F401

# Okabe–Ito. Baselines draw from PALETTE in order; orange sits late because it is close to
# OURS_COLOR (vermillion) — the first baselines should never be confusable with Ours.
OKABE_ITO = {
    "blue": "#0072B2",
    "vermillion": "#D55E00",
    "green": "#009E73",
    "orange": "#E69F00",
    "skyblue": "#56B4E9",
    "purple": "#CC79A7",
    "yellow": "#F0E442",
    "black": "#000000",
}
PALETTE = [OKABE_ITO[k] for k in ("blue", "green", "purple", "skyblue", "orange", "black", "yellow")]
OURS_COLOR = OKABE_ITO["vermillion"]
BASELINE_GRAY = "#8C8C8C"

SERIF_CANDIDATES = ["Times New Roman", "Times", "Nimbus Roman", "Nimbus Roman No9 L",
                    "TeX Gyre Termes", "Liberation Serif", "STIXGeneral", "DejaVu Serif"]
SANS_CANDIDATES = ["Helvetica", "Arial", "Nimbus Sans", "TeX Gyre Heros",
                   "Liberation Sans", "DejaVu Sans"]


def _first_available(candidates: Sequence[str]) -> str:
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in available:
            return name
    return candidates[-1]


def setup(venue: str = "cvpr", fontsize: float = 8, family: str = "serif",
          usetex: bool = False) -> None:
    """Apply rcParams for the venue. fontsize is the *printed* size in pt (7–9 is typical)."""
    venue_spec(venue)  # validate
    folder = os.getenv("PAPER_FONT_DIR")
    if folder:
        for path in Path(folder).expanduser().iterdir():
            if path.suffix.lower() in {".ttf", ".otf", ".ttc"}:
                font_manager.fontManager.addfont(str(path))
    if family == "serif":
        font = _first_available(SERIF_CANDIDATES)
        if font != "Times New Roman":
            message = f"Times New Roman unavailable. Fallback: {font}. Set PAPER_FONT_DIR."
            if os.getenv("PAPER_STRICT_FONT") == "1":
                raise RuntimeError(message)
            warnings.warn(message, stacklevel=2)
        mathfont = "stix"
    else:
        font = _first_available(SANS_CANDIDATES)
        mathfont = "dejavusans"

    mpl.rcParams.update({
        # fonts
        "font.family": family,
        f"font.{family}": [font] + (SERIF_CANDIDATES if family == "serif" else SANS_CANDIDATES),
        "mathtext.fontset": mathfont,
        "text.usetex": usetex,
        "font.size": fontsize,
        "axes.titlesize": fontsize,
        "axes.labelsize": fontsize,
        "xtick.labelsize": fontsize - 1,
        "ytick.labelsize": fontsize - 1,
        "legend.fontsize": fontsize - 1,
        "legend.title_fontsize": fontsize - 1,
        # embed fonts as TrueType, never Type 3
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        # lines & markers sized for print
        "lines.linewidth": 1.2,
        "lines.markersize": 3.5,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.minor.width": 0.4,
        "ytick.minor.width": 0.4,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "xtick.minor.size": 1.5,
        "ytick.minor.size": 1.5,
        "xtick.major.pad": 2,
        "ytick.major.pad": 2,
        "axes.labelpad": 2,
        "axes.titlepad": 3,
        "patch.linewidth": 0.5,
        "errorbar.capsize": 1.5,
        # clean axes
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "savefig.bbox": None,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "axes.axisbelow": True,
        "grid.linewidth": 0.4,
        "grid.alpha": 0.35,
        "grid.linestyle": "-",
        "axes.prop_cycle": mpl.cycler(color=PALETTE),
        "legend.frameon": False,
        "legend.handlelength": 1.6,
        "legend.handletextpad": 0.4,
        "legend.columnspacing": 1.0,
        "legend.borderaxespad": 0.3,
        # layout & output
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "figure.constrained_layout.use": True,
        "figure.constrained_layout.h_pad": 0.02,
        "figure.constrained_layout.w_pad": 0.02,
        "image.cmap": "viridis",
    })


def figure(venue: str = "cvpr", span="column", aspect: float = 0.62,
           height: float | None = None, nrows: int = 1, ncols: int = 1, **kwargs):
    """Create a figure at the exact printed size. aspect = height / width (ignored if height)."""
    w = width(venue, span)
    h = height if height is not None else w * aspect
    fig, axes = plt.subplots(nrows, ncols, figsize=(w, h), **kwargs)
    return fig, axes


def method_colors(methods: Iterable[str], ours: str | Sequence[str] | None = "Ours",
                  baselines_gray: bool = False) -> dict:
    """Map method name -> color. 'ours' (one name or several variants) gets the highlight color.

    baselines_gray=True paints every baseline gray (good for bar charts with one hero bar).
    """
    ours_set = {ours} if isinstance(ours, str) else set(ours or [])
    colors, i = {}, 0
    for m in methods:
        if m in ours_set:
            colors[m] = OURS_COLOR
        elif baselines_gray:
            colors[m] = BASELINE_GRAY
        else:
            colors[m] = PALETTE[i % len(PALETTE)]
            i += 1
    return colors


def label_panels(axes, labels=None, loc=(-0.02, 1.02), fontweight="bold", **kw):
    """Put (a), (b), ... at the top-left of each axes."""
    axes = list(getattr(axes, "flat", axes))
    labels = labels or [f"({chr(97 + i)})" for i in range(len(axes))]
    for ax, lab in zip(axes, labels):
        ax.text(*loc, lab, transform=ax.transAxes, ha="right", va="bottom",
                fontweight=fontweight, **kw)


def bar_labels(ax, bars, fmt="{:.1f}", pad=1.5, fontsize=None, **kw):
    """Write the value on top of each bar (use sparingly: only when exact numbers matter)."""
    fs = fontsize or mpl.rcParams["xtick.labelsize"] - 0.5
    for b in bars:
        hgt = b.get_height()
        ax.annotate(fmt.format(hgt), (b.get_x() + b.get_width() / 2, hgt),
                    xytext=(0, pad), textcoords="offset points",
                    ha="center", va="bottom", fontsize=fs, **kw)


def legend_above(fig_or_ax, ncol=None, **kw):
    """One shared legend centered above the plot(s) — keeps the data area free.

    Pass a Figure for a multi-panel figure (deduplicated handles from all axes; needs the
    constrained layout that setup() enables) or a single Axes.
    """
    is_figure = isinstance(fig_or_ax, mpl.figure.Figure)
    axes = fig_or_ax.axes if is_figure else [fig_or_ax]
    handles, labels, seen = [], [], set()
    for ax in axes:
        for h, l in zip(*ax.get_legend_handles_labels()):
            if l not in seen and not l.startswith("_"):
                seen.add(l); handles.append(h); labels.append(l)
    ncol = ncol or len(labels)
    if is_figure:
        return fig_or_ax.legend(handles, labels, loc="outside upper center", ncol=ncol, **kw)
    return fig_or_ax.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 1.0),
                            ncol=ncol, **kw)


def plain_log_axis(ax, axis: str = "x", base: float = 10, ticks=None):
    """Log scale with plain tick labels (1, 2, 4, 8 / 10, 100, 1k) instead of 2^k or 10^k.

    Superscript exponents render at ~70% of the tick font size, i.e. ~5 pt in print.
    """
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter

    def fmt(v, _):
        for div, suf in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "k")):
            if abs(v) >= div:
                return f"{v / div:g}{suf}"
        return f"{v:g}"

    a = getattr(ax, f"{axis}axis")
    getattr(ax, f"set_{axis}scale")("log", base=base)
    if ticks is not None:
        a.set_major_locator(FixedLocator(ticks))
    a.set_major_formatter(FuncFormatter(fmt))
    a.set_minor_formatter(NullFormatter())


def save(fig, stem: str, formats=("png",), dpi: int = 300, **kw) -> list[str]:
    """Save at the exact figure size (no bbox cropping, so the printed size stays as designed)."""
    os.makedirs(os.path.dirname(os.path.abspath(stem)), exist_ok=True)
    out = []
    for ext in formats:
        path = f"{stem}.{ext}"
        fig.savefig(path, dpi=dpi, **kw)
        out.append(path)
    w, h = fig.get_size_inches()
    print(f"saved {', '.join(out)}  ({w:.2f} x {h:.2f} in)")
    return out
