# Audit remediation and validation

## Feature filtering

The train-only filter was fitted inside the Ridge Pipeline and GridSearchCV on the same 25 outer assignments, inner 5-fold KFold, alpha grid and target. Historical versus fold-safe values are in `remediation_fold_comparison.csv`. Maximum absolute MAE difference: 2.2204460492503131e-16; maximum absolute prediction difference: 1.7763568394002505e-15. No prediction changed beyond 1e-10. E0/E5/E7 retained 47/88/125 columns on every outer fold. Changed best alpha selections: 0. Fold-safe ranking: ['E5', 'E7', 'Dummy', 'E0']. E5 remains best among E0/E5/E7. No numerical impact from global filtering was detected for these three configurations. This does not validate the other five Phase 7 configurations.

Full Phase 7 rerun: Not triggered by this three-configuration check; full eight-configuration validation remains outstanding if adopting a fully fold-safe Phase 7 result set. Phase 8 permutation and bootstrap need recalculation only if corrected predictions or fitted models change, or a full validated result set is adopted; historical Phase 8 artifacts remain historical.

## Raw provenance

All 7542124 trace rows were streamed from the two source workbooks. Process count/ratio discrepancies: 0; dialogue count discrepancies: 0; annotation count discrepancies: 0; target discrepancies: 0. Cross-file exact-row fingerprints matched 0 rows. IDs outside roster: {}. Invalid trace timestamps: 0. See `remediation_raw_provenance_checks.csv` for status and evidence.

Sequence event ordering/counts were independently replayed for all 7542124 timestamped, labeled events, including 339231 equal-timestamp adjacent pairs; 11275 saved feature cells checked and 0 mismatches. The event order uses source row ordinal as tie-breaker. A row-level `user_id` cannot independently prove semantic ownership of an event. The proposal workbook lacks a completion timestamp, so events after submission and temporal leakage cannot be established or excluded. Full-task retrospective prediction remains the supported framing.

## Reproducibility and decision

Current package versions, notebook hashes and historical artifact preservation are in `remediation_environment.json`. The fold-safe check ran in the current environment. A clean Phase 2-8 Run All was not performed, so full clean reproducibility is **NOT VERIFIED**. The historical Phase 2-9 notebooks, raw data and Phase 4-8 outputs were not modified.

**Project status: NOT READY.** The remaining source identity and completion-time checks prevent an automatic upgrade. Corrective steps: obtain a documented task completion timestamp and an independent identity source if available; run an isolated full Phase 2-8 reproduction before asserting clean reproducibility. The historical 118-predictor claim remains unresolved against the current 128 raw/125 final file.
