"""Evaluate the frozen winners once on previously unseen test vectors."""

import json
from statistics import median
from time import perf_counter

from threadpoolctl import threadpool_limits

from .models import FEATURES, MODELS, TASKS, partition, unseen_mask
from .validate import RESULTS, SELECTION, fit, save, scores


def winners(selection):
    chosen = {}
    for task in TASKS:
        result = selection[task]
        key = result["primary"]
        name = max(MODELS, key=lambda n: result["candidates"][n]["summary"][key]["mean"])
        if name != result["winner"]:
            raise ValueError(f"Selection mismatch for {task}")
        chosen[task] = name
    return chosen


def benchmark(model, batch):
    model.predict_proba(batch)
    times = []
    for _ in range(5):
        start = perf_counter()
        model.predict_proba(batch)
        times.append(perf_counter() - start)
    seconds = median(times)
    return {
        "batch_size": len(batch), "batch_ms": 1000 * seconds,
        "rows_per_s": len(batch) / seconds,
    }


def evaluate(train, test, chosen):
    keep = unseen_mask(train, test)
    retained = test.loc[keep]
    if set(retained["attack_cat"]) != set(train["attack_cat"]):
        raise ValueError("Check class coverage after excluding overlap")
    output = {
        "test_rows": len(test), "retained": len(retained),
        "excluded": test.loc[~keep, "attack_cat"].value_counts().sort_index().to_dict(),
    }
    x = retained[FEATURES]
    for task, target in TASKS.items():
        name = chosen[task]
        model, seconds = fit(name, train[FEATURES], train[target].to_numpy())
        probabilities = model.predict_proba(x)
        output[task] = {
            "winner": name, "fit_s": seconds,
            **benchmark(model, x.iloc[:4096]),
            **scores(retained[target].to_numpy(), probabilities, model.classes_, task == "binary"),
        }
        print(task, name, output[task]["metrics"], flush=True)
    return output


def main():
    chosen = winners(json.loads(SELECTION.read_text(encoding="utf-8")))
    with threadpool_limits(limits=4):
        result = evaluate(partition("training"), partition("testing"), chosen)
    save(RESULTS / "holdout.json", result)


if __name__ == "__main__":
    main()
