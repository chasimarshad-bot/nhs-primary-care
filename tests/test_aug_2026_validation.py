"""Fast, focused pytest validation suite for the August 2026 NHS dataset.

Covers:
1. Cleaned file schema, zero nulls, zero double spaces, and valid BOOKING_GAP_ORDER (1-8)
2. Reconciliation totals matching raw (990,534 rows, 28,848,524 appts, 1,196,215 DNAs)
3. Both locked DNA rate formulas: primary DNA/(Attended+DNA) and secondary DNA/All
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import pandas as pd
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = REPO_ROOT / "data" / "raw" / "Practice_Level_Crosstab_Aug_26.csv"
CLEAN_CSV = REPO_ROOT / "data" / "processed" / "practice_level_crosstab_aug_26_clean.csv"

EXPECTED_COLUMNS = [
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
    "BOOKING_GAP_ORDER",
]

EXPECTED_GAP_ORDER = {
    "Same Day": 1,
    "1 Day": 2,
    "2 to 7 Days": 3,
    "8 to 14 Days": 4,
    "15 to 21 Days": 5,
    "22 to 28 Days": 6,
    "More than 28 Days": 7,
    "Unknown / Data Issue": 8,
}


def _load_module(name: str, path: Path) -> ModuleType:
    """Import a numbered Python script from src/ by file path."""
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


clean_mod = _load_module("clean_mod", REPO_ROOT / "src" / "03_clean_aug_2026_crosstab.py")
eda_mod = _load_module("eda_mod", REPO_ROOT / "src" / "04_eda_aug_2026_mode_and_hcp.py")


@pytest.fixture(scope="module")
def clean_df() -> pd.DataFrame:
    """Load the cleaned August 2026 CSV once for all tests in this module."""
    assert CLEAN_CSV.exists(), f"Missing cleaned file: {CLEAN_CSV}"
    return pd.read_csv(CLEAN_CSV)


@pytest.fixture(scope="module")
def raw_totals() -> dict[str, int]:
    """Read only status and appointment count columns from raw CSV for fast reconciliation."""
    assert RAW_CSV.exists(), f"Missing raw file: {RAW_CSV}"
    raw_min = pd.read_csv(RAW_CSV, usecols=["APPT_STATUS", "COUNT_OF_APPOINTMENTS"])
    by_status = raw_min.groupby("APPT_STATUS")["COUNT_OF_APPOINTMENTS"].sum().to_dict()
    return {
        "rows": int(len(raw_min)),
        "total": int(raw_min["COUNT_OF_APPOINTMENTS"].sum()),
        "Attended": int(by_status.get("Attended", 0)),
        "DNA": int(by_status.get("DNA", 0)),
        "Unknown": int(by_status.get("Unknown", 0)),
    }


# ---------------------------------------------------------------------------
# 1. Schema, nulls, double spaces, and BOOKING_GAP_ORDER (1-8)
# ---------------------------------------------------------------------------


def test_cleaned_schema_and_basic_types(clean_df: pd.DataFrame) -> None:
    assert list(clean_df.columns) == EXPECTED_COLUMNS
    assert clean_df["APPOINTMENT_MONTH_START_DATE"].unique().tolist() == ["2026-08-01"]
    assert pd.api.types.is_integer_dtype(clean_df["COUNT_OF_APPOINTMENTS"])
    assert int((clean_df["COUNT_OF_APPOINTMENTS"] <= 0).sum()) == 0


def test_zero_nulls_and_zero_double_spaces(clean_df: pd.DataFrame) -> None:
    assert int(clean_df.isna().sum().sum()) == 0
    unique_gaps = clean_df["TIME_BETWEEN_BOOK_AND_APPT"].unique()
    assert all("  " not in str(label) for label in unique_gaps)


def test_booking_gap_order_valid_1_to_8(clean_df: pd.DataFrame) -> None:
    assert pd.api.types.is_integer_dtype(clean_df["BOOKING_GAP_ORDER"])
    observed_pairs = (
        clean_df[["TIME_BETWEEN_BOOK_AND_APPT", "BOOKING_GAP_ORDER"]]
        .drop_duplicates()
        .set_index("TIME_BETWEEN_BOOK_AND_APPT")["BOOKING_GAP_ORDER"]
        .to_dict()
    )
    assert observed_pairs == EXPECTED_GAP_ORDER
    assert set(observed_pairs.values()) == set(range(1, 9))


# ---------------------------------------------------------------------------
# 2. Reconciliation totals matching raw and verified baseline
# ---------------------------------------------------------------------------


def test_reconciliation_matches_raw_and_baseline(
    clean_df: pd.DataFrame, raw_totals: dict[str, int]
) -> None:
    clean_by_status = clean_df.groupby("APPT_STATUS")["COUNT_OF_APPOINTMENTS"].sum().to_dict()

    assert len(clean_df) == raw_totals["rows"] == 990_534
    assert int(clean_df["COUNT_OF_APPOINTMENTS"].sum()) == raw_totals["total"] == 28_848_524
    assert int(clean_by_status["Attended"]) == raw_totals["Attended"] == 25_859_607
    assert int(clean_by_status["DNA"]) == raw_totals["DNA"] == 1_196_215
    assert int(clean_by_status["Unknown"]) == raw_totals["Unknown"] == 1_792_702


def test_clean_function_fixes_spaces_and_rejects_unknown_labels() -> None:
    sample = pd.DataFrame(
        {
            "APPOINTMENT_MONTH_START_DATE": ["01AUG2026", "01AUG2026"],
            "TIME_BETWEEN_BOOK_AND_APPT": ["8  to 14 Days", "Same Day"],
            "COUNT_OF_APPOINTMENTS": [10, 25],
        }
    )
    cleaned = clean_mod.clean_practice_crosstab(sample)
    assert cleaned["APPOINTMENT_MONTH_START_DATE"].tolist() == ["2026-08-01", "2026-08-01"]
    assert cleaned["TIME_BETWEEN_BOOK_AND_APPT"].tolist() == ["8 to 14 Days", "Same Day"]
    assert cleaned["BOOKING_GAP_ORDER"].tolist() == [4, 1]
    assert int(cleaned["COUNT_OF_APPOINTMENTS"].sum()) == 35

    bad = sample.copy()
    bad.loc[0, "TIME_BETWEEN_BOOK_AND_APPT"] = "Unexpected Label"
    with pytest.raises(ValueError, match="Unrecognised TIME_BETWEEN_BOOK_AND_APPT"):
        clean_mod.clean_practice_crosstab(bad)


# ---------------------------------------------------------------------------
# 3. DNA rate formulas (known outcomes vs. all appointments)
# ---------------------------------------------------------------------------


def test_dna_rate_formulas_on_synthetic_data() -> None:
    # Hand-calculated check:
    # Group A: Attended=80, DNA=10, Unknown=10 -> Total=100
    #   Primary (known):  10 / (80 + 10) * 100 = 11.11%
    #   Secondary (all):  10 / 100       * 100 = 10.00%
    synthetic = pd.DataFrame(
        {
            "GROUP": ["A", "A", "A"],
            "APPT_STATUS": ["Attended", "DNA", "Unknown"],
            "COUNT_OF_APPOINTMENTS": [80, 10, 10],
        }
    )
    result = eda_mod.summarise_by_group(synthetic, "GROUP")
    row = result.iloc[0]
    assert int(row["Total"]) == 100
    assert float(row["DNA_rate_known_%"]) == 11.11
    assert float(row["DNA_rate_all_%"]) == 10.00


def test_national_dna_rates_match_locked_baselines(clean_df: pd.DataFrame) -> None:
    totals = clean_df.groupby("APPT_STATUS")["COUNT_OF_APPOINTMENTS"].sum()
    attended = int(totals["Attended"])
    dna = int(totals["DNA"])
    unknown = int(totals["Unknown"])

    dna_rate_known = round(100.0 * dna / (attended + dna), 2)
    dna_rate_all = round(100.0 * dna / (attended + dna + unknown), 2)

    assert dna_rate_known == 4.42
    assert dna_rate_all == 4.15
