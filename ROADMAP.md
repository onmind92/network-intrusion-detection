# Research roadmap

## 1 · Training data audit — implemented and checked locally

- [x] Lock the environment and document acquisition, terms and attribution.
- [x] Validate the prepared CSV schema, IDs and target consistency.
- [x] Profile class balance, missingness, distributions and repeated inputs.
- [x] Run automated tests and repeat the real training analysis.
- [x] Record [findings](docs/stage-1.md) and [contributions](docs/contributions.md).

**Review point.** Confirm the data provenance and proposed validation protocol
with the author before modeling. Compare the mirror with a direct UNSW download
when available. Keep the final test partition sealed.

## 2 · Validation and preprocessing

- [ ] Define the prediction point and review time-dependent aggregate features.
- [ ] Build seeded, group-aware splits inside the training partition. Keep equal
      feature vectors together, verify zero overlap and report per-fold support.
- [ ] Exclude both targets and the ID from both tasks. Fit imputers, encoders,
      scalers and any feature selection on each training fold only.
- [ ] Test unseen categories, leakage protections and deterministic splits.

## 3 · Statistical and machine learning comparisons

- [ ] Specify simple reference predictions, statistical methods and ML models
      for binary and ten-class classification. Use the same folds per task.
- [ ] Compare imbalance strategies within training folds. Select hyperparameters
      and thresholds using validation results only.
- [ ] Report binary precision, recall, F1, PR-AUC and false positive rate.
      For multiclass evaluation include macro-F1, per-class recall, class
      support and confusion matrices. Quantify variation across folds.
- [ ] Measure fit time, inference latency and throughput under recorded hardware
      and batch sizes. Assess feature importance on validation data and discuss
      the effect of correlated predictors.

## 4 · Final evaluation and communication

- [ ] Freeze the protocol, metrics, parameters and thresholds. Refit selected
      pipelines on development data and evaluate once on the untouched test set.
      Report any exact train/test overlap as a limitation without retuning.
- [ ] Display aggregate results in a local Streamlit dashboard.
- [ ] Complete the English research report, limitations, reproducibility guide,
      automated checks and contribution record. Keep source data out of Git.
