# Network Intrusion Detection Using Machine Learning

**Stage 1 · Data validation and exploratory analysis**

How well can statistical methods and machine learning distinguish normal traffic
from attacks on UNSW-NB15? How reliably can they identify individual attack
categories, especially rare ones?

This repository currently audits the training partition. It contains no fitted
models or benchmark scores. Read the [initial findings](docs/stage-1.md),
[research plan](ROADMAP.md) and [contribution record](docs/contributions.md).

## Reproduce the analysis

Run from the repository root with [uv](https://docs.astral.sh/uv/). The project
pins Python 3.12.16 and locks the dependency versions in `uv.lock`.

```sh
uv sync --locked
uv run --locked pytest -q
```

Tests use small synthetic rows created in temporary directories. They run
without the dataset. For real data, follow the [acquisition and citation
instructions](docs/data.md), then run

```sh
uv run --locked python -m nid.eda
```

The command reads only `data/raw/UNSW_NB15_training-set.csv`. It checks the
schema and training size before writing [the local JSON report](#report-contents)
to `artifacts/train_eda.json`. Compare its SHA-256 field with the data guide
before comparing results. Both directories are ignored by Git.

## Report contents

- Source filename, SHA-256 digest, dimensions and target distributions.
- Empty fields, distinct values, categorical frequencies and numeric summaries.
- Repeated feature vectors and groups with conflicting targets.

[Validation](nid/data.py) keeps the 42 candidate features on an explicit list.
Both tasks exclude the row identifier and **both** targets. Binary detection uses
`label` (0 normal, 1 attack). Multiclass detection uses `attack_cat` (Normal and
nine attack categories). [EDA](nid/eda.py) preserves the input rows and fits
no transformations. The final test partition stays outside exploration and
model selection.

## Dataset credit

UNSW-NB15 was created by Nour Moustafa and Jill Slay. See the
[UNSW project page](https://research.unsw.edu.au/projects/unsw-nb15-dataset)
and the [required references](docs/data.md#attribution-and-terms) before reuse.
