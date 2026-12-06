"""Build the presentation-only figures in docs/presentation/figures/.

Run from the repository root:

    python src/make_presentation_figures.py

Every number is computed from the committed CSVs in data/, so re-running after
a model is updated refreshes the slides' figures.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "data" / "results"
RIDGE = ROOT / "data" / "ridge_results"
OUT = ROOT / "docs" / "presentation" / "figures"

# Reference palette (dataviz skill): slots 1-2 pass all-pairs CVD checks.
BLUE, ORANGE = "#257de0", "#f47230"
REGION_COLORS = {"US": BLUE, "AUS": ORANGE}
TEXT, TEXT_2, GRID = "#191919", "#666666", "#e5e5e5"

plt.rcParams.update({
    "font.size": 13,
    "axes.edgecolor": TEXT_2,
    "axes.labelcolor": TEXT,
    "axes.titlecolor": TEXT,
    "axes.titlesize": 15,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.color": TEXT_2,
    "ytick.color": TEXT_2,
    "figure.dpi": 150,
    "savefig.bbox": "tight",
})


def ridge_nse_by_region(basins: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    regions = ["US", "AUS"]
    data = [basins.loc[basins.region.eq(r), "NSE"].dropna() for r in regions]
    bp = ax.boxplot(data, vert=False, widths=0.5, showfliers=False, patch_artist=True,
                    medianprops={"color": TEXT, "linewidth": 2})
    for patch, r in zip(bp["boxes"], regions):
        patch.set_facecolor(REGION_COLORS[r])
        patch.set_alpha(0.35)
        patch.set_edgecolor(REGION_COLORS[r])
    for i, (r, d) in enumerate(zip(regions, data), start=1):
        med = d.median()
        ax.annotate(f"median {med:.2f}  (n={len(d)})", (med, i + 0.3),
                    ha="center", va="bottom", color=TEXT, fontsize=12)
    ax.set_yticks([1, 2], regions)
    ax.set_ylim(0.5, 2.75)
    ax.axvline(0, color=TEXT_2, linestyle="--", linewidth=1)
    ax.text(0, 0.55, " NSE = 0: no better than the basin's mean flow",
            color=TEXT_2, fontsize=10, va="bottom")
    ax.set_xlabel("Per-basin NSE on held-out basins and years (whiskers 1.5 IQR)")
    ax.set_title(f"Ridge regression: median basin NSE {basins.NSE.median():.2f}")
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    fig.savefig(OUT / "ridge-nse-by-region.png")
    plt.close(fig)


def ridge_top_coefficients(coefs: pd.DataFrame, n: int = 15) -> None:
    num = coefs[coefs.feature.str.startswith("numeric__")].copy()
    num["feature"] = num.feature.str.removeprefix("numeric__")
    agg = num.groupby("feature").coefficient.agg(["mean", lambda s: s.abs().mean()])
    agg.columns = ["mean", "abs_mean"]
    top = agg.nlargest(n, "abs_mean").sort_values("abs_mean")
    colors = [BLUE if m > 0 else ORANGE for m in top["mean"]]
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(top.index, top["mean"], color=colors, height=0.7)
    ax.axvline(0, color=TEXT_2, linewidth=1)
    ax.set_xlabel("Mean standardised coefficient across folds (change in log flow per SD)")
    ax.set_title(f"Ridge: top {n} numeric predictors")
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    ax.text(0.99, 0.02, "blue = raises predicted flow\norange = lowers predicted flow",
            transform=ax.transAxes, ha="right", va="bottom", color=TEXT_2, fontsize=10)
    fig.savefig(OUT / "ridge-top-coefficients.png")
    plt.close(fig)


def best(df: pd.DataFrame, keys: list[str], col: str = "nse") -> tuple[float, dict]:
    med = df.groupby(keys, dropna=False)[col].median()
    idx = med.idxmax()
    idx = idx if isinstance(idx, tuple) else (idx,)
    return float(med.max()), dict(zip(keys, idx))


def model_comparison(basins: pd.DataFrame) -> pd.DataFrame:
    knn = pd.read_csv(RESULTS / "knn_donor_scores.csv")
    km = pd.read_csv(RESULTS / "kmeans_donor_scores.csv")
    km = km[km.method.eq("kmeans")]
    lgb_a = pd.read_csv(RESULTS / "lightgbm_scores.csv")
    lgb_adj = pd.read_csv(RESULTS / "lightgbm_adjusted_scores.csv")
    lgb_e = lgb_adj[lgb_adj.variant.eq("E_sqrt_lags")]

    rows = []
    for label, df, keys in [
        ("k-means donors", km, ["pca", "n_clusters", "weighting"]),
        ("kNN donors", knn, ["metric", "k", "weighting"]),
        ("LightGBM A (log target)", lgb_a, ["arm", "n_clusters"]),
        ("LightGBM E (sqrt target + rain lags)", lgb_e, ["arm", "n_clusters"]),
    ]:
        nse, setting = best(df, keys)
        rows.append({"method": label, "median_nse": nse, "setting": setting})
    rows.insert(2, {"method": "Ridge regression", "median_nse": float(basins.NSE.median()),
                    "setting": {"lambda": "fixed"}})
    res = pd.DataFrame(rows)

    fig, ax = plt.subplots(figsize=(9, 4.8))
    ypos = range(len(res))[::-1]
    ax.barh(list(ypos), res.median_nse, color=BLUE, height=0.6)
    for y, v in zip(ypos, res.median_nse):
        ax.text(v + 0.006, y, f"{v:.3f}", va="center", color=TEXT, fontsize=12)
    ax.set_yticks(list(ypos), res.method)
    ax.set_xlim(0, max(res.median_nse) * 1.18)
    ax.set_xlabel("Best median NSE across held-out test basins")
    ax.set_title("Model comparison: best configuration per method")
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    fig.text(0.01, -0.04,
             "Donor methods average donors' observed test-year flow; learned models see only weather "
             "and attributes.\nRidge uses a fixed penalty with no tuning. Same spatial folds, buffer "
             "and test years for all methods.",
             color=TEXT_2, fontsize=9, ha="left", va="top")
    fig.savefig(OUT / "model-comparison.png")
    plt.close(fig)
    return res


def lightgbm_variants() -> pd.DataFrame:
    """Median NSE per LightGBM variant (A-E) and arm, cluster arm at k = 4."""
    a = pd.read_csv(RESULTS / "lightgbm_scores.csv").assign(variant="A_log")
    adj = pd.read_csv(RESULTS / "lightgbm_adjusted_scores.csv")
    df = pd.concat([a, adj], ignore_index=True)
    df = df[df.arm.ne("cluster") | df.n_clusters.eq(4)]
    med = df.groupby(["variant", "arm"]).nse.median().unstack("arm")
    med = med.loc[["A_log", "B_sqrt", "C_sqrt_w", "D_sqrt_w_lags", "E_sqrt_lags"]]
    labels = ["A\nlog", "B\n√q", "C\n√q + weights", "D\n√q + weights\n+ lags", "E\n√q + lags"]

    arms = [("weather", "weather only", BLUE), ("cluster", "+ cluster ID (k = 4)", ORANGE),
            ("static", "+ static attributes", "#00b894")]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    width = 0.26
    for i, (arm, label, color) in enumerate(arms):
        xs = [x + (i - 1) * (width + 0.02) for x in range(len(med))]
        ax.bar(xs, med[arm], width=width, color=color, label=label)
    for x, v in enumerate(med.max(axis=1)):
        ax.text(x, v + 0.008, f"{v:.2f}", ha="center", color=TEXT, fontsize=12, fontweight="bold")
    ax.set_xticks(range(len(med)), labels, fontsize=11)
    ax.set_ylabel("Median NSE, held-out test basins")
    ax.set_ylim(0, med.values.max() * 1.18)
    ax.set_title("LightGBM variants: target and feature changes")
    ax.legend(frameon=False, loc="upper left", fontsize=11)
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)
    fig.savefig(OUT / "lightgbm-variants.png")
    plt.close(fig)
    return med


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    basins = pd.read_csv(RIDGE / "basin_metrics.csv")
    coefs = pd.read_csv(RIDGE / "coefficients.csv")
    ridge_nse_by_region(basins)
    ridge_top_coefficients(coefs)
    res = model_comparison(basins)
    print(res.to_string(index=False))
    print(lightgbm_variants().round(3).to_string())
    print("Ridge median NSE by region:")
    print(basins.groupby("region").NSE.median().round(3).to_string())


if __name__ == "__main__":
    main()
