# Qualitative comparison grids

The figure where reviewers decide whether they *believe* your numbers. The job is a fair,
legible side-by-side: same samples, same crops, same size for every method, with the
differences pointed out.

## Choosing a layout — decide from the situation, not by habit

There is no single right layout. Before building, look at the images and answer three
questions, then pick the layout whose strengths match:

1. **Where are the differences?** Whole-image (structure, color, composition, semantics —
   generation, editing, segmentation, depth) vs. fine detail (texture, edges, text, noise —
   SR, denoising, deblurring, compression).
2. **How many methods × samples?** Each extra column shrinks every image; each extra row
   adds height.
3. **How much space?** A main-paper `figure*` that's taller than ~40% of the page (~3.5–4 in)
   crowds out text; reviewers notice. Extra samples belong in the supplementary.

| Situation | Layout | Function |
|---|---|---|
| Differences are global; ≤ ~6 methods | **Full grid**: rows = samples, columns = methods | `make_grid` (no zooms) |
| Global differences but a few local details also matter | Full grid + **inset** zoom (one box) | `make_grid(zoom_mode="inset")` |
| Detail matters at several spots; space is available | Full grid + **zoom strip** under each image (2–3 boxes) | `make_grid(zoom_mode="below")` |
| Differences are in fine detail; 5+ methods, or space is tight; restoration/SR style with per-image metrics | **Reference + crops**: one full reference image with a box, then the same crop from every method, metrics under each crop | `make_crop_grid` |
| Few samples, very wide images (panoramas, video frames, long sequences) | **Transposed**: rows = methods, columns = samples/frames | `make_grid` with rows/columns swapped, method names as `row_labels` |
| Many samples of one method (diversity, prompts) | Plain image mosaic without method columns | `make_grid`, labels optional |

If two layouts fit, prefer the one that shows the claimed difference at a readable size in
the least height. When the choice isn't obvious, it's fine to render two candidates quickly
and pick by looking (or show both to the user). Say which layout you chose and why in the
hand-over note.

## Layout conventions

- **Columns = methods, rows = samples** (unless transposed as above). Order columns as
  `Input | baseline (oldest → strongest) | Ours | GT/Reference`. Ours next to GT lets the
  reader compare the two that matter most. (Transpose — rows = methods — only when there
  are many samples and few methods, or images are very wide.)
- Labels: method names under (or over) the columns in the paper font; **Ours in bold**.
  Optional per-row labels on the left (dataset or prompt). For text-to-image, put the prompt
  as a row label or in a line above the row in italics.
- Gaps: thin and uniform (~1–2 pt). No axes, ticks or frames around images.
- Show a metric under each image (e.g. PSNR/LPIPS) only if it's per-image and helps; bold
  the best. `make_grid` doesn't do this automatically — add with `fig.text` or extra rows.

## Zoom-in boxes

Fine-grained differences (texture, edges, text, artifacts) are invisible at 1.5 inches.

- Pick regions where methods **actually differ** — look at the full-resolution images
  side by side first (crop the same box from each method and view them) before committing.
  Choosing a region where Ours is visibly better is normal; choosing it honestly means it
  is representative, and the caption should not claim more than the box shows.
- Boxes are in normalized `(x, y, w, h)` with origin top-left, so one box applies to all
  methods even if their resolutions differ. Both dimensions must cover at least one pixel
  after the endpoints are rounded on the reference image grid.
- `zoom_mode="inset"`: one box, enlarged crop in the corner farthest from the box (auto).
  Compact; good for 4–6 columns.
- `zoom_mode="below"`: 1–3 boxes shown as a strip under each image, each crop framed in
  the same color as its box. Better for super-resolution/restoration where detail is the
  point.
- Crops are enlarged with nearest-neighbour by default (true pixels, no extra
  blur). Use `zoom_resample="lanczos"` for smooth natural images if blockiness
  distracts.

## Fairness and integrity

- Same samples for all methods; no per-method cherry-picked samples. If results come from
  the baselines' released checkpoints, say so in the caption.
- Same preprocessing: identical crop, resize, color space and normalization. `make_grid`
  center-crops and resizes every image in a row to the reference column (default: last
  column, i.e. GT); if a method outputs a different resolution, mention it.
