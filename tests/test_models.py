import numpy as np
import pandas as pd
import pytest
from threadpoolctl import threadpool_limits

from nid.models import FEATURES, MODELS, group_ids, grouped_folds, pipeline, unseen_mask


def sample():
    frame = pd.DataFrame(0.0, index=range(120), columns=FEATURES)
    frame["dur"] = np.arange(120) // 2
    frame["proto"], frame["service"], frame["state"] = "tcp", "-", "FIN"
    frame["id"] = frame.index + 1
    frame["label"] = frame["dur"].astype(int) % 2
    frame["attack_cat"] = np.where(frame["label"], "DoS", "Normal")
    return frame


def test_groups_ignore_both_targets_and_id():
    data = sample()
    data.loc[1, ["label", "attack_cat"]] = [1, "DoS"]
    groups = group_ids(data)
    assert groups[0] == groups[1]
    folds = list(grouped_folds(data))
    assert len(folds) == 3
    assert sorted(np.concatenate([v for _, v in folds])) == list(range(len(data)))
    for train, valid in folds:
        assert set(groups[train]).isdisjoint(groups[valid])
    assert unseen_mask(data.iloc[:3], data.iloc[3:6]).tolist() == [False, True, True]


@pytest.mark.parametrize("name", MODELS)
def test_fold_pipeline(name):
    data = sample()
    train = data[FEATURES].iloc[:100].copy()
    valid = data[FEATURES].iloc[100:].copy()
    valid["proto"] = "unseen"
    valid["dur"] = np.nan
    train.loc[0, "dur"] = np.nan
    train.loc[1, "service"] = np.nan
    with threadpool_limits(limits=1):
        model = pipeline(name).fit(train, data["label"].iloc[:100])
        probabilities = model.predict_proba(valid)
    assert np.allclose(probabilities.sum(axis=1), 1)
    if name != "Prior":
        transforms = model[0].named_transformers_
        assert transforms["numbers"][0].statistics_[0] == train["dur"].median()
        assert "unseen" not in transforms["categories"][-1].categories_[0]
