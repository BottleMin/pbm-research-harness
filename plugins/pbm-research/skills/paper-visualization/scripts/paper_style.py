"""Portable Matplotlib defaults for research figures and scientific MP4s."""
from pathlib import Path
import os
import re
from tempfile import TemporaryDirectory
import matplotlib as mpl
from matplotlib import font_manager as fm
from matplotlib.animation import FFMpegWriter
from cycler import cycler

FAMILY = "STIXGeneral"
COLORS = ("#0072B2", "#009E73", "#CC79A7", "#56B4E9", "#E69F00", "#000000", "#F0E442")
FOCUS = "#D55E00"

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

def font_path(font=None):
    """Resolve the requested face in this Python environment, without substitution."""
    name = font if font is not None else FAMILY
    default = name.casefold() == FAMILY.casefold()
    source = None if default else os.getenv("PAPER_FONT_DIR")
    unreadable = []
    if source:
        folder = Path(source).expanduser().resolve()
        if not folder.is_dir():
            raise FileNotFoundError(f"PAPER_FONT_DIR is not a directory: {folder}")
        known = {entry.fname for entry in fm.fontManager.ttflist}
        for path in sorted(folder.iterdir()):
            if not path.is_file() or path.suffix.lower() not in (".ttf", ".otf", ".ttc") or str(path) in known:
                continue
            try:
                face = fm.get_font(str(path))
            except (RuntimeError, OSError, ValueError):
                # System directories can include unsupported bitmap faces.
                unreadable.append(path.name)
                continue
            if face.family_name.casefold() == name.casefold():
                fm.fontManager.addfont(str(path))
    try:
        path = fm.findfont(fm.FontProperties(family=[name]), fallback_to_default=False)
        if fm.get_font(path).family_name.casefold() == name.casefold():
            return Path(path)
    except (ValueError, OSError):
        pass
    if default:
        raise RuntimeError(f"{FAMILY} not found. Check the Matplotlib font data in this Python environment.")
    details = f" Could not read: {', '.join(unreadable[:3])}." if unreadable else ""
    raise RuntimeError(
        f"{name} not found. Set PAPER_FONT_DIR to the installed font directory "
        f"in the environment running Python, then retry. No substitute was used.{details}"
    )


def configure(*, font=None, strict=True, video=False, fontsize=8):
    """Apply a common style. The legacy strict keyword no longer enables fallback."""
    family = fm.get_font(str(font_path(font))).family_name
    mpl.rcdefaults()
    mpl.rcParams.update({
        "font.family": [family], "font.size": fontsize, "font.weight": "normal",
        "mathtext.fontset": "stix" if family == FAMILY else "custom",
        "mathtext.rm": family,
        "mathtext.it": family + ":italic", "mathtext.bf": family + ":bold",
        "mathtext.cal": family + ":italic",
        "text.usetex": False, "svg.fonttype": "none",
        "axes.titlesize": fontsize, "axes.titleweight": "normal", "axes.labelsize": fontsize,
        "axes.edgecolor": "black", "axes.linewidth": .6, "axes.grid": True,
        "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
        "grid.alpha": .35, "grid.linewidth": .4, "grid.linestyle": "-",
        "axes.labelpad": 2, "axes.titlepad": 3, "errorbar.capsize": 1.5,
        "axes.facecolor": "white", "figure.facecolor": "white", "savefig.facecolor": "white",
        "axes.prop_cycle": cycler(color=COLORS),
        "xtick.labelsize": fontsize - 1, "ytick.labelsize": fontsize - 1,
        "legend.fontsize": fontsize - 1, "legend.title_fontsize": fontsize - 1,
        "legend.frameon": False, "legend.handlelength": 1.6, "legend.handletextpad": .4,
        "legend.borderaxespad": .3, "legend.columnspacing": 1,
        "lines.linewidth": 1.2, "lines.markersize": 3.5,
        "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.dpi": 300,
        "figure.dpi": 240 if video else 150, "savefig.bbox": None,
    })
    if video:
        # Keep the axis title above VS Code's playback controls in a 16:9 preview.
        mpl.rcParams["figure.subplot.bottom"] = .24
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

def _check_numbers(fig):
    """Check visible numeric labels in display pixels, including newly revealed values."""
    for ax in fig.axes:
        labels = [(t.get_window_extent(), t.get_text()) for t in ax.texts
                  if t.get_visible() and t.get_in_layout() and not getattr(t, "arrow_patch", None)
                  and re.fullmatch(r"[+−-]?\d+(?:\.\d+)?%?", t.get_text().strip())]
        active = []
        for box, value in sorted(labels, key=lambda item: item[0].x0):
            active = [(b, v) for b, v in active if b.x1 > box.x0]
            for other, previous in active:
                if other.overlaps(box):
                    raise ValueError(f"Numeric labels overlap: {previous} and {value}. Move the labels and preserve the data positions.")
            active.append((box, value))


def save(fig, stem, *, dpi=300, **kwargs):
    """Write a PNG at the designed physical size."""
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    fig.canvas.draw()
    _check_numbers(fig)
    kwargs.setdefault("bbox_inches", None)
    fig.savefig(f"{stem}.png", format="png", dpi=dpi, **kwargs)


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
        "-pix_fmt","yuv420p","-tag:v","avc1","-crf","17","-movflags","+faststart","-threads","2"])
    # Publish only a complete encode. A late transition can invalidate the layout.
    with TemporaryDirectory(dir=path.parent) as folder:
        output = Path(folder) / path.name
        with mpl.rc_context({"savefig.bbox": None}), writer.saving(fig, str(output), dpi=dpi):
            if writer.frame_size != (width, height):
                raise ValueError("Pixel rounding changed the frame size. Use figsize=(8,4.5) for 1080p")
            for frame in frames:
                update(frame)
                if tuple(fig.axes) != axes or geometry() != initial:
                    raise ValueError("Frame changed axes, limits or layout")
                _check_numbers(fig)
                writer.grab_frame(facecolor="white")
        output.replace(path)
