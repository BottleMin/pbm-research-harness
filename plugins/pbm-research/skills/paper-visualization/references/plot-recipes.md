# Plot recipes for ML/CV papers

Each recipe is a complete, runnable starting point using `figstyle.py`. Adapt the data
loading; keep the styling decisions unless there's a reason to change them. Examples use synthetic data. Run the following imports before each example. Only the DataFrame and Series examples require pandas.

```python
import numpy as np, matplotlib.pyplot as plt
import figstyle as fs
fs.setup("cvpr")          # venue or layout from references/venues.md
```

Contents
1. Main-result bar chart (grouped, error bars, "Ours" highlighted)
   1b. Small differences: dot / point-range plot, and how to choose
2. Scaling curve (log x, plain tick labels, seed bands)
3. Training curves (smoothed mean ± std over seeds)
4. Accuracy–efficiency scatter with Pareto front and direct labels
5. Hyper-parameter ablation heatmap
6. Multi-panel row with one shared legend
7. Horizontal bars for many methods
8. Anti-patterns to avoid

---

## 1. Main-result bar chart

Use when comparing a handful of methods on a few datasets/metrics. Bars start at 0
(bar length encodes value); if the differences are small relative to the values, see §1b.

```python
import pandas as pd
df = pd.DataFrame({  # long format: one row per (method, dataset, seed)
    "method":  ["ResNet", "ViT", "Ours"] * 6,
    "dataset": ["CIFAR-100"] * 9 + ["ImageNet"] * 9,
    "acc": [78.1, 80.2, 83.0, 78.5, 80.6, 83.4, 77.9, 80.0, 82.7,
            74.3, 76.9, 79.1, 74.6, 77.2, 79.5, 74.0, 76.5, 78.8],
})
methods = ["ResNet", "ViT", "Ours"]
datasets = ["CIFAR-100", "ImageNet"]
colors = fs.method_colors(methods, ours="Ours")
stats = df.groupby(["dataset", "method"])["acc"].agg(["mean", "std"])

fig, ax = fs.figure("cvpr", "column", aspect=0.55)
bw = 0.8 / len(methods)
x = np.arange(len(datasets))
for i, m in enumerate(methods):
    mu = [stats.loc[(d, m), "mean"] for d in datasets]
    sd = [stats.loc[(d, m), "std"] for d in datasets]
    bars = ax.bar(x + (i - (len(methods) - 1) / 2) * bw, mu, bw * 0.92, yerr=sd,
                  color=colors[m], label=m, error_kw={"elinewidth": 0.6})
    if m == "Ours":
        fs.bar_labels(ax, bars, fmt="{:.1f}", pad=4)   # exact numbers only on the hero bars
ax.set_xticks(x, datasets)
ax.set_ylabel("Top-1 accuracy (%)")
ax.set_ylim(0, 100)
ax.grid(axis="x", visible=False)
fs.legend_above(ax, ncol=len(methods))
fs.save(fig, "figures/main_bar")
```

### 1b. When the differences are small relative to the values

Accuracy 70.3 vs. 71.9 vs. 74.4 on bars from 0 looks like three equal bars — the message
disappears. Bars from 0 are honest, but they're not the only honest option. Pick by situation:

| Situation | Choice |
|---|---|
| Comparison is the point and gaps are a few % of the value | **Dot / point-range plot** (mean ± std, seed dots) on a tight axis — dots don't encode length, so a non-zero axis is fine |
| The user explicitly asked for bars, gaps are small | Bars from 0 **with value labels**, or bars on a truncated axis with the cut made visible (axis break marks or a caption note) — say which you chose |
| Absolute level matters (e.g. "all methods near ceiling") | Bars from 0 |
| Exact numbers matter more than the shape | A table may serve better; suggest it |

When the request names a form (e.g. "막대그래프") but the data makes it misleading or
uninformative, build what was asked in the most honest variant and mention the alternative
in one line — don't silently switch forms.

