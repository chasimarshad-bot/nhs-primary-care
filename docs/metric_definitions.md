# Metric Definitions: NHS Primary Care — Missed GP Appointments

**Status:** Locked (approved 5 December 2026)  
**Verified Baseline:** August 2026 (`data/raw/Practice_Level_Crosstab_Aug_26.csv` — `990,534` rows, `28,848,524` total appointments; verified row-for-row across pandas and SQLite).

---

## 1. Core Row-Grain Rule
- Each row in the practice-level crosstab represents an **aggregated count** (`COUNT_OF_APPOINTMENTS`) for a specific combination of practice, staff type, appointment mode, national category, booking gap, and status.
- **Mandatory Rule:** Always `SUM(COUNT_OF_APPOINTMENTS)`. Never use `COUNT(*)` or `value_counts()` to measure appointment volumes.

---

## 2. Primary Metric — DNA Rate (Known Outcomes)
- **Formula:**
  $$\text{DNA Rate (Known \%)} = \frac{\text{DNA}}{\text{Attended} + \text{DNA}} \times 100$$
- **August 2026 National Baseline:** `1,196,215 / (25,859,607 + 1,196,215) = 4.42%`
- **Why this is primary:** Measures missed-appointment risk among appointments with a confirmed final outcome (`Attended` or `DNA`). This avoids artificially depressing the rate in longer booking gaps where `Unknown` status rises sharply (`15.2%` of appointments in `More than 28 Days` vs. `5.0%` in `Same Day`).

---

## 3. Secondary Context Metric — DNA Rate (All Appointments)
- **Formula:**
  $$\text{DNA Rate (All \%)} = \frac{\text{DNA}}{\text{Attended} + \text{DNA} + \text{Unknown}} \times 100$$
- **August 2026 National Baseline:** `1,196,215 / 28,848,524 = 4.15%`
- **Why reported alongside primary:** Matches NHS England's published headline totals, which include `Unknown` appointments (typically `4–7%` monthly; `6.21%` in August 2026) because NHS sample audits indicate most `Unknown` appointments were left as `Booked` and were likely attended.

---

## 4. Reporting & Interpretation Guardrails
- Always display **both** metrics (or note the secondary `DNA / All` baseline clearly) in tables, charts, and decision briefs.
- Always state the `Unknown` appointment share when comparing booking gaps or practices.
- **No causal claims:** Aggregate NHS data supports observed patterns and associations only — never claim waiting time *causes* non-attendance or infer individual patient behaviour.
