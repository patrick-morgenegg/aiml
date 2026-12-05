# Pipeline sketch

From the raw data to monitoring (KETE AI Project Blueprint, item 5 "System sketch").

```
 1 Ingestion      OpenPowerlifting bulk CSV, snapshot 2026-10-10 (commit b55424f4)
        │          notebooks/01_data_extraction_and_cleaning.ipynb · specs 02, 03
        ▼
 2 Preparation    cleaning C01–C13, pseudonymous athlete id, features known after the 2nd attempt
        │          data/processed/deadlift3_attempts.* + metadata.json · specs 04, 05 · data-card.md
        │          2026 meets of the same snapshot → holdout_2026 (81,900 attempts, D-19)
        ▼
 3 Split          2015–2025 by athlete: train 70 % | validation 15 % | test 15 % · spec 06
        ▼
 4 Training       v1: logistic regression, monotone in the planned weight · notebook 02 → model_v1.json
        │          v2: gradient boosting, monotone in the planned weight · notebook 04 (D-19, D-20)
        ▼
 5 Evaluation     model choice and threshold on validation only; baselines, calibration, segments (spec 07)
        │          v1 on the test split once, 2026-10-10 (D-18) · confusion matrix: notebook 03
        │          v1 vs. v2 on the 2026 hold-out (D-20; re-run once for the deployed rounding, D-21)
        ▼
 6 Deployment     v2 exported to app/model/model.json → static HTML/JS app (app/), runs in the
        │          coach's browser, no server (D-16, D-21) · spec 08
        ▼
 7 Use            coach enters the situation, reads the risk curve, decides; overrides and
        │          outcomes go to a local decision log (browser storage, no names, CSV export)
        ▼
 8 Monitoring     per season: failure rate, jumps, precision/recall by sex and age group from shared
                   logs and new OPL snapshots → retrain/recalibrate or withdraw (spec 07, report 6.4)
```
