"""Regression checks for the public aggregates. No raw records required."""

import json
from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from nid.evaluate import winners
from nid.models import FEATURES, MODELS, PARTITIONS, TASKS

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / "results" / name).read_text(encoding="utf-8"))


def test_published_results():
    cv = read("validation.json")
    holdout = read("holdout.json")
    assert len(cv["fold_support"]) == 3
    assert sum(sum(row.values()) for row in cv["fold_support"]) == PARTITIONS["training"][0]
    assert holdout["retained"] + sum(holdout["excluded"].values()) == PARTITIONS["testing"][0]
    for task in TASKS:
        validation = cv[task]
        result = holdout[task]
        assert result["winner"] == winners(cv)[task]
        assert set(validation["importance"]) == set(FEATURES)
        assert list(validation["candidates"]) == MODELS
        for model in validation["candidates"].values():
            assert len(model["folds"]) == 3
            for key, summary in model["summary"].items():
                values = [row[key] for row in model["folds"]]
                assert np.mean(values) == pytest.approx(summary["mean"])
                assert np.std(values) == pytest.approx(summary["sd"])
        matrix = np.array(result["confusion"])
        assert matrix.sum() == holdout["retained"]
        assert matrix.sum(axis=1).tolist() == [c["support"] for c in result["per_class"]]
        f1 = 2 * matrix.diagonal() / (matrix.sum(axis=0) + matrix.sum(axis=1))
        assert result["metrics"]["macro_f1"] == pytest.approx(f1.mean())
        if task == "binary":
            assert result["metrics"]["f1"] == pytest.approx(f1[1])
        assert result["metrics"]["accuracy"] == pytest.approx(matrix.trace() / matrix.sum())


def test_dashboard():
    app = AppTest.from_file(str(ROOT / "dashboard.py"), default_timeout=45).run()
    assert not app.exception
    assert app.metric[0].label == "Attack F1"
    app.radio[0].set_value("Multiclass").run()
    assert not app.exception
    assert app.metric[0].label == "Macro-F1"
    app.toggle[0].set_value(True)
    app.slider[0].set_value(42).run()
    assert not app.exception