```python
methods = ["Baseline", "Ours w/o aux", "Ours"]
seeds = {"Baseline": [70.4, 69.8, 70.7], "Ours w/o aux": [72.2, 72.5, 71.1],
         "Ours": [75.3, 74.6, 73.5]}
colors = fs.method_colors(methods, ours="Ours")
fig, ax = fs.figure("neurips", 0.4, aspect=0.8)
for i, m in enumerate(methods):
    v = np.array(seeds[m])
    ax.errorbar(i, v.mean(), yerr=v.std(ddof=1), fmt="o", ms=5, color=colors[m],
                capsize=2.5, elinewidth=1, zorder=3)
    ax.scatter(np.full(v.size, i + 0.12), v, s=6, color=colors[m], alpha=0.5, lw=0, zorder=2)
    ax.annotate(f"{v.mean():.1f}", (i, v.mean()), xytext=(-6, 0), textcoords="offset points",
                ha="right", va="center", fontsize=7,
                fontweight="bold" if m == "Ours" else "normal")
ax.set_xticks(range(len(methods)), methods)
ax.set_xlim(-0.75, len(methods) - 0.4)
ax.set_ylabel("Final val. accuracy (%) ↑")
ax.grid(axis="x", visible=False)
fs.save(fig, "figures/final_acc_dots")
```

## 2. Scaling curve

Use for performance vs. model size / data / compute. Log x-axis with **plain** tick labels
(`1B, 7B, 70B`, not `10^9`), markers at measured points only, and a seed band if you have
repeats.

```python
sizes = np.array([0.125, 0.35, 1.3, 2.7, 6.7])          # billions of params
runs = {  # method -> array [n_seeds, n_sizes]
    "Baseline": np.array([[41, 47, 55, 59, 63], [42, 48, 54, 60, 62], [40, 47, 55, 58, 63]]),
    "Ours":     np.array([[45, 52, 60, 64, 68], [46, 51, 61, 65, 67], [44, 52, 60, 64, 69]]),
}
colors = fs.method_colors(runs, ours="Ours")
fig, ax = fs.figure("icml", "column", aspect=0.62)
for m, r in runs.items():
    mu, sd = r.mean(0), r.std(0)
    ax.plot(sizes, mu, marker="o", color=colors[m], label=m, zorder=3)
    ax.fill_between(sizes, mu - sd, mu + sd, color=colors[m], alpha=0.18, lw=0)
fs.plain_log_axis(ax, "x", ticks=sizes)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}B"))
ax.set_xlabel("Parameters")
ax.set_ylabel("Accuracy (%)")
fs.legend_above(ax)
fs.save(fig, "figures/scaling")
```

## 3. Training curves (mean ± std over seeds)

Raw curves are noisy; show an EMA-smoothed mean with a light ±1 std band, and say so in
the caption. Use `k`/`M` step labels. If the data comes from logs (wandb/tensorboard CSV
exports), align steps by interpolating onto a common grid before averaging.

```python
def ema(y, alpha=0.9):
    out, s = np.empty_like(y, dtype=float), y[0]
    for i, v in enumerate(y):
        s = alpha * s + (1 - alpha) * v
        out[i] = s
    return out

steps = np.arange(0, 100_001, 1000)
rng = np.random.default_rng(0)
curves = {m: np.stack([3.0 * np.exp(-steps / tau) + 1.0 + rng.normal(0, 0.05, steps.size)
                       for _ in range(3)])
          for m, tau in [("Baseline", 40_000), ("Ours", 22_000)]}
colors = fs.method_colors(curves, ours="Ours")

fig, ax = fs.figure("neurips", 0.48, aspect=0.75)        # half of NeurIPS text width
for m, c in curves.items():
    sm = np.stack([ema(r) for r in c])
    mu, sd = sm.mean(0), sm.std(0, ddof=1)
    ax.plot(steps, mu, color=colors[m], label=m, lw=1.1)
    ax.fill_between(steps, mu - sd, mu + sd, color=colors[m], alpha=0.2, lw=0)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v / 1000:g}k"))
ax.set_xlabel("Training step")
ax.set_ylabel("Validation loss")
ax.set_xlim(steps[0], steps[-1])
ax.legend(loc="upper right")
fs.save(fig, "figures/train_curves")
```

