# NeuroSignal

**Mohammed Haque · CS 383 Data Science and Machine Learning · York College**

NeuroSignal combines 38,323 whole-blood gene-activity measurements to predict which AddNeuroMed study group a sample resembles. Each input is a normalized reading for one named ILMN probe. The fitted pipeline stores the scaler and one logistic regression coefficient for each input. Educational project. Do not use predictions for medical, legal, financial, employment, or public-safety decisions. [Original GEO study](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63060)

[Launch the Streamlit app](https://neurosignal-capstone.streamlit.app/) · [Open the notebook](haque_capstone_baseline.ipynb)

## Use the app

- **Public examples** shows four training samples to demonstrate the interface. GSM1539119 displays a score of 0.013, and GSM1539187 displays 0.937.
- **Edit a reading** lets you search any of the 38,323 probe IDs by typing part of its name. Change one value within that probe’s observed training range and press **Predict**. The app displays the original and edited scores to six decimal places.
- **Upload a CSV** accepts one sample per row with all 38,323 numeric probe readings on the GEO study scale. The app matches columns by name and accepts an optional unique `sample_id`. It reports missing columns and flags values outside the training ranges. Use the full-width CSV directly to retain all columns.
- **Download two held-out samples** gives you a ready-to-upload file. The full model scores GSM1539120 at 0.035 (control) and GSM1539186 at 0.678 (AD). Their recorded study groups are control and AD. [Held-out CSV](heldout_samples.csv) · [Four training samples](example_samples.csv)

## Run locally on Windows

From this branch’s project folder in PowerShell, run the following commands with Python 3.12 installed.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local address printed by Streamlit. On macOS or Linux, use `python3.12 -m venv .venv` and `.venv/bin/python` for the installation and launch commands. Streamlit Community Cloud uses this branch, `streamlit-deploy`, with `app.py` as its entry point. [Streamlit deployment documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## Repeat the analysis

Install `requirements-notebook.txt`, open the notebook in JupyterLab and choose **Kernel → Restart Kernel and Run All Cells**. The final cell writes `neurosignal_model.joblib`, `example_samples.csv` and `heldout_samples.csv`. It reloads the saved pipeline and compares its predictions with the notebook scores on all 50 held-out samples.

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

AI was used for generating code however the code was reviewed by me.
