import numpy as np
import pytest

from nid.evaluate import winners
from nid.models import MODELS, TASKS
from nid.validate import scores


def test_binary_metrics_and_tie():
    result = scores(
        [0, 0, 1, 1], np.array([[.5, .5], [.1, .9], [.4, .6], [.3, .7]]),
        np.array([0, 1]), True,
    )
    assert result["confusion"] == [[1, 1], [0, 2]]
    assert result["metrics"]["f1"] == pytest.approx(.8)
    assert result["metrics"]["fpr"] == .5
    assert result["metrics"]["recall"] == 1
    assert result["metrics"]["ap"] == pytest.approx((.5 + 2 / 3) / 2)


def test_multiclass_scores_include_unpredicted_class():
    classes = np.array(["A", "B", "C"])
    result = scores(classes, np.eye(3)[[0, 1, 0]], classes, False)
    assert result["per_class"][2]["recall"] == 0
    assert result["metrics"]["macro_f1"] == pytest.approx((2 / 3 + 1) / 3)


def test_selection_cannot_be_overridden():
    selection = {
        task: {
            "primary": "metric", "winner": MODELS[0],
            "candidates": {n: {"summary": {"metric": {"mean": .5}}} for n in MODELS},
        } for task in TASKS
    }
    assert winners(selection)["binary"] == MODELS[0]
    selection["binary"]["winner"] = MODELS[1]
    with pytest.raises(ValueError, match="Selection mismatch"):
        winners(selection)
