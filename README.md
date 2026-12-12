# NeuroSignal

**Mohammed Haque · CS 383 Data Science and Machine Learning · York College**

[Open the live Streamlit demo](https://neurosignal-capstone.streamlit.app/) · [Eight-step notebook](haque_capstone_baseline.ipynb) · [All 38,323 probe weights](probe_weights.csv)

The classifier predicts the recorded Alzheimer’s disease (AD) or control group in the AddNeuroMed blood study. Each of the 38,323 normalized probe readings has its own positive multiplier. The 200 highest-ranked probes receive distinct multipliers above 1. The remaining 38,123 each have a distinct weight below 1. Ranking uses the training groups’ differences in average readings. The fitted curve has steepness 2 and logistic regularization C = 1. [Original data at NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63060)

Educational project. Do not use these predictions for medical, legal, financial, employment, or public-safety decisions.

## Published model and independent study

The public demo uses one fitted classifier, the original logistic regression with a distinct positive weight for each of its 38,323 probes. On 451 samples in a separate study it found 105 of 203 recorded Alzheimer’s cases and correctly recognized 109 of 248 controls. Balanced accuracy was 47.8%, AD precision was 43.0% and AD recall was 51.7%. The study supplied 32,695 matching probes. Missing measurements received their training means for this research comparison. The public uploader requires the complete panel.

Steps 7 and 8 of the notebook document the cross-study tuning experiment, its independent results and the reason for keeping the original model. [Notebook](haque_capstone_baseline.ipynb) · [Independent data at NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE140829)

## Try the live demo

- **Public examples** opens with GSM1539119. Its score is 0.002. Choose GSM1539187 for a second example at 0.996. The screen shows the recorded group, predicted group and four actual readings with their weights. Every prediction uses the full panel.
- **Edit a reading** lets you find any ILMN probe ID, see its rank and multiplier, and change the reading within its observed training range.
- **Upload a CSV** accepts one or more research samples. In a sample-row file, probe IDs are columns and an optional `sample_id` identifies each row. In a probe-row file, start with `ID_REF` or `probe_id` and give the other columns sample names. The app aligns measurements by probe ID, so order can vary and extra probes can be ignored. In probe-row files, common annotation columns such as `gene_symbol` and `gene_id` are ignored.

External samples need every required ILMN probe and normalized whole-blood microarray readings comparable to GSE63060. Raw counts or gene-symbol-only datasets require compatible measurements before they can be scored. Missing IDs, duplicated required probes and invalid readings are reported. Use public or de-identified research data.

The two sample files contain the same real held-out readings, with different layouts. GSM1539120 receives 0.003 (Control). GSM1539186 receives 0.138 (Control). Their recorded groups were control and AD, respectively. [Samples in rows](heldout_samples.csv) · [Probes in rows](heldout_by_probe.csv) · [Four training examples](example_samples.csv)

## Run locally on Windows

From this branch’s project folder in PowerShell, run the following commands with Python 3.12 installed.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local address printed by Streamlit. On macOS or Linux, use `python3.12 -m venv .venv` and `.venv/bin/python` for the installation and launch commands. Streamlit Community Cloud uses this branch, `streamlit-deploy`, with `app.py` as its entry point. [Streamlit deployment documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## What changed

Each outer validation fold compares the models on the same people. The 199 training participants are repartitioned into five groups for each of two shuffles. Three inner folds select the settings. The new curve search tests nine combinations. Step 7 ranks the probes afresh in each learning fold, draws the final weight curve and shows several real probe ranks and multipliers.

| Measure | 200 probes only | Previous two-level weights | Individual weights |
| --- | ---: | ---: | ---: |
| Validation balanced accuracy | 81.9% | 82.0% | 80.2% |
| Validation AD precision | 86.5% | 86.4% | 85.4% |
| Validation AD recall | 82.4% | 82.8% | 81.1% |
| Held-out balanced accuracy | 74.1% | 75.1% | 75.8% |
| Held-out AD precision | 75.8% | 75.0% | 76.5% |
| Held-out AD recall | 86.2% | 93.1% | 89.7% |
| Held-out score RMSE | 0.435 | 0.404 | 0.411 |

Step 8 uses the same 50 previously held-out people reported in earlier versions. These results do not establish performance in other research cohorts.

## Reproduce the model

Install `requirements-notebook.txt` and run all notebook cells. The first full run downloads about 380 MB. The notebook saves the trained pipeline in `neurosignal_model.joblib`, the full lookup in `probe_weights.csv`, four public training examples and two held-out samples in both CSV orientations. Every weight in the lookup appears alongside its fitted logistic coefficient. Their product is the change in model log-odds for a one-standard-deviation increase in that reading, with the other readings fixed.

AI was used for generating code however the code was reviewed by me.
