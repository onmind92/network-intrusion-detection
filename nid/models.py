"""Fixed learning pipelines and exact-vector grouped validation."""

from pathlib import Path
import hashlib

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.naive_bayes import BernoulliNB
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

from .data import CATEGORICAL, FEATURES, load_csv

SEED = 42
NUMERIC = [name for name in FEATURES if name not in CATEGORICAL]
MODELS = ["Prior", "Bernoulli NB", "Decision tree", "Boosting", "Balanced boosting"]
TASKS = {"binary": "label", "multiclass": "attack_cat"}
PARTITIONS = {
    "training": (175341, "bec7dd5ec88dc2a0ccc7a07879d338395ed7421750f675fd0339e07dfe0648fa"),
    "testing": (82332, "734fe6642edf758f7c94d7d9149426b49d202fe8e7bf0bef47392489c3c0a559"),
}


def partition(split):
    path = Path(f"data/raw/UNSW_NB15_{split}-set.csv")
    rows, digest = PARTITIONS[split]
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != digest:
            raise ValueError(f"Unexpected {split} file. Check docs/data.md before proceeding.")
    frame = load_csv(path)
    if len(frame) != rows:
        raise ValueError(f"Expected {rows} records in {split}")
    return frame


def group_ids(frame):
    return frame.groupby(FEATURES, dropna=False, sort=False).ngroup().to_numpy()


def grouped_folds(frame):
    groups = group_ids(frame)
    y = frame["attack_cat"].to_numpy()
    splitter = StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=SEED)
    for train, valid in splitter.split(frame, y, groups):
        if np.intersect1d(groups[train], groups[valid]).size:
            raise ValueError("Shared inputs across validation boundary")
        if set(y[train]) != set(y) or set(y[valid]) != set(y):
            raise ValueError("Missing classes in development split")
        yield train, valid


def unseen_mask(train, test):
    ids = group_ids(pd.concat([train[FEATURES], test[FEATURES]], ignore_index=True))
    return ~np.isin(ids[len(train):], ids[:len(train)])


def pipeline(name):
    if name == "Prior":
        return DummyClassifier(strategy="prior")
    if name == "Bernoulli NB":
        estimator = BernoulliNB(binarize=0.0)
    elif name == "Decision tree":
        estimator = DecisionTreeClassifier(max_depth=14, min_samples_leaf=10, random_state=SEED)
    elif name in ("Boosting", "Balanced boosting"):
        estimator = HistGradientBoostingClassifier(
            categorical_features=list(range(len(CATEGORICAL))),
            class_weight="balanced" if name == "Balanced boosting" else None,
            max_iter=60, early_stopping=False, random_state=SEED,
        )
    else:
        raise ValueError(f"Unknown model: {name}")

    if isinstance(estimator, HistGradientBoostingClassifier):
        encoder = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
    else:
        encoder = OneHotEncoder(handle_unknown="ignore")

    categorical = make_pipeline(SimpleImputer(strategy="most_frequent"), encoder)
    numeric = make_pipeline(SimpleImputer(strategy="median"), StandardScaler())
    transform = ColumnTransformer([
        ("categories", categorical, CATEGORICAL),
        ("numbers", numeric, NUMERIC),
    ], sparse_threshold=1.0)
    return make_pipeline(transform, estimator)
