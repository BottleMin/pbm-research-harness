---
name: paper-analysis
description: Plan and perform CV/DL result analysis, including per-sample comparisons and prediction errors. Design, create or revise research plots, image comparisons, heatmaps, videos or plotting code. Skip training, metric calculation and video review alone.
---

When planning or analyzing CV/DL results, read the [analysis guide](references/cv-analysis.md). Start with the purpose and a brief roadmap. Stop there for plan-only requests. Make the key difference visible at the requested level, down to individual samples. Skip this step for visual edits alone.

- Check units, direction, splits, seeds, samples and aggregation against sources. Flag invalid comparisons. Separate missing from zero. Show n, runs, uncertainty and smoothing.
- Plots — Zero-based bars for magnitudes, interval points for small changes, lines for ordered data. Define ROC/PR positives, AP vs trapezoidal area and ECDF weights, denominator and zeros.
- Images — Inspect originals. Explain selection. Align crops, thresholds and scales. Magnify details.

Stop here for analysis or advice alone. For requested visuals, reuse approved designs and code even after compaction. Change only requested elements and fix readability defects.

Use project Python and CLI. Share `scripts/paper_style.py` across outputs. Default to English, Matplotlib’s bundled STIXGeneral (STIX math), stable colors (#D55E00 for proposed) and distinct markers or lines. Never silently substitute fonts. Install only with permission.

- Figure — State print width. Use 8 pt labels, 7 pt ticks and legends. `save` one 300 dpi PNG per figure.
- Video — `configure(video=True)`, `movie` and FFmpeg for VS Code (H.264 MP4, yuv420p, faststart). Fix canvas, limits, scales and crops. Keep labels above controls.
- Run `python scripts/check_figure.py FILE` with actual venue and span for figures. Inspect printed-size PNG and decoded transitions against source and design. Check overlap, clipping, contrast, ROI and timing. Fix and recheck.

Read only needed [plots](references/plot-recipes.md), [grids](references/qualitative-grids.md), [venues](references/venues.md), [PDF](references/design.md), [JSON](references/format.md) or [PGFPlots](references/pgfplots.md). Never dump scripts, references or image bytes.

Link files directly. Give a PBM-independent regeneration command, assumptions and gaps.
