"""Fast pytest checks for the 3 multi-month (2026) summary CSVs in data/processed/."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
PROC_DIR = REPO_ROOT / "data" / "processed"

EXPECTED_MONTHS = ["2026-01", "2026-02", "2026-04", "2026-06", "2026-07", "2026-08"]
MISSING_MONTHS = {"2026-03", "2026-05"}
MAIN_MODES = {"Face-to-Face", "Telephone", "Video Conference/Online"}


@pytest.fixture(scope="module")
def multi_month_tables() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    nat = pd.read_csv(PROC_DIR / "multi_month_2026_national_summary.csv")
    gap = pd.read_csv(PROC_DIR / "multi_month_2026_by_booking_gap.csv")
    mode = pd.read_csv(PROC_DIR / "multi_month_2026_gap_by_mode.csv")
    return nat, gap, mode


def test_months_chronological_and_missing_months_not_fabricated(
    multi_month_tables: tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame],
) -> None:
    nat, gap, mode = multi_month_tables
    assert nat["month"].tolist() == EXPECTED_MONTHS
    assert sorted(gap["month"].unique().tolist()) == EXPECTED_MONTHS
    assert sorted(mode["month"].unique().tolist()) == EXPECTED_MONTHS
    assert MISSING_MONTHS.isdisjoint(set(nat["month"]))


def test_zero_nulls_and_clean_audit_flags_across_all_6_months(
    multi_month_tables: tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame],
) -> None:
    nat, gap, mode = multi_month_tables
    for df in (nat, gap, mode):
        assert int(df.isna().sum().sum()) == 0
    assert int(nat["nulls"].sum()) == 0
    assert int(nat["non_positive_counts"].sum()) == 0
    assert int(nat["suppression_hits"].sum()) == 0


def test_booking_gap_reconciles_to_national_every_month(
    multi_month_tables: tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame],
) -> None:
    nat, gap, _ = multi_month_tables
    gap_sums = gap.groupby("month")[["Total", "DNA", "Attended", "Unknown"]].sum()
    nat_idx = nat.set_index("month")[["Total", "DNA", "Attended", "Unknown"]]
    pd.testing.assert_frame_equal(gap_sums.loc[EXPECTED_MONTHS], nat_idx.loc[EXPECTED_MONTHS])


def test_aug_2026_matches_locked_baseline_and_gradient_holds_all_months(
    multi_month_tables: tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame],
) -> None:
    nat, gap, mode = multi_month_tables
    aug = nat.loc[nat["month"] == "2026-08"].iloc[0]
    assert int(aug["Total"]) == 28_848_524
    assert int(aug["DNA"]) == 1_196_215
    assert float(aug["DNA_rate_known_%"]) == 4.42
    assert float(aug["DNA_rate_all_%"]) == 4.15

    assert set(mode["APPT_MODE"].unique()) == MAIN_MODES

    for m in EXPECTED_MONTHS:
        m_gap = gap[gap["month"] == m].set_index("TIME_BETWEEN_BOOK_AND_APPT")["DNA_rate_known_%"]
        assert m_gap["More than 28 Days"] > m_gap["Same Day"]

        m_mode = mode[(mode["month"] == m) & (mode["TIME_BETWEEN_BOOK_AND_APPT"] == "More than 28 Days")]
        m_mode_s = m_mode.set_index("APPT_MODE")["DNA_rate_known_%"]
        assert m_mode_s["Face-to-Face"] > m_mode_s["Telephone"]
