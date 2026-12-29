# Renderer contract

Read design.md for style, theme and design overrides. This optional JSON renderer defaults to paper for every plot type. Set style explicitly for legacy themes.

Use Python 3.9+ with matplotlib >=3.6, numpy >=1.23 and Pillow >=9. Run from the skill folder or use absolute script paths. Keep outputs outside the skill.

```sh
python -B scripts/demo.py ./paper-demo
python -B scripts/render.py /path/to/existing-spec.json ./paper-demo/figure2
```

Demo fixtures are temporary. Each stem produces one 300 dpi PNG by default. Keep the original spec beside its images. Existing output files at that stem are replaced. Use a fresh stem for revisions.

## Quantitative

```json
{"size":"single","order":["Base","Ours"],"panels":[
 {"kind":"line","xlabel":"Views","ylabel":"AUROC (%)","ylim":[60,100],
  "series":[{"name":"Base","x":[1,2,4],"y":[70,75,81]},
            {"name":"Ours","x":[1,2,4],"y":[74,79,86]}]}]}
```

- Pass width in inches from the manuscript (TeX points / 72.27). Otherwise set venue to two-column (default, 3.281 or 6.875 inches), one-column (5.5) or one-column-narrow (4.803). A venue name such as cvpr also works. Specify height in inches for quantitative panels, cols for layout, dpi for raster resolution (300 default), font for an installed family. Use at least 7 pt at final size as a working target. Increase if required. Do not scale down unreadable figures.
- Copy the same top-level order list including absent methods into every spec. Override colors by name via colors object. Highlight defaults to Ours, override with highlight. Use one legend for matched methods. Verify legends in mixed mark types. Split comparisons with more than six baselines.
- Each panel requires xlabel, ylabel, kind and series. Optional title, xlim, ylim, xlog, ylog and ref (vertical). Check limits do not hide outliers. line/scatter/roc/pr use x,y arrays. Pass ROC and PR fractions in [0,1]. Supply lo, hi and interval text for a band on a line. No smoothing or implicit aggregation.
- With explicit axis limits, each scatter series must retain a point and each curve must intersect the window. A cropped line can cross the window even if both endpoints are outside it. Check the units before changing the limits.
- bar uses panel labels and each series y, optional symmetric err plus interval description. Limits must contain every bar and its error. Include the full width of each group on the category axis (xlim for bar, ylim for delta). For three categories, [-0.5, 2.5] includes both outer edges. delta takes one series of signed y values and panel labels in display order. Use sufficient height for all categories.
- ecdf takes values with optional nonnegative weights. Repeated values combine into one jump. Explicitly report any excluded samples and never call this an ROC.
- Registry changes affect subsequent sessions only if saved in the project. Keep a shared style JSON and merge into each spec before rendering.

## Qualitative

```json
{"columns":["Input","GT","Base","Ours"],"gray_range":[0,255],
 "range":[0,1],"scale_label":"Defect probability","cmap":"viridis",
 "rows":[{"id":"sample-01","roi":[12,8,40,25],
 "cells":["input.png","mask.png",{"map":"base.npy"},{"map":"ours.npy"}]}]}
```

Use one sample per row. Resolve paths relative to JSON. Supply aligned arrays of equal H × W per row. String cells are image paths. Object cells take image, map or both for overlays (global alpha default 0.65). Pass 2D scalar maps in original units and one increasing range. Inspect any saturation warnings. Use gray_range for scalar images in their stored units, e.g. [0,1] for boolean masks and [0,255] for 8-bit masks. Convert palette masks to explicit class colors before plotting. RGB inputs use uint8 or floats in [0,1]. Optional roi is [left,top,width,height] in integer pixels, upper left origin. It adds a second aligned row. Provide shortest unambiguous headers and define sample order in caption. Use diverging palettes with symmetric limits for signed differences. For time grids order columns by step and omit ROI. For different views without pixel correspondence omit ROI or project a physical region into each view first.

Use optional row label (the label key) for a vertical method or sample identifier. To transpose a comparison, provide method rows with label, sample columns and equal-size aligned inputs. Omit ROI if the samples differ within a row.
