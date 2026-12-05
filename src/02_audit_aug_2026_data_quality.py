"""Strictly read-only data-quality audit for Practice_Level_Crosstab_Aug_26.csv.

Inspects all 14 columns without modifying data/raw or performing any cleaning:
1. Dtypes, nulls, blanks, unique counts, whitespace issues, and .z suppression checks
2. Exact full-row duplicates and 13-column grain-key duplicates
3. Numeric sanity checks on COUNT_OF_APPOINTMENTS
4. Examples of leading/trailing/double spaces and suppression markers
5. Full unique-value breakdown for low-cardinality categorical columns and
   cardinality/mapping checks for high-cardinality identifier columns
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

DOUBLE_SPACE_RE = re.compile(r" {2,}")


def audit_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Return a per-column data-quality summary across all 14 columns."""
    rows = []
    for col in df.columns:
        series = df[col]
        null_count = int(series.isna().sum())

        if pd.api.types.is_string_dtype(series) or series.dtype == object:
            vc = series.dropna().astype(str).value_counts()
            nunique = len(vc)
            blank_count = int(sum(cnt for val, cnt in vc.items() if val.strip() == ""))
            leading_spaces = int(sum(cnt for val, cnt in vc.items() if val.startswith(" ")))
            trailing_spaces = int(sum(cnt for val, cnt in vc.items() if val.endswith(" ")))
            double_spaces = int(sum(cnt for val, cnt in vc.items() if DOUBLE_SPACE_RE.search(val)))
            dot_z_exact = int(sum(cnt for val, cnt in vc.items() if val.strip().lower() == ".z"))
            dot_z_any = int(sum(cnt for val, cnt in vc.items() if ".z" in val.lower()))
        else:
            nunique = int(series.nunique(dropna=True))
            blank_count = 0
            leading_spaces = 0
            trailing_spaces = 0
            double_spaces = 0
            dot_z_exact = 0
            dot_z_any = 0

        rows.append(
            {
                "column": col,
                "dtype": str(series.dtype),
                "nulls": null_count,
                "blanks": blank_count,
                "nunique": nunique,
                "lead_sp": leading_spaces,
                "trail_sp": trailing_spaces,
                "double_sp": double_spaces,
                "dot_z_exact": dot_z_exact,
                "dot_z_any": dot_z_any,
            }
        )
    return pd.DataFrame(rows)


def print_whitespace_examples(df: pd.DataFrame, summary: pd.DataFrame) -> None:
    """Print distinct values containing leading, trailing, or double spaces."""
    affected = summary[
        (summary["lead_sp"] > 0) | (summary["trail_sp"] > 0) | (summary["double_sp"] > 0)
    ]
    if affected.empty:
        print("None found across any column.")
        return

    for col in affected["column"]:
        vc = df[col].dropna().astype(str).value_counts()
        hits = [
            (val, int(cnt))
            for val, cnt in vc.items()
            if val.startswith(" ") or val.endswith(" ") or DOUBLE_SPACE_RE.search(val)
        ]
        total_rows = sum(cnt for _, cnt in hits)
        print(f"Column: {col} ({len(hits)} distinct affected values, {total_rows:,} rows)")
        for val, cnt in hits[:15]:
            print(f"  {val!r} -> {cnt:,} rows")
        if len(hits) > 15:
            print(f"  ... ({len(hits) - 15} more distinct values)")


def print_suppression_check(df: pd.DataFrame) -> None:
    """Check for .z and common NHS suppression/placeholder tokens across string columns."""
    tokens = {".z", "*", "-", "n/a", "na", "suppressed", "null", "none"}
    found_any = False
    for col in df.columns:
        series = df[col]
        if not (pd.api.types.is_string_dtype(series) or series.dtype == object):
            continue
        vc = series.dropna().astype(str).value_counts()
        hits = [(val, int(cnt)) for val, cnt in vc.items() if val.strip().lower() in tokens]
        if hits:
            found_any = True
            print(f"Column {col} exact token hits:")
            for val, cnt in hits:
                print(f"  {val!r} -> {cnt:,} rows")
    if not found_any:
        print("No exact suppression tokens (.z, *, -, N/A, Suppressed, etc.) found in any column.")


def print_categorical_uniques(df: pd.DataFrame, max_full_list: int = 30) -> None:
    """Print unique values for low-cardinality columns and mapping checks for IDs."""
    print("=== Low-Cardinality Categorical Columns (full unique value list) ===")
    for col in df.columns:
        if col == "COUNT_OF_APPOINTMENTS":
            continue
        nunique = int(df[col].nunique(dropna=False))
        if nunique <= max_full_list:
            grouped = (
                df.groupby(col, dropna=False)["COUNT_OF_APPOINTMENTS"]
                .agg(rows="size", appointments="sum")
                .sort_values("appointments", ascending=False)
            )
            print(f"\n-- {col} ({nunique} unique) --")
            for idx_val, row in grouped.iterrows():
                print(
                    f"  {idx_val!r:40s} | rows={int(row['rows']):>9,} | "
                    f"appts={int(row['appointments']):>11,}"
                )

    print("\n=== High-Cardinality Identifier Columns (counts & 1-to-1 code/name checks) ===")
    pairs = [
        ("GP_CODE", "GP_NAME"),
        ("PCN_CODE", "PCN_NAME"),
        ("SUB_ICB_LOCATION_CODE", "SUB_ICB_LOCATION_NAME"),
    ]
    for code_col, name_col in pairs:
        code_n = int(df[code_col].nunique(dropna=True))
        name_n = int(df[name_col].nunique(dropna=True))
        multi_names = int((df.groupby(code_col)[name_col].nunique() > 1).sum())
        multi_codes = int((df.groupby(name_col)[code_col].nunique() > 1).sum())
        print(
            f"  {code_col} ({code_n:,}) <-> {name_col} ({name_n:,}) | "
            f"codes with >1 name: {multi_names} | names with >1 code: {multi_codes}"
        )


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    csv_path = repo_root / "data" / "raw" / "Practice_Level_Crosstab_Aug_26.csv"

    df = pd.read_csv(csv_path)
    print(f"File: {csv_path}")
    print(f"Shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
    print()

    print("=== 1. Column-Level Quality Summary ===")
    summary = audit_columns(df)
    print(summary.to_string(index=False))
    print()

    print("=== 2. Duplicate Row Checks ===")
    exact_dups = int(df.duplicated().sum())
    grain_cols = [c for c in df.columns if c != "COUNT_OF_APPOINTMENTS"]
    grain_dups = int(df.duplicated(subset=grain_cols).sum())
    print(f"Exact full-row duplicates (all 14 columns): {exact_dups:,}")
    print(f"Duplicate grain keys (13 non-count columns): {grain_dups:,}")
    print()

    print("=== 3. Numeric Sanity Check (COUNT_OF_APPOINTMENTS) ===")
    counts = df["COUNT_OF_APPOINTMENTS"]
    print(
        f"dtype={counts.dtype} | nulls={int(counts.isna().sum())} | "
        f"<=0 count={int((counts <= 0).sum())} | min={int(counts.min())} | "
        f"median={counts.median():.1f} | max={int(counts.max()):,} | sum={int(counts.sum()):,}"
    )
    print()

    print("=== 4. Whitespace Issues (Leading / Trailing / Double Spaces) ===")
    print_whitespace_examples(df, summary)
    print()

    print("=== 5. Suppression Marker Check ===")
    print_suppression_check(df)
    print()

    print("=== 6. Categorical Unique Values & Identifier Cardinality ===")
    print_categorical_uniques(df)
    return 0


if __name__ == "__main__":
    sys.exit(main())
