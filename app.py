"""Streamlit app for the NeuroSignal blood gene activity capstone."""
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from samples import GROUP_NAMES, predict_samples, prediction_csv, read_samples

st.set_page_config(page_title="NeuroSignal · Blood gene activity", page_icon=":material/biotech:")
MODEL_PATH = Path(__file__).with_name("neurosignal_model.joblib")
GEO_URL = "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63060"


@st.cache_resource
def load_bundle():
    return joblib.load(MODEL_PATH)


def show_prediction(model, row, recorded=None):
    result = predict_samples(model, row).iloc[0]
    with st.container(border=True):
        if recorded is None:
            st.metric("Predicted study group", result["predicted_group"])
        else:
            prediction, actual = st.columns(2)
            prediction.metric("Predicted study group", result["predicted_group"])
            actual.metric("Recorded study group", GROUP_NAMES[recorded])
        score = float(result["ad_score"])
        st.progress(score, text=f"Alzheimer’s-class score  ·  {score:.3f} of 1")


st.title("NeuroSignal")
st.write("Which study group does a blood sample resemble? This model compares gene activity in "
         "whole blood from the Alzheimer’s and control groups of the AddNeuroMed study.")
st.caption("Educational project. Do not use these predictions for diagnosis or other medical, legal, "
           "financial, employment, or public-safety decisions.")
try:
    bundle = load_bundle()
except FileNotFoundError:
    st.error("The trained model is missing. Put neurosignal_model.joblib beside app.py and restart.")
    st.stop()

model = bundle["model"]
examples = bundle["examples"]
ranges = bundle["ranges"]
probes = list(model.feature_names_in_)
source = st.radio("Sample source", ["Public examples", "Edit a reading", "Upload a CSV"], horizontal=True)

if source in ("Public examples", "Edit a reading"):
    sample_id = st.selectbox("Choose a public study sample", examples.index.tolist())
    sample = examples.loc[[sample_id]].copy()
    if source == "Public examples":
        show_prediction(model, sample, bundle["example_labels"][sample_id])
        st.caption("These four public examples were used in training. Higher scores favor the Alzheimer’s study group.")
    else:
        st.write(f"Start with {sample_id} and change one of its {len(probes)} measured readings. "
                 "A probe measures gene activity. The other readings keep their original values.")
        probe = st.selectbox("Laboratory probe to edit", probes)
        low, high = float(ranges.at[probe, "low"]), float(ranges.at[probe, "high"])
        original = float(sample.at[sample_id, probe])
        st.caption(f"Original reading {original:.4f}. Observed training range {low:.4f} to {high:.4f}.")
        with st.form(f"edit-{sample_id}-{probe}"):
            value = st.number_input("Normalized gene activity", min_value=low, max_value=high,
                                    value=original, step=0.01, format="%.6f")
            submitted = st.form_submit_button("Predict")
        if submitted:
            sample.at[sample_id, probe] = value
            show_prediction(model, sample)
            st.caption("This edited example shows the model’s response to the entered value.")
else:
    st.write(f"Use one row per public research sample. Include the {len(probes)} probe columns from "
             "the example CSV, with numeric gene activity on the study’s normalized measurement scale. "
             "The ILMN headers are laboratory probe IDs. An optional sample_id names each row.")
    st.caption("Use public research examples or de-identified study data. Do not upload patient records.")
    uploaded = st.file_uploader("Choose a CSV of probe measurements", type=["csv"])
    if uploaded is not None:
        try:
            readings = read_samples(uploaded.getvalue(), probes)
            outside = readings.lt(ranges["low"], axis="columns") | readings.gt(ranges["high"], axis="columns")
            all_outside = outside.all(axis=1)
            if all_outside.any():
                first = all_outside[all_outside].index[0]
                raise ValueError(f"Every probe in sample {first} falls outside its observed training range. "
                                 "Check the laboratory scale before scoring.")
            results = predict_samples(model, readings)
        except ValueError as exc:
            st.error(str(exc))
        else:
            flagged = int(outside.any(axis=1).sum())
            if flagged:
                st.warning(f"{flagged} sample(s) have readings outside the training ranges. Interpret those scores with care.")
            st.subheader("Predictions")
            st.dataframe(results, hide_index=True, width="stretch", column_config={
                "sample_id": "Sample ID", "predicted_group": "Predicted study group",
                "ad_score": st.column_config.NumberColumn("Alzheimer’s-class score", format="%.3f"),
            })
            st.caption("Scores range from 0 to 1. A higher score favors the Alzheimer’s study group.")
            st.download_button("Download predictions", prediction_csv(results),
                               file_name="neurosignal_predictions.csv", mime="text/csv", on_click="ignore")

st.download_button("Download example CSV", examples.to_csv(), file_name="example_samples.csv",
                   mime="text/csv", on_click="ignore")
with st.expander("How the model was tested"):
    cv = pd.DataFrame(bundle["cv_results"])
    test = pd.DataFrame(bundle["test_results"])
    st.write(f"Five-fold validation on {bundle['training_count']} training samples compared nine settings. "
             f"The selected logistic regression uses {len(probes)} probes and C={bundle['C']:g}. "
             f"The final test used {bundle['test_count']} separate samples after the settings were fixed.")
    st.write("Balanced accuracy gives the two groups equal weight. AD precision counts correct AD "
             "predictions among all AD predictions. AD recall counts how many actual AD samples the model found.")
    for label, table in (("Five-fold validation", cv), ("Final test", test)):
        st.markdown(f"**{label}**")
        st.dataframe(table.rename_axis("Measure").reset_index(), hide_index=True, width="stretch",
                     column_config={col: st.column_config.NumberColumn(format="%.3f") for col in table})
    st.markdown(f"[Original study and data at NCBI GEO]({GEO_URL})")

st.caption("AI was used for generating code however the code was reviewed by me.")
