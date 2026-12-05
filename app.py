"""Scope-locked NHS Primary Care missed-appointments dashboard (2026).

Designed for Streamlit Community Cloud: loads ONLY the 5 compact pre-aggregated
summary CSVs (~17 KB total) from data/processed/. Never loads raw or cleaned
185 MB crosstabs.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="NHS GP missed appointments (2026)",
    page_icon=":material/medical_services:",
    layout="wide",
)

PROC_DIR = Path(__file__).resolve().parent / "data" / "processed"
ORDERED_GAPS = [
    "Same Day",
    "1 Day",
    "2 to 7 Days",
    "8 to 14 Days",
    "15 to 21 Days",
    "22 to 28 Days",
    "More than 28 Days",
]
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
MAIN_MODES = ["Face-to-Face", "Telephone", "Video Conference/Online"]


@st.cache_data
def load_summaries() -> dict[str, pd.DataFrame]:
    """Load the 5 compact pre-aggregated CSVs from data/processed/."""
    return {
        "national": pd.read_csv(PROC_DIR / "multi_month_2026_national_summary.csv"),
        "by_gap": pd.read_csv(PROC_DIR / "multi_month_2026_by_booking_gap.csv"),
        "gap_mode": pd.read_csv(PROC_DIR / "multi_month_2026_gap_by_mode.csv"),
        "aug_mode": pd.read_csv(PROC_DIR / "aug_2026_by_mode.csv"),
        "aug_hcp": pd.read_csv(PROC_DIR / "aug_2026_by_hcp.csv"),
    }


data = load_summaries()
nat_df = data["national"]
gap_df = data["by_gap"]
gap_mode_df = data["gap_mode"]
aug_mode_df = data["aug_mode"]
aug_hcp_df = data["aug_hcp"]

aug_nat = nat_df.loc[nat_df["month"] == "2026-08"].iloc[0]

# --- Header & Controls ---
st.title(
    "NHS England GP missed appointments (2026)",
    anchor=False,
)
st.caption(
    "Business question: Are appointments booked further ahead more likely to be missed, "
    "and what could a practice change to reduce that? "
    "(Source: NHS England Appointments in General Practice, public aggregate statistics.)"
)

with st.container(horizontal=True, vertical_alignment="bottom"):
    view = st.segmented_control(
        "Dashboard view",
        [
            "Executive & booking gap",
            "Mode & staff context",
            "6-month stability",
        ],
        default="Executive & booking gap",
        required=True,
        key="view",
    )
    metric_choice = st.segmented_control(
        "DNA rate metric",
        [
            "Known outcomes — Primary (4.42%)",
            "All appointments — Context (4.15%)",
        ],
        default="Known outcomes — Primary (4.42%)",
        required=True,
        key="metric_mode",
    )

is_primary = metric_choice.startswith("Known outcomes")
rate_col = "DNA_rate_known_%" if is_primary else "DNA_rate_all_%"
rate_label = "DNA rate (known outcomes, %)" if is_primary else "DNA rate (all appointments, %)"
aug_baseline = float(aug_nat[rate_col])

# =============================================================================
# VIEW 1: Executive Headline & August 2026 Booking-Gap Pattern
# =============================================================================
if view == "Executive & booking gap":
    aug_gap = gap_df[gap_df["month"] == "2026-08"].sort_values("BOOKING_GAP_ORDER")
    aug_gap_ord = aug_gap[aug_gap["TIME_BETWEEN_BOOK_AND_APPT"].isin(ORDERED_GAPS)].copy()

    vol_2_14 = aug_gap_ord[
        aug_gap_ord["TIME_BETWEEN_BOOK_AND_APPT"].isin(["2 to 7 Days", "8 to 14 Days"])
    ]
    share_2_14 = float(vol_2_14["Share_of_monthly_DNAs_%"].sum())
    dnas_2_14 = int(vol_2_14["DNA"].sum())

    with st.container(horizontal=True):
        st.metric(
            "August 2026 DNA rate",
            f"{aug_baseline:.2f}%",
            border=True,
            help=(
                "Primary: DNA / (Attended + DNA) = 4.42%. "
                "Secondary context: DNA / All = 4.15% (includes 6.21% Unknown status)."
            ),
        )
        st.metric(
            "Total appointments (Aug 2026)",
            f"{int(aug_nat['Total']) / 1_000_000:.2f}M",
            border=True,
            help="Verified sum of COUNT_OF_APPOINTMENTS across 990,534 rows.",
        )
        st.metric(
            "Missed appointments (DNAs)",
            f"{int(aug_nat['DNA']) / 1_000_000:.2f}M",
            border=True,
            help="Exact August 2026 count: 1,196,215 DNAs.",
        )
        st.metric(
            "2–14 days share of all DNAs",
            f"{share_2_14:.1f}%",
            border=True,
            help=f"2 to 7 Days + 8 to 14 Days together account for {dnas_2_14:,} missed appointments.",
        )

    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.subheader("DNA rate by booking gap (August 2026)", anchor=False)
            st.caption(
                f"Metric: {rate_label}. Dashed line shows the {aug_baseline:.2f}% national baseline."
            )
            rate_source = aug_gap_ord[["TIME_BETWEEN_BOOK_AND_APPT", rate_col]].rename(
                columns={"TIME_BETWEEN_BOOK_AND_APPT": "Booking gap", rate_col: "DNA rate (%)"}
            )
            st.echarts_chart(
                {
                    "tooltip": {"trigger": "axis"},
                    "dataset": {"source": rate_source},
                    "grid": {"left": 48, "right": 20, "top": 24, "bottom": 68},
                    "xAxis": {"type": "category", "axisLabel": {"rotate": 25}},
                    "yAxis": {"type": "value", "name": "%"},
                    "series": [
                        {
                            "type": "bar",
                            "name": "DNA rate (%)",
                            "encode": {"x": "Booking gap", "y": "DNA rate (%)"},
                            "label": {"show": True, "position": "top", "formatter": "{@[1]}%"},
                            "markLine": {
                                "symbol": "none",
                                "data": [
                                    {
                                        "yAxis": aug_baseline,
                                        "name": f"Baseline {aug_baseline:.2f}%",
                                        "label": {"formatter": f"Baseline {aug_baseline:.2f}%"},
                                    }
                                ],
                            },
                        }
                    ],
                },
                height=360,
                alt=(
                    "August 2026 DNA rate rising steadily from 1.75 percent on Same Day "
                    "to 8.79 percent for More than 28 Days"
                ),
            )

    with col2:
        with st.container(border=True):
            st.subheader("Share of all missed appointments (August 2026)", anchor=False)
            st.caption(
                "2 to 7 Days (23.0%) and 8 to 14 Days (20.6%) hold 43.6% of all missed appointments."
            )
            vol_source = aug_gap_ord[
                ["TIME_BETWEEN_BOOK_AND_APPT", "Share_of_monthly_DNAs_%", "DNA"]
            ].rename(
                columns={
                    "TIME_BETWEEN_BOOK_AND_APPT": "Booking gap",
                    "Share_of_monthly_DNAs_%": "Share of DNAs (%)",
                    "DNA": "DNA count",
                }
            )
            st.echarts_chart(
                {
                    "tooltip": {"trigger": "axis"},
                    "dataset": {"source": vol_source},
                    "grid": {"left": 48, "right": 20, "top": 24, "bottom": 68},
                    "xAxis": {"type": "category", "axisLabel": {"rotate": 25}},
                    "yAxis": {"type": "value", "name": "% of DNAs"},
                    "series": [
                        {
                            "type": "bar",
                            "name": "Share of DNAs (%)",
                            "encode": {
                                "x": "Booking gap",
                                "y": "Share of DNAs (%)",
                                "tooltip": ["Share of DNAs (%)", "DNA count"],
                            },
                            "label": {"show": True, "position": "top", "formatter": "{@[1]}%"},
                        }
                    ],
                },
                height=360,
                alt=(
                    "Share of August 2026 missed appointments peaking in 2 to 7 Days at 23.0 percent "
                    "and 8 to 14 Days at 20.6 percent"
                ),
            )

    with st.container(border=True):
        st.subheader("Verified August 2026 booking-gap table", anchor=False)
        st.caption("Includes Unknown / Data Issue (22,292 appointments, 1.80% known DNA rate).")
        display_gap = aug_gap[
            [
                "TIME_BETWEEN_BOOK_AND_APPT",
                "Attended",
                "DNA",
                "Unknown",
                "Total",
                "Unknown_share_%",
                "DNA_rate_known_%",
                "DNA_rate_all_%",
                "Share_of_monthly_DNAs_%",
            ]
        ].rename(
            columns={
                "TIME_BETWEEN_BOOK_AND_APPT": "Booking gap",
                "Unknown_share_%": "Unknown %",
                "DNA_rate_known_%": "DNA rate (Known %)",
                "DNA_rate_all_%": "DNA rate (All %)",
                "Share_of_monthly_DNAs_%": "Share of DNAs %",
            }
        )
        st.dataframe(
            display_gap,
            hide_index=True,
            alt="Verified August 2026 appointment counts and DNA rates across all 8 booking-gap bands",
        )

# =============================================================================
# VIEW 2: Appointment Mode & Staff Context (August 2026)
# =============================================================================
elif view == "Mode & staff context":
    f2f_row = aug_mode_df.loc[aug_mode_df["APPT_MODE"] == "Face-to-Face"].iloc[0]
    tel_row = aug_mode_df.loc[aug_mode_df["APPT_MODE"] == "Telephone"].iloc[0]
    other_staff_row = aug_hcp_df.loc[aug_hcp_df["HCP_TYPE"] == "Other Practice staff"].iloc[0]

    with st.container(horizontal=True):
        st.metric(
            "Face-to-Face share of DNAs",
            f"{float(f2f_row['Share_of_DNAs_%']):.1f}%",
            border=True,
            help=f"Face-to-Face DNA rate: {float(f2f_row[rate_col]):.2f}% ({int(f2f_row['DNA']):,} DNAs).",
        )
        st.metric(
            "Other Practice staff share of DNAs",
            f"{float(other_staff_row['Share_of_DNAs_%']):.1f}%",
            border=True,
            help=(
                f"Other Practice staff DNA rate: {float(other_staff_row[rate_col]):.2f}% "
                f"({int(other_staff_row['DNA']):,} DNAs) vs. GP 3.22% known."
            ),
        )
        st.metric(
            "Telephone DNA rate",
            f"{float(tel_row[rate_col]):.2f}%",
            border=True,
            help=f"Telephone accounts for {float(tel_row['Share_of_DNAs_%']):.1f}% of all DNAs.",
        )

    with st.container(border=True):
        st.subheader("Booking-gap DNA rate by main appointment mode (August 2026)", anchor=False)
        st.caption(
            f"Metric: {rate_label}. Face-to-Face climbs steeply with lead time, "
            "while Telephone plateaus around 4.2%–4.5% after 8–14 days."
        )
        aug_gm = gap_mode_df[
            (gap_mode_df["month"] == "2026-08")
            & (gap_mode_df["TIME_BETWEEN_BOOK_AND_APPT"].isin(ORDERED_GAPS))
        ]
        mode_wide = (
            aug_gm.pivot(
                index=["BOOKING_GAP_ORDER", "TIME_BETWEEN_BOOK_AND_APPT"],
                columns="APPT_MODE",
                values=rate_col,
            )
            .reset_index()
            .sort_values("BOOKING_GAP_ORDER")
            .drop(columns=["BOOKING_GAP_ORDER"])
            .rename(columns={"TIME_BETWEEN_BOOK_AND_APPT": "Booking gap"})
        )
        st.echarts_chart(
            {
                "legend": {},
                "tooltip": {"trigger": "axis"},
                "dataset": {"source": mode_wide},
                "grid": {"left": 48, "right": 24, "top": 40, "bottom": 60},
                "xAxis": {"type": "category", "axisLabel": {"rotate": 20}},
                "yAxis": {"type": "value", "name": "%"},
                "series": [
                    {
                        "type": "line",
                        "name": mode,
                        "encode": {"x": "Booking gap", "y": mode},
                        "symbolSize": 7,
                        **(
                            {
                                "markLine": {
                                    "symbol": "none",
                                    "data": [
                                        {
                                            "yAxis": aug_baseline,
                                            "label": {"formatter": f"Baseline {aug_baseline:.2f}%"},
                                        }
                                    ],
                                }
                            }
                            if mode == "Face-to-Face"
                            else {}
                        ),
                    }
                    for mode in MAIN_MODES
                ],
            },
            height=360,
            alt=(
                "August 2026 booking-gap DNA rate by mode, showing Face-to-Face rising steeply to "
                "9.56 percent while Telephone flattens around 4.2 to 4.5 percent"
            ),
        )

    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.subheader("DNA rate by appointment mode", anchor=False)
            st.caption(
                "Note: Unknown mode includes non-appointment/admin slots (44.66% Unknown status)."
            )
            m_src = (
                aug_mode_df[["APPT_MODE", rate_col, "Share_of_DNAs_%"]]
                .sort_values(rate_col, ascending=True)
                .rename(
                    columns={
                        "APPT_MODE": "Mode",
                        rate_col: "DNA rate (%)",
                        "Share_of_DNAs_%": "Share of DNAs (%)",
                    }
                )
            )
            st.echarts_chart(
                {
                    "tooltip": {"trigger": "axis"},
                    "dataset": {"source": m_src},
                    "grid": {"left": 155, "right": 45, "top": 18, "bottom": 36},
                    "xAxis": {"type": "value", "name": "%"},
                    "yAxis": {"type": "category"},
                    "series": [
                        {
                            "type": "bar",
                            "name": "DNA rate (%)",
                            "encode": {
                                "x": "DNA rate (%)",
                                "y": "Mode",
                                "tooltip": ["DNA rate (%)", "Share of DNAs (%)"],
                            },
                            "label": {"show": True, "position": "right", "formatter": "{@[1]}%"},
                            "markLine": {
                                "symbol": "none",
                                "data": [{"xAxis": aug_baseline}],
                            },
                        }
                    ],
                },
                height=260,
                alt="August 2026 DNA rate by appointment mode, highest for Face-to-Face at 5.81 percent",
            )

    with col2:
        with st.container(border=True):
            st.subheader("DNA rate by staff type", anchor=False)
            st.caption(
                "Other Practice staff handle a larger share of pre-booked routine clinics (66.7% of DNAs)."
            )
            h_src = (
                aug_hcp_df[["HCP_TYPE", rate_col, "Share_of_DNAs_%"]]
                .sort_values(rate_col, ascending=True)
                .rename(
                    columns={
                        "HCP_TYPE": "Staff type",
                        rate_col: "DNA rate (%)",
                        "Share_of_DNAs_%": "Share of DNAs (%)",
                    }
                )
            )
            st.echarts_chart(
                {
                    "tooltip": {"trigger": "axis"},
                    "dataset": {"source": h_src},
                    "grid": {"left": 145, "right": 45, "top": 18, "bottom": 36},
                    "xAxis": {"type": "value", "name": "%"},
                    "yAxis": {"type": "category"},
                    "series": [
                        {
                            "type": "bar",
                            "name": "DNA rate (%)",
                            "encode": {
                                "x": "DNA rate (%)",
                                "y": "Staff type",
                                "tooltip": ["DNA rate (%)", "Share of DNAs (%)"],
                            },
                            "label": {"show": True, "position": "right", "formatter": "{@[1]}%"},
                            "markLine": {
                                "symbol": "none",
                                "data": [{"xAxis": aug_baseline}],
                            },
                        }
                    ],
                },
                height=260,
                alt="August 2026 DNA rate by staff type, higher for Other Practice staff at 5.55 percent than GP at 3.22 percent",
            )

# =============================================================================
# VIEW 3: 6-Month Stability Check (Jan, Feb, Apr, Jun, Jul, Aug 2026)
# =============================================================================
else:
    st.info(
        "March 2026 and May 2026 are absent from the supplied raw datasets and are left as explicit "
        "gaps on the timeline below (never interpolated).",
        title="Missing calendar months",
        icon=":material/calendar_month:",
    )

    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.subheader("National DNA rate across 2026", anchor=False)
            st.caption("Primary (4.37%–4.55%) and secondary (4.09%–4.27%) remain stable across all 6 observed months.")
            nat_cal = (
                nat_df.set_index("month")
                .reindex(CALENDAR_MONTHS)
                .reset_index()
            )
            nat_cal["Label"] = CALENDAR_LABELS
            cal_src = nat_cal[["Label", "DNA_rate_known_%", "DNA_rate_all_%"]].rename(
                columns={
                    "Label": "Month",
                    "DNA_rate_known_%": "Known outcomes (%)",
                    "DNA_rate_all_%": "All appointments (%)",
                }
            )
            st.echarts_chart(
                {
                    "legend": {},
                    "tooltip": {"trigger": "axis"},
                    "dataset": {"source": cal_src},
                    "grid": {"left": 48, "right": 20, "top": 40, "bottom": 36},
                    "xAxis": {"type": "category"},
                    "yAxis": {"type": "value", "min": 3.6, "max": 5.0, "name": "%"},
                    "series": [
                        {
                            "type": "line",
                            "name": "Known outcomes (%)",
                            "encode": {"x": "Month", "y": "Known outcomes (%)"},
                            "symbolSize": 7,
                            "markArea": {
                                "silent": True,
                                "data": [
                                    [{"xAxis": "Mar*", "name": "Missing"}, {"xAxis": "Mar*"}],
                                    [{"xAxis": "May*", "name": "Missing"}, {"xAxis": "May*"}],
                                ],
                            },
                        },
                        {
                            "type": "line",
                            "name": "All appointments (%)",
                            "encode": {"x": "Month", "y": "All appointments (%)"},
                            "lineStyle": {"type": "dashed"},
                            "symbolSize": 6,
                        },
                    ],
                },
                height=360,
                alt=(
                    "National DNA rate across six observed months in 2026 staying stable between "
                    "4.37 and 4.55 percent known outcomes, with March and May shown as missing gaps"
                ),
            )

    with col2:
        with st.container(border=True):
            st.subheader("Booking-gap gradient stability (all 6 months)", anchor=False)
            st.caption(f"Metric: {rate_label}. Every observed month follows the same ~5x upward gradient.")
            gap_ord = gap_df[gap_df["TIME_BETWEEN_BOOK_AND_APPT"].isin(ORDERED_GAPS)]
            gap_wide = (
                gap_ord.pivot(
                    index=["BOOKING_GAP_ORDER", "TIME_BETWEEN_BOOK_AND_APPT"],
                    columns="month",
                    values=rate_col,
                )
                .reset_index()
                .sort_values("BOOKING_GAP_ORDER")
                .drop(columns=["BOOKING_GAP_ORDER"])
                .rename(columns={"TIME_BETWEEN_BOOK_AND_APPT": "Booking gap"})
            )
            month_cols = [c for c in gap_wide.columns if c != "Booking gap"]
            st.echarts_chart(
                {
                    "legend": {"type": "scroll"},
                    "tooltip": {"trigger": "axis"},
                    "dataset": {"source": gap_wide},
                    "grid": {"left": 48, "right": 20, "top": 40, "bottom": 68},
                    "xAxis": {"type": "category", "axisLabel": {"rotate": 25}},
                    "yAxis": {"type": "value", "name": "%"},
                    "series": [
                        {
                            "type": "line",
                            "name": m,
                            "encode": {"x": "Booking gap", "y": m},
                            "lineStyle": {"width": 3 if m == "2026-08" else 1.5},
                            "symbolSize": 6 if m == "2026-08" else 4,
                        }
                        for m in month_cols
                    ],
                },
                height=360,
                alt=(
                    "Booking-gap DNA rate curves for all six observed months in 2026 overlapping closely "
                    "from around 1.8 percent on Same Day to 8.5 to 9.0 percent for More than 28 Days"
                ),
            )

    with st.container(border=True):
        st.subheader("Monthly national summary table (2026-01 to 2026-08)", anchor=False)
        nat_display = nat_df[
            [
                "month",
                "Total",
                "DNA",
                "Unknown_share_%",
                "DNA_rate_known_%",
                "DNA_rate_all_%",
            ]
        ].rename(
            columns={
                "month": "Month",
                "Total": "Total appointments",
                "DNA": "DNAs",
                "Unknown_share_%": "Unknown %",
                "DNA_rate_known_%": "DNA rate (Known %)",
                "DNA_rate_all_%": "DNA rate (All %)",
            }
        )
        st.dataframe(
            nat_display,
            hide_index=True,
            alt="Monthly national appointment volume, DNA counts, and primary and secondary DNA rates across six observed months in 2026",
        )

# =============================================================================
# Persistent Scope & Limits + Practical Recommendation
# =============================================================================
st.divider()
lim_col, rec_col = st.columns(2)
with lim_col:
    st.warning(
        "- **Observed associations only:** Higher DNA rates in longer booking gaps do not prove "
        "waiting causes non-attendance.\n"
        "- **Aggregate counts only:** Monthly practice-level totals cannot explain individual "
        "reasons or predict one patient's attendance.\n"
        "- **Planned-followup confounder:** Longer booking gaps hold more pre-booked routine and "
        "planned review clinics than urgent same-day slots.\n"
        "- **Missing months:** March 2026 and May 2026 are absent and never interpolated.",
        title="Scope, limits and planned-followup confounder",
        icon=":material/info:",
    )
with rec_col:
    st.success(
        "**Pilot a targeted reminder and easy-cancellation SMS workflow for longer-gap "
        "Face-to-Face appointments:**\n"
        "- Start with **2 to 7 Days** and **8 to 14 Days** (43.6% of all missed appointments by volume) "
        "and add a closer reminder for **15+ Days** Face-to-Face slots (8.5%–9.8% DNA rate across all 6 months).\n"
        "- Prioritise routine Face-to-Face clinics (80.2% of DNAs; Other Practice staff 66.7%) and "
        "evaluate slot recovery locally over 4–8 weeks before scaling.",
        title="Practical recommendation for GP practices",
        icon=":material/sms:",
    )
