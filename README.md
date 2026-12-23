# Network Intrusion Detection Using Machine Learning

[![Tests](https://github.com/onmind92/network-intrusion-detection/actions/workflows/tests.yml/badge.svg)](https://github.com/onmind92/network-intrusion-detection/actions/workflows/tests.yml)

**How well do classifiers recognize attacks when the exact traffic pattern
has never appeared in training?** This offline study compares five approaches
on UNSW-NB15 for binary detection and ten-class identification.

[Research report](docs/report.md) · [Evaluation protocol](docs/protocol.md) ·
[Training data audit](docs/stage-1.md) · [Data and citations](docs/data.md) ·
[Author contributions and AI disclosure](docs/contributions.md)

## Main findings

The training data contained 175,341 records but only 101,040 distinct
42-feature vectors. Grouped validation kept equal vectors together.
We excluded 8,541 of 82,332 test records that matched training inputs before
scoring. **All final scores below refer to the 73,791 retained test records.**

| Task | Validation winner | Mean validation score | Final score | Final accuracy |
| --- | --- | ---: | ---: | ---: |
| Binary · attack F1 | Histogram gradient boosting | 0.9647 | **0.8822** | 86.35% |
| Ten classes · macro-F1 | Class-weighted histogram boosting | 0.6110 | **0.5325** | 70.72% |

The binary detector found 98.55% of attacks but flagged **26.78% of normal
flows**. Class weighting improved multiclass validation macro-F1 and reduced
binary validation F1. The [error analysis](docs/report.md#final-evaluation)
explains why high recall alone does not justify deployment.

## Explore the dashboard

![Streamlit dashboard showing binary test metrics and the grouped validation comparison](docs/dashboard.png)

From the repository root, use [uv](https://docs.astral.sh/uv/) to install the
locked environment. The dashboard reads committed aggregate JSON. It runs
without the dataset, model files or a remote inference service.

```sh
uv sync --locked
uv run --locked pytest -q
uv run --locked streamlit run dashboard.py --server.address=127.0.0.1
```

Choose **Binary** or **Multiclass**. Inspect the validation folds, switch
between confusion counts and row percentages, rank features by permutation
importance, or compare local batch timings.

## Reproduce the experiments

The project pins Python 3.12.16 and locks dependencies. Run on a clean checkout
if you want to preserve the published JSON files unchanged. Timings depend on
hardware and load. Seeds and model settings are in [nid/models.py](nid/models.py).

1. Follow the [data guide](docs/data.md) to obtain the pinned training CSV.
2. Run the training audit and grouped validation.

   ```sh
   uv run --locked python -m nid.eda
   uv run --locked python -m nid.validate
   ```

3. Review `artifacts/train_eda.json` and [results/validation.json](results/validation.json).
   Preserve the [selection protocol](docs/protocol.md).
4. For final reproduction, obtain the pinned test CSV and run

   ```sh
   uv run --locked python -m nid.evaluate
   ```

   The command refits only the validation winners, excludes cross-partition
   matches and writes [results/holdout.json](results/holdout.json).
   The dashboard displays those outputs. Do not select new settings on this
   published test split.

## Verification and scope

[Tests](tests/) cover CSV validation, leakage boundaries, fold-specific
preprocessing, unseen categories, scoring, model selection, consistency of the
published results and Streamlit controls. GitHub Actions uses only small
synthetic fixtures and aggregate outputs. Model training was performed locally.

The benchmark covers completed flows. It cannot establish performance on a
live network or verify when every source counter was computed. See the
[limitations](docs/report.md#limitations-and-conclusion) and [roadmap](ROADMAP.md).

**Dataset credit.** UNSW-NB15 was created by Nour Moustafa and Jill Slay
(MilCIS 2015 and Information Security Journal 2016). See the
[UNSW project page](https://research.unsw.edu.au/projects/unsw-nb15-dataset)
and [required references](docs/data.md#attribution-and-terms). Raw data is
excluded from version control.
