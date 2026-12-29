---
name: paper-visualization
description: Write or revise reproducible ML/CV figure code and publication-ready plots, qualitative comparisons, ROI grids, heatmaps, and research MP4s. Use for 논문 Figure, 실험 결과 시각화, 그래프 코드, 정성 비교, ablation, scaling, ROC/PR, ECDF, and scientific video requests.
---

# Paper Visualization

For advice alone, use the guidance here. Open references for implementation or when specific details are missing.

## Define the comparison

- Identify the question the figure answers. Choose the main takeaway from the actual data. Check metric direction, units, splits, sample alignment, seeds, missing observations and aggregation before highlighting a result. If the inputs cannot support the comparison, identify the affected data and stop that comparison. Never silently discard or impute invalid values.
- Read the project’s plotting code and data format. Preserve its CLI and metric definitions. Edit the requested script directly. For a new script, read the original inputs and include a runnable command.
- Measure the manuscript’s target width when possible. Otherwise use the venue and span presets in [venues.md](references/venues.md) and state the assumption. Use English labels by default and the user's language for discussion.

## Choose the figure

- When implementing quantitative plots consult [plot-recipes.md](references/plot-recipes.md). Use zero-based bars for magnitudes, point ranges for small differences, lines for ordered observations, scatter plots for cost trade-offs and heatmaps for two-variable sweeps. Respect a requested format.
- Show variation across independent runs when available. Report sample count, uncertainty definition and smoothing. Keep missing values distinct from zeros. For ROC/PR specify the positive class and distinguish AP from trapezoidal PR area. For ECDF define weights, denominator and handling of zeros.
- When implementing image comparisons consult [qualitative-grids.md](references/qualitative-grids.md). Use full grids for global differences and aligned insets, strips or reference-plus-crop grids for fine detail. Inspect full-resolution samples. Match crops, thresholds and comparable scales across methods. State selection criteria.
- For a supplied visual reference inspect the actual figure. Use scripts/inspect_style.py with PyMuPDF for vector PDFs. Compare the result at the same width. For PGFPlots projects see [pgfplots.md](references/pgfplots.md).

## Implement

- Use the project interpreter. Run `python scripts/check_env.py` from the skill directory when needed. Install packages only when authorized. Use existing project helpers or incorporate just the required code so the project runs independently of the skill.
- For Matplotlib use scripts/figstyle.py with scripts/venue_specs.py. Add scripts/image_grid.py for image grids. Call setup after other themes, before creating axes. Use the full project method order for consistent colors. Reserve #D55E00 for the proposed method and distinguish series by shape or line style where needed.
- Prefer Times New Roman, STIX math, 8 pt labels and 7 pt ticks and legends. Use PAPER_FONT_DIR for supplied fonts and PAPER_STRICT_FONT=1 for exact Times New Roman. Report fallbacks. Keep legends clear of data and panel labels aligned.
- Save each static figure only as a single 300 dpi PNG. Do not export PDF or SVG.
- For explicit video requests use scripts/paper_style.py configure(video=True) and movie with FFmpeg. Keep canvas, limits, normalization, timestamps and crops stable. Verify dimensions, timing and sampled frames.
- For existing JSON specifications retain scripts/render.py and [format.md](references/format.md). New workflows can read project data directly.

## Verify and deliver

Run `python scripts/check_figure.py figure.png --venue cvpr --span column` with the actual output file, venue and span. Use measured widths when the manuscript differs. The PNG check detects unreadable or uniform images, low resolution and a designed width that LaTeX would rescale. Axes alone can pass. Verify that the exported figure shows the requested series or crops and compare representative and extreme values with the source. Inspect at print size for clipping, overlaps, contrast, legend mapping and ROI alignment. Investigate warnings and disclose skipped checks. Fix failures, rerender and recheck.

Deliver the requested files, regeneration command and any assumptions. For manuscript placement include a short caption and LaTeX snippet when useful. For code-only requests test in temporary storage and return the code and usage.
