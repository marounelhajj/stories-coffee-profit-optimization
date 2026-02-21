# src/cleaning.py
from __future__ import annotations

import re
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

MONTHS = [
    "January","February","March","April","May","June",
    "July","August","September","October","November","December"
]

# ----------------------------
# Generic helpers for messy POS exports
# ----------------------------

def drop_unnamed_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Drop Excel index columns like Unnamed: 0, Unnamed: 1, ..."""
    cols = df.columns.astype(str)
    mask = ~cols.str.contains(r"^Unnamed", case=False, regex=True)
    return df.loc[:, mask].copy()


def clean_whitespace(df: pd.DataFrame) -> pd.DataFrame:
    """Strip whitespace from column names and string cells."""
    out = df.copy()
    out.columns = [str(c).strip() for c in out.columns]
    for c in out.columns:
        if pd.api.types.is_object_dtype(out[c]):
            s = out[c].astype(str).str.strip()
            s = s.replace({"nan": np.nan, "None": np.nan, "": np.nan})
            out[c] = s
    return out


def _to_numeric_one(x: object) -> float:
    """
    Convert POS-like numeric strings to float.
    Handles commas, %, and accounting negatives like (123.45).
    """
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return np.nan

    s = str(x).strip()
    if s == "" or s.lower() in {"nan", "none"}:
        return np.nan

    # Percent
    if s.endswith("%"):
        s = s[:-1].strip()

    # Accounting negative
    paren_neg = bool(re.match(r"^\(.*\)$", s))
    if paren_neg:
        s = s.strip("()").strip()

    # Remove commas/spaces
    s = s.replace(",", "").replace(" ", "")

    try:
        val = float(s)
    except ValueError:
        return np.nan

    return -val if paren_neg else val


def coerce_numeric_cols(df: pd.DataFrame, cols: List[str]) -> pd.DataFrame:
    """Convert selected columns to numeric floats."""
    out = df.copy()
    for c in cols:
        if c in out.columns:
            out[c] = out[c].map(_to_numeric_one)
    return out


def standardize_branch_name(name: object) -> Optional[str]:
    """
    Normalize branch names:
    - Removes ' - ' variations
    - Normalizes spaces
    - Keeps 'Stories <name>' format consistent
    """
    if name is None or (isinstance(name, float) and np.isnan(name)):
        return None

    s = str(name).strip()
    if s == "" or s.lower() == "nan":
        return None

    # normalize dashes/spaces
    s = re.sub(r"\s*-\s*", " ", s)
    s = re.sub(r"\s+", " ", s)

    # ensure Stories prefix consistency
    if s.lower().startswith("stories"):
        parts = s.split(" ", 1)
        s = "Stories" if len(parts) == 1 else ("Stories " + parts[1].strip())

    # keep acronyms uppercase (LAU), else capitalize words
    words = []
    for w in s.split():
        words.append(w.upper() if w.isupper() else w.capitalize())
    return " ".join(words)


def remove_report_noise_rows(raw_df: pd.DataFrame) -> pd.DataFrame:
    """
    Removes typical repeated report headers:
    'Page X of Y', 'Printed on', etc.
    Works best on header=None reads.
    """
    df = raw_df.copy()
    row_text = df.astype(str).agg(" ".join, axis=1).str.lower()

    patterns = [
        r"page\s+\d+\s+of\s+\d+",
        r"printed\s+on",
        r"report\s+name",
        r"^\s*$",
    ]

    noise = np.zeros(len(df), dtype=bool)
    for pat in patterns:
        noise |= row_text.str.contains(pat, regex=True, na=False)

    return df.loc[~noise].copy()


# ----------------------------
# File type: Monthly sales by branch (wide months)
# ----------------------------

def clean_monthly_branch_sales(df: pd.DataFrame) -> pd.DataFrame:
    """
    Expected: first column = branch, remaining columns = months (subset or full year).
    """
    out = drop_unnamed_columns(df)
    out = clean_whitespace(out)

    # rename first column to Branch
    out = out.rename(columns={out.columns[0]: "Branch"})
    out["Branch"] = out["Branch"].map(standardize_branch_name)

    month_cols = [c for c in out.columns if str(c).strip().capitalize() in MONTHS]
    out = coerce_numeric_cols(out, month_cols)

    # drop rows without branch
    out = out.dropna(subset=["Branch"])
    return out


# ----------------------------
# File type: Category summary by branch (block format)
# Example: fourth_file_modified.csv
# ----------------------------

def parse_category_summary_by_branch_blocks(raw_df: pd.DataFrame) -> pd.DataFrame:
    """
    Parses blocks like:
      '<branch> Branch'
      'Category | Qty | Total Price | Total Cost | Total Cost % | Total Profit | Total Profit % | unit profit'
      'BEVERAGES ...'
      'FOOD ...'
      'Total By Branch: ...'
      (repeat)

    Input must be read with header=None.
    Output: tidy dataframe.
    """
    df = remove_report_noise_rows(raw_df)

    # strip cells
    df = df.applymap(lambda x: str(x).strip() if not (x is None or (isinstance(x, float) and np.isnan(x))) else np.nan)

    records: List[Dict[str, object]] = []
    current_branch: Optional[str] = None
    headers: Optional[List[str]] = None

    def is_blank(row: pd.Series) -> bool:
        return row.isna().all()

    def branch_title(row: pd.Series) -> Optional[str]:
        v0 = row.iloc[0]
        if v0 is None or (isinstance(v0, float) and np.isnan(v0)):
            return None
        s = str(v0).strip()
        if not s:
            return None
        # branch title row usually has only col0 and includes "Branch"
        if ("branch" in s.lower()) and row.iloc[1:].isna().all():
            s2 = re.sub(r"\bbranch\b", "", s, flags=re.IGNORECASE).strip()
            if not s2.lower().startswith("stories"):
                s2 = "Stories " + s2
            return standardize_branch_name(s2)
        return None

    def is_header(row: pd.Series) -> bool:
        cells = row.astype(str).str.strip().str.lower().tolist()
        return len(cells) >= 2 and cells[0] == "category" and "qty" in cells[1]

    for i in range(len(df)):
        row = df.iloc[i]
        if is_blank(row):
            continue

        b = branch_title(row)
        if b:
            current_branch = b
            headers = None
            continue

        if is_header(row):
            headers = [str(x).strip() if not (x is None or (isinstance(x, float) and np.isnan(x))) else None for x in row.tolist()]
            continue

        if current_branch is None or headers is None:
            continue

        # map header->value
        values = row.tolist()
        r: Dict[str, object] = {"Branch": current_branch}
        for h, v in zip(headers, values):
            if h is None or str(h).strip() == "" or str(h).lower() == "nan":
                continue
            r[h] = v

        if "Category" not in r or r["Category"] is None or str(r["Category"]).strip() == "":
            continue

        r["Category"] = str(r["Category"]).strip()
        records.append(r)

    out = pd.DataFrame(records)

    # ensure numeric cols exist
    num_cols = ["Qty","Total Price","Total Cost","Total Cost %","Total Profit","Total Profit %","unit profit"]
    for c in num_cols:
        if c not in out.columns:
            out[c] = np.nan

    out = coerce_numeric_cols(out, num_cols)

    # POS-safe revenue
    out["Revenue"] = out["Total Cost"] + out["Total Profit"]

    # flag mismatch if Total Price is wrong
    out["revenue_price_ratio"] = out["Total Price"] / out["Revenue"]
    out["revenue_price_mismatch_flag"] = (
        out["revenue_price_ratio"].notna() & (np.abs(out["revenue_price_ratio"] - 1) > 0.05)
    )

    out["is_branch_total_row"] = out["Category"].astype(str).str.contains("Total By Branch", case=False, na=False)

    return out