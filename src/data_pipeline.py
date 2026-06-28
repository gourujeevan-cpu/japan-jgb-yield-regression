"""
Data pipeline: load raw sources, align to month-end, and build the analysis panel.

The single public entry point is `build_panel()`, which returns a monthly
DataFrame containing both the month-end levels and all derived regressors,
restricted to the configured sample window.
"""
import numpy as np
import pandas as pd

from . import config as cfg


# ----------------------------------------------------------------------
# Individual loaders
# ----------------------------------------------------------------------
def load_jgb() -> pd.DataFrame:
    """Ministry of Finance JGB yields. Row 0 is a title banner; missing = '-'."""
    df = pd.read_csv(cfg.FILES["jgb"], skiprows=1, na_values=["-"])
    df["Date"] = pd.to_datetime(df["Date"], format="%Y/%m/%d")
    return df.set_index("Date").sort_index()[["10Y", "20Y", "30Y"]]


def _load_fred(path, col) -> pd.Series:
    df = pd.read_csv(path, na_values=["."])
    df["observation_date"] = pd.to_datetime(df["observation_date"])
    return df.set_index("observation_date").sort_index()[col]


def load_boj_call_rate() -> pd.Series:
    """
    BoJ uncollateralised overnight call rate (end-of-month) from the BoJ
    time-series export. Several metadata rows precede the data; data rows
    are 'YYYY/MM,<end-of-month>,<average>'. We use the END-OF-MONTH series
    so each policy step lands cleanly in its decision month.
    """
    raw = pd.read_csv(cfg.FILES["boj_rate"], header=None, skiprows=9,
                      names=["YM", "CallEOM", "CallAvg"])
    raw = raw[raw["YM"].astype(str).str.match(r"^\d{4}/\d{1,2}$")].copy()
    raw["date"] = pd.to_datetime(raw["YM"], format="%Y/%m").dt.to_period("M").dt.to_timestamp("M")
    return raw.set_index("date")["CallEOM"].astype(float).sort_index()


def load_cpi_yoy() -> pd.Series:
    """
    Statistics Bureau 2020-base CPI 'Indices of Items'. Headers occupy the
    first rows; column 0 = YYYYMM, column 1 = headline 'All items' index.
    The file is not UTF-8 (Japanese headers), but the numeric columns are
    ASCII, so latin-1 reads them losslessly. Returns the year-on-year
    inflation rate (%), i.e. the official headline figure.
    """
    raw = pd.read_csv(cfg.FILES["cpi"], skiprows=6, header=None, encoding="latin-1",
                      usecols=[0, 1], names=["YM", "AllItems"])
    raw = raw[raw["YM"].astype(str).str.match(r"^\d{6}$")].copy()
    raw["date"] = pd.to_datetime(raw["YM"].astype(int).astype(str), format="%Y%m") \
                    .dt.to_period("M").dt.to_timestamp("M")
    idx = pd.to_numeric(raw["AllItems"], errors="coerce")
    idx.index = raw["date"]
    idx = idx.sort_index()
    return (idx / idx.shift(12) - 1.0) * 100.0


# ----------------------------------------------------------------------
# Panel construction
# ----------------------------------------------------------------------
def _month_end(s: pd.Series) -> pd.Series:
    return s.resample("ME").last()


