"""Multi-month (Jan, Feb, Apr, Jun, Jul, Aug 2026) practice-level DNA analysis.

Processes strictly ONE raw CSV at a time (never loads multiple raw files into
memory simultaneously), validates headers, schema, suppression markers, and
booking-gap labels for every month, applies our locked cleaning rules and DNA
metrics, and saves 3 compact chronologically sorted summary tables to
data/processed/:
  1. multi_month_2026_national_summary.csv
  2. multi_month_2026_by_booking_gap.csv
  3. multi_month_2026_gap_by_mode.csv

Note: March 2026 and May 2026 are absent from data/raw/ and are NOT interpolated.
"""

from __future__ import annotations

import gc
import importlib.util
import re
import sys
from pathlib import Path
from types import ModuleType

import pandas as pd

EXPECTED_RAW_HEADERS = [
    "APPOINTMENT_MONTH_START_DATE",
    "GP_CODE",
    "GP_NAME",
    "SUPPLIER",
    "PCN_CODE",
    "PCN_NAME",
    "SUB_ICB_LOCATION_CODE",
    "SUB_ICB_LOCATION_NAME",
    "HCP_TYPE",
    "APPT_MODE",
    "NATIONAL_CATEGORY",
    "TIME_BETWEEN_BOOK_AND_APPT",
    "COUNT_OF_APPOINTMENTS",
    "APPT_STATUS",
]

MONTH_FILES = [
    ("2026-01", "Practice_Level_Crosstab_Jan_26.csv"),
    ("2026-02", "Practice_Level_Crosstab_Feb_26.csv"),
    ("2026-04", "Practice_Level_Crosstab_Apr_26.csv"),
    ("2026-06", "Practice_Level_Crosstab_Jun_26.csv"),
    ("2026-07", "Practice_Level_Crosstab_Jul_26.csv"),
    ("2026-08", "Practice_Level_Crosstab_Aug_26.csv"),
]

MAIN_MODES = ["Face-to-Face", "Telephone", "Video Conference/Online"]
DOUBLE_SPACE_RE = re.compile(r" {2,}")
SUPPRESSION_TOKENS = {".z", "*", "-", "n/a", "na", "suppressed"}


