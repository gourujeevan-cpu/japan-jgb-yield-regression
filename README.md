# Japanese Government Bond Yield Dynamics

A linear-regression study of what drives **monthly changes in Japanese Government Bond (JGB) yields** across the 10-year, 20-year, and 30-year maturities, using macroeconomic, monetary-policy, global-rate, inflation, exchange-rate, commodity, and market-risk factors.

---

## Research question

How do domestic Japanese macroeconomics, Bank of Japan policy, global interest rates, the yen exchange rate, oil prices, and market risk sentiment drive monthly JGB yield changes — and do the 10Y benchmark, the 20Y, and the 30Y respond **differently** across the curve?

The 10Y is treated as the benchmark; the 20Y and 30Y characterise the long end. A secondary question concerns the **slope** of the curve (the 20Y–10Y and 30Y–10Y spreads).

## Why model *changes*, not levels

Yield **levels** are highly persistent and effectively non-stationary, so regressions in levels risk spurious results. The dependent variables are therefore **monthly changes** in yields, measured in **basis points** (not log returns, since JGB yields have been near zero or negative for much of the sample).

## Data

Monthly, **January 2010 – May 2026** (197 observations after alignment).

| Series | Source |
|---|---|
| JGB 10Y / 20Y / 30Y yields | Ministry of Finance, Japan |
| US 10Y / 20Y / 30Y Treasury yields (`DGS10/20/30`) | FRED |
| USD/JPY (`DEXJPUS`), Brent crude (`DCOILBRENTEU`) | FRED |
| BoJ total assets (`JPNASSETS`), VIX (`VIXCLS`), Nikkei 225 (`NIKKEI225`) | FRED |
| BoJ policy rate — uncollateralised overnight call rate, end-of-month | Bank of Japan |
| CPI, 2020-base, headline "All items" | Statistics Bureau of Japan |

All daily series are resampled to **month-end**. The BoJ **end-of-month** call rate is used (rather than the monthly average) so each policy step lands cleanly in its decision month. The headline **inflation rate (YoY %)** is computed from the CPI index as `100 × (CPIₜ / CPIₜ₋₁₂ − 1)`, which reproduces the official figure (2025 average +3.18% vs. the published +3.2%).

> Data files are included under `data/raw/` for reproducibility. They remain the property of their respective publishers and should be cited accordingly; redistribute only in line with each source's terms.

## Variables and transformations

| Variable | Definition |
|---|---|
| `JGB_10Y_Change` / `20Y` / `30Y` | monthly change in the JGB yield (bps) — **dependent** |
| `US10Y_Yield_Change` / `20Y` / `30Y` | monthly change in the US Treasury yield (bps), maturity-matched |
| `Japan_Inflation` | headline CPI, year-on-year (%) |
| `BoJ_Policy_Rate_Change` | monthly change in the overnight call rate (bps) |
| `USDJPY_Return`, `Oil_Return`, `Nikkei_Return` | monthly log returns (%) |
| `BoJ_Balance_Sheet_Change` | month-on-month change in BoJ total assets (%) |
| `VIX` | VIX index (level) |
| `Yield_Differential_L1` | one-month-lagged (JGB10Y − US10Y), an error-correction term |
| `Spread_20Y_10Y`, `Spread_30Y_10Y`, `Spread_30Y_20Y` | yield-curve spreads (pp) |
| `D_YCC` | 1 during yield-curve control (Sep 2016 – Mar 2024) |
| `D_Covid` | 1 during the COVID dislocation (Mar – Dec 2020) |

## Model

For each maturity *m*, the **headline (core)** specification is a lean 7-regressor model plus two structural dummies:

```
ΔJGB_m = β0 + β1·US_m_Yield_Change + β2·Japan_Inflation + β3·BoJ_Policy_Rate_Change
            + β4·USDJPY_Return + β5·Oil_Return + β6·BoJ_Balance_Sheet_Change + β7·VIX
            + γ1·D_YCC + γ2·D_Covid + ε
```

The **extended (robustness)** specification adds `Nikkei_Return` and `Yield_Differential_L1`.

**Estimator.** OLS with an automatic standard-error rule: **Newey–West HAC** when residual autocorrelation is detected (Breusch–Godfrey), **HC3** when only heteroskedasticity is present (Breusch–Pagan), classical otherwise. Multicollinearity is checked with VIF.

### Deliberately excluded factors

To avoid spurious results, the following are **not** in the model:

- the **contemporaneous** yield differential — it contains JGB10Y(t), the endpoint of the dependent variable, so any contemporaneous relationship is mechanical (only the one-month **lag** is used, as an error-correction term);
- **government-debt-to-GDP, GDP growth, fiscal deficit** — low frequency / quarterly, mismatched with a monthly model;
- a **term-premium proxy** — circularly derived from yields themselves.

