# NHS Primary Care: Understanding Missed GP Appointments

An evidence-based data analytics portfolio project investigating missed GP appointments (Did Not Attend / DNA) using publicly available, aggregated NHS England **Appointments in General Practice** data (`2026`).

**Live Interactive Dashboard:** [Launch NHS GP Missed Appointments Dashboard (Streamlit Community Cloud)](https://nhs-primary-care-snubaqzxrptdirlzpadpsr.streamlit.app/)

> **Scope & Honesty Guardrail:** This project analyses **public, aggregated monthly publication counts** — not patient-level records. Findings describe **observed patterns and associations only** (never causal proof and never individual-patient predictions). Raw NHS files in `data/raw/` are never modified or committed to Git.

---

## Business Question

**Are appointments booked further ahead more likely to be missed, and what could a practice change to reduce that?**

---

## Headline Verified Findings

Full analysis, caveats, and tables are in [reports/findings_report.md](reports/findings_report.md).

- **Consistent ~5× booking-gap gradient:** Across all 6 observed months in 2026 (`Jan, Feb, Apr, Jun, Jul, Aug`; **Mar & May 2026 absent and not interpolated**), the primary DNA rate (`DNA / (Attended + DNA)`) rises steadily from **`1.72%–1.81%`** (`Same Day`) to **`8.49%–9.00%`** (`More than 28 Days`).
- **Rate vs. volume (August 2026 baseline — `28.85M` appointments, `4.42%` primary / `4.15%` all-appointments):** `More than 28 Days` has the highest *rate* (**8.79%**), while **`2 to 7 Days` (23.0%)** and **`8 to 14 Days` (20.6%)** account for **43.6%** of all missed appointments by *volume*.
- **Channel & staff concentration:** **Face-to-Face** accounts for **80.2%** of all DNAs (`5.81%` rate; climbs `2.09% → 9.56%` with booking gap), while **Telephone** plateaus near `4.2%–4.5%` after `8 to 14 Days`. **Other Practice staff** represent **66.7%** of all DNAs (`5.55%` vs. `3.22%` for GPs).
- **Planned-followup confounder:** Longer booking gaps disproportionately contain pre-booked routine/planned review clinics rather than urgent same-day slots — an important confounder that aggregate counts cannot separate.
- **Practical recommendation:** Pilot a targeted reminder and easy-cancellation SMS workflow focused on **longer-gap Face-to-Face appointments (`2–14 Days` for volume, `15+ Days` for highest risk)** and measure slot recovery locally before scaling.

![Missed-Appointment Rate vs. Volume by Booking Gap (Aug 2026)](reports/figures/01_dna_rate_and_volume_by_booking_gap.png)

---

## Documentation

- [Findings Report](reports/findings_report.md) — full evidence-based findings, embedded charts, limitations, and GP practice recommendation
- [Metric Definitions](docs/metric_definitions.md) — locked primary (`DNA / (Attended + DNA)`) and secondary (`DNA / All`) formulas and NHS caveats
- [Power BI & Deployment Guide](docs/POWERBI_DEPLOYMENT.md) — Power Query, DAX measures, 3-page layout, and Streamlit Cloud deployment steps
- [AI Usage & Verification Log](docs/AI_USAGE_AND_VERIFICATION.md) — human-in-the-loop governance and independent verification ledger

---

## Locked Metrics & Data Quality

- **Primary metric:** `DNA / (Attended + DNA) × 100` (**4.42%** in Aug 2026; `4.37%–4.55%` across all 6 months) — documented in [docs/metric_definitions.md](docs/metric_definitions.md).
- **Secondary context:** `DNA / All × 100` (**4.15%** in Aug 2026; `4.09%–4.27%` across all 6 months) — reported alongside primary to align with NHS England headline totals.
- **Row-grain rule:** Always `SUM(COUNT_OF_APPOINTMENTS)` — never `COUNT(*)`.
- **Independent verification:** August 2026 totals reconciled row-for-row between pandas and an independent `csv.reader` → SQLite pipeline (`sql/01_verify_booking_gap_dna.sql`), plus **11 passing `pytest` checks** (`tests/`).

---

## Repository Structure

```text
nhs-primary-care/
├── README.md
├── .gitignore
├── data/
│   ├── raw/                     # Untouched NHS CSVs (excluded from Git)
│   └── processed/               # Cleaned Aug 2026 CSV + 3 compact multi-month summaries
├── docs/
│   ├── metric_definitions.md    # Locked primary/secondary DNA formulas & caveats
│   ├── POWERBI_DEPLOYMENT.md    # Power BI & Streamlit Cloud deployment guide
│   ├── AI_USAGE_AND_VERIFICATION.md  # Governance & independent verification ledger
│   ├── nhs_primary_care_project_harness.md
│   └── project_status_and_handover_brief.md
├── notebooks/
│   └── 01_inspect_aug_2026_crosstab.ipynb
├── sql/
│   └── 01_verify_booking_gap_dna.sql
├── src/
│   ├── 01_verify_aug_2026_sql_vs_pandas.py
│   ├── 02_audit_aug_2026_data_quality.py
│   ├── 03_clean_aug_2026_crosstab.py
│   ├── 04_eda_aug_2026_mode_and_hcp.py
│   ├── 05_plot_aug_2026_figures.py
│   ├── 06_multi_month_2026_analysis.py
│   └── 07_plot_multi_month_stability.py
├── reports/
│   ├── findings_report.md       # Full evidence-based findings, limits & recommendation
│   └── figures/
│       ├── 01_dna_rate_and_volume_by_booking_gap.png
│       ├── 02_dna_rate_by_mode_and_hcp.png
│       ├── 03_booking_gap_gradient_by_mode.png
│       └── 04_multi_month_2026_dna_stability.png
└── tests/
    ├── test_aug_2026_validation.py
    └── test_multi_month_summaries.py
```

---

## Reproducibility

**Environment:** Windows, Python `3.12.8` (`.venv`), `pandas`, `matplotlib 3.11.2`, `pytest 9.2.0`, built-in `sqlite3`.

Place the NHS England `Practice_Level_Crosstab_*_26.csv` files (`Jan, Feb, Apr, Jun, Jul, Aug 2026`) in `data/raw/`, then run from the repository root:

```powershell
# Verify August 2026 baseline (SQLite vs. pandas) & audit all 14 columns
.\.venv\Scripts\python.exe src\01_verify_aug_2026_sql_vs_pandas.py
.\.venv\Scripts\python.exe src\02_audit_aug_2026_data_quality.py

# Clean August 2026 data, run mode/HCP EDA, and generate Charts 1–3
.\.venv\Scripts\python.exe src\03_clean_aug_2026_crosstab.py
.\.venv\Scripts\python.exe src\04_eda_aug_2026_mode_and_hcp.py
.\.venv\Scripts\python.exe src\05_plot_aug_2026_figures.py

# Run 6-month one-at-a-time analysis & generate Chart 4
.\.venv\Scripts\python.exe src\06_multi_month_2026_analysis.py
.\.venv\Scripts\python.exe src\07_plot_multi_month_stability.py

# Run automated validation suite (11 tests)
.\.venv\Scripts\python.exe -m pytest -v
```

---

## Project Status

- [x] Inspect August 2026 practice-level CSV and NHS England publication notes
- [x] Lock primary (`DNA / (Attended + DNA)`) and secondary (`DNA / All`) metric definitions
- [x] Independent SQLite vs. pandas cross-verification (`PASS`)
- [x] Read-only 14-column data-quality audit & reusable cleaning script (`src/`)
- [x] Secondary EDA by appointment mode and staff type (`APPT_MODE`, `HCP_TYPE`)
- [x] 6-month one-at-a-time stability check (`Jan, Feb, Apr, Jun, Jul, Aug 2026`)
- [x] 4 verified figures (`reports/figures/`) and 11 automated `pytest` checks (`tests/`)
- [x] Final findings report (`reports/findings_report.md`) and polished `README.md`
- [x] Interactive Streamlit dashboard (`app.py`) deployed on [Streamlit Community Cloud](https://nhs-primary-care-snubaqzxrptdirlzpadpsr.streamlit.app/)
- [ ] Optional next step: Power BI Desktop report (setup guide in `docs/POWERBI_DEPLOYMENT.md`)

---

## Source & Licence

Primary source: NHS England, **Appointments in General Practice** (Open Government Licence v3.0). Public aggregate statistics only; no patient-identifiable data (PII) is used anywhere in this repository.
