# Data card – `deadlift3_attempts`

Compact data card following the KETE lecture (Data Transparency – Data Cards). Details: specs 02–06,
`data/processed/metadata.json` and the [decision log](decisions.md).

| Field | Content |
|---|---|
| **Name / owner** | `deadlift3_attempts`, schema 1.0.0. Owners: Patrick Morgenegg, Niklas Grün (KETE AI/ML project, HSLU). |
| **Provenance** | OpenPowerlifting bulk CSV, snapshot 2026-10-10, commit `b55424f4`, SHA-256 stored in `metadata.json`. Built by `notebooks/01_data_extraction_and_cleaning.ipynb` (rules C01–C13, spec 03). |
| **Intended use** | Train and evaluate models (v1, v2) that estimate the risk that the 3rd deadlift attempt fails, as decision support for coaches (Third Attempt Planner). Not for rating, selecting or ranking individual athletes. |
| **Population** | Sanctioned full-power (SBD) meets 2015–2025 with recorded 2nd and 3rd deadlift attempts: 879,465 records (one per lifter and meet) of 343,047 athletes. Federations that publish only best lifts are missing (selection bias, report 7.1). |
| **Labels** | `dl3_failed = 1` if the 3rd attempt was judged a no-lift (negative weight in OPL), else 0. 38.7 % positive. Only the last declared 3rd-attempt weight is recorded; judging standards differ between federations. |
| **Features** | Known after the 2nd attempt only (spec 05, report 3.2): 2nd attempt weight and result, planned jump, bodyweight, best squat and bench of the day, previous best competition deadlift, equipment, age group. `sex` is kept for fairness checks only. |
| **Split** | Hash of the pseudonymous athlete id: train 70 % / validation 15 % / test 15 % of athletes (spec 06). Separate time hold-out `holdout_2026`: all 2026 meets of the same snapshot, 81,900 attempts of 65,073 athletes, 39.9 % failed (D-19). |
| **Quality notes** | Cleaning funnel 4,046,411 → 879,465 rows (`metadata.json`). Plausibility bounds, jump cap 25 %, no decreasing attempts, 62,110 duplicate division entries removed. Pound meets are converted by OPL (rounding of a few tenths of a kg). Small groups: Mx, Multi-ply, Unlimited. |
| **Legal / ethics** | Source is Public Domain; attribution: "This project uses data from the OpenPowerlifting project, https://www.openpowerlifting.org." Names and meet names are personal data under the Swiss FADP: they are used only to build the salted pseudonymous `athlete_id` and are dropped before export (data minimisation). No special categories of personal data. |
| **Storage / access / retention** | Raw download and full exports stay on the authors' machines and are not in git (D-10); only `metadata.json` and a 5,000-row sample are versioned. They are deleted after the course has been graded; they can be rebuilt from the public snapshot at any time. |
| **Updates** | Rebuild with a newer snapshot via the notebook (skill `refresh-dataset`). The athlete-hash split keeps earlier test athletes in the test split. |
