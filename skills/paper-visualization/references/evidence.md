# Evidence and design choices

Use this purposive sample of eight papers for structural precedents. CVF observations use the published figure descriptions and captions, PMLR observations use rendered pages and captions. Treat the sample as examples of visual reasoning. It cannot establish venue-wide frequencies, font measurements or official rules.

| Paper and figure | Observed comparison | Reusable decision |
|---|---|---|
| [PatchCore, CVPR 2022](https://openaccess.thecvf.com/content/CVPR2022/papers/Roth_Towards_Total_Recall_in_Industrial_Anomaly_Detection_CVPR_2022_paper.pdf), Fig. 4 | A 2×2 arrangement crosses detection and localization with neighborhood sweeps and feature configurations. | Use one factor per axis of the panel grid. Connect ordered settings and group discrete configurations. |
| [WinCLIP, CVPR 2023](https://openaccess.thecvf.com/content/CVPR2023/papers/Jeong_WinCLIP_Zero-Few-Shot_Anomaly_Classification_and_Segmentation_CVPR_2023_paper.pdf), Fig. 5 | Two datasets each show Image, GT, SPADE, PaDiM, PatchCore and Ours in matching order. | Keep columns fixed across datasets and label a method once per block. |
| [Bayes-PFL, CVPR 2025](https://openaccess.thecvf.com/content/CVPR2025/papers/Qu_Bayesian_Prompt_Flow_Learning_for_Zero-Shot_Anomaly_Detection_CVPR_2025_paper.pdf), Figs. 3–5 | Method rows across examples, AP over epochs and grouped improvements across datasets. | Use a compact sample axis when showing many cases. Separate metric levels from changes in percentage points. |
| [Segment Anything, ICCV 2023](https://openaccess.thecvf.com/content/ICCV2023/papers/Kirillov_Segment_Anything_ICCV_2023_paper.pdf), Figs. 3, 5, 6 | Multiple valid masks for a fixed point, normalized density maps and three distributions sharing a legend. | Maintain prompt coordinates and distinguish ambiguity from errors. Reuse colors and one legend. |
| [DiT, ICCV 2023](https://openaccess.thecvf.com/content/ICCV2023/papers/Peebles_Scalable_Diffusion_Models_with_Transformers_ICCV_2023_paper.pdf), Figs. 6–8 | Training curves grouped by held factor, paired outputs at fixed noise and class, compute vs FID. | Hold inputs constant and expose the cost axis. State that lower FID is better. |
| [SALAD, ICCV 2025 supplement](https://openaccess.thecvf.com/content/ICCV2025/supplemental/Fucka_SALAD_--_Semantics-Aware_ICCV_2025_supplemental.pdf), Figs. 1, 10 | Failure cases and sample columns with input, segmentation methods and GT. | Preserve failure cases and report sample selection. GT position varies across papers. Keep it stable within a project. |
| [Improved DDPM, ICML 2021](https://proceedings.mlr.press/v139/nichol21a/nichol21a.pdf), Figs. 3–5 | Rows of latent states at matched steps and aligned schedule comparisons. | Order time consistently. Describe schedules in the caption and reserve panels for comparisons. |
| [CLIP, ICML 2021](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf), Fig. 4 | Signed horizontal bars compare 27 datasets with a baseline around zero. | Sort signed differences, keep both signs visible and state the subtraction order. |

## Apply across venues

Reuse these structures by experimental question. Start with the manuscript column width. Choose rows by samples and columns by methods by default. If transposing, keep sample labels in columns and method labels on rows. Apply the same transform to each registered sample. Provide separate blocks for mismatched resolutions. Use a single scale only for comparable values.

Treat DejaVu Sans, 7.5–8.5 pt, a white background, restrained gray guides, blue baseline, orange focus, explicit symbols, ROI outlines and ECDF support as implementation choices. Preserve the project's existing registry if available. Keep signed differences and cost axes interpretable without color. Use real data and disclose interval construction. Do not infer metric values from a thumbnail.
