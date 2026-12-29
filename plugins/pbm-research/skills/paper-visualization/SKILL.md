---
name: paper-visualization
description: Design, create or revise research plots, image comparisons, heatmaps, videos or visualization code. Skip metrics, training and video analysis alone.
---

- Check units, direction, splits, seeds, samples and aggregation against source and text. Flag invalid comparisons. Distinguish missing data from zero. Show n, runs, uncertainty and smoothing.
- Plots — Zero-based bars for magnitudes, points with intervals for small changes, lines for ordered data. Define ROC/PR positives, AP vs trapezoidal area and ECDF weights, denominator and zeros.
- Images — Inspect originals. Explain selection. Align crops, thresholds and scales. Magnify details.

For advice, stop here. For production, use project Python, CLI and formats. Keep outputs reproducible without PBM. Install only with permission. Default to English, stable colors (#D55E00 for proposed) and distinct markers or lines.

- Static — State print width or assumption. Times New Roman/STIX, 8 pt labels, 7 pt ticks and legends. Export one 300 dpi PNG per figure. Run `python scripts/check_figure.py FILE --venue cvpr --span column` with actual settings. View at print size. Check overlap, clipping, contrast, series and ROI against source.
- Video — Use `scripts/paper_style.py`, `configure(video=True)`, `movie` and FFmpeg. Fix canvas, limits, scales and crops. Verify dimensions, duration, timing and decoded transitions against source.

Read only missing details in [plots](references/plot-recipes.md), [grids](references/qualitative-grids.md) or [venues](references/venues.md). Never dump scripts, references or image bytes. In `scripts/`, see `figstyle.py` for Matplotlib, `image_grid.py` for grids, `inspect_style.py` for [PDF](references/design.md), `render.py` for [JSON](references/format.md). Preserve [PGFPlots](references/pgfplots.md).

Test code, fix and recheck. Give regeneration command, assumptions, font substitutions and gaps.