## Results

See [`results/RESULTS.md`](results/RESULTS.md) for the full tables; headline core coefficients:

| Regressor | JGB 10Y | JGB 20Y | JGB 30Y |
|---|---|---|---|
| US yield Δ (matched, bps) | 0.171*** | 0.200*** | 0.195*** |
| Japan inflation (YoY %) | 0.974** | 1.318*** | 1.472*** |
| BoJ policy-rate Δ (bps) | 0.348 | 0.290* | 0.162 |
| VIX (level) | 0.033 | 0.152* | 0.165* |
| R² / Adj-R² | .29 / .26 | .31 / .28 | .26 / .23 |

\*\*\* p<0.01, \*\* p<0.05, \* p<0.10.

- **US Treasury yields** are the dominant driver at every maturity (damped pass-through ≈0.17–0.20 bp per 1 bp US move).
- **Japan inflation** is the second systematic driver, and its effect **grows with maturity** — the textbook pattern of inflation-risk compensation loading on longer bonds.
- The exchange rate, oil, and the balance sheet are insignificant in the core; VIX is marginally positive at the long end (a term-premium reading, not safe-haven).

### Yield-curve (slope) analysis
The long end is more sensitive to both US rates and inflation than the 10Y, so positive US-rate and inflation shocks tend to **steepen** the 20Y–10Y and 30Y–10Y curve. Direct spread regressions are flagged as a robustness extension.

> **Important interpretive caveat — yield-curve control.** The 10Y was administratively pinned under YCC for ≈46% of the sample (Sep 2016 – Mar 2024). Its weaker sensitivities may be a **regime artifact, not a structural property**. A pre/post-March-2024 split (or a YCC-interaction term) is required before attributing the 10Y's muted response to economics.

## Limitations

- Modest R² (≈0.26–0.31): monthly yield changes are largely unpredictable; the systematic part is US rates plus the inflation regime.
- A single linear model spans structurally different regimes (pre-NIRP, NIRP/YCC, post-liftoff).
- The BoJ policy-rate coefficient is weakly identified (variation concentrated post-2024).
- Month-end sampling can capture local extremes (e.g. the March-2020 Brent trough); contemporaneous risk/FX regressors are jointly determined with yields.

## Possible improvements

1. Pre/post-March-2024 split or YCC-interaction terms (resolves the 10Y artifact).
2. Lagged regressors to address contemporaneous endogeneity.
3. Sub-sample / rolling-window estimation by policy regime.
4. Core and core-core CPI; a BoJ policy-normalisation dummy.
5. Direct slope regressions on the spread changes; optionally a German Bund or MOVE control.

## Repository structure

```
jgb-yield-analysis/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/                     # source CSVs (FRED, MoF, BoJ, Statistics Bureau)
│   └── processed/
│       └── jgb_monthly_panel.csv
├── src/
│   ├── config.py                # paths, sample window, variable & dummy definitions
│   ├── data_pipeline.py         # load → align to month-end → build derived variables
│   ├── regression.py            # OLS + automatic robust SE + VIF + diagnostics
│   └── visualization.py         # figures
├── notebooks/
│   └── jgb_yield_analysis.ipynb # full walkthrough, steps 1–21
├── results/
│   ├── RESULTS.md
│   ├── regression_results.csv
│   └── regression_diagnostics.csv
└── figures/                     # generated charts (PNG)
```

## How to run

```bash
python -m venv .venv && source .venv/bin/activate     # optional
pip install -r requirements.txt

# Option A — the notebook (open in VS Code / Jupyter and Run All)
jupyter notebook notebooks/jgb_yield_analysis.ipynb

# Option B — from the command line
python -m src.data_pipeline      # build & save the monthly panel
python -m src.regression         # estimate all models, write results CSVs
python -m src.visualization      # regenerate all figures
```

Opening the notebook in **VS Code**: install the *Python* and *Jupyter* extensions, open the repo folder, open `notebooks/jgb_yield_analysis.ipynb`, select the `.venv` kernel, and **Run All**. The pipeline resolves data paths relative to the project root, so it runs from either the repo root or the `notebooks/` folder.

## Methodological note

This project is built to support **critical interpretation**: every transformation is documented, spurious and mechanically-overlapping factors are excluded by design, standard errors are chosen by diagnostic rule rather than assumption, and the central YCC caveat is stated wherever the 10Y result is discussed. Coefficients are reported with significance and signs checked against theory — not presented as conclusions without evidence.
