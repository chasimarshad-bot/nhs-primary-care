# Findings Report: Understanding Missed GP Appointments in NHS England (2026)

**Author:** Muhammad Asim Arshad  
**Date:** 5 December 2026  
**Data Source:** NHS England — *Appointments in General Practice* (Public, Aggregated, Open Government Licence v3.0)  
**Scope:** August 2026 detailed baseline (`28,848,524` appointments) + 6-month stability check (`Jan, Feb, Apr, Jun, Jul, Aug 2026`; **March and May 2026 absent and not interpolated**)

---

## 1. Business Question & Executive Summary

> **Business Question:** *Are appointments booked further ahead more likely to be missed, and what could a practice change to reduce that?*

**Short Answer:** **Yes — consistently across every observed month in 2026**, appointments booked further ahead show a markedly higher Did Not Attend (DNA) rate than same-day bookings.

- **Consistent 5× rate gradient:** In August 2026, the primary DNA rate (`DNA / (Attended + DNA)`) rises monotonically from **1.75%** (`Same Day`) to **8.79%** (`More than 28 Days`) against a **4.42%** national baseline (**4.15%** on all appointments). This exact gradient repeats across all 6 observed months (`Same Day` `1.72%–1.81%` vs. `More than 28 Days` `8.49%–9.00%`).
- **Where volume actually sits:** While `More than 28 Days` has the highest *rate*, the largest *volume* of missed appointments sits in **`2 to 7 Days` (23.0%, `275,186` DNAs)** and **`8 to 14 Days` (20.6%, `246,011` DNAs)** — together **43.6%** of all missed appointments in August 2026.
- **Mode & staff concentration:** **Face-to-Face** appointments account for **80.2%** of all DNAs (`5.81%` rate) and climb steepest with booking gap (`2.09% → 9.56%` in August; `~2.1% → ~9.1%–9.8%` across all 6 months). **Telephone** appointments flatten around `4.1%–4.55%` after `8 to 14 Days`. **Other Practice staff** appointments represent **66.7%** of all DNAs (`5.55%` vs. `3.22%` for GPs).
- **Important interpretation limit:** These are **observed aggregate associations**, not proof that waiting causes non-attendance. Longer booking gaps disproportionately include pre-booked routine reviews and planned follow-up clinics, whereas same-day bookings are heavily urgent — a **planned-followup confounder** that aggregate counts cannot separate.

---

## 2. Metric Definitions (Locked)

Full details are documented in [docs/metric_definitions.md](../docs/metric_definitions.md).

| Metric | Formula | Aug 2026 Baseline | Role |
|---|---|---:|---|
| **Primary: DNA Rate (Known Outcomes)** | `DNA / (Attended + DNA) × 100` | **4.42%** | Primary analytical metric (avoids distortion where `Unknown` status rises to `15.2%` in `More than 28 Days` vs. `5.0%` in `Same Day`) |
| **Secondary: DNA Rate (All Appointments)** | `DNA / (Attended + DNA + Unknown) × 100` | **4.15%** | Reported alongside primary to match NHS England headline totals (which include `Unknown`) |

**Row-Grain Rule:** Each row in the crosstab is an aggregated appointment count (`COUNT_OF_APPOINTMENTS`). Every calculation sums `COUNT_OF_APPOINTMENTS` — never counting rows.

---

## 3. Finding 1 — DNA Rate vs. Volume by Booking Gap (August 2026 Baseline)

In August 2026 (`990,534` rows; `28,848,524` total appointments; `1,196,215` DNAs; `1,792,702` Unknown), DNA rates increase at every single step of booking lead time:

| Booking Gap | Attended | DNA | Unknown | Total | DNA Rate (Known %) | DNA Rate (All %) | Share of All DNAs |
|---|---:|---:|---:|---:|---:|---:|---:|
| Same Day | 12,130,736 | 216,355 | 644,372 | 12,991,463 | **1.75%** | 1.67% | 18.1% |
| 1 Day | 1,950,106 | 76,588 | 102,265 | 2,128,959 | **3.78%** | 3.60% | 6.4% |
| 2 to 7 Days | 4,341,948 | 275,186 | 239,727 | 4,856,861 | **5.96%** | 5.67% | **23.0%** |
| 8 to 14 Days | 3,088,681 | 246,011 | 241,061 | 3,575,753 | **7.38%** | 6.88% | **20.6%** |
| 15 to 21 Days | 1,846,347 | 154,627 | 177,978 | 2,178,952 | **7.73%** | 7.10% | 12.9% |
| 22 to 28 Days | 1,242,863 | 107,543 | 140,135 | 1,490,541 | **7.96%** | 7.22% | 9.0% |
| More than 28 Days | 1,240,832 | 119,574 | 243,297 | 1,603,703 | **8.79%** | 7.46% | 10.0% |
| Unknown / Data Issue | 18,094 | 331 | 3,867 | 22,292 | **1.80%** | 1.48% | 0.0% |