def build_panel() -> pd.DataFrame:
    """Build the merged monthly panel of levels + derived regressors."""
    jgb = load_jgb()
    cpi_yoy = load_cpi_yoy()

    # --- month-end levels ---
    lvl = pd.DataFrame({
        "JGB_10Y": _month_end(jgb["10Y"]),
        "JGB_20Y": _month_end(jgb["20Y"]),
        "JGB_30Y": _month_end(jgb["30Y"]),
        "US_10Y":  _month_end(_load_fred(cfg.FILES["us10y"], "DGS10")),
        "US_20Y":  _month_end(_load_fred(cfg.FILES["us20y"], "DGS20")),
        "US_30Y":  _month_end(_load_fred(cfg.FILES["us30y"], "DGS30")),
        "USDJPY":  _month_end(_load_fred(cfg.FILES["usdjpy"], "DEXJPUS")),
        "Oil":     _month_end(_load_fred(cfg.FILES["oil"], "DCOILBRENTEU")),
        "VIX":     _month_end(_load_fred(cfg.FILES["vix"], "VIXCLS")),
        "Nikkei":  _month_end(_load_fred(cfg.FILES["nikkei"], "NIKKEI225")),
        "BoJ_Assets":     _month_end(_load_fred(cfg.FILES["boj_assets"], "JPNASSETS")),
        "BoJ_Policy_Rate": _month_end(load_boj_call_rate()),
    })
    lvl["Japan_Inflation"] = cpi_yoy.reindex(lvl.index)

    # --- derived variables (computed on the full history, then trimmed) ---
    p = pd.DataFrame(index=lvl.index)
    p["JGB_10Y_Change"] = lvl["JGB_10Y"].diff() * 100      # bps
    p["JGB_20Y_Change"] = lvl["JGB_20Y"].diff() * 100
    p["JGB_30Y_Change"] = lvl["JGB_30Y"].diff() * 100
    p["US10Y_Yield_Change"] = lvl["US_10Y"].diff() * 100   # bps (maturity-matched set)
    p["US20Y_Yield_Change"] = lvl["US_20Y"].diff() * 100
    p["US30Y_Yield_Change"] = lvl["US_30Y"].diff() * 100
    p["Japan_Inflation"]         = lvl["Japan_Inflation"]               # YoY %, level
    p["BoJ_Policy_Rate_Change"]  = lvl["BoJ_Policy_Rate"].diff() * 100  # bps change
    p["USDJPY_Return"]           = np.log(lvl["USDJPY"]).diff() * 100   # % log return
    p["Oil_Return"]              = np.log(lvl["Oil"]).diff() * 100
    p["Nikkei_Return"]           = np.log(lvl["Nikkei"]).diff() * 100
    p["BoJ_Balance_Sheet_Change"] = lvl["BoJ_Assets"].pct_change() * 100  # MoM %
    p["VIX"]                     = lvl["VIX"]                            # level

    # yield differential: contemporaneous kept for reference; LAG used in models
    p["Yield_Differential"]    = lvl["JGB_10Y"] - lvl["US_10Y"]
    p["Yield_Differential_L1"] = p["Yield_Differential"].shift(1)

    # yield-curve spreads (levels)
    p["Spread_20Y_10Y"] = lvl["JGB_20Y"] - lvl["JGB_10Y"]
    p["Spread_30Y_10Y"] = lvl["JGB_30Y"] - lvl["JGB_10Y"]
    p["Spread_30Y_20Y"] = lvl["JGB_30Y"] - lvl["JGB_20Y"]

    # structural dummies
    idx = p.index
    p["D_YCC"]   = ((idx >= cfg.YCC_START)   & (idx <= cfg.YCC_END)).astype(int)
    p["D_Covid"] = ((idx >= cfg.COVID_START) & (idx <= cfg.COVID_END)).astype(int)

    panel = pd.concat([lvl, p.drop(columns=[c for c in p.columns if c in lvl.columns])], axis=1)
    panel = panel.loc[cfg.SAMPLE_START:cfg.SAMPLE_END]
    panel.index.name = "Date"
    return panel


def save_panel(panel: pd.DataFrame | None = None) -> str:
    """Persist the panel to data/processed and return the path."""
    if panel is None:
        panel = build_panel()
    out = cfg.PROCESSED_DIR / "jgb_monthly_panel.csv"
    panel.to_csv(out)
    return str(out)


if __name__ == "__main__":
    panel = build_panel()
    print(f"Panel: {panel.shape[0]} months  {panel.index.min().date()} -> {panel.index.max().date()}")
    print("Saved ->", save_panel(panel))
