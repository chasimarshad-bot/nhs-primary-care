"""Generate Chart 4: Multi-month (Jan–Aug 2026) DNA rate stability figure.

Reads compact summary CSVs from data/processed/ and saves:
  reports/figures/04_multi_month_2026_dna_stability.png

Explicitly leaves March 2026 and May 2026 as gaps (NaN, never interpolated)
and notes the planned-followup confounder in the caption.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

NHS_DARK_BLUE = "#003087"
NHS_BLUE = "#005EB8"
NHS_AMBER = "#ED8B00"
SLATE = "#425563"
MUTED = "#768692"
LIGHT_GREY = "#E8EDEE"

CALENDAR_MONTHS = [
    "2026-01",
    "2026-02",
    "2026-03",
    "2026-04",
    "2026-05",
    "2026-06",
    "2026-07",
    "2026-08",
]
CALENDAR_LABELS = ["Jan", "Feb", "Mar*", "Apr", "May*", "Jun", "Jul", "Aug"]

ORDERED_GAPS = [
    "Same Day",
    "1 Day",
    "2 to 7 Days",
    "8 to 14 Days",
    "15 to 21 Days",
    "22 to 28 Days",
    "More than 28 Days",
]


def configure_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": MUTED,
            "axes.linewidth": 0.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.color": LIGHT_GREY,
            "grid.linewidth": 0.7,
            "axes.axisbelow": True,
        }
    )


def main() -> int:
    configure_style()
    repo_root = Path(__file__).resolve().parents[1]
    proc_dir = repo_root / "data" / "processed"
    fig_dir = repo_root / "reports" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    nat = pd.read_csv(proc_dir / "multi_month_2026_national_summary.csv")
    gap = pd.read_csv(proc_dir / "multi_month_2026_by_booking_gap.csv")

    # Align national series onto full Jan–Aug calendar with NaN for missing Mar & May.
    nat_indexed = nat.set_index("month").reindex(CALENDAR_MONTHS)
    x_cal = list(range(len(CALENDAR_MONTHS)))
    y_known = nat_indexed["DNA_rate_known_%"].to_numpy(dtype=float)
    y_all = nat_indexed["DNA_rate_all_%"].to_numpy(dtype=float)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.6), dpi=180)

    # --- Left Panel: National DNA Rate Over Calendar Months (with gaps) ---
    for missing_idx in (2, 4):  # Mar and May
        ax1.axvspan(missing_idx - 0.35, missing_idx + 0.35, color="#F3F5F6", zorder=0)
        ax1.text(
            missing_idx,
            3.62,
            "Missing\nmonth",
            ha="center",
            va="bottom",
            fontsize=7.8,
            color=MUTED,
            style="italic",
        )

    ax1.plot(
        x_cal,
        y_known,
        color=NHS_DARK_BLUE,
        marker="o",
        linewidth=2.2,
        markersize=6.5,
        label="Primary: DNA / (Attended + DNA)",
    )
    ax1.plot(
        x_cal,
        y_all,
        color=NHS_AMBER,
        marker="s",
        linestyle="--",
        linewidth=1.8,
        markersize=5.5,
        label="Secondary: DNA / All",
    )

    for xi, yk, ya in zip(x_cal, y_known, y_all):
        if not np.isnan(yk):
            ax1.text(xi, yk + 0.06, f"{yk:.2f}%", ha="center", va="bottom", fontsize=8, color=NHS_DARK_BLUE, fontweight="bold")
            ax1.text(xi, ya - 0.09, f"{ya:.2f}%", ha="center", va="top", fontsize=7.8, color="#B26500")

    ax1.set_title("National DNA Rate Across 2026 (Mar & May Missing)", fontsize=11.3, fontweight="bold", pad=10)
    ax1.set_ylabel("DNA Rate (%)")
    ax1.set_xticks(x_cal)
    ax1.set_xticklabels(CALENDAR_LABELS, fontsize=9)
    ax1.set_ylim(3.55, 5.15)
    ax1.legend(frameon=False, loc="upper left", fontsize=8.8)

    # --- Right Panel: Booking-Gap Gradient Across All 6 Observed Months ---
    gap_ord = gap[gap["TIME_BETWEEN_BOOK_AND_APPT"].isin(ORDERED_GAPS)].copy()
    x_gap = list(range(len(ORDERED_GAPS)))
    other_months = ["2026-01", "2026-02", "2026-04", "2026-06", "2026-07"]
    other_colors = ["#9AA8B2", "#7D95A8", "#5E829E", "#4170A6", "#1F68B5"]

    for m, col in zip(other_months, other_colors):
        sub = gap_ord[gap_ord["month"] == m].sort_values("BOOKING_GAP_ORDER")
        ax2.plot(
            x_gap,
            sub["DNA_rate_known_%"].tolist(),
            color=col,
            marker="o",
            linewidth=1.4,
            markersize=4,
            alpha=0.82,
            label=m,
        )

    aug_sub = gap_ord[gap_ord["month"] == "2026-08"].sort_values("BOOKING_GAP_ORDER")
    ax2.plot(
        x_gap,
        aug_sub["DNA_rate_known_%"].tolist(),
        color=NHS_DARK_BLUE,
        marker="o",
        linewidth=2.6,
        markersize=6.2,
        label="2026-08 (baseline)",
    )

    ax2.axhline(4.42, color=NHS_AMBER, linestyle=":", linewidth=1.6, label="Aug 2026 baseline (4.42%)")
    ax2.set_title("Booking-Gap DNA Rate Stability (All 6 Observed Months)", fontsize=11.3, fontweight="bold", pad=10)
    ax2.set_ylabel("DNA Rate = DNA / (Attended + DNA) (%)")
    ax2.set_xticks(x_gap)
    ax2.set_xticklabels(ORDERED_GAPS, rotation=26, ha="right", fontsize=8.6)
    ax2.set_ylim(0, 10.2)
    ax2.legend(frameon=False, loc="upper left", ncol=2, fontsize=8.1)

    fig.suptitle(
        "NHS England GP Appointments (Jan–Aug 2026): Multi-Month Stability of DNA Rates & Booking-Gap Gradient",
        fontsize=12.8,
        fontweight="bold",
        y=0.98,
    )
    caption = (
        "Source: NHS England Practice-Level Crosstabs (6 observed months: Jan, Feb, Apr, Jun, Jul, Aug 2026; "
        "*Mar & *May 2026 absent and not interpolated).\n"
        "Primary metric: DNA / (Attended + DNA) (4.37%–4.55%); secondary context: DNA / All (4.09%–4.27%). "
        "Unknown / Data Issue omitted from ordered axis.\n"
        "Caveat (planned-followup confounder): Observed aggregate associations only — longer booking gaps contain "
        "more pre-booked routine/planned clinics than urgent same-day slots; do not infer causation."
    )
    fig.text(0.01, 0.01, caption, fontsize=8, color=SLATE, va="bottom")
    fig.tight_layout(rect=(0.0, 0.13, 1.0, 0.93))

    out_path = fig_dir / "04_multi_month_2026_dna_stability.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)

    assert out_path.exists() and out_path.stat().st_size > 10_000
    print(f"Saved: {out_path} ({out_path.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
