"""Portable Matplotlib defaults for research figures and scientific MP4s."""
from pathlib import Path
import os
import warnings
import matplotlib as mpl
from matplotlib import font_manager as fm
from matplotlib.animation import FFMpegWriter
from cycler import cycler

FAMILY = "Times New Roman"
COLORS = ("#0072B2", "#009E73", "#CC79A7", "#56B4E9", "#E69F00", "#000000", "#F0E442")
FOCUS = "#D55E00"
WIDTHS = {"cvpr": (3.281, 6.875), "iccv": (3.281, 6.875), "icml": (3.25, 6.75),
          "eccv": (4.803, 4.803), "neurips": (5.5, 5.5), "iclr": (5.5, 5.5)}

def width(venue="icml", *, full=False):
    """Approximate inches. Prefer measured manuscript dimensions."""
    return WIDTHS[venue.lower()][int(full)]

def method_colors(order, highlight="Ours"):
    """Pass the full project order even when a panel omits methods."""
    order = list(order)
    base = [n for n in order if n != highlight]
    if len(order) != len(set(order)) or len(base) > len(COLORS):
        raise ValueError("Use unique names and at most seven baselines")
    colors = dict(zip(base, COLORS))
    return {n: FOCUS if n == highlight else colors[n] for n in order}

DASH = ("-", "--", "-.", ":", (0, (6, 2, 1, 2)), (0, (3, 1)), (0, (1, 1)))
MARK = ("o", "s", "^", "D", "v", "P", "X")

def configure(*, font=FAMILY, strict=None, video=False):
    """Call after third-party style setup, before constructing any axes."""
    if strict is None:
        strict = os.getenv("PAPER_STRICT_FONT", "0") == "1"
    source = os.getenv("PAPER_FONT_DIR")
    if source:
        folder = Path(source).expanduser()
        if not folder.is_dir():
            raise FileNotFoundError(folder)
        for path in sorted(folder.iterdir()):
            if path.suffix.lower() in (".ttf", ".otf", ".ttc"):
                fm.fontManager.addfont(str(path))
    for candidate in dict.fromkeys([font, "Times", "Liberation Serif", "Nimbus Roman", "TeX Gyre Termes", "STIXGeneral", "DejaVu Serif"]):
        try:
            path = fm.findfont(fm.FontProperties(family=[candidate]), fallback_to_default=False)
            family = fm.FontProperties(fname=path).get_name()
            if family.casefold() == candidate.casefold():
                break
        except ValueError:
            pass
    else:
        raise RuntimeError("No supported serif font found")
    if family.casefold() != font.casefold():
        message = f"{font} unavailable. Preview fallback: {family}. Set PAPER_FONT_DIR to a licensed font directory."
        if strict:
            raise RuntimeError(message)
        warnings.warn(message, stacklevel=2)
    mpl.rcdefaults()
    mpl.rcParams.update({
        "font.family": [family], "font.size": 8, "font.weight": "normal",
        "mathtext.fontset": "stix", "text.usetex": False,
        "axes.titlesize": 8, "axes.titleweight": "normal", "axes.labelsize": 8,
        "axes.edgecolor": "black", "axes.linewidth": .6, "axes.grid": True,
        "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
        "grid.alpha": .35, "grid.linewidth": .4, "grid.linestyle": "-",
        "axes.labelpad": 2, "axes.titlepad": 3, "errorbar.capsize": 1.5,
        "axes.facecolor": "white", "figure.facecolor": "white", "savefig.facecolor": "white",
        "axes.prop_cycle": cycler(color=COLORS),
        "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
        "legend.frameon": False, "legend.handlelength": 1.6, "legend.handletextpad": .4,
        "legend.borderaxespad": .3, "legend.columnspacing": 1,
        "lines.linewidth": 1.2, "lines.markersize": 3.5,
        "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.dpi": 300,
        "figure.dpi": 240 if video else 150, "savefig.bbox": None,
    })
    for axis in ("x", "y"):
        mpl.rcParams.update({axis+"tick.direction":"out", axis+"tick.major.width":.6,
                             axis+"tick.major.size":2.5, axis+"tick.major.pad":2,
                             axis+"tick.minor.size":1.5, axis+"tick.minor.width":.4})
    return family

def series(index, *, color=None, markers=True, mono=False):
    if not 0 <= index < len(COLORS):
        raise ValueError("Split panels with more than seven series")
    return dict(color="black" if mono else color or COLORS[index],
                linestyle=DASH[index] if mono else "-", linewidth=1.2,
                marker=(MARK[index] if mono else "o") if markers else None,
                markersize=3.5, markerfacecolor="white" if mono else "auto",
                markeredgewidth=.7)

def panel(ax, letter, text=""):
    ax.set_title(f"({letter}) {text}".rstrip(), loc="left", fontweight="bold", fontsize=8)

def save(fig, stem, *, dpi=300):
    """Write exactly two files at the designed physical size."""
    stem=Path(stem)
    stem.parent.mkdir(parents=True,exist_ok=True)
    fig.canvas.draw()
    for fmt in ("png", "pdf"):
        fig.savefig(str(stem)+"."+fmt, dpi=dpi, bbox_inches=None)

def movie(fig, update, frames, path, *, fps=30, width=1920, height=1080):
    """Update existing artists. Preallocate axes and use fixed limits before calling."""
    if min(width,height,fps)<=0 or width%2 or height%2:
        raise ValueError("Use positive fps and even frame dimensions")
    if not FFMpegWriter.isAvailable():
        raise RuntimeError("FFmpeg with libx264 is required")
    if abs(fig.get_figwidth()/fig.get_figheight()-width/height)>1e-6:
        raise ValueError("Figure and movie must have the same aspect ratio")
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    dpi=width/fig.get_figwidth()
    fig.set_dpi(dpi)
    fig.canvas.draw()
    fig.set_layout_engine("none")
    axes=tuple(fig.axes)
    def geometry():
        return [(ax.get_xlim(),ax.get_ylim(),ax.get_position().bounds) for ax in fig.axes]
    initial=geometry()
    writer=FFMpegWriter(fps=fps,codec="libx264",extra_args=[
        "-pix_fmt","yuv420p","-crf","17","-movflags","+faststart","-threads","2"])
    with mpl.rc_context({"savefig.bbox":None}), writer.saving(fig,str(path),dpi=dpi):
        if writer.frame_size != (width,height):
            raise ValueError("Pixel rounding changed the frame size. Use figsize=(8,4.5) for 1080p")
        for frame in frames:
            update(frame)
            if tuple(fig.axes)!=axes or geometry()!=initial:
                raise ValueError("Frame changed axes, limits or layout")
            writer.grab_frame(facecolor="white")