## 4. Accuracy–efficiency scatter (Pareto)

The classic "ours is up-and-left" plot. Label points directly instead of a legend with 10
entries; draw each method family as a connected line if it has several sizes; mark Ours
with a star.

```python
import pandas as pd
pts = pd.DataFrame({
    "method": ["DeiT-S", "DeiT-B", "Swin-T", "Swin-S", "ConvNeXt-T", "Ours-S", "Ours-B"],
    "family": ["DeiT", "DeiT", "Swin", "Swin", "ConvNeXt", "Ours", "Ours"],
    "gflops": [4.6, 17.6, 4.5, 8.7, 4.5, 4.2, 9.0],
    "acc":    [79.8, 81.8, 81.3, 83.0, 82.1, 82.6, 84.1],
})
fams = list(dict.fromkeys(pts.family))
colors = fs.method_colors(fams, ours="Ours")
fig, ax = fs.figure("cvpr", "column", aspect=0.7)
offsets = {"DeiT-S": (4, -9), "DeiT-B": (4, 2), "Swin-T": (6, -5),
           "Swin-S": (4, 2), "ConvNeXt-T": (32, -5), "Ours-S": (6, -1), "Ours-B": (6, -2)}
for f in fams:
    d = pts[pts.family == f].sort_values("gflops")
    is_ours = f == "Ours"
    ax.plot(d.gflops, d.acc, color=colors[f], marker="*" if is_ours else "o",
            ms=7 if is_ours else 3.5, lw=1.4 if is_ours else 0.9, zorder=4 if is_ours else 3)
    for _, r in d.iterrows():
        ax.annotate(r.method, (r.gflops, r.acc), xytext=offsets[r.method],
                    textcoords="offset points", fontsize=6.5, color=colors[f],
                    fontweight="bold" if is_ours else "normal")
ax.set_xlabel("GFLOPs")
ax.set_ylabel("ImageNet top-1 (%)")
ax.margins(x=0.18, y=0.12)
fs.save(fig, "figures/pareto")
```
If labels collide, nudge them by hand with per-point offsets (a dict of `xytext`) or use
`adjustText` if installed — never leave overlapping text.

## 5. Hyper-parameter ablation heatmap

Sequential colormap (`viridis`/`cividis`/`Blues`), the value written in each cell, the best
cell outlined. Text color flips on dark cells so numbers stay legible.

```python
lrs = ["1e-4", "3e-4", "1e-3"]; wds = ["0", "0.01", "0.05", "0.1"]
acc = np.array([[71.2, 72.0, 72.4, 71.9],
                [72.8, 73.5, 74.1, 73.2],
                [70.1, 71.0, 71.8, 70.5]])
fig, ax = fs.figure("cvpr", "column", aspect=0.6)
im = ax.imshow(acc, cmap="Blues", aspect="auto")
ax.set_xticks(range(len(wds)), wds); ax.set_yticks(range(len(lrs)), lrs)
ax.set_xlabel("Weight decay"); ax.set_ylabel("Learning rate")
ax.grid(False); [s.set_visible(False) for s in ax.spines.values()]
thr = acc.min() + 0.6 * (acc.max() - acc.min())
for i in range(acc.shape[0]):
    for j in range(acc.shape[1]):
        ax.text(j, i, f"{acc[i, j]:.1f}", ha="center", va="center",
                color="white" if acc[i, j] > thr else "black")
bi, bj = np.unravel_index(acc.argmax(), acc.shape)
ax.add_patch(plt.Rectangle((bj - 0.5, bi - 0.5), 1, 1, fill=False, ec=fs.OURS_COLOR, lw=1.2))
cb = fig.colorbar(im, ax=ax, pad=0.02, fraction=0.05)
cb.outline.set_linewidth(0.4); cb.set_label("Accuracy (%)")
fs.save(fig, "figures/ablation_heatmap")
```

