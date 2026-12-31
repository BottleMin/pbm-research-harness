---
name: paper-visualization
description: Diagnose CV/DL prediction errors or design, create or revise research plots, image comparisons, heatmaps, videos or plotting code. Skip training, metric calculation and video review alone.
---

Read [diagnostics](references/cv-diagnostics.md) only for CV/DL error analysis. Lead with a concrete comparison. Create visuals only on request.

- Check units, direction, splits, seeds, samples and aggregation against sources. Flag invalid comparisons. Separate missing from zero. Show n, runs, uncertainty and smoothing.
- Plots — Zero-based bars for magnitudes, interval points for small changes, lines for ordered data. Define ROC/PR positives, AP vs trapezoidal area and ECDF weights, denominator and zeros.
- Images — Inspect originals. Explain selection. Align crops, thresholds and scales. Magnify details.

Advice ends here. Reuse approved designs and code even after compaction. Change only requested elements and fix readability defects.

Use project Python and CLI. Share `scripts/paper_style.py` across outputs. Default to English, Matplotlib’s bundled STIXGeneral (STIX math), stable colors (#D55E00 for proposed) and distinct markers or lines. Never silently substitute fonts. Install only with permission.

- Figure — State print width. Use 8 pt labels, 7 pt ticks and legends. `save` one 300 dpi PNG per figure.
- Video — `configure(video=True)`, `movie` and FFmpeg for VS Code (H.264 MP4, yuv420p, faststart). Fix canvas, limits, scales and crops. Keep labels above controls.
- Run `python scripts/check_figure.py FILE` with actual venue and span for figures. Inspect printed-size PNG and decoded transitions against source and design. Check overlap, clipping, contrast, ROI and timing. Fix and recheck.

Read only needed [plots](references/plot-recipes.md), [grids](references/qualitative-grids.md), [venues](references/venues.md), [PDF](references/design.md), [JSON](references/format.md) or [PGFPlots](references/pgfplots.md). Never dump scripts, references or image bytes.

Link files directly. Give a PBM-independent regeneration command, assumptions and gaps.
