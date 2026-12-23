"""Explore the published aggregate results without loading traffic records."""

import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="UNSW-NB15 · Detection study", layout="wide")
root = Path(__file__).parent / "results"
cv = json.loads((root / "validation.json").read_text(encoding="utf-8"))
test = json.loads((root / "holdout.json").read_text(encoding="utf-8"))
st.html("""
<style>
.block-container {max-width:1220px;padding-top:4.5rem}
[data-testid="stMetric"] {background:white;border:1px solid #dfe7ed;
 border-radius:12px;padding:12px 18px}
.kicker {color:#08766f;font:700 12px monospace;letter-spacing:1.6px}
</style>
<div class="kicker">UNSW-NB15 &nbsp; / &nbsp; OFFLINE BENCHMARK</div>
""")
left, right = st.columns([2, 1], vertical_alignment="center")
left.title("Network intrusion detection")
choice = right.radio("Prediction task", ["Binary", "Multiclass"], horizontal=True)
task = choice.lower()
binary = task == "binary"
validation, final = cv[task], test[task]
primary = validation["primary"]
label = "Attack F1" if binary else "Macro-F1"
m = final["metrics"]
st.caption(
    f"Selected model · {final['winner']} 　|　 {test['retained']:,} of "
    f"{test['test_rows']:,} test rows scored 　|　 "
    f"{sum(test['excluded'].values()):,} rows matched training inputs and were excluded"
)
stats = [(label, m[primary]), ("Accuracy", m["accuracy"])]
if binary:
    stats += [("Attack recall", m["recall"]), ("False positive rate", m["fpr"])]
else:
    stats += [("Lowest class recall", min(c["recall"] for c in final["per_class"])),
              ("Mean class recall", sum(c["recall"] for c in final["per_class"]) / len(final["classes"]))]
for column, (name, value) in zip(st.columns(4), stats):
    column.metric(name, f"{value:.2%}")

comparison, errors, importance, speed = st.tabs(
    ["Model comparison", "Errors by class", "Feature importance", "Runtime"]
)
teal, blue = "#08766f", "#7799b6"
with comparison:
    st.subheader("Validation performance")
    st.caption(f"{label} across three grouped folds · bars show means and points show individual folds")
    rows = []
    for model, candidate in validation["candidates"].items():
        for i, fold in enumerate(candidate["folds"], 1):
            rows.append({"Model": model, "Fold": i, "Score": fold[primary],
                         "Mean": candidate["summary"][primary]["mean"]})
    data = pd.DataFrame(rows)
    order = data.sort_values("Mean", ascending=False)["Model"].unique().tolist()
    base = alt.Chart(data).encode(y=alt.Y("Model:N", sort=order, title=None))
    means = base.transform_filter(alt.datum.Fold == 1)
    bars = means.mark_bar(size=24, cornerRadiusEnd=4).encode(
        x=alt.X("Mean:Q", stack=None, scale=alt.Scale(domain=[0, 1.07]),
                axis=alt.Axis(format=".0%", tickCount=5, orient="top"), title=None),
        color=alt.condition(alt.datum.Model == final["winner"], alt.value(teal), alt.value(blue)),
        tooltip=["Model", alt.Tooltip("Mean:Q", format=".4f")],
    )
    dots = base.mark_circle(size=46, color="#193953", stroke="white", opacity=1).encode(
        x="Score:Q", tooltip=["Model", "Fold", alt.Tooltip("Score:Q", format=".4f")])
    labels = means.mark_text(align="left", dx=10, color="#193953", fontSize=13, fontWeight="bold").encode(
        x="Mean:Q", text=alt.Text("Mean:Q", format=".3f"))
    st.altair_chart((bars + dots + labels).properties(height=235), width="stretch")
    st.caption("Teal marks the highest validation mean. The cards above use only the held-out test data.")
    with st.expander("Fold-level metrics and timings"):
        st.dataframe(pd.DataFrame([
            {"Model": name, "Fold": i, **row}
            for name, result in validation["candidates"].items()
            for i, row in enumerate(result["folds"], 1)
        ]), hide_index=True)

with errors:
    st.subheader("Where predictions went wrong")
    classes = ["Normal", "Attack"] if binary else final["classes"]
    stats = pd.DataFrame(final["per_class"], index=classes)
    st.dataframe(stats.style.format({"precision": "{:.2%}", "recall": "{:.2%}", "f1": "{:.2%}"}),
                 height="content")
    st.markdown("**Confusion matrix** · true classes in rows, predictions in columns")
    matrix = pd.DataFrame(final["confusion"], index=classes, columns=classes)
    if st.toggle("Show percentages within each true class"):
        matrix = matrix.div(matrix.sum(axis=1), axis=0).map(lambda value: f"{value:.1%}")
    st.dataframe(matrix, height="content")
    if binary:
        st.caption(f"Average precision {m['ap']:.4f} · Trapezoidal PR-AUC {m['pr_auc']:.4f}")

with importance:
    st.subheader("Which inputs affected the score?")
    st.caption(f"Mean drop in {label} after three shuffles per feature on 5,000 validation rows. "
               "Correlated inputs may share importance. These effects do not establish causality.")
    n = st.slider("Features to show", 5, 42, 10)
    effects = pd.DataFrame(validation["importance"]).T.nlargest(n, "mean").rename_axis("Feature").reset_index()
    chart = alt.Chart(effects).mark_bar(color=teal, cornerRadiusEnd=3).encode(
        y=alt.Y("Feature:N", sort="-x", title=None), x=alt.X("mean:Q", title="Score decrease"),
        tooltip=["Feature", alt.Tooltip("mean", format=".5f"), alt.Tooltip("sd", format=".5f")])
    st.altair_chart(chart.properties(height=n * 30), width="stretch")

with speed:
    st.subheader("Local CPU benchmark")
    a, b, c = st.columns(3)
    a.metric("Training time", f"{final['fit_s']:.2f} s")
    b.metric("Median batch time", f"{final['batch_ms']:.1f} ms")
    c.metric("Records per second", f"{final['rows_per_s']:,.0f}")
    st.caption(f"Intel Core i5-1334U · four native threads · {final['batch_size']:,} rows per batch · "
               "five measured runs after warm-up · includes preprocessing and excludes disk I/O")

st.divider()
st.caption("UNSW-NB15 · Moustafa & Slay (2015, 2016) · Completed flows only · "
           "[Methods and limitations](https://github.com/onmind92/network-intrusion-detection/blob/main/docs/report.md)")