![DNA Rate and Volume by Booking Gap (August 2026)](figures/01_dna_rate_and_volume_by_booking_gap.png)

---

## 4. Finding 2 — Concentration by Appointment Mode & Staff Type (August 2026)

| Dimension | Category | Total Appointments | DNAs | Unknown % | DNA Rate (Known %) | DNA Rate (All %) | Share of All DNAs |
|---|---|---:|---:|---:|---:|---:|---:|
| **Mode** | Face-to-Face | 17,278,933 | 959,670 | 4.49% | **5.81%** | 5.55% | **80.2%** |
| **Mode** | Telephone | 6,989,443 | 204,490 | 4.96% | **3.08%** | 2.93% | 17.1% |
| **Mode** | Home Visit | 334,965 | 7,802 | 12.42% | **2.66%** | 2.33% | 0.7% |
| **Mode** | Unknown *(incl. admin slots)* | 710,811 | 8,370 | 44.66% | **2.13%** | 1.18% | 0.7% |
| **Mode** | Video Conference/Online | 3,534,372 | 15,883 | 8.82% | **0.49%** | 0.45% | 1.3% |
| **Staff** | Other Practice staff | 15,315,259 | 797,450 | 6.25% | **5.55%** | 5.21% | **66.7%** |
| **Staff** | GP | 12,827,134 | 389,342 | 5.68% | **3.22%** | 3.04% | 32.5% |
| **Staff** | Unknown | 706,131 | 9,423 | 15.04% | **1.57%** | 1.33% | 0.8% |

![DNA Rate by Appointment Mode and Staff Type (August 2026)](figures/02_dna_rate_by_mode_and_hcp.png)

Splitting the booking-gap curve by appointment mode shows that the overall gradient is **not** uniform across channels:

- **Face-to-Face** climbs sharply from **2.09%** (`Same Day`) to **9.56%** (`More than 28 Days`).
- **Video Conference/Online** starts near zero (**0.33%**) and rises to **6.61%** (`More than 28 Days`).
- **Telephone** rises early (`2.31% → 4.21%` by `8 to 14 Days`) and then plateaus around **4.2%–4.5%**.

![Booking-Gap DNA Rate Gradient by Appointment Mode (August 2026)](figures/03_booking_gap_gradient_by_mode.png)

---

## 5. Finding 3 — 6-Month Stability Check (Jan, Feb, Apr, Jun, Jul, Aug 2026)

To test whether August 2026 was a summer one-off, all 6 available 2026 practice-level CSVs were validated and processed strictly one file at a time. **March 2026 and May 2026 are missing from the supplied files and were left as explicit gaps (never interpolated).**

| Month | Total Appointments | DNAs | Unknown % | DNA Rate (Known %) | DNA Rate (All %) | Same Day (Known %) | More than 28 Days (Known %) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-01 | 32,748,006 | 1,347,785 | 6.33% | **4.39%** | 4.12% | 1.81% | 9.00% |
| 2026-02 | 30,845,608 | 1,273,258 | 6.23% | **4.40%** | 4.13% | 1.77% | 8.49% |
| 2026-04 | 31,004,608 | 1,269,547 | 6.21% | **4.37%** | 4.09% | 1.72% | 8.62% |
| 2026-06 | 33,846,245 | 1,411,178 | 6.21% | **4.45%** | 4.17% | 1.76% | 8.70% |
| 2026-07 | 33,935,300 | 1,447,392 | 6.22% | **4.55%** | 4.27% | 1.79% | 8.93% |
| 2026-08 | 28,848,524 | 1,196,215 | 6.21% | **4.42%** | 4.15% | 1.75% | 8.79% |

- **Mode divergence also repeats every month:** Across all 6 months, Face-to-Face reaches **9.13%–9.84%** in `More than 28 Days`, whereas Telephone stays capped at **4.20%–4.50%**.

![Multi-Month Stability of DNA Rates and Booking-Gap Gradient (Jan–Aug 2026)](figures/04_multi_month_2026_dna_stability.png)

---

## 6. Limitations & Honest Caveats

1. **Aggregate monthly counts only:** These files contain practice-level sums, not patient-level records. They cannot explain *why* an individual patient missed an appointment (illness resolved, transport barriers, work commitments, forgetting, or administrative error) and cannot be used to predict individual patient attendance.
2. **Observed associations only — never causation:** A strong correlation between longer booking gaps and higher DNA rates does not prove that waiting causes non-attendance.
3. **Planned-followup / review-appointment confounder:** Longer booking gaps (`8+ Days`, especially Face-to-Face and Other Practice staff) contain a much higher share of pre-booked routine reviews, chronic-disease monitoring, and planned clinics, whereas `Same Day` bookings are heavily urgent acute demand. The observed gradient reflects both clinical appointment mix and lead time.
4. **Missing calendar months:** **March 2026 and May 2026** are not present in `data/raw/`. No values were interpolated or imputed; findings describe the 6 observed months (`Jan, Feb, Apr, Jun, Jul, Aug 2026`).
5. **NHS England publication caveats:**
   - Classified as *Official Statistics in Development* (captures participating GP/PCN appointment systems, not total primary-care workload).
   - `Unknown` appointment status (`6.21%–6.33%` monthly) mostly reflects slots left as `Booked`; NHS sample audits indicate most were likely attended, which is why both `DNA / (Attended + DNA)` and `DNA / All` are reported.
   - `Unknown` appointment mode (`44.66%` Unknown status in August) currently includes `Not an appointment` / admin slots.
   - Practice names are not unique (`200` duplicate `GP_NAME` values in August 2026); all joins or practice-level groupings must use `GP_CODE`.

