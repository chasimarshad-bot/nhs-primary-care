"""Reusable cleaning script for NHS Practice-Level Appointment Crosstabs.

Applies only the approved cleaning rules to data/raw/Practice_Level_Crosstab_Aug_26.csv
and writes the cleaned dataset to data/processed/practice_level_crosstab_aug_26_clean.csv:
1. Collapse multiple consecutive spaces in TIME_BETWEEN_BOOK_AND_APPT.
2. Parse APPOINTMENT_MONTH_START_DATE ('01AUG2026') to ISO format ('2026-08-01').
3. Add BOOKING_GAP_ORDER (1..8) for consistent sorting in charts and tables.
4. Preserve all rows intact (including Unknown, Unmapped, and Unknown / Data Issue).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

BOOKING_GAP_ORDER: dict[str, int] = {
    "Same Day": 1,
    "1 Day": 2,
    "2 to 7 Days": 3,
    "8 to 14 Days": 4,
    "15 to 21 Days": 5,
    "22 to 28 Days": 6,
    "More than 28 Days": 7,
    "Unknown / Data Issue": 8,
}


def clean_practice_crosstab(df: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy of a practice-level crosstab DataFrame."""
    cleaned = df.copy()

    # 1. Collapse double/multiple spaces in booking-gap labels.
    cleaned["TIME_BETWEEN_BOOK_AND_APPT"] = (
        cleaned["TIME_BETWEEN_BOOK_AND_APPT"]
        .astype(str)
        .str.replace(r" {2,}", " ", regex=True)
    )

    # 2. Parse NHS date strings (e.g. '01AUG2026') to ISO YYYY-MM-DD; fail loudly if invalid.
    parsed_dates = pd.to_datetime(
        cleaned["APPOINTMENT_MONTH_START_DATE"],
        format="%d%b%Y",
        errors="raise",
    )
    cleaned["APPOINTMENT_MONTH_START_DATE"] = parsed_dates.dt.strftime("%Y-%m-%d")

    # 3. Map ordered sort key; fail loudly if any unrecognised label appears.
    order_series = cleaned["TIME_BETWEEN_BOOK_AND_APPT"].map(BOOKING_GAP_ORDER)
    if order_series.isna().any():
        unknown_labels = sorted(
            cleaned.loc[order_series.isna(), "TIME_BETWEEN_BOOK_AND_APPT"].unique()
        )
        raise ValueError(f"Unrecognised TIME_BETWEEN_BOOK_AND_APPT labels: {unknown_labels}")
    cleaned["BOOKING_GAP_ORDER"] = order_series.astype("int64")

    return cleaned


def verify_cleaned_output(raw_df: pd.DataFrame, reloaded_df: pd.DataFrame) -> None:
    """Assert that cleaning preserved all rows/totals and fixed targeted issues."""
    assert len(reloaded_df) == len(raw_df), (
        f"Row count changed: raw={len(raw_df):,} vs clean={len(reloaded_df):,}"
    )
    assert int(reloaded_df["COUNT_OF_APPOINTMENTS"].sum()) == int(
        raw_df["COUNT_OF_APPOINTMENTS"].sum()
    ), "Total appointment sum changed during cleaning!"

    raw_status = raw_df.groupby("APPT_STATUS")["COUNT_OF_APPOINTMENTS"].sum().to_dict()
    clean_status = reloaded_df.groupby("APPT_STATUS")["COUNT_OF_APPOINTMENTS"].sum().to_dict()
    assert raw_status == clean_status, (
        f"Status totals changed: raw={raw_status} vs clean={clean_status}"
    )

    double_spaces_left = int(
        reloaded_df["TIME_BETWEEN_BOOK_AND_APPT"]
        .astype(str)
        .str.contains(r" {2,}", regex=True)
        .sum()
    )
    assert double_spaces_left == 0, f"Double spaces still remain: {double_spaces_left:,} rows"

    nulls_total = int(reloaded_df.isna().sum().sum())
    assert nulls_total == 0, f"Unexpected nulls introduced: {nulls_total:,}"


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    raw_path = repo_root / "data" / "raw" / "Practice_Level_Crosstab_Aug_26.csv"
    out_dir = repo_root / "data" / "processed"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "practice_level_crosstab_aug_26_clean.csv"

    raw_df = pd.read_csv(raw_path)
    clean_df = clean_practice_crosstab(raw_df)
    clean_df.to_csv(out_path, index=False)

    # Reload from disk to verify the saved file itself.
    reloaded_df = pd.read_csv(out_path)
    verify_cleaned_output(raw_df, reloaded_df)

    print(f"Input (raw, untouched):  {raw_path}")
    print(f"Output (cleaned):        {out_path}")
    print(f"Shape:                   {reloaded_df.shape[0]:,} rows x {reloaded_df.shape[1]} columns")
    print(f"Unique month date(s):    {reloaded_df['APPOINTMENT_MONTH_START_DATE'].unique().tolist()}")
    print(f"Total appointments:      {int(reloaded_df['COUNT_OF_APPOINTMENTS'].sum()):,}")
    print()
    print("Cleaned Booking-Gap Labels (in BOOKING_GAP_ORDER):")
    summary = (
        reloaded_df.groupby(["BOOKING_GAP_ORDER", "TIME_BETWEEN_BOOK_AND_APPT"])[
            "COUNT_OF_APPOINTMENTS"
        ]
        .agg(rows="size", appointments="sum")
        .reset_index()
        .sort_values("BOOKING_GAP_ORDER")
    )
    print(summary.to_string(index=False))
    print()
    print("VERIFICATION: PASS (rows, totals, status counts preserved; 0 double spaces; 0 nulls)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
