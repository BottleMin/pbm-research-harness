# Reproduce figure design

Choose the visual grammar before rendering. Follow the user's example first, then an existing theme, then the paper preset. The venue name alone does not specify a single style. Preserve actual data, units, class semantics and uncertainty. Never transfer values, conclusions, images or branding from a reference.

## Match a supplied figure

1. View the actual crop, including legends. Inspect aspect, margins, axis box, tick direction and length, grid, stroke widths, dashes, markers, fill opacity, font hierarchy, labels, panel seams, crops and colorbars. If only the paper title is available, retrieve the figure or state that a preset is being used.
2. For a local vector PDF use python3 scripts/inspect_style.py sample.pdf --page 3 --box 40 50 290 230 with PyMuPDF. Page numbers start at 1. Crop coordinates are PDF points from the top left of an upright page. Omit --box for a standalone figure. Inspect fonts, RGB, line widths, dashes and raster placements. Match each result visually to its role. Grouped paths and flattened images can hide marks. Never report inferred values as exact measurements.
3. Express measurements as code in the project. Keep all semantic method colors and order stable. Compare source and result at equal width. For existing JSON workflows only, use references/format.md.

## Choose the figure by the comparison

- Ordered budgets or steps: solid curves with markers on observed budgets. For log axes label actual values. Show bands only from valid replicates and name the interval. Disclose smoothing.
- Main comparisons: grouped bars starting at zero. For small differences use dots with intervals or signed differences anchored at zero. Mark missing runs explicitly.
- Efficiency: scatter cost versus metric with units, direction and direct labels. Draw a Pareto frontier only for verified nondominated observations under stated objectives.
- Ablations: heatmap with fixed normalization, one scale and legible values. Use a diverging palette centered at zero for signed changes. Disable axes grids over maps.
- Qualitative: sample rows and method columns for whole scenes. Use a common inset for one local detail, strips for multiple regions, or one full reference with aligned crops when methods are numerous. For wide frames put time across columns. Use identical pixel regions only when registered. Label selection criteria and do not obscure evidence.
- Verify PNG dimensions against physical size × dpi within one pixel. For a requested PDF, check page size and embedded fonts with pdfinfo and pdffonts when available. Review text, legend and raster details at final size. Keep audit results out of the figure directory.

## Visual presets

These designs generalize visual properties. RGB, dimensions and line weights are adjustable approximations. The first three target quantitative panels. For an exact match use the actual reference and inspect the output.

| style | Features | Source cue |
|---|---|---|
| scaling | Light two-axis grid, no outer box, square/triangle/circle markers, blue/green/red lines, internal key | [DiT scaling plot](https://www.wpeebles.com/images/DiT/scaling.png), ICCV 2023 |
| schedule | Black boxed axes, no grid, continuous thin lines, compact framed key | [Improved DDPM](https://proceedings.mlr.press/v139/nichol21a/nichol21a.pdf), ICML 2021 Fig. 5 |
| signed | Zero-centered horizontal bars, muted red/teal by sign, labels opposite bars, signed values at tips | [CLIP](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf), ICML 2021 Fig. 4 |
| mask | Narrow gutters, one header per method, registered source pixels under red binary highlights | [WinCLIP](https://openaccess.thecvf.com/content/CVPR2023/papers/Jeong_WinCLIP_Zero-Few-Shot_Anomaly_Classification_and_Segmentation_CVPR_2023_paper.pdf), CVPR 2023 Fig. 5 |
| strip | Touching cells, no axes or headers, matched steps in aligned rows | Improved DDPM Fig. 3 |
| paper | Times New Roman, left and bottom axes, light grid, filled markers, Okabe–Ito colors | Default for all new plots and grids |
| classic | Original shared key, horizontal guides, accent color and optional aligned ROI | Mixed plots, continuous score maps, legacy specs |

Set style explicitly on new specs. All unstyled specs use paper. Other presets require explicit selection. For older outputs set style to classic to retain the previous design. Use strip explicitly only when the caption or row labels explain sequence order. For dense scaling curves marker spacing is decimated without dropping data. In color-sensitive comparisons use distinct markers as well as hue.

Example theme for several experiments, stored as curves.json:

```json
{"style":"scaling","order":["Base","Augmented","Ours"],"size":"single",
 "design":{"legend":"shared","line_width":1.3,"marker_size":4,"grid_color":"#E6E6E6"}}
```

Pass "theme":"curves.json" in each curve spec. For a single figure use style and design directly. Use "legend_loc":"upper right" inside a panel for a fixed internal key. For signed differences keep zero visible, put units and subtraction direction in label or caption, and increase decimals for small values. Inspect rounding. When a smaller score is better, use appropriate positive and negative colors or plot a clearly labeled improvement.

Mask cells take {"image":"input.png","mask":"pred.npy","threshold":0.45}. Supply an aligned RGB uint8 image and scalar map. Only 0/1 or 0/255 inputs may omit threshold. For scores use the study's documented threshold and disclose it. Keep GT binary. Without a valid threshold use a continuous map and colorbar. Never infer a threshold for visual appeal. Set design.gap_pt and design.opacity to adjust separation and opacity. With strip provide one image path per step and a unique columns entry for each time. Use explicit row labels if needed.
