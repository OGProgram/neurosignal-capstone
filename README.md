# NeuroSignal

**Mohammed Haque · CS 383 Data Science and Machine Learning · York College**

NeuroSignal uses every one of the 38,323 normalized blood gene-activity probes in AddNeuroMed study GSE63060 to classify samples into the study’s Alzheimer’s and control groups. The target is the recorded study label. This is an educational research demonstration. [Original public data at NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63060)

[Open the live Streamlit app](https://neurosignal-capstone.streamlit.app/) · [Open the eight-step notebook](haque_capstone_baseline.ipynb) · [App, model and full-width CSVs](https://github.com/OGProgram/neurosignal-capstone/tree/streamlit-deploy)

## Model performance

The dataset contains 329 blood samples and 38,323 probes. The recorded Alzheimer’s and control groups supply 249 samples. The split reserves 199 for training and 50 for evaluation. The notebook tests six L2 penalty settings across the same five stratified training folds. The all-probe logistic model selected C = 0.001. It has 38,323 nonzero probe coefficients.

| Measure | Earlier 200-probe logistic | All 38,323 probes |
| --- | ---: | ---: |
| Five-fold balanced accuracy | 83.3% | 71.8% |
| Held-out balanced accuracy | 74.1% | 66.9% |
| Held-out AD precision | 75.8% | 69.4% |
| Held-out AD recall | 86.2% | 86.2% |
| Held-out control recall | 61.9% | 47.6% |
| Held-out RMSE on AD scores | 0.435 | 0.382 |

The two logistic models each found 25 of 29 AD samples. At the 0.50 cutoff, the earlier model flagged 8 of 21 controls and the full-panel model flagged 11. The full-panel model scored 100% balanced accuracy on its fold training rows and 71.8% on validation, suggesting overfitting. The comparison reuses the original study’s 50 held-out samples. An independent cohort would help assess generalization.

## Run the notebook

Use Python 3.12. Install the packages with `python -m pip install -r requirements-notebook.txt` and open JupyterLab. Choose **Kernel → Restart Kernel and Run All Cells**. The first run downloads the public GEO matrix (about 63 MB) and verifies its checksum. The notebook saves the fitted model, four training examples and two held-out examples beside the notebook.

AI was used for generating code however the code was reviewed by me.
