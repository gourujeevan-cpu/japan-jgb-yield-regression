"""
Central configuration for the JGB yield regression project.

All paths are resolved relative to the project root so the project runs
identically from a script, a notebook, or after cloning the repo.
"""
from pathlib import Path

# ----------------------------------------------------------------------
# Paths
# ----------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR       = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
RESULTS_DIR   = PROJECT_ROOT / "results"
FIGURES_DIR   = PROJECT_ROOT / "figures"

for _d in (PROCESSED_DIR, RESULTS_DIR, FIGURES_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# Raw source files (clean names; see README for original sources)
FILES = {
    "jgb":        RAW_DIR / "jgb_yields.csv",            # Ministry of Finance Japan
    "us10y":      RAW_DIR / "DGS10.csv",                 # FRED
    "us20y":      RAW_DIR / "DGS20.csv",                 # FRED
    "us30y":      RAW_DIR / "DGS30.csv",                 # FRED
    "usdjpy":     RAW_DIR / "DEXJPUS.csv",               # FRED
    "oil":        RAW_DIR / "DCOILBRENTEU.csv",          # FRED (Brent)
    "boj_assets": RAW_DIR / "JPNASSETS.csv",             # FRED
    "vix":        RAW_DIR / "VIXCLS.csv",                # FRED
    "nikkei":     RAW_DIR / "NIKKEI225.csv",             # FRED
    "boj_rate":   RAW_DIR / "boj_call_rate.csv",         # Bank of Japan (uncollateralised O/N call rate)
    "cpi":        RAW_DIR / "cpi_japan_2020base.csv",    # Statistics Bureau of Japan (2020-base CPI)
}

# ----------------------------------------------------------------------
# Sample window
# ----------------------------------------------------------------------
SAMPLE_START = "2010-01-01"
SAMPLE_END   = "2026-05-31"   # last fully-populated month across all series

# ----------------------------------------------------------------------
# Structural dummies
# ----------------------------------------------------------------------
YCC_START,   YCC_END   = "2016-09-01", "2024-03-31"   # BoJ yield-curve control regime
COVID_START, COVID_END = "2020-03-01", "2020-12-31"   # COVID-19 market dislocation

# ----------------------------------------------------------------------
# Model specification
# ----------------------------------------------------------------------
DEPENDENT = {                       # monthly yield change (bps) per maturity
    "10Y": "JGB_10Y_Change",
    "20Y": "JGB_20Y_Change",
    "30Y": "JGB_30Y_Change",
}

US_MATCH = {                        # maturity-matched US Treasury yield change
    "10Y": "US10Y_Yield_Change",
    "20Y": "US20Y_Yield_Change",
    "30Y": "US30Y_Yield_Change",
}

# Lean 7-regressor core (the maturity-matched US yield change is added per model)
CORE_REGRESSORS = [
    "Japan_Inflation",
    "BoJ_Policy_Rate_Change",
    "USDJPY_Return",
    "Oil_Return",
    "BoJ_Balance_Sheet_Change",
    "VIX",
    "D_YCC",
    "D_Covid",
]

# Extended robustness terms added on top of the core
EXTENDED_EXTRA = [
    "Nikkei_Return",
    "Yield_Differential_L1",        # one-month-lagged JGB10Y - US10Y (error-correction term)
]

# Variables deliberately EXCLUDED and why (documented for transparency)
EXCLUDED = {
    "Yield_Differential (contemporaneous)": "mechanically overlaps with the dependent yield change",
    "Government_Debt_to_GDP":               "low frequency; slow-moving trend induces spurious correlation",
    "GDP_Growth":                           "quarterly frequency mismatch with a monthly model",
    "Fiscal_Deficit":                       "low frequency; not available monthly",
    "Term_Premium_proxy":                   "circularly derived from yields themselves",
}
