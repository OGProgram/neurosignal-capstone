# NeuroSignal

**Mohammed Haque · CS 383 Data Science and Machine Learning · York College**

[Open the live Streamlit demo](https://neurosignal-capstone.streamlit.app/) · [Eight-step notebook](haque_capstone_baseline.ipynb) · [All 38,323 probe weights](probe_weights.csv) · [Deployment files and sample CSVs](https://github.com/OGProgram/neurosignal-capstone/tree/streamlit-deploy)

The classifier predicts the recorded Alzheimer’s disease (AD) or control group in the AddNeuroMed blood study. Each of the 38,323 normalized probe readings has its own positive multiplier. The 200 highest-ranked probes receive distinct multipliers above 1. The remaining 38,123 each have a distinct weight below 1. Ranking uses the training groups’ differences in average readings. The fitted curve has steepness 2 and logistic regularization C = 1. [Original data at NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63060)

Educational project. Do not use these predictions for medical, legal, financial, employment, or public-safety decisions.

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

## Run the capstone

Use Python 3.12 with `python -m pip install -r requirements-notebook.txt` in the project folder. In JupyterLab, choose **Kernel → Restart Kernel and Run All Cells**. The first run downloads the public GEO matrix (about 63 MB) and checks its checksum. Later runs reuse it. The notebook saves the trained pipeline in `neurosignal_model.joblib`, the full lookup in `probe_weights.csv`, four public training examples and two held-out samples in both CSV orientations. Every weight in the lookup appears alongside its fitted logistic coefficient. Their product is the change in model log-odds for a one-standard-deviation increase in that reading, with the other readings fixed.

AI was used for generating code however the code was reviewed by me.
