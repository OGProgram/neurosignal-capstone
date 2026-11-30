# NeuroSignal capstone baseline

Mohammed Haque · CS 383 Data Science and Machine Learning

Can measurements of gene activity in blood distinguish samples labeled Alzheimer’s disease from controls in the AddNeuroMed study? The notebook starts with the public laboratory file and ends with a comparison of two models. [Open the notebook](haque_capstone_baseline.ipynb)

## Data and results

The source has 329 blood samples and 38,323 probe measurements per sample. The two-group question uses 145 Alzheimer’s samples and 104 controls. It excludes 80 samples labeled mild cognitive impairment. [Study record at NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63060)

Five-fold cross-validation used the 199 training samples. The baseline guessed Alzheimer’s every time, giving it 50.0% balanced accuracy. Logistic regression reached 80.4%, identifying about 80% of the Alzheimer’s group and 81% of controls. These scores describe this study. The 50 reserved samples are set aside for the final evaluation.

## Run the notebook

Use Python 3.12. From the repository folder, run the following commands in your Python environment.

```bash
python -m pip install -r requirements.txt
python -m jupyterlab
```

Open `haque_capstone_baseline.ipynb` and choose **Kernel → Restart Kernel and Run All Cells**. The first run downloads about 63 MB from NCBI into `data/`. Later runs reuse the file. The notebook ends with an AI-assistance disclosure.
