"""Secondary EDA breakdowns for August 2026: APPT_MODE and HCP_TYPE.

Reads the cleaned dataset (data/processed/practice_level_crosstab_aug_26_clean.csv)
and computes both locked DNA metrics:
- Primary:   DNA_rate_known_pct = DNA / (Attended + DNA) * 100
- Secondary: DNA_rate_all_pct   = DNA / (Attended + DNA + Unknown) * 100
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd


def summarise_by_group(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """Aggregate appointment counts and DNA metrics for a categorical column."""
    pivoted = (
        df.groupby([group_col, "APPT_STATUS"])["COUNT_OF_APPOINTMENTS"]
        .sum()
        .unstack(fill_value=0)
    )
    for col in ("Attended", "DNA", "Unknown"):
        if col not in pivoted.columns:
            pivoted[col] = 0

    summary = pivoted[["Attended", "DNA", "Unknown"]].copy()
    summary["Total"] = summary["Attended"] + summary["DNA"] + summary["Unknown"]
    summary["Unknown_share_%"] = (summary["Unknown"] / summary["Total"] * 100).round(2)
    summary["DNA_rate_known_%"] = (
        summary["DNA"] / (summary["Attended"] + summary["DNA"]) * 100
    ).round(2)
    summary["DNA_rate_all_%"] = (summary["DNA"] / summary["Total"] * 100).round(2)

    total_dnas = int(summary["DNA"].sum())
    summary["Share_of_DNAs_%"] = (summary["DNA"] / total_dnas * 100).round(1)
    return summary.sort_values("DNA_rate_known_%", ascending=False).reset_index()


def booking_gap_cross_pivot(df: pd.DataFrame, split_col: str, keep_values: list[str]) -> pd.DataFrame:
    """Compute primary DNA rate (known %) by booking gap across selected split values."""
    sub = df[df[split_col].isin(keep_values)]
    grouped = (
        sub.groupby(["BOOKING_GAP_ORDER", "TIME_BETWEEN_BOOK_AND_APPT", split_col, "APPT_STATUS"])[
            "COUNT_OF_APPOINTMENTS"
        ]
        .sum()
        .unstack(fill_value=0)
    )
    grouped["DNA_rate_known_%"] = (
        grouped["DNA"] / (grouped["Attended"] + grouped["DNA"]) * 100
    ).round(2)
    pivot = (
        grouped["DNA_rate_known_%"]
        .unstack(split_col)
        .reset_index()
        .sort_values("BOOKING_GAP_ORDER")
    )
    return pivot[["TIME_BETWEEN_BOOK_AND_APPT", *keep_values]]


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    clean_path = repo_root / "data" / "processed" / "practice_level_crosstab_aug_26_clean.csv"

    usecols = [
        "BOOKING_GAP_ORDER",
        "TIME_BETWEEN_BOOK_AND_APPT",
        "APPT_MODE",
        "HCP_TYPE",
        "APPT_STATUS",
        "COUNT_OF_APPOINTMENTS",
    ]
    df = pd.read_csv(clean_path, usecols=usecols)
    expected_total = int(df["COUNT_OF_APPOINTMENTS"].sum())
    expected_dna = int(df.loc[df["APPT_STATUS"] == "DNA", "COUNT_OF_APPOINTMENTS"].sum())

    by_mode = summarise_by_group(df, "APPT_MODE")
    by_hcp = summarise_by_group(df, "HCP_TYPE")

    # Reconcile both breakdowns against the verified national totals.
    assert int(by_mode["Total"].sum()) == expected_total == 28_848_524
    assert int(by_mode["DNA"].sum()) == expected_dna == 1_196_215
    assert int(by_hcp["Total"].sum()) == expected_total == 28_848_524
    assert int(by_hcp["DNA"].sum()) == expected_dna == 1_196_215

    print("=== 1. DNA Rate by Appointment Mode (APPT_MODE) ===")
    print(by_mode.to_string(index=False))
    print()

    print("=== 2. DNA Rate by Staff Type (HCP_TYPE) ===")
    print(by_hcp.to_string(index=False))
    print()

    print("=== 3. Booking-Gap DNA Rate (Known %) by Staff Type ===")
    gap_by_hcp = booking_gap_cross_pivot(df, "HCP_TYPE", ["GP", "Other Practice staff"])
    print(gap_by_hcp.to_string(index=False))
    print()

    print("=== 4. Booking-Gap DNA Rate (Known %) by Main Appointment Modes ===")
    gap_by_mode = booking_gap_cross_pivot(
        df, "APPT_MODE", ["Face-to-Face", "Telephone", "Video Conference/Online"]
    )
    print(gap_by_mode.to_string(index=False))
    print()
    print("RECONCILIATION: PASS (both breakdowns sum to 28,848,524 appointments and 1,196,215 DNAs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
