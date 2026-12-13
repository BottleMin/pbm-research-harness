"""Portable Matplotlib defaults for research figures and scientific MP4s."""
from pathlib import Path
import os
import warnings
import matplotlib as mpl
from matplotlib import font_manager as fm
from matplotlib.animation import FFMpegWriter
from cycler import cycler

FAMILY = "Times New Roman"
COLORS = ("#202020", "#25558B", "#A33031", "#26674F", "#735485", "#895323", "#526574")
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
    for candidate in dict.fromkeys([font, "Liberation Serif", "STIXGeneral", "DejaVu Serif"]):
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
        "font.family": [family], "font.size": 9, "font.weight": "normal",
        "mathtext.fontset": "stix", "text.usetex": False,
        "axes.titlesize": 9, "axes.titleweight": "normal", "axes.labelsize": 9,
        "axes.edgecolor": "black", "axes.linewidth": .65, "axes.grid": False,
        "axes.facecolor": "white", "figure.facecolor": "white", "savefig.facecolor": "white",
        "axes.prop_cycle": cycler(color=COLORS) + cycler(linestyle=DASH),
        "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
        "legend.frameon": False, "legend.handlelength": 2.5, "legend.labelspacing": .28,
        "legend.borderaxespad": .45, "lines.linewidth": 1.15, "lines.markersize": 3.8,
        "lines.markeredgewidth": .8, "lines.markerfacecolor": "white",
        "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
        "svg.hashsalt": "research-paper", "savefig.dpi": 400,
        "figure.dpi": 240 if video else 120, "savefig.bbox": None,
    })
    for axis in ("x", "y"):
        mpl.rcParams.update({axis+"tick.direction":"in",axis+"tick.major.width":.65,
                             axis+"tick.major.size":3,axis+"tick.major.pad":3,
                             axis+"tick.minor.size":1.6,axis+"tick.minor.width":.45})
    return family

def series(index, *, markers=True):
    """Use the same zero-based method index throughout one manuscript."""
    if not 0 <= index < len(COLORS):
        raise ValueError("Use a stable index 0..6 or split the panels")
    return dict(color=COLORS[index], linestyle=DASH[index], linewidth=1.15,
                marker=MARK[index] if markers else None, markersize=3.8,
                markerfacecolor="white", markeredgewidth=.8)

def panel(ax, letter, text):
    """Attach the identifier below the x label, inside layout calculations."""
    label = ax.get_xlabel()
    ax.set_xlabel((label+"\n" if label else "")+f"({letter}) {text}".rstrip(), linespacing=1.5)

def save(fig, stem, formats=("pdf","png")):
    stem=Path(stem)
    stem.parent.mkdir(parents=True,exist_ok=True)
    fig.canvas.draw()
    for fmt in formats:
        fig.savefig(str(stem)+"."+fmt, dpi=400, bbox_inches=None)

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
