"""Generate 3 publication-ready August 2026 charts in reports/figures/.

Primary metric:   DNA / (Attended + DNA) * 100 (4.42% national baseline)
Secondary context: DNA / All * 100 (4.15% national baseline, noted in captions)
All figures note the planned-followup confounder (observed association, not causation).
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

# NHS-inspired accessible palette
NHS_BLUE = "#005EB8"
NHS_DARK_BLUE = "#003087"
NHS_GREEN = "#007F3B"
NHS_AMBER = "#ED8B00"
SLATE = "#425563"
MUTED = "#768692"
HIGHLIGHT_BLUE = "#0072CE"
LIGHT_GREY = "#E8EDEE"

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
    """Apply clean, readable styling across all charts."""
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


def compute_summary(df: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    """Aggregate appointment counts and compute primary/secondary DNA rates."""
    pivoted = (
        df.groupby([*group_cols, "APPT_STATUS"])["COUNT_OF_APPOINTMENTS"]
        .sum()
        .unstack(fill_value=0)
    )
    for col in ("Attended", "DNA", "Unknown"):
        if col not in pivoted.columns:
            pivoted[col] = 0

    out = pivoted[["Attended", "DNA", "Unknown"]].copy()
    out["Total"] = out["Attended"] + out["DNA"] + out["Unknown"]
    out["DNA_rate_known_%"] = out["DNA"] / (out["Attended"] + out["DNA"]) * 100.0
    out["DNA_rate_all_%"] = out["DNA"] / out["Total"] * 100.0
    return out.reset_index()


def plot_booking_gap_rate_and_volume(
    df: pd.DataFrame, national_known: float, national_all: float, out_path: Path
) -> None:
    """Chart 1: DNA rate (known %) and DNA volume/share by booking gap."""
    by_gap = compute_summary(df, ["BOOKING_GAP_ORDER", "TIME_BETWEEN_BOOK_AND_APPT"])
    total_dnas = float(by_gap["DNA"].sum())
    by_gap["DNA_share_%"] = by_gap["DNA"] / total_dnas * 100.0

    ordered = by_gap[by_gap["TIME_BETWEEN_BOOK_AND_APPT"].isin(ORDERED_GAPS)].sort_values(
        "BOOKING_GAP_ORDER"
    )
    labels = ordered["TIME_BETWEEN_BOOK_AND_APPT"].tolist()
    rates = ordered["DNA_rate_known_%"].tolist()
    shares = ordered["DNA_share_%"].tolist()
    dna_counts = ordered["DNA"].tolist()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.6), dpi=180)
    x = range(len(labels))

    # Left panel: DNA rate (%)
    bar_colors_rate = [NHS_DARK_BLUE if r >= national_known else NHS_BLUE for r in rates]
    bars1 = ax1.bar(x, rates, color=bar_colors_rate, width=0.64)
    ax1.axhline(
        national_known,
        color=NHS_AMBER,
        linestyle="--",
        linewidth=1.6,
        label=f"National baseline: {national_known:.2f}%",
    )
    for bar, r in zip(bars1, rates):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            r + 0.18,
            f"{r:.2f}%",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color=SLATE,
        )
    ax1.set_title("DNA Rate (Known Outcomes %)", fontsize=11.5, fontweight="bold", pad=10)
    ax1.set_ylabel("DNA Rate = DNA / (Attended + DNA) (%)")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(labels, rotation=28, ha="right", fontsize=8.8)
    ax1.set_ylim(0, max(rates) * 1.18)
    ax1.legend(frameon=False, loc="upper left", fontsize=9)

    # Right panel: Share of all missed appointments (%) + count
    highlight_bands = {"2 to 7 Days", "8 to 14 Days"}
    bar_colors_vol = [NHS_AMBER if lbl in highlight_bands else MUTED for lbl in labels]
    bars2 = ax2.bar(x, shares, color=bar_colors_vol, width=0.64)
    for bar, sh, cnt in zip(bars2, shares, dna_counts):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            sh + 0.45,
            f"{sh:.1f}%\n({cnt / 1000:.0f}k)",
            ha="center",
            va="bottom",
            fontsize=8,
            color=SLATE,
        )
    ax2.set_title(
        "Share of All Missed Appointments (% & Volume)", fontsize=11.5, fontweight="bold", pad=10
    )
    ax2.set_ylabel("Share of All DNAs (%)")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(labels, rotation=28, ha="right", fontsize=8.8)
    ax2.set_ylim(0, max(shares) * 1.25)
    ax2.annotate(
        "43.6% of all DNAs occur in\n2–7 Days & 8–14 Days",
        xy=(2.5, 22.0),
        xytext=(3.7, 24.8),
        fontsize=8.5,
        fontweight="bold",
        color=SLATE,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFF8EB", edgecolor=NHS_AMBER),
    )

    fig.suptitle(
        "NHS England GP Appointments (Aug 2026): Missed-Appointment Rate vs. Volume by Booking Gap",
        fontsize=13,
        fontweight="bold",
        y=0.98,
    )
    caption = (
        f"Source: NHS England Practice-Level Crosstab (Aug 2026; 28.85M appts, 1.20M DNAs). "
        f"Primary metric: DNA / (Attended + DNA) (national baseline {national_known:.2f}%; "
        f"all-appointments context {national_all:.2f}%).\n"
        "Caveat (planned-followup confounder): Observed association only — longer booking gaps "
        "contain more pre-booked routine/planned clinics than urgent same-day slots; do not infer causation.\n"
        "Note: Unknown / Data Issue (22k appointments, 1.80% DNA rate) is omitted from the ordered axis."
    )
    fig.text(0.01, 0.01, caption, fontsize=8, color=SLATE, va="bottom")
    fig.tight_layout(rect=(0.0, 0.12, 1.0, 0.93))
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def plot_mode_and_hcp(
    df: pd.DataFrame, national_known: float, national_all: float, out_path: Path
) -> None:
    """Chart 2: DNA rate (known %) by APPT_MODE and HCP_TYPE."""
    by_mode = compute_summary(df, ["APPT_MODE"]).sort_values("DNA_rate_known_%", ascending=True)
    by_hcp = compute_summary(df, ["HCP_TYPE"]).sort_values("DNA_rate_known_%", ascending=True)
    total_dnas = float(by_mode["DNA"].sum())
    by_mode["DNA_share_%"] = by_mode["DNA"] / total_dnas * 100.0
    by_hcp["DNA_share_%"] = by_hcp["DNA"] / total_dnas * 100.0

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2), dpi=180)

    # Left panel: APPT_MODE
    mode_colors = [
        NHS_DARK_BLUE if r >= national_known else NHS_BLUE for r in by_mode["DNA_rate_known_%"]
    ]
    bars1 = ax1.barh(by_mode["APPT_MODE"], by_mode["DNA_rate_known_%"], color=mode_colors, height=0.58)
    ax1.axvline(
        national_known,
        color=NHS_AMBER,
        linestyle="--",
        linewidth=1.6,
        label=f"National baseline: {national_known:.2f}%",
    )
    for bar, r, sh in zip(bars1, by_mode["DNA_rate_known_%"], by_mode["DNA_share_%"]):
        ax1.text(
            r + 0.12,
            bar.get_y() + bar.get_height() / 2,
            f"{r:.2f}% ({sh:.1f}% of DNAs)",
            va="center",
            ha="left",
            fontsize=8.5,
            color=SLATE,
        )
    ax1.set_title("By Appointment Mode (APPT_MODE)", fontsize=11.5, fontweight="bold", pad=10)
    ax1.set_xlabel("DNA Rate (Known Outcomes, %)")
    ax1.set_xlim(0, max(by_mode["DNA_rate_known_%"]) * 1.48)
    ax1.legend(frameon=False, loc="lower right", fontsize=9)

    # Right panel: HCP_TYPE
    hcp_colors = [
        NHS_DARK_BLUE if r >= national_known else NHS_BLUE for r in by_hcp["DNA_rate_known_%"]
    ]
    bars2 = ax2.barh(by_hcp["HCP_TYPE"], by_hcp["DNA_rate_known_%"], color=hcp_colors, height=0.48)
    ax2.axvline(
        national_known,
        color=NHS_AMBER,
        linestyle="--",
        linewidth=1.6,
        label=f"National baseline: {national_known:.2f}%",
    )
    for bar, r, sh in zip(bars2, by_hcp["DNA_rate_known_%"], by_hcp["DNA_share_%"]):
        ax2.text(
            r + 0.12,
            bar.get_y() + bar.get_height() / 2,
            f"{r:.2f}% ({sh:.1f}% of DNAs)",
            va="center",
            ha="left",
            fontsize=8.5,
            color=SLATE,
        )
    ax2.set_title("By Staff Type (HCP_TYPE)", fontsize=11.5, fontweight="bold", pad=10)
    ax2.set_xlabel("DNA Rate (Known Outcomes, %)")
    ax2.set_xlim(0, max(by_hcp["DNA_rate_known_%"]) * 1.48)
    ax2.legend(frameon=False, loc="lower right", fontsize=9)

    fig.suptitle(
        "NHS England GP Appointments (Aug 2026): DNA Rate by Appointment Mode & Staff Type",
        fontsize=13,
        fontweight="bold",
        y=0.98,
    )
    caption = (
        f"Source: NHS England Practice-Level Crosstab (Aug 2026). Primary metric: DNA / (Attended + DNA) "
        f"(national baseline {national_known:.2f}%; all-appointments context {national_all:.2f}%).\n"
        "Caveats: Unknown mode includes non-appointment/admin slots (44.7% Unknown status). "
        "Planned-followup confounder: Other Practice staff & Face-to-Face include higher shares of "
        "pre-booked routine clinics; observed associations only."
    )
    fig.text(0.01, 0.01, caption, fontsize=8, color=SLATE, va="bottom")
    fig.tight_layout(rect=(0.0, 0.10, 1.0, 0.92))
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def plot_booking_gap_by_mode(
    df: pd.DataFrame, national_known: float, national_all: float, out_path: Path
) -> None:
    """Chart 3: Booking-gap DNA rate gradient split by main appointment modes."""
    modes = ["Face-to-Face", "Telephone", "Video Conference/Online"]
    sub = df[df["APPT_MODE"].isin(modes) & df["TIME_BETWEEN_BOOK_AND_APPT"].isin(ORDERED_GAPS)]
    summary = compute_summary(sub, ["BOOKING_GAP_ORDER", "TIME_BETWEEN_BOOK_AND_APPT", "APPT_MODE"])

    pivot = (
        summary.pivot(
            index=["BOOKING_GAP_ORDER", "TIME_BETWEEN_BOOK_AND_APPT"],
            columns="APPT_MODE",
            values="DNA_rate_known_%",
        )
        .reset_index()
        .sort_values("BOOKING_GAP_ORDER")
    )

    fig, ax = plt.subplots(figsize=(11.2, 5.6), dpi=180)
    x = list(range(len(pivot)))
    labels = pivot["TIME_BETWEEN_BOOK_AND_APPT"].tolist()

    series_styles = [
        ("Face-to-Face", NHS_DARK_BLUE, "o", "-"),
        ("Telephone", NHS_GREEN, "s", "-"),
        ("Video Conference/Online", HIGHLIGHT_BLUE, "^", "--"),
    ]
    for mode, color, marker, linestyle in series_styles:
        y = pivot[mode].tolist()
        ax.plot(
            x,
            y,
            label=mode,
            color=color,
            marker=marker,
            linestyle=linestyle,
            linewidth=2.3,
            markersize=6.5,
        )
        for xi, yi in zip(x, y):
            if mode == "Face-to-Face" and xi == 0:
                offset = -0.58
            elif mode == "Telephone" and xi == 5:
                offset = 0.36
            elif mode == "Video Conference/Online" and xi == 5:
                offset = -0.58
            elif mode == "Telephone" and xi >= 2:
                offset = -0.52
            else:
                offset = 0.30
            ax.text(xi, yi + offset, f"{yi:.2f}%", ha="center", fontsize=8, color=color)

    ax.axhline(
        national_known,
        color=NHS_AMBER,
        linestyle=":",
        linewidth=1.8,
        label=f"National baseline ({national_known:.2f}%)",
    )

    ax.set_title(
        "Booking-Gap DNA Rate Gradient by Appointment Mode (Aug 2026)",
        fontsize=12.5,
        fontweight="bold",
        pad=12,
    )
    ax.set_ylabel("DNA Rate = DNA / (Attended + DNA) (%)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=24, ha="right", fontsize=9)
    ax.set_ylim(0, 10.8)
    ax.legend(frameon=False, loc="upper left", fontsize=9.2)

    caption = (
        f"Source: NHS England Practice-Level Crosstab (Aug 2026). Primary metric: DNA / (Attended + DNA) "
        f"(national baseline {national_known:.2f}%; all-appointments context {national_all:.2f}%).\n"
        "Caveat (planned-followup confounder): Face-to-Face rises steepest (2.09% -> 9.56%), while Telephone "
        "flattens near 4.2%–4.5% after 8–14 days.\n"
        "Differences reflect appointment mix (pre-booked routine vs. urgent slots) as well as lead time — "
        "observed patterns only, not causal proof."
    )
    fig.text(0.01, 0.01, caption, fontsize=8, color=SLATE, va="bottom")
    fig.tight_layout(rect=(0.0, 0.13, 1.0, 0.96))
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def main() -> int:
    configure_style()
    repo_root = Path(__file__).resolve().parents[1]
    clean_path = repo_root / "data" / "processed" / "practice_level_crosstab_aug_26_clean.csv"
    fig_dir = repo_root / "reports" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    usecols = [
        "BOOKING_GAP_ORDER",
        "TIME_BETWEEN_BOOK_AND_APPT",
        "APPT_MODE",
        "HCP_TYPE",
        "APPT_STATUS",
        "COUNT_OF_APPOINTMENTS",
    ]
    df = pd.read_csv(clean_path, usecols=usecols)

    totals = df.groupby("APPT_STATUS")["COUNT_OF_APPOINTMENTS"].sum()
    attended = int(totals["Attended"])
    dna = int(totals["DNA"])
    unknown = int(totals["Unknown"])
    national_known = 100.0 * dna / (attended + dna)
    national_all = 100.0 * dna / (attended + dna + unknown)

    outputs = [
        fig_dir / "01_dna_rate_and_volume_by_booking_gap.png",
        fig_dir / "02_dna_rate_by_mode_and_hcp.png",
        fig_dir / "03_booking_gap_gradient_by_mode.png",
    ]
    plot_booking_gap_rate_and_volume(df, national_known, national_all, outputs[0])
    plot_mode_and_hcp(df, national_known, national_all, outputs[1])
    plot_booking_gap_by_mode(df, national_known, national_all, outputs[2])

    for path in outputs:
        assert path.exists() and path.stat().st_size > 10_000, f"Chart failed: {path}"
        print(f"Saved: {path} ({path.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
