"""
Visualisation helpers. Each function saves a PNG to figures/ and returns the
matplotlib Figure so it also renders inline in the notebook.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from . import config as cfg
from .regression import fit_specification

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 140, "savefig.bbox": "tight",
    "axes.grid": True, "grid.alpha": 0.3,
})


def _save(fig, name):
    path = cfg.FIGURES_DIR / name
    fig.savefig(path)
    return path


def plot_yield_levels(panel):
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for c, lab in [("JGB_10Y", "10Y"), ("JGB_20Y", "20Y"), ("JGB_30Y", "30Y")]:
        ax.plot(panel.index, panel[c], label=f"JGB {lab}")
    ax.axvspan(pd.Timestamp(cfg.YCC_START), pd.Timestamp(cfg.YCC_END),
               color="grey", alpha=0.12, label="YCC regime")
    ax.set_title("JGB yield levels (month-end)")
    ax.set_ylabel("Yield (%)"); ax.legend(ncol=4, fontsize=8)
    return _save(fig, "01_jgb_yield_levels.png"), fig


def plot_yield_changes(panel):
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar(panel.index, panel["JGB_10Y_Change"], width=20, color="#3b6", alpha=0.8)
    ax.axhline(0, color="k", lw=0.6)
    ax.set_title("Monthly 10Y JGB yield change (bps) — the dependent variable")
    ax.set_ylabel("Change (bps)")
    return _save(fig, "02_jgb_yield_changes.png"), fig


def plot_curve_spreads(panel):
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for c, lab in [("Spread_20Y_10Y", "20Y–10Y"), ("Spread_30Y_10Y", "30Y–10Y"),
                   ("Spread_30Y_20Y", "30Y–20Y")]:
        ax.plot(panel.index, panel[c], label=lab)
    ax.set_title("JGB yield-curve spreads (slope)")
    ax.set_ylabel("Spread (pp)"); ax.legend(fontsize=8)
    return _save(fig, "03_curve_spreads.png"), fig


def plot_correlation_heatmap(panel):
    cols = ["JGB_10Y_Change", "JGB_20Y_Change", "JGB_30Y_Change",
            "US10Y_Yield_Change", "Japan_Inflation", "BoJ_Policy_Rate_Change",
            "USDJPY_Return", "Oil_Return", "BoJ_Balance_Sheet_Change", "VIX",
            "Nikkei_Return"]
    corr = panel[cols].corr()
    fig, ax = plt.subplots(figsize=(8.5, 7))
    im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(cols))); ax.set_yticks(range(len(cols)))
    short = [c.replace("_Change", "Δ").replace("_Yield", "").replace("_Return", " ret")
             .replace("Japan_", "").replace("BoJ_", "BoJ ") for c in cols]
    ax.set_xticklabels(short, rotation=45, ha="right", fontsize=8)
    ax.set_yticklabels(short, fontsize=8)
    for i in range(len(cols)):
        for j in range(len(cols)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center",
                    fontsize=6, color="black")
    ax.grid(False)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ax.set_title("Correlation matrix — dependent variables and regressors")
    return _save(fig, "04_correlation_heatmap.png"), fig


def plot_coefficient_comparison(panel):
    """Core coefficients on the key drivers, across maturities."""
    keys = ["US_yield", "Japan_Inflation", "BoJ_Policy_Rate_Change", "VIX"]
    labels = {"US_yield": "US yield Δ", "Japan_Inflation": "Japan inflation",
              "BoJ_Policy_Rate_Change": "BoJ rate Δ", "VIX": "VIX"}
    data = {k: [] for k in keys}
    for m in ("10Y", "20Y", "30Y"):
        res, _, _ = fit_specification(panel, m, extended=False)
        for k in keys:
            term = cfg.US_MATCH[m] if k == "US_yield" else k
            data[k].append(res.params[term])
    x = np.arange(3); w = 0.2
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for i, k in enumerate(keys):
        ax.bar(x + (i - 1.5) * w, data[k], w, label=labels[k])
    ax.axhline(0, color="k", lw=0.6)
    ax.set_xticks(x); ax.set_xticklabels(["JGB 10Y", "JGB 20Y", "JGB 30Y"])
    ax.set_ylabel("Coefficient"); ax.legend(fontsize=8)
    ax.set_title("Core-model coefficients on key drivers, by maturity")
    return _save(fig, "05_coefficient_comparison.png"), fig


def plot_residual_diagnostics(panel, maturity="10Y"):
    res, _, _ = fit_specification(panel, maturity, extended=False)
    resid = res.resid
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
    axes[0].plot(resid.index, resid.values, color="#36c"); axes[0].axhline(0, color="k", lw=0.6)
    axes[0].set_title(f"Residuals over time (JGB {maturity} core)")
    axes[1].hist(resid.values, bins=25, color="#36c", alpha=0.8)
    axes[1].set_title("Residual distribution")
    # simple ACF
    r = resid.values - resid.values.mean()
    acf = [1.0] + [np.corrcoef(r[:-k], r[k:])[0, 1] for k in range(1, 13)]
    axes[2].bar(range(13), acf, color="#36c")
    ci = 1.96 / np.sqrt(len(r))
    axes[2].axhline(ci, color="r", ls="--", lw=0.8); axes[2].axhline(-ci, color="r", ls="--", lw=0.8)
    axes[2].set_title("Residual autocorrelation (lags 0–12)")
    fig.tight_layout()
    return _save(fig, "06_residual_diagnostics.png"), fig


def generate_all(panel):
    figs = [
        plot_yield_levels(panel), plot_yield_changes(panel), plot_curve_spreads(panel),
        plot_correlation_heatmap(panel), plot_coefficient_comparison(panel),
        plot_residual_diagnostics(panel),
    ]
    return [str(p) for p, _ in figs]


if __name__ == "__main__":
    from .data_pipeline import build_panel
    for p in generate_all(build_panel()):
        print("saved", p)
