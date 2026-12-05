# AI Usage & Independent Verification Log

**Project:** NHS Primary Care — Understanding Missed GP Appointments (`2026`)  
**Core Governance Rule:** *AI proposes; the data confirms.* Two AI models agreeing is never proof — every number, schema, cleaning rule, and chart in this repository was independently executed and verified against the source data.

---

## 1. How AI Was Used (Human-in-the-Loop)

AI assistance (Google Antigravity) was used under explicit standing instructions — `learning_style_and_master_reference.md` (local workspace instruction file kept outside this repository) and `docs/nhs_primary_care_project_harness.md` (project harness, copied from the local workspace into `docs/`) — to accelerate engineering and documentation while keeping all analytical decisions under human ownership:

- **Brainstorming & planning:** Initial multi-model brainstorming (ChatGPT, Claude, and Gemini) was used to frame the business question, define analytical limits, and identify the planned-followup / review-appointment confounder before hands-on execution in Google Antigravity.
- **Assisted with:** Writing reproducible Python scripts (`src/`), SQL verification queries (`sql/`), automated `pytest` checks (`tests/`), static `matplotlib` figures (`reports/figures/`), interactive `st.echarts_chart` visuals built into Streamlit (`app.py`; `requirements.txt` pins only `streamlit==1.68.0` and `pandas==3.1.2`), and structured documentation (`docs/`, `reports/`, `README.md`).
- **Human-approved decision gates:**
  1. Locking the primary DNA metric (`DNA / (Attended + DNA)`, `4.42%`) and secondary context metric (`DNA / All`, `4.15%`).
  2. Approving exact cleaning rules only **after** a strictly read-only 14-column data-quality audit.
  3. Keeping scope strictly inside the primary business question (no unrequested Supplier/ICB/PCN sprawl).
  4. Reviewing and approving each milestone step by step before moving on.

---

## 2. Analytical Safety & Privacy Guardrails Enforced

1. **No PII / patient-level data:** Uses only public, aggregated NHS England *Appointments in General Practice* publications (Open Government Licence v3.0).
2. **Raw data protection:** All original CSVs in `data/raw/` remained strictly read-only and excluded from Git via `.gitignore`.
3. **No silent cleaning:** Zero rows were dropped, coerced, or imputed. Only explicitly approved transformations were applied (collapsing double spaces in `TIME_BETWEEN_BOOK_AND_APPT`, parsing `APPOINTMENT_MONTH_START_DATE` to ISO `YYYY-MM-DD`, and adding `BOOKING_GAP_ORDER` 1–8), while preserving all `Unknown`, `Unmapped`, and `Unknown / Data Issue` records.
4. **Honest limitations:** Every report, chart caption, and dashboard view explicitly states that monthly aggregate counts show **observed associations only** (not causation, not individual predictions), flags the **planned-followup / review-appointment confounder**, and leaves missing **March and May 2026** months uninterpolated.

---

## 3. Independent Verification Ledger (Executed & Verified)

| # | Verification Step | Script / Artefact | Verified Outcome |
|---:|---|---|---|
| 1 | **SQLite vs. Pandas Reconciliation (Aug 2026)** | `sql/01_verify_booking_gap_dna.sql`, `src/01_verify_aug_2026_sql_vs_pandas.py` | **PASS** — Independent `csv.reader` → in-memory SQLite matched pandas row-for-row across all 8 booking-gap bands (`990,534` rows, `28,848,524` appts, `1,196,215` DNAs, `4.42%` known / `4.15%` all) |
| 2 | **Read-Only 14-Column Quality Audit (Aug 2026)** | `src/02_audit_aug_2026_data_quality.py` | **PASS** — `0` nulls, `0` blanks, `0` exact/grain duplicates, `0` `.z` suppression tokens; identified `394,385` double-space rows in `TIME_BETWEEN_BOOK_AND_APPT` and `200` duplicate `GP_NAME` values |
| 3 | **Cleaned CSV Disk-Reload Check (Aug 2026)** | `src/03_clean_aug_2026_crosstab.py` | **PASS** — Reloaded `data/processed/practice_level_crosstab_aug_26_clean.csv` matched raw row count and all status sums identically with `0` double spaces and `0` nulls |
| 4 | **Mode & Staff Breakdown Reconciliation** | `src/04_eda_aug_2026_mode_and_hcp.py`, `src/08_export_dashboard_summaries.py` | **PASS** — Both `APPT_MODE` and `HCP_TYPE` breakdowns summed identically to `28,848,524` appointments and `1,196,215` DNAs |
| 5 | **6-Month One-at-a-Time Validation (2026)** | `src/06_multi_month_2026_analysis.py` | **PASS** — All 6 available CSVs (`Jan, Feb, Apr, Jun, Jul, Aug 2026`) processed individually; `0` schema mismatches, `0` nulls, `0` suppression hits; monthly booking-gap totals reconciled 100% to national totals |
| 6 | **Automated Validation Suite (`pytest`)** | `tests/test_aug_2026_validation.py` (`7`), `tests/test_multi_month_summaries.py` (`4`) | **PASS** — `11 passed in 4.72s` via `.venv` (`Python 3.12.8`, `pytest 9.2.0`) |
| 7 | **Visual Inspection of All 4 Figures** | `reports/figures/01–04_*.png` | **PASS** — Inspected every exported PNG; fixed minor caption clipping and close line labels on Charts 1 & 3 and re-verified |
| 8 | **Streamlit Runtime, `.gitignore` & Manual Local Verification** | `app.py`, `.gitignore`, VS Code / PowerShell / Chrome | **PASS** — Automated check verified all 3 dashboard views + primary/secondary metric toggle via Streamlit `1.68.0` agent API (`status=ready`, zero console warnings) and `git check-ignore` confirmed only the 5 tiny summary CSVs (~17 KB) are tracked; complemented by manual local verification in VS Code (PowerShell header checks, `pytest -v`, manual Git commits, and live Chrome browser inspection at `http://localhost:8501`) |
