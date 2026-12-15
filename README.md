# Braking Before the Break: Quantifying Hard-Stop Route-Break Mechanics from 10 Hz Combine Telemetry

Submission codebase and reproducible analytics pipeline for the **NFL Big Data Bowl 2027**.

## Overview

Traditional NFL Scouting Combine evaluation captures straight-line speed (40-yard dash) and suffers from widespread opt-outs in timed agility drills (69.2% of wide receivers skipped the 3-cone drill across 2023-2025). However, 100% of wide receivers (`n = 107`) wear 10 Hz Zebra tracking sensors during position-specific on-field drills (`1,529` of `6,310` total Combine events), with `98` WRs passing Comeback QC (`110/110` reps), `102` passing Curl QC (`104/110` reps), and `97` passing both.

This project defines the **Break Control Index (BCI)**, an equal-weight composite computed from physical-completeness-filtered, within-`(drill_name, draft_year)` z-scored 10 Hz Combine route tracking (`COMEBACK_ROUTE_RIGHT` and `CURL_ROUTE_RIGHT`). Linked to 31,035 regular-season NFL route snaps (`n = 64` WRs with >= 30 separation snaps), BCI boosts Leave-One-Draft-Year-Out cross-validated `R^2` on context-adjusted separation (`sep_oe_v2`) from `0.0387` (anthropometrics + slot rate + draft capital) to `0.2919` (`r = 0.5428, p < 0.0001`; partial `r = +0.4699, p = 0.00023, df = 55`).

## Repository Structure

```text
NFL Big Data Bowl 2027/
├── LICENSE                         # MIT License (Open Source Initiative approved)
├── README.md                       # Setup, pipeline, and reproduction guide
├── .gitignore                      # Excludes raw/processed competition CSVs & caches
├── submission/
│   └── writeup.md                  # Competition submission (< 2,000 words, 8 visuals/tables)
├── notebooks/
│   └── bdb2027_wr_break_control_index.ipynb  # Self-contained Public Kaggle Notebook
├── figures/                        # Publication-quality 300-DPI figures (fig1 - fig5)
├── reports/                        # Audit trails, model statistics, and compliance checks
└── scripts/
    ├── 01_data_audit.py            # Phase 1: Dataset schema, coverage, and opt-out audit
    ├── 02_feasibility_probe.py     # Phase 2a: DL & OL Combine-to-NFL feasibility probe
    ├── 03_feasibility_probe_wr_db.py # Phase 2b: WR & DB Combine-to-NFL feasibility probe
    ├── 04_wr_mechanism_diagnostic.py # Phase 3: Cross-year drift & game route mechanics
    ├── 05_cross_year_stability_audit.py # Phase 3b: Multi-position LODO-CV benchmark
    ├── 06_wr_trajectory_and_robustness_audit.py # Phase 4a: Trajectory & outlier audit
    ├── 07_wr_clean_rep_audit.py    # Phase 4a-bis: Automated physical completeness QC
    ├── 08_build_final_model_and_figures.py # Phase 4b: Final dataset, stats & 5 figures
    ├── 09_build_kaggle_notebook.py # Phase 5: Programmatic Kaggle Notebook builder
    └── 10_audit_submission_package.py # Phase 5: Automated compliance & limit verifier
```

## Environment & Dependencies

- **Python**: 3.10+
- **Core Packages**: `numpy`, `pandas`, `scipy`, `scikit-learn`, `matplotlib`, `pyarrow`

Install dependencies via:

```bash
pip install numpy pandas scipy scikit-learn matplotlib pyarrow
```

## Data Placement & License Compliance

Competition CSV files are governed by **CC BY-NC 4.0** and are excluded from version control via `.gitignore`.
To run locally, extract the 9 Kaggle competition CSV files into:

```text
data/nfl-big-data-bowl-2027/
```

On Kaggle, the [Public Companion Notebook](https://www.kaggle.com/code/daudsibanda/braking-before-the-break-quantifying-hard-stop-ro) (`notebooks/bdb2027_wr_break_control_index.ipynb`) automatically discovers `/kaggle/input` and rebuilds all derived metrics end-to-end from raw CSVs if no processed cache exists.

## Reproducing the Full Analysis

Run the end-to-end local pipeline from the repository root:

```bash
python scripts/04_wr_mechanism_diagnostic.py
python scripts/07_wr_clean_rep_audit.py
python scripts/08_build_final_model_and_figures.py
python scripts/09_build_kaggle_notebook.py
python scripts/10_audit_submission_package.py
```

## License

All original analysis code and documentation are released under the [MIT License](LICENSE). Competition data remains subject to NFL Big Data Bowl 2027 terms (CC BY-NC 4.0).
