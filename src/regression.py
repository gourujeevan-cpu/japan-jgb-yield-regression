"""
Regression engine for the JGB yield models.

`fit_specification()` estimates one model (core or extended) for one maturity
and chooses the standard-error estimator automatically:
  * Newey-West HAC  if residual autocorrelation is detected (Breusch-Godfrey)
  * HC3             if only heteroskedasticity is present (Breusch-Pagan)
  * classical OLS   otherwise
`run_all()` returns tidy coefficient and diagnostic tables for every model.
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.diagnostic import acorr_breusch_godfrey, het_breuschpagan
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.stattools import durbin_watson

from . import config as cfg


def _regressor_list(maturity: str, extended: bool) -> list[str]:
    cols = [cfg.US_MATCH[maturity]] + list(cfg.CORE_REGRESSORS)
    if extended:
        cols += list(cfg.EXTENDED_EXTRA)
    return cols


def _vif(design: pd.DataFrame) -> dict:
    """VIF for continuous regressors (dummies excluded)."""
    cont = [c for c in design.columns if c not in ("D_YCC", "D_Covid")]
    X = sm.add_constant(design[cont])
    out = {}
    for i, c in enumerate(X.columns):
        if c != "const":
            out[c] = float(variance_inflation_factor(X.values, i))
    return out


def fit_specification(panel: pd.DataFrame, maturity: str, extended: bool = False):
    """Estimate one model; return (fitted_result, diagnostics_dict, vif_dict)."""
    cols = _regressor_list(maturity, extended)
    data = pd.concat([panel[cfg.DEPENDENT[maturity]], panel[cols]], axis=1).dropna()
    y = data[cfg.DEPENDENT[maturity]]
    X = sm.add_constant(data[cols])

    ols = sm.OLS(y, X).fit()
    n = int(ols.nobs)
    bg_p = float(acorr_breusch_godfrey(ols, nlags=4)[1])
    bp_p = float(het_breuschpagan(ols.resid, ols.model.exog)[1])
    dw = float(durbin_watson(ols.resid))
    hac_lags = int(np.floor(4 * (n / 100.0) ** (2.0 / 9.0)))

    if bg_p < 0.05:
        se_type = f"Newey-West HAC (L={hac_lags})"
        result = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": hac_lags})
    elif bp_p < 0.05:
        se_type = "HC3"
        result = sm.OLS(y, X).fit(cov_type="HC3")
    else:
        se_type = "Classical OLS"
        result = ols

    vif = _vif(data[cols])
    diagnostics = {
        "maturity": maturity,
        "spec": "extended" if extended else "core",
        "n": n,
        "r2": float(ols.rsquared),
        "adj_r2": float(ols.rsquared_adj),
        "f_stat": float(ols.fvalue),
        "f_pvalue": float(ols.f_pvalue),
        "durbin_watson": dw,
        "breusch_godfrey_p": bg_p,
        "breusch_pagan_p": bp_p,
        "se_type": se_type,
        "max_vif": max(vif.values()),
    }
    return result, diagnostics, vif


def coefficients_frame(result, spec: str, maturity: str) -> pd.DataFrame:
    """Tidy one fitted model's coefficients (constant dropped)."""
    df = pd.DataFrame({
        "spec": spec,
        "maturity": maturity,
        "term": result.params.index,
        "coef": result.params.values,
        "std_err": result.bse.values,
        "t_stat": result.tvalues.values,
        "p_value": result.pvalues.values,
    })
    return df[df["term"] != "const"].reset_index(drop=True)


def run_all(panel: pd.DataFrame):
    """Estimate core + extended for 10Y/20Y/30Y. Return (coefs_df, diagnostics_df)."""
    coef_frames, diag_rows = [], []
    for extended in (False, True):
        spec = "extended" if extended else "core"
        for m in ("10Y", "20Y", "30Y"):
            res, diag, _ = fit_specification(panel, m, extended)
            coef_frames.append(coefficients_frame(res, spec, m))
            diag_rows.append(diag)
    coefs = pd.concat(coef_frames, ignore_index=True)
    diags = pd.DataFrame(diag_rows)
    return coefs, diags


def save_results(panel: pd.DataFrame):
    """Run everything and write results CSVs. Return (coefs_df, diagnostics_df)."""
    coefs, diags = run_all(panel)
    coefs.round(4).to_csv(cfg.RESULTS_DIR / "regression_results.csv", index=False)
    diags.round(4).to_csv(cfg.RESULTS_DIR / "regression_diagnostics.csv", index=False)
    return coefs, diags


if __name__ == "__main__":
    from .data_pipeline import build_panel
    coefs, diags = save_results(build_panel())
    print(diags[["spec", "maturity", "n", "r2", "adj_r2", "se_type", "max_vif"]].to_string(index=False))
