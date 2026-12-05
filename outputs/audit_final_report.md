# Project audit — Phase 2–8

## Executive summary

**NOT READY** for unqualified scientific reporting. Artifact checks confirm the 275-student tables, 25 outer folds and saved prediction arithmetic. A methodological warning remains: Phase 6–8 remove constant and duplicate predictors using all 275 rows before outer CV. This uses no target, but feature selection can see test-fold predictor values. A versioned fold-local rerun is needed to establish whether reported estimates change. Raw event joins and temporal provenance were not independently replayed.

## Inventory and execution

Seven Phase 2–8 notebooks parsed successfully. The actual Phase 3 file is `03_eda_FIXED.ipynb`. All code cells in these seven files have saved execution counts and no saved error outputs. This establishes saved execution evidence, not clean Run All reproducibility. Inventory: 70 files, including 48 prior outputs; SHA-256 values in `audit_file_manifest.csv`. Runtime versions in `audit_environment.json` are the audit environment, not proven historical versions.

## Data and features

Baseline: 275 students, 48 raw predictors, 47 final. Improved: 275 students, **128 raw**, 2 constant, 1 exact duplicate, **125 final**. Controls: 275 students, 6 predictors. **118 is not explained by the current files**; no current raw or final count equals 118. A historical file or misreported count remains possible but unverified. Student IDs match the roster, and Baseline/Improved targets agree row by row. Group counts: {'B': 48, 'P': 39, 'S': 39, 'A': 2}. Full source joins and event ownership: **NOT VERIFIED**.

## Leakage and CV

No direct target/rubric/post-task predictor was found in the saved feature matrices or Phase 4 exclusion code. Full-task behavior supports retrospective prediction only. CV assignments contain 1375 rows, 275 students, five repeats and five folds each. Saved OOF keys align to assignments; inner search is fitted on outer-training rows in the reviewed Phase 7–8 code. Global unsupervised feature removal before CV is a **WARNING**, not a proven target-leakage failure.

## Metrics, reproduction, uncertainty

Row absolute and squared errors were recalculated from saved OOF predictions. `audit_metric_recalculation.csv` separates mean fold MAE/RMSE/R² from pooled OOF metrics; these must not be interchanged. The Phase 6 baseline differences and Phase 7–8 saved reproduction statuses are in `audit_reproduction_checks.csv`; no models were retrained in this audit. Student bootstrap observed deltas independently recalculated from `phase8_student_errors.csv`: [('E5', 'E0', -0.010359185, True), ('E5', 'Dummy', -0.006506187, True), ('E5', 'E7', -0.002675643, True)]. All three saved percentile intervals include zero. Bootstrap draws and interval endpoints were not independently regenerated. Intervals are conditional on selected models and this cohort.

## Claims and decisions

Use the wording in `audit_claim_validation.csv`. Process feature importance does not establish a causal effect or a useful incremental prediction gain. Do not describe this as early prediction. External validation is absent from the repository. Discuss the paper baseline and any change in research question with the supervisor.

## Remediation and reproducibility

1. Keep historical Phase 2–8 notebooks and outputs intact. Create a versioned fold-local preprocessing branch for Phase 6–8, rerun on the *same* outer assignments, compare against historical predictions, and validate before adopting corrected estimates.
2. Independently verify raw joins and timing from original event logs when a stronger provenance claim is required.
3. Reproduce in phase order 2, 3 (`03_eda_FIXED`), 4, 5, 6, 7, 8 in a separate copy; preserve original outputs. Use the listed package versions only as audit-runtime evidence until historical environment is established.

The full evidence tables and issue register are in `outputs/audit_*.csv`.
