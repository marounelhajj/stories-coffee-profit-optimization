from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
import pandas as pd

from .cleaning import clean_monthly_branch_sales, parse_category_summary_by_branch_blocks


@dataclass
class LoadedData:
    name: str
    df: pd.DataFrame


def read_csv_safely(path: str, header: Optional[int] = 0) -> pd.DataFrame:
    """
    Safe reader for messy CSV exports.
    Uses python engine and skips problematic lines.
    """
    return pd.read_csv(
        path,
        header=header,
        engine="python",
        sep=",",
        on_bad_lines="skip"
    )


def load_monthly_branch_sales(path: str) -> LoadedData:
    """
    File like: second_file_modified.csv
    Wide format: Branch + month columns.
    """
    df = read_csv_safely(path, header=0)
    df = clean_monthly_branch_sales(df)
    return LoadedData(name="monthly_branch_sales", df=df)


def load_category_summary_by_branch(path: str) -> LoadedData:
    """
    File like: fourth_file_modified.csv
    Block format with branch title rows.
    MUST read header=None.
    """
    raw = read_csv_safely(path, header=None)
    tidy = parse_category_summary_by_branch_blocks(raw)
    return LoadedData(name="category_summary_by_branch", df=tidy)