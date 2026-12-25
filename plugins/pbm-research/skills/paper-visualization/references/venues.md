# Venue geometry and LaTeX placement

Use these widths as starting estimates. Templates change slightly between
years, so when the user has the paper source, confirm with LaTeX itself:

```latex
\showthe\columnwidth   % printed to the log in pt; divide by 72.27 for inches
\showthe\textwidth
```

| Venue | Layout | `\columnwidth` | `\textwidth` | Body font | `figstyle` key |
|---|---|---|---|---|---|
| CVPR / ICCV / WACV | 2 columns | 3.281 in (237 pt) | 6.875 in (496.8 pt) | Times 10 pt | `cvpr`, `iccv`, `wacv` |
| ICML | 2 columns | 3.25 in (234.9 pt) | 6.75 in (487.8 pt) | Times 10 pt | `icml` |
| AAAI | 2 columns | 3.3 in | 7.0 in | Times 10 pt | `aaai` |
| NeurIPS | 1 column | 5.5 in (397.5 pt) | 5.5 in | Times 10 pt | `neurips` |
| ICLR | 1 column | 5.5 in | 5.5 in | Times 10 pt | `iclr` |
| ECCV (Springer LNCS) | 1 column | 12.2 cm = 4.80 in | same | Times 10 pt | `eccv` |

Note ECCV is **not** two-column like CVPR/ICCV: it uses the narrower single-column LNCS page,
so a figure designed for CVPR's full width (6.9 in) will be scaled to ~70% in ECCV.

## Choosing the span

- **Two-column venues (CVPR, ICCV, ICML):**
  - `span="column"` → `\begin{figure}` … `\includegraphics[width=\columnwidth]{…}`.
    Fits 1 plot, or 2 small panels side by side.
  - `span="full"` → `\begin{figure*}` … `\includegraphics[width=\textwidth]{…}`.
    Teasers, qualitative grids, 3–4 panel rows. `figure*` floats only to the top of a page
    (`[t]`), usually the page after it is defined.
- **One-column venues (NeurIPS, ICLR, ECCV):** everything is full width. To save space
  put two plots side by side (`span=0.48` each, or one multi-panel figure) or use `wrapfigure`
  with `span≈0.45` for a single small plot next to text.

## Font sizes

The body is 10 pt and captions are ~9 pt in these templates. Figure text at **7–9 pt
printed** reads as part of the paper; below ~6 pt is hard to read in print and is a common
reviewer complaint. Because `figstyle` builds the figure at the printed width, the font
sizes you set are the printed sizes — as long as LaTeX includes it at (close to) 100%:

```latex
\includegraphics[width=\columnwidth]{figures/ablation.png}  % scale ≈ 1.0 by construction
```

Avoid `width=0.8\linewidth` on a figure designed at full column width (fonts shrink to 80%).
If it must be narrower, rebuild it with `span=` the narrower width instead.

## LaTeX snippets

Single-column figure in a two-column paper:

```latex
\begin{figure}[t]
  \centering
  \includegraphics[width=\columnwidth]{figures/scaling.png}
  \caption{\textbf{Accuracy vs.\ model size.} Ours (red) improves over all baselines
  at every scale; shaded regions show $\pm$1 std over 3 seeds.}
  \label{fig:scaling}
\end{figure}
```

Full-width figure:

```latex
\begin{figure*}[t]
  \centering
  \includegraphics[width=\textwidth]{figures/qualitative.png}
  \caption{\textbf{Qualitative comparison on DIV2K.} Zoomed regions (boxes) highlight
  texture recovery. Best viewed zoomed in.}
  \label{fig:qualitative}
\end{figure*}
```

Side-by-side sub-figures (prefer one multi-panel figure with (a)/(b) labels; use
`subcaption` only when each panel needs its own referenceable caption):

```latex
\usepackage{subcaption}
\begin{figure}[t]
  \centering
  \begin{subfigure}[b]{0.49\linewidth}
    \includegraphics[width=\linewidth]{figures/a.png}\caption{Loss}\label{fig:a}
  \end{subfigure}\hfill
  \begin{subfigure}[b]{0.49\linewidth}
    \includegraphics[width=\linewidth]{figures/b.png}\caption{Accuracy}\label{fig:b}
  \end{subfigure}
  \caption{…}
\end{figure}
```
(design each panel at `span=0.49 * column width / full width`, i.e. pass the exact inches
via `fs.figure(..., span=<fraction of full>)`.)

Wrapped figure in NeurIPS/ICLR:

```latex
\usepackage{wrapfig}
\begin{wrapfigure}{r}{0.45\textwidth}
  \centering
  \vspace{-1em}
  \includegraphics[width=0.45\textwidth]{figures/ablation.png}
  \caption{…}
  \vspace{-1em}
\end{wrapfigure}
```

## Caption conventions in ML/CV papers

- Start with a bold one-line takeaway (`\textbf{…}`), then explain encodings: what colors,
  shading, error bars, and boxes mean, and how many seeds/runs.
- State the dataset/split and metric direction (↑/↓) if not on the axis.
- Captions go **below** figures (and above tables) in all of these templates.
- The figure should be understandable from figure + caption alone; reviewers skim.
