# Venue geometry and LaTeX placement

Use these widths as starting estimates. Templates change slightly between
years, so when the user has the paper source, confirm with LaTeX itself:

```latex
\showthe\columnwidth   % printed to the log in pt; divide by 72.27 for inches
\showthe\textwidth
```

Three layouts cover the common venues. Pass the layout or the venue name as `venue`.
The default is a two-column paper, so the user need not name a venue unless the paper has one column.

| Layout | Venues | `span="column"` | `span="full"` |
|---|---|---|---|
| `two-column` | CVPR, ICCV, WACV, ICML, AAAI | 3.281 in | 6.875 in |
| `one-column` | NeurIPS, ICLR | 5.5 in | 5.5 in |
| `one-column-narrow` | ECCV and other Springer LNCS papers | 4.803 in | 4.803 in |

The two-column widths are those of CVPR. ICML (3.25 / 6.75 in) and AAAI (3.3 / 7.0 in) differ by
at most 2%, which changes 8 pt text by less than 0.2 pt. The narrow layout is separate because a 5.5 in
figure would shrink to 87% there, and a two-column full-width figure to about 70%.

## Choosing the span

- **Two-column papers:**
  - `span="column"` → `\begin{figure}` … `\includegraphics[width=\columnwidth]{…}`.
    Fits 1 plot, or 2 small panels side by side.
  - `span="full"` → `\begin{figure*}` … `\includegraphics[width=\textwidth]{…}`.
    Teasers, qualitative grids, 3–4 panel rows. `figure*` floats only to the top of a page
    (`[t]`), usually the page after it is defined.
- **One-column papers, wide or narrow:** everything is full width. To save space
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
