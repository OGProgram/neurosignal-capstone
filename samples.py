"""Read a measurement CSV and apply the fitted NeuroSignal model."""
# AI was used for generating code however the code was reviewed by me.

import csv
from io import BytesIO, TextIOWrapper
from itertools import chain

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


def _header_key(value):
    return value.strip().casefold().replace(" ", "_")


def _probe_id(value):
    value = value.strip()
    return value.upper() if value.upper().startswith("ILMN_") else value


def _missing_probes(expected, present):
    missing = [name for name in expected if name not in present]
    if missing:
        raise ValueError(f"Matched {len(expected)-len(missing):,} of {len(expected):,} required probes. "
                         f"Missing {len(missing):,}, including {', '.join(missing[:3])}. "
                         "Use all required ILMN IDs and comparable normalized readings.")


def _read_rows(reader, probe_names):
    header = next((row for row in reader if row), None)
    if not header:
        raise ValueError("The CSV is empty. Start with the example CSV below.")
    header = [name.strip() for name in header]
    keys = [_header_key(name) for name in header]
    if keys[0] == "probe_id" and {"training_rank", "multiplier", "logistic_coefficient"} <= set(keys):
        raise ValueError("This is the probe weight lookup. Upload measured readings or one of the sample CSVs.")
    first = next((row for row in reader if row), None)
    if first is None:
        raise ValueError("Add at least one row of measurements below the column names.")
    rows = chain((first,), reader)
    if keys[0] in {"probe_id", "id_ref", "ilmn_id", "probe"} or (
            keys[0] in {"", "unnamed:_0"} and _probe_id(first[0]).startswith("ILMN_")):
        return _read_probe_rows(rows, header, probe_names)
    columns = {_probe_id(name): i for i, name in enumerate(header)}
    if len(columns) != len(header):
        raise ValueError("Two columns share a name. Give each column a unique header.")
    _missing_probes(probe_names, columns)

    positions = [columns[name] for name in probe_names]
    id_position = next((keys.index(name) for name in ("sample_id", "geo_accession", "gsm_id", "sample")
                        if name in keys), None)
    if id_position is None and keys[0] in {"", "unnamed:_0"}:
        id_position = 0
    samples = {}
    for row_number, row in enumerate(rows, start=2):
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


def _read_probe_rows(rows, header, probe_names):
    annotations = {"gene_symbol", "gene_id", "gene_name", "gene_title", "annotation", "description"}
    positions = [i for i in range(1, len(header)) if _header_key(header[i]) not in annotations]
    sample_ids = [header[i] for i in positions]
    if not sample_ids or not all(sample_ids) or len(set(sample_ids)) != len(sample_ids):
        raise ValueError("In a probe-row CSV, give each sample column a distinct, nonempty ID.")
    required = set(probe_names)
    measured = {}
    for row_number, row in enumerate(rows, start=2):
        if not row:
            continue
        if len(row) != len(header):
            raise ValueError(f"Row {row_number} has {len(row)} fields. The header has {len(header)}.")
        probe = _probe_id(row[0])
        if probe not in required:
            continue
        if probe in measured:
            raise ValueError(f"Probe {probe} occurs more than once. Supply one row per required probe.")
        values = [row[i] for i in positions]
        try:
            numbers = np.asarray(values, dtype=float)
        except ValueError:
            numbers = pd.to_numeric(pd.Series(values), errors="coerce").to_numpy(dtype=float)
        invalid = np.flatnonzero(~np.isfinite(numbers))
        if invalid.size:
            raise ValueError(f"Probe {probe}, sample {sample_ids[invalid[0]]} needs a finite numeric reading.")
        measured[probe] = numbers
    _missing_probes(probe_names, measured)
    return pd.DataFrame(np.stack([measured[probe] for probe in probe_names], axis=1),
                        index=sample_ids, columns=probe_names).rename_axis("sample_id")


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