def _load_clean_module(repo_root: Path) -> ModuleType:
    path = repo_root / "src" / "03_clean_aug_2026_crosstab.py"
    spec = importlib.util.spec_from_file_location("clean_mod", path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def validate_raw_month(df: pd.DataFrame, filename: str, expected_ym: str) -> dict[str, int | str]:
    """Validate headers, dtypes, nulls, suppression tokens, and double spaces."""
    actual_headers = list(df.columns)
    if actual_headers != EXPECTED_RAW_HEADERS:
        raise ValueError(
            f"{filename}: header mismatch.\n"
            f"  Expected: {EXPECTED_RAW_HEADERS}\n"
            f"  Actual:   {actual_headers}"
        )

    nulls = int(df.isna().sum().sum())
    if not pd.api.types.is_integer_dtype(df["COUNT_OF_APPOINTMENTS"]):
        raise ValueError(
            f"{filename}: COUNT_OF_APPOINTMENTS dtype is {df['COUNT_OF_APPOINTMENTS'].dtype}, "
            "expected integer."
        )
    non_positive = int((df["COUNT_OF_APPOINTMENTS"] <= 0).sum())

    # Check suppression markers across all string columns via unique values (fast).
    suppression_hits = 0
    for col in df.columns:
        if col == "COUNT_OF_APPOINTMENTS":
            continue
        uniques = df[col].dropna().astype(str).unique()
        for val in uniques:
            if val.strip().lower() in SUPPRESSION_TOKENS:
                suppression_hits += int((df[col].astype(str) == val).sum())

    # Count double-space rows in booking-gap column prior to cleaning.
    gap_vc = df["TIME_BETWEEN_BOOK_AND_APPT"].dropna().astype(str).value_counts()
    double_space_rows = int(sum(cnt for val, cnt in gap_vc.items() if DOUBLE_SPACE_RE.search(val)))

    # Validate unique status labels.
    statuses = sorted(df["APPT_STATUS"].dropna().astype(str).unique().tolist())
    if not set(statuses).issubset({"Attended", "DNA", "Unknown"}):
        raise ValueError(f"{filename}: unexpected APPT_STATUS values: {statuses}")

    return {
        "month": expected_ym,
        "filename": filename,
        "rows": int(len(df)),
        "nulls": nulls,
        "non_positive_counts": non_positive,
        "suppression_hits": suppression_hits,
        "raw_double_space_rows": double_space_rows,
    }


def add_dna_metrics(df_wide: pd.DataFrame) -> pd.DataFrame:
    """Add Total, Unknown_share_%, primary DNA_rate_known_%, and secondary DNA_rate_all_%."""
    for col in ("Attended", "DNA", "Unknown"):
        if col not in df_wide.columns:
            df_wide[col] = 0
    df_wide["Total"] = df_wide["Attended"] + df_wide["DNA"] + df_wide["Unknown"]
    df_wide["Unknown_share_%"] = (df_wide["Unknown"] / df_wide["Total"] * 100.0).round(2)
    df_wide["DNA_rate_known_%"] = (
        df_wide["DNA"] / (df_wide["Attended"] + df_wide["DNA"]) * 100.0
    ).round(2)
    df_wide["DNA_rate_all_%"] = (df_wide["DNA"] / df_wide["Total"] * 100.0).round(2)
    return df_wide


def process_single_month(
    csv_path: Path, expected_ym: str, clean_mod: ModuleType
) -> tuple[dict[str, object], pd.DataFrame, pd.DataFrame]:
    """Load, validate, clean, and summarise exactly ONE monthly CSV, then free memory."""
    raw_df = pd.read_csv(csv_path)
    audit = validate_raw_month(raw_df, csv_path.name, expected_ym)

    clean_df = clean_mod.clean_practice_crosstab(raw_df)
    del raw_df

    unique_dates = clean_df["APPOINTMENT_MONTH_START_DATE"].unique().tolist()
    if len(unique_dates) != 1 or not unique_dates[0].startswith(expected_ym):
        raise ValueError(
            f"{csv_path.name}: expected month {expected_ym}, found {unique_dates}"
        )
    month_date = unique_dates[0]

    # 1. National monthly summary
    status_sums = clean_df.groupby("APPT_STATUS")["COUNT_OF_APPOINTMENTS"].sum().to_dict()
    attended = int(status_sums.get("Attended", 0))
    dna = int(status_sums.get("DNA", 0))
    unknown = int(status_sums.get("Unknown", 0))
    total = attended + dna + unknown

    national_row: dict[str, object] = {
        "month": expected_ym,
        "month_start_date": month_date,
        "rows": audit["rows"],
        "Attended": attended,
        "DNA": dna,
        "Unknown": unknown,
        "Total": total,
        "Unknown_share_%": round(100.0 * unknown / total, 2),
        "DNA_rate_known_%": round(100.0 * dna / (attended + dna), 2),
        "DNA_rate_all_%": round(100.0 * dna / total, 2),
        "nulls": audit["nulls"],
        "non_positive_counts": audit["non_positive_counts"],
        "suppression_hits": audit["suppression_hits"],
        "raw_double_space_rows": audit["raw_double_space_rows"],
    }

    # 2. Booking-gap summary
    by_gap = (
        clean_df.groupby(["BOOKING_GAP_ORDER", "TIME_BETWEEN_BOOK_AND_APPT", "APPT_STATUS"])[
            "COUNT_OF_APPOINTMENTS"
        ]
        .sum()
        .unstack(fill_value=0)
    )
    by_gap = add_dna_metrics(by_gap).reset_index()
    by_gap["Share_of_monthly_DNAs_%"] = (by_gap["DNA"] / dna * 100.0).round(1)
    by_gap.insert(0, "month", expected_ym)

    # Reconcile booking-gap totals against national monthly totals.
    assert int(by_gap["Total"].sum()) == total, f"{expected_ym}: gap total mismatch"
    assert int(by_gap["DNA"].sum()) == dna, f"{expected_ym}: gap DNA mismatch"

    # 3. Booking-gap x APPT_MODE (Face-to-Face, Telephone, Video Conference/Online)
    mode_sub = clean_df[clean_df["APPT_MODE"].isin(MAIN_MODES)]
    gap_mode = (
        mode_sub.groupby(
            ["APPT_MODE", "BOOKING_GAP_ORDER", "TIME_BETWEEN_BOOK_AND_APPT", "APPT_STATUS"]
        )["COUNT_OF_APPOINTMENTS"]
        .sum()
        .unstack(fill_value=0)
    )
    gap_mode = add_dna_metrics(gap_mode).reset_index()
    gap_mode.insert(0, "month", expected_ym)

    del mode_sub
    del clean_df
    gc.collect()

    return national_row, by_gap, gap_mode


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    raw_dir = repo_root / "data" / "raw"
    out_dir = repo_root / "data" / "processed"
    out_dir.mkdir(parents=True, exist_ok=True)
    clean_mod = _load_clean_module(repo_root)

    national_rows: list[dict[str, object]] = []
    gap_frames: list[pd.DataFrame] = []
    mode_frames: list[pd.DataFrame] = []

    for expected_ym, filename in MONTH_FILES:
        csv_path = raw_dir / filename
        if not csv_path.exists():
            raise FileNotFoundError(f"Missing expected raw file: {csv_path}")
        print(f"Processing {expected_ym} ({filename})...", flush=True)
        nat_row, by_gap, gap_mode = process_single_month(csv_path, expected_ym, clean_mod)
        national_rows.append(nat_row)
        gap_frames.append(by_gap)
        mode_frames.append(gap_mode)

    national_df = pd.DataFrame(national_rows).sort_values("month").reset_index(drop=True)
    gap_df = (
        pd.concat(gap_frames, ignore_index=True)
        .sort_values(["month", "BOOKING_GAP_ORDER"])
        .reset_index(drop=True)
    )
    mode_df = (
        pd.concat(mode_frames, ignore_index=True)
        .sort_values(["APPT_MODE", "month", "BOOKING_GAP_ORDER"])
        .reset_index(drop=True)
    )

    # Confirm Aug 2026 matches our locked baseline exactly.
    aug = national_df.loc[national_df["month"] == "2026-08"].iloc[0]
    assert int(aug["Total"]) == 28_848_524
    assert int(aug["DNA"]) == 1_196_215
    assert float(aug["DNA_rate_known_%"]) == 4.42
    assert float(aug["DNA_rate_all_%"]) == 4.15

    nat_path = out_dir / "multi_month_2026_national_summary.csv"
    gap_path = out_dir / "multi_month_2026_by_booking_gap.csv"
    mode_path = out_dir / "multi_month_2026_gap_by_mode.csv"

    national_df.to_csv(nat_path, index=False)
    gap_df.to_csv(gap_path, index=False)
    mode_df.to_csv(mode_path, index=False)

    print("\n=== 1. National DNA Rate & Total Volume by Month (2026-01 to 2026-08; Mar & May missing) ===")
    print(
        national_df[
            [
                "month",
                "rows",
                "Total",
                "DNA",
                "Unknown_share_%",
                "DNA_rate_known_%",
                "DNA_rate_all_%",
                "nulls",
                "suppression_hits",
                "raw_double_space_rows",
            ]
        ].to_string(index=False)
    )

    print("\n=== 2. Primary DNA Rate (Known %) by Booking Gap Across All 6 Months ===")
    gap_pivot = (
        gap_df.pivot(
            index=["BOOKING_GAP_ORDER", "TIME_BETWEEN_BOOK_AND_APPT"],
            columns="month",
            values="DNA_rate_known_%",
        )
        .reset_index()
        .sort_values("BOOKING_GAP_ORDER")
        .drop(columns=["BOOKING_GAP_ORDER"])
    )
    print(gap_pivot.to_string(index=False))

    print("\n=== 3. Booking-Gap Primary DNA Rate (Known %) Split by Main APPT_MODE ===")
    for mode in MAIN_MODES:
        print(f"\n-- {mode} --")
        sub = mode_df[mode_df["APPT_MODE"] == mode]
        mp = (
            sub.pivot(
                index=["BOOKING_GAP_ORDER", "TIME_BETWEEN_BOOK_AND_APPT"],
                columns="month",
                values="DNA_rate_known_%",
            )
            .reset_index()
            .sort_values("BOOKING_GAP_ORDER")
            .drop(columns=["BOOKING_GAP_ORDER"])
        )
        print(mp.to_string(index=False))

    print("\nSaved compact summary tables:")
    for p in (nat_path, gap_path, mode_path):
        print(f"  - {p} ({p.stat().st_size:,} bytes)")
    print("RECONCILIATION: PASS (all 6 months validated, cleaned one-at-a-time, and reconciled)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
