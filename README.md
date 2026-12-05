# NHS Primary Care: Understanding Missed GP Appointments

## Project overview
This portfolio project uses publicly available, aggregated NHS England **Appointments in General Practice** data to investigate patterns in missed GP appointments (often reported as Did Not Attend / DNA).

The aim is to develop practical data-analytics skills while answering a real-world primary-care question using Python, pandas, SQL, statistics, visualisation, Power BI and, where useful, AI-assisted workflows.

> **Important:** This is exploratory analysis of aggregated publication data. It is not patient-level data and cannot explain why an individual patient missed an appointment. Findings will be described as patterns or associations, not proof of cause and effect.

## Main research question
**Are appointments booked further ahead more likely to be missed, and what might primary-care practices learn from the patterns in the published data?**

## Working hypothesis
**H1:** Appointments with longer booking lead times may have a higher missed-appointment rate than appointments booked closer to the appointment date.

This is a hypothesis to test, not an established fact. First, we must confirm the NHS definitions of booking lead time, appointment status and the correct denominator for the DNA-rate calculation.

**Null hypothesis (H0):** There is no difference in the missed-appointment rate between the booking lead-time groups being compared.

The precise statistical test and grouping will be selected only after inspecting the data and its definitions.

## What we want to find out
1. How does the missed-appointment rate vary across booking lead-time categories?
2. Do patterns differ by appointment mode, appointment type or healthcare professional category, where the data supports this?
3. Do rates vary between GP practices or geographical areas?
4. Are there differences across the available months or years?
5. Which patterns are consistent, what are the limitations, and what practical questions should practices investigate further?

We will not assume every question can be answered by every file.

## What we hope to gain

### Analytical outputs
- A documented understanding of the dataset and official definitions.
- Reproducible data-quality checks and data preparation.
- SQL queries and Python notebooks to calculate and validate measures.
- Exploratory charts and suitable statistical analysis.
- A Power BI dashboard or equivalent presentation.
- An evidence-based report explaining findings, limitations and cautious recommendations.

### Learning outcomes
- Python fundamentals, pandas and data cleaning.
- SQL querying, aggregation, joins and CTEs.
- Descriptive statistics and appropriate hypothesis testing.
- Data visualisation and dashboard design.
- Reproducible analysis, validation and documentation.
- Responsible AI assistance, with independent verification of important outputs.

## Data currently supplied
These filenames are an initial inventory. Their contents, definitions and suitability still need to be checked.

### Practice-level CSV files
- `Practice_Level_Crosstab_Jun_26.csv`
- `Practice_Level_Crosstab_Jul_26.csv`
- `Practice_Level_Crosstab_Aug_26.csv`

### Sub-ICB-level CSV files
- `SUB_ICB_LOCATION_CSV_Apr_24.csv`
- `SUB_ICB_LOCATION_CSV_Aug_24.csv`
- `SUB_ICB_LOCATION_CSV_Apr_25.csv`
- `SUB_ICB_LOCATION_CSV_Apr_26.csv`

### Other supplied files
- `GP_Appointment_Publication_Summary_September_2026.xlsx`
- `Mapping.csv`

The current inventory includes two months from 2024, one month from 2025 and several months from 2026. It is **not yet a complete 2024 annual dataset**. Do not describe it as a full-year dataset unless the remaining monthly files are located and checked.

## Data and analysis principles
1. Preserve original downloads unchanged in `data/raw/`.
2. Do not combine files until their periods, row meanings, definitions and categories have been checked.
3. Check geography, coverage and comparability before joining or comparing files.
4. Define the DNA rate using the official publication definition and a verified denominator. Document the formula.
5. Check missing values, duplicates, totals, unusual values and definition changes.
6. Do not treat aggregated practice or area data as patient-level evidence.
7. Do not infer that booking lead time causes non-attendance from an observed association.
8. Use public aggregate data only. Never add identifiable or real patient-level health information.
9. Record how AI was used and independently verify important calculations and claims.

## Repository structure

Repository folder name: `nhs-primary-care`.

```text
nhs-primary-care/
├── README.md
├── .gitignore
├── data/
│   ├── raw/             # Original source files; do not commit to Git
│   └── processed/       # Derived working data
├── notebooks/           # Learning and exploratory notebooks
├── sql/                 # SQL queries and validation checks
├── src/                 # Reusable Python code
├── reports/
│   └── figures/          # Exported charts
├── docs/                 # Data dictionary, decisions and notes
└── tests/                # Checks for code and data rules
```

## First milestone
Start with `Practice_Level_Crosstab_Aug_26.csv`.

1. Confirm the file opens and record its size.
2. Inspect column names and a small sample of rows.
3. Count rows and columns.
4. Establish what one row represents.
5. Find the NHS publication notes defining the fields and categories.
6. Write a short data dictionary before calculating rates.

**Do not clean, merge or overwrite the raw file during this first inspection.**

## Project status
- [x] Initial project question and working hypothesis drafted.
- [x] Initial inventory of supplied files recorded.
- [ ] Inspect August 2026 practice-level CSV.
- [ ] Confirm official definitions and DNA-rate calculation.
- [ ] Create first Python notebook and SQL validation query.
- [ ] Complete exploratory analysis.
- [ ] Build dashboard and final report.

## Reproducibility
Python environment, package versions, data-processing commands and database setup will be documented after we choose and verify the working environment. No package installation or database setup is needed for this initial repository structure.

## Source
Primary source: NHS England, **Appointments in General Practice**. As we work, record the exact publication page, reporting period, download date and relevant technical notes in `docs/`.
