# Project Harness: NHS Primary Care — Understanding Missed GP Appointments

**Active Project:** `nhs-primary-care`  
**Local Path:** `C:\Users\chasi\projects\nhs-primary-care`  
**Python Environment:** `.venv` (Python 3.12.8) in VS Code / Jupyter  
**Data Source:** NHS England — *Appointments in General Practice* (Public, Aggregated, Open Government Licence v3.0)

---

## 1. Research Question & Hypotheses
- **Main Question:** Are GP appointments booked further ahead more likely to be missed (Did Not Attend / DNA), and what practical patterns could primary care practices investigate?
- **Working Hypothesis (H1):** Longer booking lead times are associated with a higher missed-appointment (DNA) rate.
- **Null Hypothesis (H0):** There is no difference in missed-appointment rates across booking lead-time groups.
- **Scope Rule:** Exploratory analysis of aggregate NHS data. Patterns and associations only—never claim waiting *causes* non-attendance, and never draw patient-level conclusions.

---

## 2. Repository Structure

    nhs-primary-care/
    ├── README.md
    ├── .gitignore            # Ignores data/raw/*, data/processed/*, .venv/, .env
    ├── data/
    │   ├── raw/              # Untouched NHS source files (NEVER overwrite)
    │   └── processed/        # Cleaned working datasets & local SQLite DB
    ├── notebooks/            # Step-by-step learning & EDA notebooks
    ├── sql/                  # Numbered SQL validation & analysis queries
    ├── src/                  # Reusable Python loading, cleaning & validation scripts
    ├── reports/
    │   └── figures/          # Exported charts
    ├── docs/                 # Project harnesses, data dictionary, decisions & caveats
    └── tests/                # Data-quality & reconciliation tests

---

## 3. Supplied Data Inventory
*Do not combine files until periods, schemas, and definitions are checked.*

- **Practice-level monthly crosstabs:**
  - `Practice_Level_Crosstab_Aug_26.csv` (~185 MB — primary starting file)
  - `Practice_Level_Crosstab_Jul_26.csv`
  - `Practice_Level_Crosstab_Jun_26.csv`
- **Sub-ICB monthly files:**
  - `SUB_ICB_LOCATION_CSV_Apr_24.csv`, `Aug_24`, `Apr_25`, `Apr_26` (plus `Aug_26` in Google Drive)
  - *Note:* Not a complete annual 2024 dataset.
- **Publication summary workbook:**
  - `GP_Appointment_Publication_Summary_September_2026.xlsx` (24 sheets: Title, Official Statistics in Development, PCN Information, Data Quality, Tables 1a–1c, 2a–2d, 3a–3j, 4, 5, 6; published 29 October 2026).
- **Geography lookup:**
  - `Mapping.csv` (practice-to-PCN / Sub-ICB / ICB / Region mapping).

---

## 4. Verified NHS England Data Quality Caveats
(Confirmed directly from the workbook's *Data Quality*, *PCN Information*, and *Official Statistics in Development* sheets)
1. **Official Statistics in Development:** Captures activity recorded in participating GP practice and PCN appointment systems—not total primary care workload.
2. **Do not combine with Online Consultation Submissions:** Separate collection with unknown overlap/double-counting.
3. **Suppression:** Low-quality suppressed cells appear as `".z"`.
4. **Excluded practices:** Inactive/closed practices and practices with `< 1` appointment per registered patient per year are excluded.
5. **`Unknown` appointment status (typically 4–7% monthly):** Mostly appointments left as `Booked` where final status was not updated. NHS sample audits indicate most were likely attended, so NHS England includes them in total appointment counts.
6. **`Unknown` appointment mode:** Currently includes `Not an appointment` slots (e.g., admin/training).
7. **Known text formatting quirk in `Practice_Level_Crosstab_Aug_26.csv`:** Double spaces appear in `8  to 14 Days`, `15  to 21 Days`, and `22  to 28 Days`. Clean deliberately before joining or charting.

---

## 5. Step-by-Step Project Workflow
1. Inspect `Practice_Level_Crosstab_Aug_26.csv` (columns, row count, row meaning, sample rows).
2. Read NHS publication notes and definitions.
3. Inspect data quality before cleaning; keep raw files untouched.
4. Agree and document the DNA rate denominator (`DNA / All` vs. `DNA / (Attended + DNA)`).
5. Test H1 (DNA rate by booking gap) in **pandas** AND cross-verify independently in **SQL (SQLite)**.
6. Explore secondary patterns supported by the data (appointment mode, HCP staff type, practice/ICB variation, multi-month consistency across Jun–Aug 2026).
7. Build reusable cleaning functions (`src/`) and automated validation checks (`tests/`).
8. Create clear charts (`reports/figures/`) and an interactive **Power BI dashboard or Streamlit app**.
9. Write final findings report, limitations, AI-usage/verification log, and polish `README.md`.