"""Independent SQL vs pandas cross-verification for August 2026 NHS appointments.

Reads data/raw/Practice_Level_Crosstab_Aug_26.csv in read-only mode, computes
booking-gap DNA counts and rates using both pandas and an independent SQLite
pipeline (loaded directly via csv.reader), and reconciles every row and column.
"""

from __future__ import annotations

import csv
import sqlite3
import sys
from pathlib import Path

import pandas as pd

COMPARISON_COLUMNS = [
    "TIME_BETWEEN_BOOK_AND_APPT",
    "Attended",
    "DNA",
    "Unknown",
    "Total_Appointments",
    "DNA_rate_known_pct",
    "DNA_rate_all_pct",
]


def compute_pandas_summary(csv_path: Path) -> tuple[pd.DataFrame, tuple[int, int], int]:
    """Compute booking-gap summary metrics from the raw CSV using pandas."""
    df = pd.read_csv(csv_path)
    shape = (int(df.shape[0]), int(df.shape[1]))
    total_appointments = int(df["COUNT_OF_APPOINTMENTS"].sum())

    by_gap = (
        df.groupby(["TIME_BETWEEN_BOOK_AND_APPT", "APPT_STATUS"])[
            "COUNT_OF_APPOINTMENTS"
        ]
        .sum()
        .unstack(fill_value=0)
    )

    for col in ("Attended", "DNA", "Unknown"):
        if col not in by_gap.columns:
            by_gap[col] = 0

    by_gap = by_gap[["Attended", "DNA", "Unknown"]].copy()
    by_gap["Total_Appointments"] = (
        by_gap["Attended"] + by_gap["DNA"] + by_gap["Unknown"]
    )
    by_gap["DNA_rate_known_pct"] = (
        by_gap["DNA"] / (by_gap["Attended"] + by_gap["DNA"]) * 100
    ).round(2)
    by_gap["DNA_rate_all_pct"] = (
        by_gap["DNA"] / by_gap["Total_Appointments"] * 100
    ).round(2)

    result = by_gap.sort_values("DNA_rate_known_pct", ascending=False).reset_index()[
        COMPARISON_COLUMNS
    ]
    return result, shape, total_appointments


def compute_sqlite_summary(
    csv_path: Path, sql_path: Path, batch_size: int = 50_000
) -> tuple[pd.DataFrame, dict[str, float | int]]:
    """Load CSV directly with csv.reader into in-memory SQLite and run SQL."""
    sql_query = sql_path.read_text(encoding="utf-8")

    with sqlite3.connect(":memory:") as conn:
        conn.execute(
            """
            CREATE TABLE appointments_aug_2026 (
                TIME_BETWEEN_BOOK_AND_APPT TEXT,
                APPT_STATUS TEXT,
                COUNT_OF_APPOINTMENTS INTEGER
            );
            """
        )

        # Stream CSV independently of pandas so SQLite provides a true second check.
        with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader)
            gap_idx = header.index("TIME_BETWEEN_BOOK_AND_APPT")
            status_idx = header.index("APPT_STATUS")
            count_idx = header.index("COUNT_OF_APPOINTMENTS")

            batch: list[tuple[str, str, int]] = []
            insert_sql = (
                "INSERT INTO appointments_aug_2026 "
                "(TIME_BETWEEN_BOOK_AND_APPT, APPT_STATUS, COUNT_OF_APPOINTMENTS) "
                "VALUES (?, ?, ?);"
            )
            for row in reader:
                batch.append((row[gap_idx], row[status_idx], int(row[count_idx])))
                if len(batch) >= batch_size:
                    conn.executemany(insert_sql, batch)
                    batch.clear()
            if batch:
                conn.executemany(insert_sql, batch)
            conn.commit()

        cursor = conn.execute(sql_query)
        columns = [desc[0] for desc in cursor.description]
        sql_df = pd.DataFrame(cursor.fetchall(), columns=columns)[COMPARISON_COLUMNS]

        totals_row = conn.execute(
            """
            SELECT
                SUM(CASE WHEN APPT_STATUS = 'Attended' THEN COUNT_OF_APPOINTMENTS ELSE 0 END),
                SUM(CASE WHEN APPT_STATUS = 'DNA'      THEN COUNT_OF_APPOINTMENTS ELSE 0 END),
                SUM(CASE WHEN APPT_STATUS = 'Unknown'  THEN COUNT_OF_APPOINTMENTS ELSE 0 END),
                SUM(COUNT_OF_APPOINTMENTS)
            FROM appointments_aug_2026;
            """
        ).fetchone()

    attended, dna, unknown, total = [int(val) for val in totals_row]
    national_totals: dict[str, float | int] = {
        "Attended": attended,
        "DNA": dna,
        "Unknown": unknown,
        "Total": total,
        "DNA_rate_known_pct": round(100.0 * dna / (attended + dna), 2),
        "DNA_rate_all_pct": round(100.0 * dna / total, 2),
    }
    return sql_df, national_totals


def reconcile_tables(pandas_df: pd.DataFrame, sql_df: pd.DataFrame) -> list[str]:
    """Compare pandas and SQLite tables row-for-row after sorting by booking gap."""
    p_sorted = pandas_df.sort_values("TIME_BETWEEN_BOOK_AND_APPT").reset_index(
        drop=True
    )
    s_sorted = sql_df.sort_values("TIME_BETWEEN_BOOK_AND_APPT").reset_index(drop=True)

    diffs: list[str] = []
    if len(p_sorted) != len(s_sorted):
        diffs.append(
            f"Row count mismatch: pandas={len(p_sorted)} vs sqlite={len(s_sorted)}"
        )
        return diffs

    for idx in range(len(p_sorted)):
        for col in COMPARISON_COLUMNS:
            p_val = p_sorted.at[idx, col]
            s_val = s_sorted.at[idx, col]
            if p_val != s_val:
                diffs.append(
                    f"Row {idx} ({p_sorted.at[idx, 'TIME_BETWEEN_BOOK_AND_APPT']}) "
                    f"col {col}: pandas={p_val!r} vs sqlite={s_val!r}"
                )
    return diffs


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    csv_path = repo_root / "data" / "raw" / "Practice_Level_Crosstab_Aug_26.csv"
    sql_path = repo_root / "sql" / "01_verify_booking_gap_dna.sql"

    pandas_df, (n_rows, n_cols), pandas_total = compute_pandas_summary(csv_path)
    sql_df, national_totals = compute_sqlite_summary(csv_path, sql_path)

    print(f"Dataset shape: {n_rows:,} rows x {n_cols} columns")
    print(f"Total appointments (pandas): {pandas_total:,}")
    print(f"Total appointments (SQLite): {national_totals['Total']:,}")
    print()
    print("SQLite Booking-Gap Summary Table:")
    print(sql_df.to_string(index=False))
    print()
    print("SQLite National Totals:")
    print(
        f"  Attended={national_totals['Attended']:,} | "
        f"DNA={national_totals['DNA']:,} | "
        f"Unknown={national_totals['Unknown']:,} | "
        f"Total={national_totals['Total']:,}"
    )
    print(
        f"  National DNA rate (known outcomes): {national_totals['DNA_rate_known_pct']:.2f}% | "
        f"(all appointments): {national_totals['DNA_rate_all_pct']:.2f}%"
    )
    print()

    diffs = reconcile_tables(pandas_df, sql_df)
    if diffs:
        print("RECONCILIATION: FAIL")
        for line in diffs:
            print(f"  - {line}")
        return 1

    print(
        f"RECONCILIATION: PASS (exact row-for-row match across all {len(sql_df)} booking-gap groups)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
