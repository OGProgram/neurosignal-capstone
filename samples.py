"""Read a measurement CSV and apply the fitted NeuroSignal model."""
# AI was used for generating code however the code was reviewed by me.

import csv
from io import BytesIO, TextIOWrapper

import numpy as np
import pandas as pd


GROUP_NAMES = {0: "Control", 1: "Alzheimer’s"}


def read_samples(content, probe_names):
    """Read only the model's probes and put them in its training order."""
    try:
        with TextIOWrapper(BytesIO(content), encoding="utf-8-sig", newline="") as text:
            return _read_rows(csv.reader(text, strict=True), list(probe_names))
    except UnicodeDecodeError as exc:
        raise ValueError("Save the CSV with UTF-8 encoding and try again.") from exc
    except csv.Error as exc:
        raise ValueError("The CSV has a formatting error. Check the commas and quotation marks.") from exc


def _read_rows(reader, probe_names):
    header = next(reader, None)
    if not header:
        raise ValueError("The CSV is empty. Start with the example CSV below.")
    columns = {name.strip(): i for i, name in enumerate(header)}
    if len(columns) != len(header):
        raise ValueError("Two columns share a name. Give each column a unique header.")
    missing = [name for name in probe_names if name not in columns]
    if missing:
        preview = ", ".join(missing[:3])
        raise ValueError(f"Missing {len(missing):,} of {len(probe_names):,} required probe columns, "
                         f"including {preview}. Use the full-panel example CSV or the held-out sample CSV.")

    positions = [columns[name] for name in probe_names]
    id_position = columns.get("sample_id")
    samples = {}
    for row_number, row in enumerate(reader, start=2):
        if not row:
            continue
        if len(row) != len(header):
            raise ValueError(f"Row {row_number} has {len(row)} fields. The header has {len(header)}.")
        sample_id = row[id_position].strip() if id_position is not None else f"Sample {len(samples) + 1}"
        if not sample_id or sample_id in samples:
            raise ValueError(f"Use a distinct, nonempty sample_id in row {row_number}.")
        values = [row[i] for i in positions]
        try:
            readings = np.asarray(values, dtype=float)
        except ValueError:
            # Recover the exact probe name so a visitor can fix the file.
            readings = pd.to_numeric(pd.Series(values), errors="coerce").to_numpy(dtype=float)
        invalid = np.flatnonzero(~np.isfinite(readings))
        if len(invalid):
            probe = probe_names[invalid[0]]
            raise ValueError(f"Row {row_number} needs a finite number in column {probe}.")
        samples[sample_id] = readings
    if not samples:
        raise ValueError("Add at least one row of measurements below the column names.")

    return pd.DataFrame(np.stack(list(samples.values())), index=list(samples),
                        columns=probe_names).rename_axis("sample_id")


def predict_samples(model, measurements):
    """Return one study-group prediction and Alzheimer's-class score per sample."""
    readings = measurements.loc[:, model.feature_names_in_]
    ad_position = list(model.classes_).index(1)
    try:
        with np.errstate(over="raise", invalid="raise"):
            probabilities = model.predict_proba(readings)
            if not np.isfinite(probabilities).all():
                raise ValueError("The model could not produce a finite score. Check the probe readings.")
            labels = model.classes_[probabilities.argmax(axis=1)]
            scores = probabilities[:, ad_position]
    except FloatingPointError as exc:
        raise ValueError("A measurement is too large to score. Check the normalized probe values.") from exc
    return pd.DataFrame({
        "sample_id": readings.index.tolist(),
        "predicted_group": [GROUP_NAMES[int(label)] for label in labels],
        "ad_score": scores,
    })


def prediction_csv(results):
    """Keep sample IDs as text when a downloaded CSV is opened in a spreadsheet."""
    safe = results.copy()
    ids = safe["sample_id"].astype(str)
    formula = ids.str.lstrip().str.startswith(("=", "+", "-", "@"))
    safe.loc[formula, "sample_id"] = "'" + ids[formula]
    return safe.to_csv(index=False)
