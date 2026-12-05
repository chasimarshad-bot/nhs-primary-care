"""Export compact August 2026 mode and HCP summary CSVs for Streamlit and Power BI.

Reads data/processed/practice_level_crosstab_aug_26_clean.csv once and writes:
  - data/processed/aug_2026_by_mode.csv
  - data/processed/aug_2026_by_hcp.csv

Reconciles totals against the locked August 2026 baseline (28,848,524 appts, 1,196,215 DNAs).
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pandas as pd


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    clean_path = repo_root / "data" / "processed" / "practice_level_crosstab_aug_26_clean.csv"
    out_dir = repo_root / "data" / "processed"

    spec = importlib.util.spec_from_file_location(
        "eda_mod", repo_root / "src" / "04_eda_aug_2026_mode_and_hcp.py"
    )
    assert spec is not None and spec.loader is not None
    eda_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(eda_mod)

    df = pd.read_csv(
        clean_path,
        usecols=["APPT_MODE", "HCP_TYPE", "APPT_STATUS", "COUNT_OF_APPOINTMENTS"],
    )
    by_mode = eda_mod.summarise_by_group(df, "APPT_MODE")
    by_hcp = eda_mod.summarise_by_group(df, "HCP_TYPE")

    assert int(by_mode["Total"].sum()) == 28_848_524
    assert int(by_mode["DNA"].sum()) == 1_196_215
    assert int(by_hcp["Total"].sum()) == 28_848_524
    assert int(by_hcp["DNA"].sum()) == 1_196_215

    mode_path = out_dir / "aug_2026_by_mode.csv"
    hcp_path = out_dir / "aug_2026_by_hcp.csv"
    by_mode.to_csv(mode_path, index=False)
    by_hcp.to_csv(hcp_path, index=False)

    print(f"Saved: {mode_path} ({mode_path.stat().st_size:,} bytes)")
    print(f"Saved: {hcp_path} ({hcp_path.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
