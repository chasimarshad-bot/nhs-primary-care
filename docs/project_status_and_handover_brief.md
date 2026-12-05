# Project Status & Handover Brief (For Google Antigravity)

**Last Updated:** 5 December 2026  
**Project Folder:** `C:\Users\chasi\projects\nhs-primary-care`  
**Active Notebook:** `notebooks/01_inspect_aug_2026_crosstab.ipynb`  
**Active Dataset:** `data/raw/Practice_Level_Crosstab_Aug_26.csv`

---

## 1. Data Files to Move into `data/raw/`

Move (or copy) your untouched NHS source files from `C:\Users\chasi\OneDrive\Desktop\NHS primary care` (and Google Drive, where needed) into:
`C:\Users\chasi\projects\nhs-primary-care\data\raw\`

> **Rule:** Never overwrite files in `data/raw/`. Your `.gitignore` already excludes `data/raw/*` so large CSVs will not be pushed to GitHub.

### Priority 1 — Needed Now (Active Analysis & Reference)
- [x] `Practice_Level_Crosstab_Aug_26.csv` (~185 MB — primary file; already copied to `data\raw` per stop note)
- [ ] `GP_Appointment_Publication_Summary_September_2026.xlsx` (official NHS definitions and data-quality notes)
- [ ] `Mapping.csv` (practice-to-PCN / Sub-ICB / ICB / Region lookup)

### Priority 2 — Needed Next (Multi-Month Practice Comparison)
- [ ] `Practice_Level_Crosstab_Jun_26.csv`
- [ ] `Practice_Level_Crosstab_Jul_26.csv`

### Priority 3 — Needed Later (Sub-ICB Trend Files)
*(Do not combine these with practice-level files until schemas and definitions are checked.)*
- [ ] `SUB_ICB_LOCATION_CSV_Apr_24.csv`
- [ ] `SUB_ICB_LOCATION_CSV_Aug_24.csv`
- [ ] `SUB_ICB_LOCATION_CSV_Apr_25.csv`
- [ ] `SUB_ICB_LOCATION_CSV_Apr_26.csv`
- [ ] `SUB_ICB_LOCATION_CSV_Aug_26.csv` *(currently in Google Drive)*

---

## 2. What We Have Done So Far (Verified)

- **Workspace & Repo:** Created folder structure at `C:\Users\chasi\projects\nhs-primary-care` with `.venv` (Python 3.12.8), `README.md`, `.gitignore`, and `data/raw/`.
- **Publication Notes Checked:** Inspected all 24 sheets and data-quality tabs of `GP_Appointment_Publication_Summary_September_2026.xlsx` (published 29 October 2026).
- **August 2026 Practice-Level Inspection (`01_inspect_aug_2026_crosstab.ipynb`):**
  - Confirmed **14 columns** and **990,534 rows** representing **28,848,524 total appointments**.
  - Confirmed **row grain**: each row is an aggregated count (`COUNT_OF_APPOINTMENTS`) for a unique combination of practice, staff type, appointment mode, booking gap, and status.
  - Verified key rule: always **sum `COUNT_OF_APPOINTMENTS`**, never count rows.
- **Verified August 2026 National Status Totals:**
  - **Attended:** `25,859,607`
  - **DNA:** `1,196,215`
  - **Unknown:** `1,792,702` (**6.21%** of all appointments)
  - **National DNA rate (known outcomes only, `DNA / (Attended + DNA)`):** **4.42%**
  - **National DNA rate (all appointments, `DNA / Total`):** **4.15%**
- **First Hypothesis Test (H1 — Pandas `groupby` by `TIME_BETWEEN_BOOK_AND_APPT`):**
  - Confirmed a steady upward gradient at every step of the booking gap:

| Booking Gap | Attended | DNA | Unknown | DNA Rate (Known %) | DNA Rate (All %) | Share of All DNAs (%) |
|---|---:|---:|---:|---:|---:|---:|
| Same Day | 12,130,736 | 216,355 | 644,372 | 1.75% | 1.67% | 18.1% |
| 1 Day | 1,950,106 | 76,588 | 102,265 | 3.78% | 3.60% | 6.4% |
| 2 to 7 Days | 4,341,948 | 275,186 | 239,727 | 5.96% | 5.67% | 23.0% |
| 8  to 14 Days | 3,088,681 | 246,011 | 241,061 | 7.38% | 6.88% | 20.6% |
| 15  to 21 Days | 1,846,347 | 154,627 | 177,978 | 7.73% | 7.10% | 12.9% |
| 22  to 28 Days | 1,242,863 | 107,543 | 140,135 | 7.96% | 7.22% | 9.0% |
| More than 28 Days | 1,240,832 | 119,574 | 243,297 | 8.79% | 7.46% | 10.0% |
| Unknown / Data Issue | 18,094 | 331 | 3,867 | 1.80% | 1.48% | 0.0% |

- **Key Takeaway So Far:** The DNA rate is ~5× higher for `More than 28 Days` (8.79%) than `Same Day` (1.75%), while the **largest volume** of missed appointments sits in `2 to 7 Days` (23.0%) and `8 to 14 Days` (20.6%)—together **43.6%** of all DNAs. `Unknown` status also jumps to **15.2%** in `More than 28 Days` vs. **5.0%** in `Same Day`.

---

## 3. What We Have NOT Done Yet (Backlog)

- [ ] **SQL Cross-Verification (Immediate Next Step):** Run an independent `sqlite3` `SUM(CASE WHEN ...)` query on `Practice_Level_Crosstab_Aug_26.csv` to verify the pandas booking-gap table row for row.
- [ ] **Lock Denominator Decision:** Formally decide between `DNA / All` (matches NHS headline totals) and `DNA / (Attended + DNA)` (sensitivity check) and record in `docs/metric_definitions.md`.
- [ ] **Full Data-Quality Audit & Cleaning:** Check all 14 columns for nulls, duplicates, `.z` suppression markers, and unexpected values; clean double spaces in booking-gap labels (`8  to 14 Days`, `15  to 21 Days`, `22  to 28 Days`); move reusable logic into `src/`.
- [ ] **Secondary EDA Breakdowns:** Analyse DNA rates by `APPT_MODE` (Face-to-Face vs. Telephone vs. Video/Online), `HCP_TYPE` (GP vs. Other Practice Staff), and geography/practice variation using `Mapping.csv`.
- [ ] **Multi-Month Check:** Compare June, July, and August 2026 practice crosstabs (and check Sub-ICB files) to see if the booking-gap pattern is consistent across months.
- [ ] **Charts & Visualisation:** Produce clean, well-labelled charts saved to `reports/figures/`.
- [ ] **Dashboard:** Build an interactive Power BI dashboard or Streamlit app.
- [ ] **Validation Tests (`tests/`):** Add automated checks for row counts, missing columns, negative counts, and total reconciliation.
- [ ] **Final Portfolio Polish:** Findings report, limitations log, AI-verification log, and updated `README.md`.
- [ ] *(Later / Optional)* Supervised AI Agent / Care Companion layer (only after core analytics is complete).

---

## 4. Exact Restart Instruction for Antigravity

**One-Task Card:** Open `notebooks/01_inspect_aug_2026_crosstab.ipynb`, re-run all cells, and run the independent `sqlite3` SQL query to verify that SQL matches the pandas booking-gap DNA table row for row. Do not start cleaning or multi-file merging until this SQL check is confirmed.