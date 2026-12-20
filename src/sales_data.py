"""Shared loader and definitions for the sales-analysis project.

Every notebook starts from the original UCI Excel file and calls load_lines(),
so each one runs standalone and every filter lives in exactly one place.

First run reads the Excel (about a minute) and caches the combined table as
Parquet in data/processed/. Later runs read the cache.
"""
from __future__ import annotations

import os
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW_XLSX = pathlib.Path(os.environ.get("RETAIL_XLSX", ROOT / "data" / "raw" / "online_retail_II.xlsx"))
CACHE = ROOT / "data" / "processed" / "online_retail_clean_lines.parquet"
TABLES = ROOT / "outputs" / "tables"
IMAGES = ROOT / "outputs" / "images"

# Two full 12-month periods (start inclusive, end exclusive). Dec 2011 is partial and unused.
PRIOR = ("2009-12-01", "2010-12-01")
CURRENT = ("2010-12-01", "2011-12-01")
PRODUCT_CODE_REGEX = r"^\d{5}"      # real products start with 5 digits (85123A, 22423, ...)
RANDOM_STATE = 42
# Gross-margin assumption used only to turn revenue levers into gross profit. The data has no costs.
GROSS_MARGIN = (0.40, 0.50, 0.60)    # low, base, high


def _read_excel(path: pathlib.Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"Raw data not found at {path}.\n"
            "Download 'Online Retail II' from the UCI Machine Learning Repository "
            "(https://archive.ics.uci.edu/dataset/502/online+retail+ii), unzip it, and put online_retail_II.xlsx in data/raw/ "
            "(or set the RETAIL_XLSX environment variable)."
        )
    sheets = pd.read_excel(path, sheet_name=None)
    frames = sorted(sheets.values(), key=lambda f: f["InvoiceDate"].min())
    first, second = frames[0].copy(), frames[1].copy()
    # FILTER 1: the first sheet runs to 9 Dec 2010 and the second sheet starts on 1 Dec 2010, so
    # December 2010 is in both. The second sheet holds the complete month (42,481 rows vs 22,523 of
    # the first), so December 2010 is taken from the second sheet only.
    overlap_start = second["InvoiceDate"].min().normalize()
    n_dropped = int((first["InvoiceDate"] >= overlap_start).sum())
    first = first[first["InvoiceDate"] < overlap_start]
    print(f"Sheet overlap: dropped {n_dropped:,} rows dated from {overlap_start.date()} in the first sheet.")
    df = pd.concat([first, second], ignore_index=True)
    df = df.rename(columns={"CustomerID": "Customer ID", "UnitPrice": "Price", "InvoiceNo": "Invoice"})
    df["Invoice"] = df["Invoice"].astype(str)
    df["StockCode"] = df["StockCode"].astype(str)
    df["Description"] = df["Description"].astype("string")   # a few descriptions are numbers in the raw file
    df["Customer ID"] = pd.to_numeric(df["Customer ID"], errors="coerce")
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    return df


def load_lines(refresh: bool = False) -> pd.DataFrame:
    """Transaction lines from the original Excel, sheets combined, overlap removed (cached)."""
    if CACHE.exists() and not refresh:
        return pd.read_parquet(CACHE)
    df = _read_excel(RAW_XLSX)
    # sanity check: duplicates should not spike in any month (the sign of an unfixed overlap)
    dup = df.duplicated().groupby(df["InvoiceDate"].dt.to_period("M")).mean()
    assert dup.max() < 0.30, f"monthly duplicate rate {dup.max():.0%} in {dup.idxmax()}: overlap not fixed"
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(CACHE, index=False)
    return df


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Add the flags every analysis uses. Does not drop any rows."""
    out = df.copy()
    out["revenue"] = out["Quantity"] * out["Price"]
    out["has_id"] = out["Customer ID"].notna()
    out["is_credit"] = out["Invoice"].str.startswith("C")
    out["is_product"] = out["StockCode"].str.match(PRODUCT_CODE_REGEX).fillna(False).astype(bool)
    out["is_sale"] = (~out["is_credit"]) & (out["Quantity"] > 0) & (out["Price"] > 0)
    return out


def combine_repeated_lines(df: pd.DataFrame) -> pd.DataFrame:
    """Sum quantity over lines that are identical except for Quantity.

    Repeated lines inside one invoice are most likely the same item scanned twice. Summing keeps
    revenue exactly unchanged and lets credit notes still offset them. Dropping one side of a
    duplicate/credit pair would misstate revenue, so rows are never dropped here.
    """
    key = ["Invoice", "StockCode", "Description", "InvoiceDate", "Price", "Customer ID", "Country"]
    before = (df["Quantity"] * df["Price"]).sum()
    out = df.groupby(key, dropna=False, as_index=False)["Quantity"].sum()
    assert abs(before - (out["Quantity"] * out["Price"]).sum()) < 1.0, "combining lines changed revenue"
    return out


def window(d: pd.DataFrame, w: tuple[str, str]) -> pd.DataFrame:
    return d[(d["InvoiceDate"] >= pd.Timestamp(w[0])) & (d["InvoiceDate"] < pd.Timestamp(w[1]))]


def issues_table(df: pd.DataFrame) -> pd.DataFrame:
    """Rows and revenue touched by each data issue, and how each is handled."""
    d = prepare(df)
    total_rev = d["revenue"].sum()
    dup_exact = d.duplicated(keep="first")
    rows = [
        ("Credit notes (invoice starts with C)", d.is_credit, "Kept in revenue as negatives; excluded from order counts"),
        ("Zero or negative price", d.Price <= 0, "Excluded from sales"),
        ("Non-product stock codes (POST, M, D, fees, ...)", ~d.is_product, "Excluded from product analysis and revenue definitions"),
        ("No Customer ID", ~d.has_id, "Kept for company totals; excluded from customer metrics; never imputed"),
        ("Exact duplicate rows", dup_exact, "Kept; repeated lines are combined by summing quantity so credits still offset them"),
    ]
    out = []
    for name, mask, how in rows:
        out.append({"issue": name, "rows": int(mask.sum()), "share of rows": mask.mean(),
                    "net revenue": d.loc[mask, "revenue"].sum(),
                    "share of net revenue": d.loc[mask, "revenue"].sum() / total_rev, "handling": how})
    return pd.DataFrame(out)
