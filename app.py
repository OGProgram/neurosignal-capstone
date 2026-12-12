"""Streamlit app for the NeuroSignal blood gene activity capstone."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from samples import GROUP_NAMES, predict_samples, prediction_csv, read_samples

st.set_page_config(page_title="NeuroSignal · Blood gene activity", page_icon=":material/biotech:")
MODEL_PATH = Path(__file__).with_name("neurosignal_model.joblib")
GEO_URL = "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63060"


@st.cache_resource
def load_bundle(file_stamp):
    bundle = joblib.load(MODEL_PATH)
    model = bundle["model"]
    audit = bundle.get("probe_weights")
    step = model.named_steps.get("weights")
    if audit is None or step is None:
        raise ValueError("This release needs the NeuroSignal model with one multiplier per probe.")
    weights = step.func.args[0]
    if (list(audit.index) != list(model.feature_names_in_)
            or not np.array_equal(weights, audit["multiplier"].to_numpy())
            or not np.isfinite(weights).all() or (weights <= 0).any() or (weights == 1).any()
            or np.unique(weights).size != len(model.feature_names_in_)):
        raise ValueError("The fitted probe multipliers and their lookup table do not match.")
    return bundle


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
    return score


st.title("NeuroSignal")
st.caption("Educational project. Do not use these predictions for diagnosis or other medical, legal, "
           "financial, employment, or public-safety decisions.")
try:
    stamp = MODEL_PATH.stat()
    bundle = load_bundle((stamp.st_size, stamp.st_mtime_ns))
except FileNotFoundError:
    st.error("The trained model is missing. Put neurosignal_model.joblib beside app.py and restart.")
    st.stop()
except ValueError as exc:
    st.error(str(exc))
    st.stop()

model = bundle["model"]
examples = bundle["examples"]
ranges = bundle["ranges"]
probes = list(model.feature_names_in_)
audit = bundle["probe_weights"]
amplified = int((audit["multiplier"] > 1).sum())
st.write(f"Each of the {len(probes):,} blood gene-activity probes has its own multiplier. "
         f"The {amplified:,} highest-ranked probes receive weights above 1. "
         f"The other {len(probes)-amplified:,} receive distinct positive weights below 1. "
         "The score predicts the recorded AddNeuroMed study group.")
source = st.radio("Sample source", ["Public examples", "Edit a reading", "Upload a CSV"], horizontal=True)

if source in ("Public examples", "Edit a reading"):
    sample_id = st.selectbox("Choose a public study sample", examples.index.tolist())
    sample = examples.loc[[sample_id]].copy()
    if source == "Public examples":
        show_prediction(model, sample, bundle["example_labels"][sample_id])
        st.caption("These four public examples were used in training. Higher scores favor the Alzheimer’s study group.")
        st.subheader("Readings from this sample")
        ranks_to_show = [1, amplified, amplified + 1, len(probes)]
        preview = audit.loc[audit["training_rank"].isin(ranks_to_show), ["training_rank", "multiplier"]].sort_values("training_rank")
        preview = preview.assign(reading=sample.iloc[0].reindex(preview.index))
        st.dataframe(preview.reset_index()[["probe_id", "reading", "training_rank", "multiplier"]],
                     hide_index=True, width="stretch", column_config={
                         "probe_id": "Probe ID", "training_rank": "Training rank",
                         "reading": st.column_config.NumberColumn("Measured reading", format="%.6f"),
                         "multiplier": st.column_config.NumberColumn("Probe multiplier", format="%.10f"),
                     })
        st.caption(f"These four readings illustrate the weights. The prediction uses all {len(probes):,} readings.")
    else:
        st.write(f"Change one reading for {sample_id}. The other {len(probes)-1:,} readings keep their study values.")
        search = st.text_input("Find a probe by ID", placeholder="For example, ILMN_1652073").strip().upper()
        matches = [probe for probe in probes if search in probe]
        choices = matches[:50]
        if not search and "ILMN_1652073" in ranges.index:
            choices = ["ILMN_1652073"] + [p for p in choices if p != "ILMN_1652073"][:49]
        if choices:
            st.caption(f"Showing {len(choices)} of {len(matches):,} matches. Enter more of the ID to narrow the list.")
            probe = st.selectbox("Laboratory probe to edit", choices)
            low, high = float(ranges.at[probe, "low"]), float(ranges.at[probe, "high"])
            original = float(sample.at[sample_id, probe])
            st.caption(f"Original reading {original:.6f}. Observed training range {low:.6f} to {high:.6f}.")
            st.caption(f"Training rank {int(audit.at[probe,'training_rank']):,} of {len(probes):,}. "
                       f"Probe multiplier {audit.at[probe,'multiplier']:.10f}.")
            if low < high:
                with st.form(f"edit-{sample_id}-{probe}"):
                    value = st.number_input("Normalized gene activity", min_value=low, max_value=high,
                                            value=original, step=0.01, format="%.6f")
                    submitted = st.form_submit_button("Predict")
                if submitted:
                    original_score = float(predict_samples(model, sample).iloc[0]["ad_score"])
                    sample.at[sample_id, probe] = value
                    edited_score = show_prediction(model, sample)
                    st.caption(f"Original score {original_score:.6f}. Edited score {edited_score:.6f}. "
                               f"Change {edited_score-original_score:+.6f}.")
            else:
                st.info("This probe had the same reading in every training sample.")
        else:
            st.info("Enter all or part of an ILMN probe ID from the full-panel CSV.")
else:
    st.write(f"Upload a compatible research dataset with all {len(probes):,} ILMN probe IDs. "
             "Use normalized whole-blood microarray readings on the same scale as GSE63060. "
             "A different study may have different prediction accuracy.")
    st.markdown("- **One sample per row** — name the measurement columns with probe IDs. An optional "
                "`sample_id` column names the samples.\n"
                "- **One probe per row** — name the first column `probe_id` or `ID_REF` and use sample IDs "
                "for the remaining column headers. Extra probes are ignored in either layout.")
    st.caption("The sample downloads below show both layouts. Raw RNA-seq counts and gene symbols alone "
               "are incompatible with this model.")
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
            st.caption(f"Matched all {len(probes):,} required probes for {len(readings):,} sample(s) by ID.")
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

st.download_button("Download example CSV", MODEL_PATH.with_name("example_samples.csv").read_bytes(),
                   file_name="example_samples.csv", mime="text/csv", on_click="ignore")
st.download_button("Download two held-out samples", MODEL_PATH.with_name("heldout_samples.csv").read_bytes(),
                   file_name="heldout_samples.csv", mime="text/csv", on_click="ignore")
st.download_button("Download probe-row example CSV", MODEL_PATH.with_name("heldout_by_probe.csv").read_bytes(),
                   file_name="heldout_by_probe.csv", mime="text/csv", on_click="ignore")
with st.expander("How the model was tested"):
    st.markdown("**Independent blood study**")
    st.write("On 451 UCLA study samples, this model found 105 of 203 recorded Alzheimer’s cases "
             "and correctly recognized 109 of 248 controls. AD precision was 43.0%, AD recall was "
             "51.7% and balanced accuracy was 47.8%.")
    st.write("The laboratory supplied 32,695 of the required probes on a different array. In the "
             "notebook comparison, the 5,628 unavailable readings received their training means. "
             "The public uploader requires all 38,323 measured readings.")
    st.markdown("[Independent dataset at NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE140829) · "
                "[Methods and model comparison](https://github.com/OGProgram/neurosignal-capstone/blob/main/haque_capstone_baseline.ipynb)")
    st.markdown("**Original study results**")
    cv = pd.DataFrame(bundle["cv_results"])
    test = pd.DataFrame(bundle["test_results"])
    name = bundle["model_name"]
    prior = bundle["prior_model_name"]
    st.write(f"The {bundle['training_count']} training people were split into {bundle['outer_folds']} folds "
             f"in each of {bundle['cv_rounds']} rounds. In each round, {bundle['inner_folds']} inner folds "
             f"tested {bundle['logistic_settings']} combinations of curve steepness and regularization for the new model. "
             f"The fitted model uses curve steepness {bundle['curve_power']:g}, C={bundle['C']:g} "
             f"and a {bundle['decision_threshold']:.2f} cutoff.")
    st.write(f"Validation balanced accuracy was {cv.at['Balanced accuracy', prior]:.1%} with the previous "
             f"two-level weights and {cv.at['Balanced accuracy', name]:.1%} with individual weights. "
             f"On the {bundle['test_count']} previously held-out samples, the respective balanced accuracies "
             f"were {test.at['Balanced accuracy', prior]:.1%} and {test.at['Balanced accuracy', name]:.1%}. "
             "These samples come from the same study and were also used to report earlier models.")
    st.write("Balanced accuracy gives the two groups equal weight. AD precision counts correct AD "
             "predictions among all AD predictions. AD recall counts how many actual AD samples the model found.")
    for label, table in (("Repeated validation on the training participants", cv),
                         ("Previously reported held-out group", test)):
        st.markdown(f"**{label}**")
        st.dataframe(table.rename_axis("Measure").reset_index(), hide_index=True, width="stretch",
                     column_config={col: st.column_config.NumberColumn(format="%.3f") for col in table})
    st.markdown(f"[Original study and data at NCBI GEO]({GEO_URL})")
st.download_button("Download all probe weights", MODEL_PATH.with_name("probe_weights.csv").read_bytes(),
                   file_name="probe_weights.csv", mime="text/csv", on_click="ignore")

st.caption("AI was used for generating code however the code was reviewed by me.")
