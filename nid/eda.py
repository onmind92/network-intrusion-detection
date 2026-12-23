"""Generate a deterministic, aggregate-only training report."""

import hashlib
import json
from pathlib import Path

import pandas as pd

from .data import CATEGORICAL, FEATURES, load_csv

TRAIN = Path("data/raw/UNSW_NB15_training-set.csv")
REPORT = Path("artifacts/train_eda.json")


def distribution(series: pd.Series) -> dict:
    counts = series.value_counts().sort_index()
    return {
        str(key): {"count": int(count), "percent": round(100 * count / len(series), 4)}
        for key, count in counts.items()
    }


def summarize(frame: pd.DataFrame) -> dict:
    features = frame[FEATURES]
    # Group identical inputs even when their record IDs or targets differ.
    groups = frame.groupby(FEATURES, dropna=False, sort=False)
    conflicts = groups[["label", "attack_cat"]].nunique().gt(1).sum()
    numeric = features.drop(columns=CATEGORICAL).describe()
    return {
        "rows": len(frame),
        "predictors": len(FEATURES),
        "binary": distribution(frame["label"]),
        "multiclass": distribution(frame["attack_cat"]),
        "missing": features.isna().sum().to_dict(),
        "distinct_non_null": features.nunique().to_dict(),
        "repeated_rows_beyond_first": len(frame) - groups.ngroups,
        "groups_with_conflicting_targets": conflicts.to_dict(),
        "categorical": {name: distribution(frame[name]) for name in CATEGORICAL},
        "numeric": numeric.astype(object).where(numeric.notna(), None).to_dict(),
    }


def main() -> None:
    frame = load_csv(TRAIN)
    if len(frame) != 175_341:
        raise ValueError(f"Expected 175341 training rows, got {len(frame)}. Check the split.")
    with TRAIN.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    report = {"file": TRAIN.name, "sha256": digest, **summarize(frame)}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"Wrote {REPORT} for {len(frame):,} training rows.")


if __name__ == "__main__":
    main()
