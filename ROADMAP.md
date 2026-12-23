# Research roadmap

## Completed benchmark

- [x] [Audit the training partition](docs/stage-1.md), including repeated
      vectors, inconsistent targets, imbalance and numeric distributions.
- [x] [Specify a protocol](docs/protocol.md) with group-disjoint validation,
      fold-specific preprocessing, class coverage checks and fixed objectives.
- [x] Compare five candidates across the same three folds for both tasks.
      Measure class weighting effects and validation permutation importance.
- [x] Freeze choices, refit on the training partition, exclude overlapping test
      inputs, and measure detection quality, errors by class and CPU performance.
- [x] Provide a local Streamlit dashboard, aggregate outputs, an [English
      report](docs/report.md), automated tests and a [contribution record](docs/contributions.md).

## Remaining research questions

- Would the results transfer to another capture environment with different
  network topology and attack prevalence?
- How much does an ordinary row split change scores relative to grouped
  validation under otherwise identical settings?
- Can a false-alarm budget defined on development data improve the operational
  trade-off? Use fresh evaluation data to assess any subsequent redesign.

## Verification outside the experiment

- [ ] Compare the pinned mirror files with a direct UNSW download when available.
- [ ] Record the author's independent reproduction, review and interpretation.