---

## 7. Practical Recommendation for GP Practices

**Pilot a targeted reminder + one-tap cancellation/confirmation SMS workflow focused on pre-booked Face-to-Face appointments booked 2+ days ahead:**

- **Where to focus first:** Prioritise **Face-to-Face bookings** (`80.2%` of all DNAs), starting with **`2 to 7 Days` and `8 to 14 Days`** (where **43.6%** of all missed appointments sit by volume) and adding a second reminder closer to the appointment date for **`15+ Days`** bookings (where Face-to-Face DNA rates reach `8.5%–9.8%` across all 6 months).
- **Why this is practical & proportionate:** Rather than messaging every same-day or telephone booking indiscriminately (where DNA rates are already low and flat), targeting longer-gap Face-to-Face slots focuses practice effort on the intersection of highest risk and largest recoverable slot volume — especially routine/planned nurse and HCA clinics (`Other Practice staff`, `66.7%` of DNAs).
- **How to evaluate locally:** Run as a time-boxed practice pilot (e.g., 4–8 weeks) tracking both DNA rate and rebooked-slot recovery before rolling out permanently, since national aggregate data identifies *where* to test an intervention rather than guaranteeing its effect size.

---

## 8. Verification Log & Reproducibility

### Independent Verification Log
| Check | Method | Result |
|---|---|---|
| **SQL vs. Pandas Reconciliation (Aug 2026)** | Independent `csv.reader` → in-memory SQLite (`sql/01_verify_booking_gap_dna.sql`) vs. pandas `groupby` (`src/01_verify_aug_2026_sql_vs_pandas.py`) | **PASS** — exact row-for-row match across all 8 booking-gap groups (`990,534` rows, `28,848,524` appts, `1,196,215` DNAs) |
| **Read-Only Data-Quality Audit (Aug 2026)** | All 14 columns checked for nulls, blanks, duplicates, whitespace, and `.z` suppression (`src/02_audit_aug_2026_data_quality.py`) | **PASS** — `0` nulls, `0` duplicates, `0` `.z` tokens; caught `394,385` double-space rows in `TIME_BETWEEN_BOOK_AND_APPT` and `200` duplicate `GP_NAME`s |
| **Cleaning Reload Check (Aug 2026)** | Reloaded `data/processed/practice_level_crosstab_aug_26_clean.csv` and verified against untouched raw CSV (`src/03_clean_aug_2026_crosstab.py`) | **PASS** — `0` double spaces, `0` nulls, identical row and status totals |
| **6-Month One-at-a-Time Validation** | Validated headers, nulls, suppression markers, and monthly reconciliation across Jan, Feb, Apr, Jun, Jul, Aug 2026 (`src/06_multi_month_2026_analysis.py`) | **PASS** — `0` schema errors, `0` nulls, `0` suppression hits across all 6 months |
| **Automated Test Suite (`pytest`)** | `tests/test_aug_2026_validation.py` (`7` tests) + `tests/test_multi_month_summaries.py` (`4` tests) | **PASS** — `11 passed in 4.72s` |

### Reproducibility Commands (Windows PowerShell, from repo root)
```powershell
# 1. Independent SQLite vs. pandas cross-verification (August 2026)
.\.venv\Scripts\python.exe src\01_verify_aug_2026_sql_vs_pandas.py

# 2. Strictly read-only 14-column data-quality audit (August 2026)
.\.venv\Scripts\python.exe src\02_audit_aug_2026_data_quality.py

# 3. Clean August 2026 crosstab to data/processed/ (data/raw/ untouched)
.\.venv\Scripts\python.exe src\03_clean_aug_2026_crosstab.py

# 4. Secondary EDA by APPT_MODE and HCP_TYPE (August 2026)
.\.venv\Scripts\python.exe src\04_eda_aug_2026_mode_and_hcp.py

# 5. Generate August 2026 figures (Charts 1–3)
.\.venv\Scripts\python.exe src\05_plot_aug_2026_figures.py

# 6. Process all 6 available 2026 CSVs one at a time & save compact summaries
.\.venv\Scripts\python.exe src\06_multi_month_2026_analysis.py

# 7. Generate multi-month stability figure (Chart 4)
.\.venv\Scripts\python.exe src\07_plot_multi_month_stability.py

# 8. Run full automated validation suite (11 tests)
.\.venv\Scripts\python.exe -m pytest -v
```
