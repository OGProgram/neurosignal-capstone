# NeuroSignal

**Mohammed Haque · CS 383 Data Science and Machine Learning · York College**

[Open the live Streamlit app](https://neurosignal-capstone.streamlit.app/) · [Open the eight-step notebook](haque_capstone_baseline.ipynb)

NeuroSignal uses all **38,323 blood gene-activity probes** from the AddNeuroMed study to predict its recorded Alzheimer’s disease (AD) or control group. The live logistic regression keeps 200 standardized probes at full scale and multiplies the remaining 38,123 by 0.05 before fitting their coefficients. The final regularization setting is C = 1. [Original dataset at NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63060)

Educational project. Do not use these predictions for medical, legal, financial, employment, or public-safety decisions.

## Use the app

- **Public examples** scores four training samples. GSM1539119 displays 0.006 (control) and GSM1539187 displays 0.994 (AD).
- **Edit a reading** lets you search any probe ID, enter a value inside its training range and press **Predict**. The original and edited scores are shown to six decimal places.
- **Upload a CSV** takes a row per sample and all 38,323 numeric probe columns. The app matches each probe by its name. A supplied `sample_id` must be unique.
- **Download two held-out samples** provides a ready-to-upload CSV. GSM1539120 scores 0.006 (control). GSM1539186 scores 0.263 and is also predicted control. The second sample’s recorded study group is AD, so it demonstrates a false negative. [Held-out samples](heldout_samples.csv) · [Training examples](example_samples.csv)

## Run locally on Windows

From this branch’s project folder in PowerShell, run the following commands with Python 3.12 installed.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local address printed by Streamlit. On macOS or Linux, use `python3.12 -m venv .venv` and `.venv/bin/python` for the installation and launch commands. Streamlit Community Cloud uses this branch, `streamlit-deploy`, with `app.py` as its entry point. [Streamlit deployment documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## Repeat the analysis

Install the packages in `requirements-notebook.txt` and run the notebook top to bottom. Its final code cell saves `neurosignal_model.joblib`, `example_samples.csv` and `heldout_samples.csv`. The notebook reloads the fitted model and checks all 50 held-out scores.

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

AI was used for generating code however the code was reviewed by me.
