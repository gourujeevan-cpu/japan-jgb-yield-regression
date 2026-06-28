# Regression Results

Monthly sample, January 2010 – May 2026 (N = 197). Dependent variables: monthly changes in 10Y/20Y/30Y JGB yields (basis points). Standard errors selected automatically (Newey–West HAC if residual autocorrelation, HC3 if only heteroskedasticity, classical otherwise). US yield change is maturity-matched (US10Y→10Y, US20Y→20Y, US30Y→30Y). The contemporaneous yield differential is excluded (mechanical overlap with the dependent variable); the extended spec uses its one-month lag as an error-correction term.

## Core specification (headline)
| Regressor | JGB 10Y | JGB 20Y | JGB 30Y |
|---|---|---|---|
| US yield Δ (matched, bps) | 0.171*** | 0.200*** | 0.195*** |
| Japan_Inflation | 0.973** | 1.318*** | 1.472*** |
| BoJ_Policy_Rate_Change | 0.348 | 0.290* | 0.162 |
| USDJPY_Return | 0.037 | 0.064 | 0.034 |
| Oil_Return | -0.028 | 0.008 | 0.024 |
| BoJ_Balance_Sheet_Change | 0.177 | 0.358 | 0.331 |
| VIX | 0.033 | 0.152* | 0.165* |
| D_YCC | -0.653 | -0.138 | 0.182 |
| D_Covid | 2.834 | 1.499 | 2.424 |

## Extended specification (robustness: + Nikkei return, + lagged differential)
| Regressor | JGB 10Y | JGB 20Y | JGB 30Y |
|---|---|---|---|
| US yield Δ (matched, bps) | 0.176*** | 0.203*** | 0.196*** |
| Japan_Inflation | 0.305 | 0.820 | 1.127* |
| BoJ_Policy_Rate_Change | 0.334 | 0.278* | 0.154 |
| USDJPY_Return | 0.148 | 0.217 | 0.156 |
| Oil_Return | -0.024 | 0.013 | 0.028 |
| BoJ_Balance_Sheet_Change | 0.235 | 0.378 | 0.340 |
| VIX | 0.048 | 0.133 | 0.146 |
| Nikkei_Return | -0.030 | -0.106 | -0.089 |
| Yield_Differential_L1 | -2.043* | -1.528 | -1.061 |
| D_YCC | -1.500 | -0.845 | -0.319 |
| D_Covid | 5.272 | 3.967 | 4.253* |

Significance: *** p<0.01, ** p<0.05, * p<0.10. Yield/US changes in bps, returns in %, VIX and inflation in levels.

## Diagnostics
| Spec | Model | N | R² | Adj-R² | SE used | DW | BG p | BP p | Max VIF |
|---|---|---|---|---|---|---|---|---|---|
| core | JGB 10Y | 197 | 0.291 | 0.257 | HC3 | 2.03 | 0.402 | 0.000 | 1.67 |
| core | JGB 20Y | 197 | 0.308 | 0.275 | Newey-West HAC (L=4) | 1.83 | 0.049 | 0.141 | 1.54 |
| core | JGB 30Y | 197 | 0.260 | 0.225 | Newey-West HAC (L=4) | 1.80 | 0.028 | 0.508 | 1.46 |
| extended | JGB 10Y | 197 | 0.306 | 0.265 | HC3 | 2.01 | 0.421 | 0.000 | 2.35 |
| extended | JGB 20Y | 197 | 0.317 | 0.277 | Newey-West HAC (L=4) | 1.79 | 0.034 | 0.178 | 2.34 |
| extended | JGB 30Y | 197 | 0.265 | 0.221 | Newey-West HAC (L=4) | 1.77 | 0.021 | 0.594 | 2.33 |

## Headline findings
1. **US Treasury yield changes** dominate at every maturity (t ≈ 5–7); damped pass-through ≈0.17–0.20 bp per 1 bp US move.
2. **Japan inflation** is the second systematic driver, loading more heavily on longer maturities (≈0.97 → 1.32 → 1.47) — consistent with inflation-risk compensation rising with maturity.
3. The 10Y shows the weakest sensitivities, **plausibly a yield-curve-control artifact** (pinned Sep 2016 – Mar 2024). Verify with a pre/post-March-2024 split before interpreting structurally.
4. **BoJ policy-rate change** is weakly identified (variation concentrated in the post-2024 hiking cycle).
5. The extended terms add little (R² barely moves; Nikkei insignificant; lagged differential significant only for the 10Y), so the lean core is the preferred model.
6. **No multicollinearity concern** — maximum VIF ≈1.7 in the core.
