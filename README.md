# NeuroSignal

**Mohammed Haque · CS 383 Data Science and Machine Learning · York College**

[**Try the live Streamlit app**](https://neurosignal-capstone.streamlit.app/) · [**Open the final notebook**](haque_capstone_baseline.ipynb) · [**App code and trained model**](https://github.com/OGProgram/neurosignal-capstone/tree/streamlit-deploy)

Can blood gene activity help distinguish the Alzheimer’s and control groups in a European study? This project uses [AddNeuroMed laboratory data from NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63060). The notebook follows eight steps from collecting and cleaning the data through comparing models and reporting the results.

## What the model found

Five-fold validation on 199 training samples compared nine logistic regression settings. The selected 200-probe model achieved 83.3% balanced accuracy in validation and 74.1% on the separate 50-sample final test. It identified 25 of 29 Alzheimer’s samples and flagged 8 of 21 controls. The 100-probe model correctly recognized one more control on that test. These results apply to the study groups. This educational demo is unsuitable for medical decisions.

## Try or reproduce it

- **Use it online.** Select a public sample in the app or choose **Edit a reading**, change a value and press **Predict**. You can use the examples without providing any private information.
- **Run the notebook.** Use Python 3.12. Install the notebook packages with `python -m pip install -r requirements-notebook.txt`. Start JupyterLab with `python -m jupyterlab`, open the notebook and choose **Restart Kernel and Run All Cells**. Its first run downloads about 63 MB from the public source.
- **Run the app locally.** [Open the deployment branch](https://github.com/OGProgram/neurosignal-capstone/tree/streamlit-deploy) for `app.py`, the fitted model, the example CSV and local installation instructions.

The earlier course checkpoint is preserved in Git history.

AI was used for generating code however the code was reviewed by me.
