# Power BI & Dashboard Deployment Guide

**Project:** NHS Primary Care — Understanding Missed GP Appointments (`2026`)  
**Principle:** Power BI Desktop and the Streamlit app (`app.py`) consume the **exact same 5 compact pre-aggregated summary CSVs** (~17 KB total) in `data/processed/`, so both tools stay 100% reconciled without loading 185 MB raw files.

---

## 1. Compact Data Sources (`data/processed/`)

Load these 5 tracked CSV files into Power BI Desktop (`Home → Get Data → Text/CSV`):

| File | Rows | Size | Purpose |
|---|---:|---:|---|
| `multi_month_2026_national_summary.csv` | 6 | 707 B | Monthly national totals, `Unknown %`, primary & secondary DNA rates (`2026-01` to `2026-08`; Mar & May absent) |
| `multi_month_2026_by_booking_gap.csv` | 48 | 3.6 KB | Monthly & August 2026 counts and DNA rates across all 8 booking-gap bands (`BOOKING_GAP_ORDER` 1–8) |
| `multi_month_2026_gap_by_mode.csv` | 144 | 11.7 KB | Booking-gap DNA rates split by `Face-to-Face`, `Telephone`, and `Video Conference/Online` across all 6 months |
| `aug_2026_by_mode.csv` | 5 | 414 B | August 2026 breakdown across all 5 `APPT_MODE` categories (incl. `Home Visit` and `Unknown`) |
| `aug_2026_by_hcp.csv` | 3 | 286 B | August 2026 breakdown across all 3 `HCP_TYPE` categories (`Other Practice staff`, `GP`, `Unknown`) |

> **Rule:** Never connect Power BI directly to `data/raw/Practice_Level_Crosstab_*.csv` for the summary dashboard; regenerate the 5 compact CSVs via `src/06_multi_month_2026_analysis.py` and `src/08_export_dashboard_summaries.py` whenever new monthly files arrive.

---

## 2. Power Query & Data Model Setup

1. **Check column data types** in Power Query Editor:
   - `month`: Text (`"2026-01"` .. `"2026-08"`)
   - `BOOKING_GAP_ORDER`, `Attended`, `DNA`, `Unknown`, `Total`: Whole Number
   - `DNA_rate_known_%`, `DNA_rate_all_%`, `Unknown_share_%`, `Share_of_monthly_DNAs_%`, `Share_of_DNAs_%`: Decimal Number
2. **Sort booking gaps chronologically (do not sort alphabetically):**
   - In **Table view**, select `TIME_BETWEEN_BOOK_AND_APPT` in `multi_month_2026_by_booking_gap` and `multi_month_2026_gap_by_mode`.
   - Click **Column tools → Sort by column → `BOOKING_GAP_ORDER`**.
3. **Keep March & May 2026 as explicit gaps:**
   - Do **not** enable continuous date interpolation across `2026-03` or `2026-05`. Use categorical month labels (`2026-01`, `2026-02`, `2026-04`, `2026-06`, `2026-07`, `2026-08`) and note the two missing months in the visual subtitle.

---

## 3. Core DAX Measures (Reconciled to `docs/metric_definitions.md`)

Always aggregate numerator and denominator separately with `DIVIDE` — never average pre-calculated percentages across rows:

```dax
Total Appointments =
SUM ( 'multi_month_2026_by_booking_gap'[Total] )

Total DNAs =
SUM ( 'multi_month_2026_by_booking_gap'[DNA] )

DNA Rate (Known %) =
DIVIDE (
    SUM ( 'multi_month_2026_by_booking_gap'[DNA] ),
    SUM ( 'multi_month_2026_by_booking_gap'[Attended] )
        + SUM ( 'multi_month_2026_by_booking_gap'[DNA] )
)

DNA Rate (All %) =
DIVIDE (
    SUM ( 'multi_month_2026_by_booking_gap'[DNA] ),
    SUM ( 'multi_month_2026_by_booking_gap'[Total] )
)
```

Format both DNA rate measures as **Percentage (`0.00%`)**.

---

## 4. Recommended 3-Page Power BI Layout

| Page | Visuals | Required Annotations |
|---|---|---|
| **1. Executive & Aug 2026 Booking Gap** | 4 KPI cards (`4.42%` primary DNA rate, `28.85M` appts, `1.20M` DNAs, `43.6%` in `2–14 Days`); bar chart of DNA rate by booking gap with `4.42%` reference line; bar chart of DNA share by booking gap | Note `4.15%` secondary (`DNA / All`) context and planned-followup confounder |
| **2. Mode & Staff Context (Aug 2026)** | Multi-line chart of booking-gap DNA rate by `Face-to-Face`, `Telephone`, `Video Conference/Online`; horizontal bar charts for `APPT_MODE` (`80.2%` Face-to-Face share) and `HCP_TYPE` (`66.7%` Other Practice staff share) | Note `Unknown` mode includes admin slots (`44.66%` Unknown status) |
| **3. 6-Month Stability (2026)** | Line chart of national primary (`4.37%–4.55%`) & secondary (`4.09%–4.27%`) rates; multi-line booking-gap overlay across all 6 observed months | Explicit note that March & May 2026 are absent and not interpolated |

Include the **Scope & Limits** note (aggregate counts only, observed associations, planned-followup confounder) and the **one practical GP practice recommendation** (targeted reminder/easy-cancellation SMS pilot for longer-gap Face-to-Face bookings) on Page 1.

---

## 5. Pre-Publish Reconciliation Checklist

Before publishing to Power BI Service (or exporting screenshots to `reports/figures/`), confirm every KPI matches our verified August 2026 baseline:

- [ ] August 2026 Total Appointments = **`28,848,524`**
- [ ] August 2026 Total DNAs = **`1,196,215`**
- [ ] August 2026 Primary DNA Rate (`Known %`) = **`4.42%`**
- [ ] August 2026 Secondary DNA Rate (`All %`) = **`4.15%`**
- [ ] Face-to-Face share of DNAs = **`80.2%`** (`5.81%` known rate)
- [ ] Other Practice staff share of DNAs = **`66.7%`** (`5.55%` known rate)
- [ ] `2 to 7 Days` + `8 to 14 Days` share of DNAs = **`43.6%`**

---

## 6. Streamlit Community Cloud Deployment (Companion Live App)

1. Push the repository to GitHub (`.gitignore` already tracks the 5 compact CSVs in `data/processed/` while excluding all large raw and cleaned CSVs).
2. In Streamlit Community Cloud, select the repository, branch, and set **Main file path** to `app.py`.
3. Dependencies are pinned in `requirements.txt` (`streamlit==1.68.0`, `pandas==3.1.2`).
