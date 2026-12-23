"""Compare fixed candidates on development folds only."""

import json
from pathlib import Path
from time import perf_counter

import numpy as np
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    auc, average_precision_score, confusion_matrix, precision_recall_curve,
    precision_recall_fscore_support,
)
from sklearn.model_selection import train_test_split
from threadpoolctl import threadpool_limits

from .models import FEATURES, MODELS, SEED, TASKS, grouped_folds, partition, pipeline

RESULTS = Path("results")
SELECTION = RESULTS / "validation.json"


def scores(y, probabilities, classes, binary):
    predictions = classes[probabilities.argmax(axis=1)]
    matrix = confusion_matrix(y, predictions, labels=classes)
    p, r, f, support = precision_recall_fscore_support(
        y, predictions, labels=classes, average=None, zero_division=0
    )
    metrics = {"macro_f1": float(f.mean()), "accuracy": float(np.trace(matrix) / len(y))}
    if binary:
        precision, recall, _ = precision_recall_curve(y, probabilities[:, 1])
        metrics.update(
            f1=float(f[1]), precision=float(p[1]), recall=float(r[1]),
            fpr=float(1 - r[0]), ap=float(average_precision_score(y, probabilities[:, 1])),
            pr_auc=float(auc(recall, precision)),
        )
    return {
        "metrics": metrics,
        "classes": [str(c) for c in classes],
        "confusion": matrix.tolist(),
        "per_class": [
            dict(precision=float(a), recall=float(b), f1=float(c), support=int(n))
            for a, b, c, n in zip(p, r, f, support)
        ],
    }


def fit(name, x, y):
    model = pipeline(name)
    start = perf_counter()
    model.fit(x, y)
    return model, perf_counter() - start


def compare(x, y, folds, binary):
    primary = "f1" if binary else "macro_f1"
    candidates = {}
    for name in MODELS:
        runs = []
        for train, valid in folds:
            model, seconds = fit(name, x.iloc[train], y[train])
            batch = x.iloc[valid]
            start = perf_counter()
            prob = model.predict_proba(batch)
            elapsed = perf_counter() - start
            result = scores(y[valid], prob, model.classes_, binary)
            runs.append({**result["metrics"], "fit_s": seconds, "predict_s": elapsed})
        summary = {}
        for key in runs[0]:
            values = [run[key] for run in runs]
            summary[key] = {"mean": float(np.mean(values)), "sd": float(np.std(values))}
        candidates[name] = {"folds": runs, "summary": summary}
        print(name, primary, summary[primary], flush=True)

    winner = max(MODELS, key=lambda name: candidates[name]["summary"][primary]["mean"])
    train, valid = folds[0]
    _, sample = train_test_split(valid, test_size=5000, stratify=y[valid], random_state=SEED)
    model, _ = fit(winner, x.iloc[train], y[train])
    imp = permutation_importance(
        model, x.iloc[sample], y[sample], scoring="f1" if binary else "f1_macro",
        n_repeats=3, random_state=SEED,
    )
    return {
        "primary": primary, "winner": winner, "candidates": candidates,
        "importance": {
            name: {"mean": float(mean), "sd": float(sd)}
            for name, mean, sd in zip(FEATURES, imp.importances_mean, imp.importances_std)
        },
    }


def save(path, result):
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def main():
    frame = partition("training")
    folds = list(grouped_folds(frame))
    results = {"fold_support": [
        frame.iloc[valid]["attack_cat"].value_counts().sort_index().to_dict()
        for _, valid in folds
    ]}
    with threadpool_limits(limits=4):
        for task, target in TASKS.items():
            print(task, flush=True)
            results[task] = compare(
                frame[FEATURES], frame[target].to_numpy(), folds, task == "binary"
            )
    save(SELECTION, results)


if __name__ == "__main__":
    main()
