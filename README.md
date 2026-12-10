# NeuroSignal

**Mohammed Haque · CS 383 Data Science and Machine Learning · York College**  
**Public demo** — awaiting deployment to Streamlit Community Cloud.

NeuroSignal classifies a research blood sample into one of the AddNeuroMed study’s recorded groups, Alzheimer’s disease (AD) or control. The inputs are the normalized activities of 200 laboratory probes. The app loads the saved classifier and its scaler at startup. Educational project. Do not use these results for medical decisions. [Original public data at NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63060)

## Try the model

- **Public examples** opens with a real prediction. Sample **GSM1539119** should show **Control** and an AD-class score of **0.021**. Sample **GSM1539187** should show **Alzheimer’s** and **0.997**. These examples come from training and demonstrate how the software works.
- **Edit a reading** lets you choose a public sample and a laboratory probe, enter a normalized value in the training range and press **Predict**. The other 199 readings come from the selected sample.
- **Upload a CSV** lets you set every input for one or more samples. Download the example to get the required probe names. Give each row 200 finite numbers on the GSE63060 scale. An optional unique sample_id names the row. The app accepts reordered columns, warns about readings outside the observed training ranges and explains invalid input. **Download predictions** saves the results.

## Run the app on Windows

Extract the package. Open PowerShell in the folder containing app.py and run these commands with Python 3.12 installed.

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m streamlit run app.py

Open the local address printed in the terminal. On macOS or Linux, create the environment with python3.12 and use .venv/bin/python to install the requirements and run Streamlit.

## Publish it yourself

1. Create a public GitHub repository or open your existing capstone repository. Upload the **extracted files** at the top level and commit them to your chosen branch. Include app.py, samples.py, neurosignal_model.joblib, example_samples.csv, requirements.txt, requirements-notebook.txt, the notebook and this README. The included .gitignore allows this specific fitted model. The .streamlit folder only sets the theme.
2. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/). Choose **Create app** and **Yup, I have an app**. Use **OGProgram/neurosignal-capstone**, the **streamlit-deploy** branch and **app.py** as the entry point. The main branch keeps the original course checkpoint.
3. Under **Advanced settings**, choose **Python 3.12**, then deploy. In a signed-out or private browser window, open the resulting URL, try the two example checks above, then change a value under **Edit a reading** and press **Predict**.
4. Add the working public URL near the top of this README and in the notebook’s final section. Submit the public app URL and repository URL. [Official deployment instructions](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## Reproduce the eight-step notebook

From the project folder, install the notebook requirements and start JupyterLab.

    .\.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt
    .\.venv\Scripts\python.exe -m jupyterlab

Open **haque_capstone_baseline.ipynb** and choose **Kernel → Restart Kernel and Run All Cells**. The first run downloads the public GEO file and verifies its checksum. A repeat run uses that file in the data folder. The last code cell exports the fitted model and example CSV, so there is no separate training script to run.

The study file has 329 blood samples and 38,323 probes. The binary question uses 249 samples. Five-fold validation on the 199 training rows compared 25, 100 and 200 probes at each of C = 0.01, 0.1 and 1.0. Each fold selected its own probes. The highest mean balanced accuracy was 83.3% with 200 probes and C = 1.0, compared with 80.4% for the initial 100-probe model and 50.0% for always predicting AD. All settings were fixed before the separate 50-sample evaluation.

| Final test measure | Majority baseline | Initial logistic | Selected logistic |
| --- | ---: | ---: | ---: |
| Balanced accuracy | 50.0% | 76.4% | 74.1% |
| AD precision | 58.0% | 78.1% | 75.8% |
| AD recall | 100.0% | 86.2% | 86.2% |
| Control recall | 0.0% | 66.7% | 61.9% |

The selected model found 25 of 29 AD samples and flagged 8 of 21 controls. Each logistic model identified 25 AD samples. The initial model correctly recognized one additional control. These results concern one European study measured and processed together. Independent validation is needed before applying the approach to a different population.