## 6. Multi-panel row with a shared legend

For 2–4 related plots in a full-width figure. One legend for the whole figure (above),
panel labels (a)(b)(c), consistent colors across panels, `sharey` only when the units match.

```python
fig, axes = fs.figure("cvpr", "full", aspect=0.24, nrows=1, ncols=3)
methods = ["SimCLR", "BYOL", "Ours"]
colors = fs.method_colors(methods, ours="Ours")
x = np.array([1, 5, 10, 50, 100])                    # % labels
for ax, title, base in zip(axes, ["CIFAR-10", "STL-10", "ImageNet"], [80, 70, 55]):
    for k, m in enumerate(methods):
        ax.plot(x, base + 3 * k + 5 * np.log10(x), marker="o", color=colors[m], label=m)
    fs.plain_log_axis(ax, "x", ticks=x)
    ax.set_title(title)
    ax.set_xlabel("Labeled data (%)")
axes[0].set_ylabel("Accuracy (%)")
fs.legend_above(fig)
fs.label_panels(axes)
fs.save(fig, "figures/semi_supervised")
```

## 7. Horizontal bars for many methods

Past ~6 methods, vertical bar labels get rotated and unreadable. Sort, go horizontal,
gray baselines + colored Ours.

```python
import pandas as pd
res = pd.Series({"CLIP": 68.3, "ALIGN": 70.1, "BLIP": 72.4, "CoCa": 74.0,
                 "SigLIP": 74.9, "EVA-CLIP": 75.6, "Ours": 77.2}).sort_values()
colors = fs.method_colors(res.index, ours="Ours", baselines_gray=True)
fig, ax = fs.figure("cvpr", "column", aspect=0.65)
ax.barh(res.index, res.values, color=[colors[m] for m in res.index], height=0.7)
for i, v in enumerate(res.values):
    ax.text(v + 0.3, i, f"{v:.1f}", va="center", fontsize=7)
ax.set_xlabel("Zero-shot accuracy (%)")
ax.set_xlim(0, 87)
ax.grid(axis="y", visible=False)
for t in ax.get_yticklabels():
    if t.get_text() == "Ours":
        t.set_fontweight("bold")
fs.save(fig, "figures/zero_shot_bars")
```
Use the point-range example for a tighter axis.

## 8. Anti-patterns (what reviewers notice)

| Avoid | Why | Instead |
|---|---|---|
| Figure designed at 10 in, scaled to a 3.3 in column | fonts end up 3–4 pt | build at printed width (`fs.figure`) |
| `jet` / `rainbow` colormaps | perceptually uneven, fails in grayscale/colorblind | `viridis`, `cividis`, `magma`; diverging `RdBu` centered at 0 |
| Red vs. green to separate Ours/baseline | ~8% of men can't tell them apart | Okabe–Ito palette (`fs.PALETTE`), plus markers/line styles |
| Legend covering data, or a 10-entry legend box | hides results, forces eye travel | legend above the axes, or direct labels |
| 3D bars, pie charts, drop shadows | distort values, add ink without information | flat bars, dot plots |
| Single-seed curves presented as conclusive | reviewers ask for variance | mean ± std (or CI) over seeds, say N in caption |
| Truncated bar axis without notice | exaggerates gaps | start at 0, or dots (§1b), or make the cut visible |
| Bars from 0 where the gaps are 2% of the value | message invisible | dot/point-range plot (§1b) or value labels |
| `10^3`-style tick labels on log axes | superscripts print at ~5 pt | `fs.plain_log_axis` |
| PNG of a plot inside the PDF | blurry when zoomed, text not searchable | if PDF is requested, use `fs.save(fig, stem, formats=("pdf",))` |
| Different colors for the same method across figures | readers relearn each figure | one `method_colors` dict reused for the paper |
| Dense scatter with 100k points as vector | huge PDF, slow viewer | `ax.scatter(..., rasterized=True)` keeps axes/text vector |
