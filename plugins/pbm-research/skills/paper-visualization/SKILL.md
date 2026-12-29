---
name: paper-visualization
description: Design, create or revise research figures, videos and plotting code. Excludes metric computation or video analysis alone.
---

- Check direction, units, split, samples, seeds and aggregation against source and text. Flag invalid comparisons. Never silently fill or drop gaps. Show runs, n, uncertainty and smoothing.
- Use zero-based bars for magnitudes, point ranges for small differences, lines for ordered data. Define ROC/PR positives. Distinguish AP from trapezoidal area. Specify ECDF weights, denominator and zeros.
- Inspect original images. Disclose selection. Align crops, scales and thresholds. Magnify fine detail.

## Production

Preserve project CLI, formats and metrics. Use project Python. Install only with permission. Default to English, stable colors (#D55E00 for proposed) and distinct markers or lines.

Apply defaults directly in standalone code. Keep outputs independent of PBM. Never dump scripts or references. Look up only missing details in [plots](references/plot-recipes.md), [grids](references/qualitative-grids.md) or [venues](references/venues.md).

- Static figures — Confirm print width or state assumptions. Times New Roman/STIX, 8 pt labels, 7 pt ticks and legends. Reuse the font cache. Export one 300 dpi PNG per figure.
- Helpers in `scripts/` — Matplotlib `figstyle.py` with `venue_specs.py` exposes `setup(venue)`, `figure(venue, span)`, `save(fig, stem)`. Use `image_grid.py` for grids, `inspect_style.py` for [PDFs](references/design.md), `render.py` for [JSON](references/format.md). Keep [PGFPlots](references/pgfplots.md).
- Batch rendering and `python scripts/check_figure.py FILE --venue cvpr --span column` with actual settings. View the PNG directly. Never print image bytes. Check print legibility, overlap, clipping, contrast, series, ROI, typical and extreme values against source.
- MP4 — Use `paper_style.py`, `configure(video=True)`, `movie` and FFmpeg. Fix canvas, limits, scale and crops. Verify dimensions, duration, timing and decoded transitions against source.

Fix and recheck. Give regeneration command, assumptions, font substitutions and unchecked items. Test code-only requests temporarily.