- Don't sharpen, color-correct or contrast-stretch only some methods. If you visualize
  depth/flow/attention with a colormap, use the same colormap and the **same value range**
  for all methods in a row.
- Include at least one failure case or a sample where baselines are competitive when the
  paper has the space (often in supplementary) — reviewers trust it more.

## File size

Each image is averaged down to what the printed cell can show at `dpi` (default 300), and the file is
saved at the same `dpi`. Raise it to 450 only when the venue asks for more, and watch the file
size. Keep full-resolution comparisons for the
supplementary material or project page.

## Attention maps / heatmap overlays

```python
import numpy as np
from PIL import Image
import matplotlib as mpl

def overlay(img_path, heat, alpha=0.5, cmap="inferno", vmin=None, vmax=None):
    """Heat in [vmin, vmax] blended over the image. Pass the same vmin/vmax for every method."""
    img = np.asarray(Image.open(img_path).convert("RGB"), dtype=float) / 255
    h = np.asarray(Image.fromarray(heat.astype(np.float32)).resize(img.shape[1::-1], Image.BILINEAR))
    norm = mpl.colors.Normalize(vmin if vmin is not None else h.min(), vmax if vmax is not None else h.max())
    col = mpl.colormaps[cmap](norm(h))[..., :3]
    return Image.fromarray((255 * ((1 - alpha) * img + alpha * col)).clip(0, 255).astype(np.uint8))
```
Then pass the returned PIL images to `make_grid` (it accepts PIL images and arrays as well
as paths). Add a slim shared colorbar only if absolute values matter.

## `make_grid` quick reference

```python
from image_grid import make_grid
fig = make_grid(
    rows,                       # [[img, img, ...], ...] paths / PIL / numpy, one list per row
    col_labels=["Input", "SwinIR", "HAT", "Ours", "GT"],
    row_labels=None,            # e.g. ["Urban100", "Manga109"]
    zooms=[(0.62, 0.40, 0.16, 0.16)],          # same box(es) for all rows ...
    # zooms=[[box_row1], [box_row2a, box_row2b]],  # ... or per-row lists of boxes
    zoom_mode="inset",          # or "below"
    venue="cvpr", span="full",  # or "column", or a fraction of the full width
    ours="Ours",                # label(s) to bold
    label_pos="bottom",         # or "top"
    ref_col=None,               # column every image is aligned to (default: last)
    fontsize=8, dpi=300,
    out="figures/qualitative",  # writes .png
)
```
Equivalent CLI: `python image_grid.py --pattern "res/{row}/{col}.png" --rows ... --cols ...`
(see `--help`), or `--spec grid.json`.

## `make_crop_grid` quick reference (reference + crops)

```python
from image_grid import make_crop_grid
fig = make_crop_grid(
    rows,                         # one list per (sample, box): every method's image, GT last
    boxes=[(0.60, 0.17, 0.2, 0.2), (0.12, 0.60, 0.2, 0.2)],   # one box per row
    col_labels=["LR", "Bicubic", "SwinIR", "Ours", "HR"],
    ref_label="HR",               # label over the full reference image
    ref_col=None,                 # which image is shown whole (default: last)
    row_labels=["Urban100 #12", "Manga109 #3"],
    cell_captions=[["24.1/0.71", "25.3/0.75", "27.9/0.83", ("28.6/0.85", True), "PSNR/SSIM"],
                   [...]],        # optional; (text, True) = bold (the best value)
    venue="cvpr", span="full", out="figures/qualitative_crops",
)
```
To show two regions of the same sample, give the sample twice in `rows` with different
boxes. When boxes or images differ in aspect between rows, the columns no longer line up, so the
labels are repeated above every row. Compute metrics with the paper's own protocol (e.g. Y channel, border crop) and say so
in the caption; never mix per-crop and per-image numbers.

Both functions enlarge images smaller than the reference (LR inputs) with nearest-neighbour
(`upscale_resample="nearest"`), so the input's real pixels are visible instead of a smooth
upscale that would look like the Bicubic baseline.
