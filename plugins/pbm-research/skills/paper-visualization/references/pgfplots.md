# TikZ / PGFPlots plots

Choose PGFPlots over matplotlib when:
- the user's paper already uses PGFPlots (keep figures consistent), or asks for it;
- the plot is simple (a few lines/bars) and the user wants to tweak it in LaTeX, with text
  rendered by the paper's own fonts and `\cite`/`\ref`/math macros usable in labels.

Stay with matplotlib for image grids, heatmaps with many cells, >~2,000 points (PGFPlots is
slow and can exceed TeX memory), or data that needs heavy processing.

## Standalone PNG

Use the plot source in the existing document when the paper compiles its own plots. Otherwise compile
the standalone template and deliver a PNG. LaTeX writes a PDF first, so convert it and remove it.
Put data in a CSV next to the `.tex` file.

```latex
\documentclass[tikz]{standalone}
\usepackage{stix}             % standalone only; keep the manuscript’s own fonts in-document
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
\usepgfplotslibrary{fillbetween}
% Okabe–Ito
\definecolor{ours}{HTML}{D55E00}
\definecolor{c1}{HTML}{0072B2}
\definecolor{c2}{HTML}{E69F00}
\definecolor{c3}{HTML}{009E73}
\pgfplotsset{
  paper/.style={
    width=3.28in, height=2.0in,          % two-column; one-column 5.5in; narrow 4.80in
    scale only axis=false,
    font=\footnotesize,                   % 8pt
    tick label style={font=\scriptsize},  % 7pt
    axis lines*=left, axis line style={line width=0.5pt},
    grid=major, grid style={line width=0.3pt, draw=black!12},
    legend style={draw=none, fill=none, font=\scriptsize, at={(0.5,1.02)}, anchor=south,
                  legend columns=-1, /tikz/every even column/.append style={column sep=6pt}},
    every axis plot/.append style={line width=1.1pt, mark size=1.4pt},
  }
}
\begin{document}
\begin{tikzpicture}
\begin{axis}[paper, xmode=log, log basis x=2, log ticks with fixed point,
             xlabel={Parameters (B)}, ylabel={Accuracy (\%)}, xtick={1,2,4,8,16}]
  \addplot[c1, mark=*] table[x=size, y=baseline, col sep=comma] {scaling.csv};
  \addlegendentry{Baseline}
  \addplot[ours, mark=*] table[x=size, y=ours, col sep=comma] {scaling.csv};
  \addlegendentry{Ours}
  % seed band: upper/lower columns, then fill between
  \addplot[name path=up, draw=none, forget plot] table[x=size, y expr=\thisrow{ours}+\thisrow{ours_std}, col sep=comma] {scaling.csv};
  \addplot[name path=lo, draw=none, forget plot] table[x=size, y expr=\thisrow{ours}-\thisrow{ours_std}, col sep=comma] {scaling.csv};
  \addplot[ours, opacity=0.2, forget plot] fill between[of=up and lo];
\end{axis}
\end{tikzpicture}
\end{document}
```

Build and check:

```bash
pdflatex -interaction=nonstopmode scaling.tex
python check_figure.py scaling.pdf --venue two-column --span column   # text size and fonts
pdftoppm -png -r 300 -singlefile scaling.pdf scaling && rm scaling.pdf
python check_figure.py scaling.png --venue two-column --span column
```

Note: with `width=3.28in` PGFPlots sizes the whole picture (labels included) to roughly that
width; the checker reports the actual width, so adjust `width` until scale ≈ 1.0.

## Grouped bars with error bars

```latex
\begin{axis}[paper, ybar=1pt, bar width=7pt, ymin=0, ymax=100,
             symbolic x coords={CIFAR-100,ImageNet}, xtick=data,
             enlarge x limits=0.4, ylabel={Top-1 (\%)}]
  \addplot[fill=c1, draw=none, error bars/.cd, y dir=both, y explicit]
    coordinates {(CIFAR-100,78.2) +- (0,0.3) (ImageNet,74.3) +- (0,0.3)};
  \addplot[fill=c2, draw=none, error bars/.cd, y dir=both, y explicit]
    coordinates {(CIFAR-100,80.3) +- (0,0.3) (ImageNet,76.9) +- (0,0.4)};
  \addplot[fill=ours, draw=none, error bars/.cd, y dir=both, y explicit]
    coordinates {(CIFAR-100,83.0) +- (0,0.4) (ImageNet,79.1) +- (0,0.4)};
  \legend{ResNet, ViT, \textbf{Ours}}
\end{axis}
```

## Inline in the paper instead of standalone

If the user wants the plot compiled inside the paper, wrap the `tikzpicture` in the
`figure` environment and use `width=\columnwidth` in the axis options. Consider
`\usetikzlibrary{external}` + `\tikzexternalize` to cache compiled plots when there are many.
