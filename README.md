# NeuroSignal

**Mohammed Haque · CS 383 Data Science and Machine Learning · York College**

[Open the live Streamlit app](https://neurosignal-capstone.streamlit.app/) · [Open the eight-step notebook](haque_capstone_baseline.ipynb) · [Streamlit source, trained model and sample files](https://github.com/OGProgram/neurosignal-capstone/tree/streamlit-deploy)

NeuroSignal uses all **38,323 blood gene-activity probes** from the AddNeuroMed study to predict its recorded Alzheimer’s disease (AD) or control group. The live logistic regression keeps 200 standardized probes at full scale and multiplies the remaining 38,123 by 0.05 before fitting their coefficients. The final regularization setting is C = 1. [Original dataset at NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63060)

Educational project. Do not use these predictions for medical, legal, financial, employment, or public-safety decisions.

## Model performance

The notebook fits the model on 199 training participants. Inside each learning fold it reranks the probes and tests three multipliers and five regularization settings. Each setting is chosen in three inner folds and evaluated in an outer fold. The two rounds of five outer folds use the same participants. Step 7 reports that comparison. Step 8 scores the frozen models on the original 50 held-out participants.

| Measure | 200-probe reference | Original full-panel logistic | Weighted full-panel logistic |
| --- | ---: | ---: | ---: |
| Repeated validation balanced accuracy | 81.9% | 74.2% | 82.0% |
| Repeated validation AD precision | 86.5% | 76.9% | 86.4% |
| Repeated validation AD recall | 82.4% | 84.6% | 82.8% |
| Held-out balanced accuracy | 74.1% | 66.9% | 75.1% |
| Held-out AD precision | 75.8% | 69.4% | 75.0% |
| Held-out AD recall | 86.2% | 86.2% | 93.1% |
| Held-out score RMSE | 0.435 | 0.382 | 0.404 |

At the 0.50 cutoff, the weighted model found 27 of 29 recorded AD samples and 12 of 21 controls. It flagged 9 controls and missed 2 AD samples. The original 50 evaluation samples were also used in prior reports. An independent cohort would test transfer to new people.

## Run the notebook

Use Python 3.12. Install the packages with `python -m pip install -r requirements-notebook.txt` and choose **Kernel → Restart Kernel and Run All Cells** in JupyterLab. The first run downloads the public study file (about 63 MB). Later runs use the verified local copy. The notebook exports the weighted model and both demonstration CSVs beside it.

AI was used for generating code however the code was reviewed by me.
