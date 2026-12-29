---
name: paper-visualization
description: Design, create or revise research figures, plots, image comparisons, heatmaps, MP4s or their code. Skip metric computation or video analysis alone.
---

# Paper Visualization

Start with the question the visual should answer. For advice alone, use the guidance here. Consult only the relevant reference sections as needed.

## Fair comparisons

Check metric direction, units, splits, sample alignment, seeds and aggregation against the source and any accompanying text. Keep missing values distinct from zeros. Flag invalid data and withhold unsupported comparisons. Never silently drop or impute values.

- **Plots** — See [plot recipes](references/plot-recipes.md). Use zero-based bars for magnitudes, point ranges for small differences and lines for ordered observations. Report sample count, uncertainty and smoothing. Show independent runs when available. For ROC/PR specify the positive class and distinguish AP from trapezoidal PR area. For ECDF define weights, denominator and zero handling.
- **Image comparisons** — See [qualitative grids](references/qualitative-grids.md). Inspect full-resolution samples. Use aligned insets or strips for fine detail. Match crops, thresholds and scales where comparable. State how examples were selected.
- **Visual references** — Inspect the original at the intended width. Use `scripts/inspect_style.py` with PyMuPDF for vector PDFs.

## Implementation

Preserve project CLI, data formats and metric definitions. Use the project interpreter and helpers. Run `python scripts/check_env.py` if needed. Install packages only when authorized. Keep the project runnable from original inputs without this skill.

Use English labels by default. Keep method colors consistent across panels using the full method order. Reserve #D55E00 for the proposed method. Use shapes or line styles for additional contrast.

### Static figures

Measure print width or state the [venue and span assumption](references/venues.md). For Matplotlib use `scripts/figstyle.py` with `scripts/venue_specs.py` and call `setup` after themes, before axes. Use `scripts/image_grid.py` for grids. For existing [JSON specs](references/format.md) retain `scripts/render.py`. For [PGFPlots](references/pgfplots.md) follow the project workflow.

Prefer Times New Roman, STIX math, 8 pt labels and 7 pt ticks and legends. Use `PAPER_FONT_DIR` for supplied fonts and `PAPER_STRICT_FONT=1` for exact Times New Roman. Report fallbacks.

Export each figure as a single 300 dpi PNG only. Run `python scripts/check_figure.py figure.png --venue cvpr --span column` with the actual file, venue and span. Empty axes can pass. At print size inspect clipping, overlap, contrast, legends, series and ROI alignment. Compare representative and extreme values or crops against the source.

### Research videos

For requested MP4s use `scripts/paper_style.py` with `configure(video=True)` and `movie` with FFmpeg. Keep canvas, limits, normalization and crops stable. Check encoded dimensions, duration and frame timing. Inspect decoded frames around important changes against the source timestamps and content.

## Delivery

Fix problems, rerender and recheck. Provide requested files, regeneration command, assumptions and skipped checks. Include a caption and LaTeX snippet when useful for placement. For code alone, test in temporary storage and return code and usage.
