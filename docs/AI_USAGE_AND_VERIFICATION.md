# AI Usage & Independent Verification Log

**Project:** NHS Primary Care — Understanding Missed GP Appointments (`2026`)  
**Core Governance Rule:** *AI proposes; the data confirms.* Two AI models agreeing is never proof — every number, schema, cleaning rule, and chart in this repository was independently executed and verified against the source data.

---

## 1. How AI Was Used (Human-in-the-Loop)

AI was used in this project deliberately, openly and in stages — to learn how it can speed up real work, and to document that learning honestly. The aim was to upskill myself, not to hand the analysis to a tool.

**How the project started:** the first idea was a personal finance project, suggested by Muse. I took that same question to Claude — how can I learn on the job, and build something real for my portfolio that uses SQL, pandas and Python together? Claude suggested NHS waiting times, but I had already done a waiting-times project. I then worked with ChatGPT on the next step: how long-term and short-term appointments affect missed appointments at primary-care level. That became this project.

**Stage 1 — framing, with Claude, Gemini and Muse:** I refined the business question and the overall organisation with Claude, Gemini and Muse. That is where the question, the scope rule (associations only, never causation, never individual predictions), and the planned-followup confounder were settled.

**Stage 2 — August baseline, without Antigravity:** the August 2026 summary and the inspection notebook (`notebooks/01_inspect_aug_2026_crosstab.ipynb`) were done without Antigravity. Those August findings are the baseline everything else was checked against.

**Stage 3 — harness, then coding, in Antigravity:** I created a harness with Gemini, Claude and Muse — a master reference (`learning_style_and_master_reference.md`, kept outside this repository) and a project-specific harness (`docs/nhs_primary_care_project_harness.md`) — and fed both to Antigravity as the reference to work from. Antigravity was then directed and prompted step by step. It did the coding — mainly the SQL verification (`sql/01_verify_booking_gap_dna.sql`) — plus the Python scripts (`src/`), pytest checks (`tests/`), figures and Streamlit visuals, and documentation. Every outcome was reviewed against the actual August summary and notebook findings before it was accepted.

**Human-approved decision gates:**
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
