"""Zonal sums of forest and forest loss over a strip of Hansen pixels."""

import numpy as np

N_CODES = 26          # lossyear codes 0..25 (0 = no loss, 1..25 = 2001..2025)


def empty_totals(n_units, thresholds):
    """Accumulators for land, forest in 2000 and loss by unit x lossyear code."""
    out = {"land": np.zeros(n_units + 1)}
    for t in thresholds:
        out[f"forest_{t}"] = np.zeros(n_units + 1)
        out[f"loss_{t}"] = np.zeros((n_units + 1, N_CODES))
    return out


def strip_sums(labels, cover, year, row_areas, n_units, thresholds):
    """Area sums for one strip of pixels.

    labels     int array (rows, cols): unit id per pixel, 0 outside every unit
    cover      uint8 array: canopy cover in 2000 (%)
    year       uint8 array: Hansen lossyear code
    row_areas  float array (rows,): ground area of one pixel in each row (m2)

    Loss is only counted inside pixels that were forest in 2000 at each threshold.
    Returns a dict shaped like `empty_totals`, in m2.
    """
    out = empty_totals(n_units, thresholds)
    inside = labels > 0
    if not inside.any():
        return out

    lab = labels[inside]
    pix_area = np.broadcast_to(np.asarray(row_areas)[:, None], labels.shape)[inside]
    cov = cover[inside]
    yr = year[inside]

    out["land"] += np.bincount(lab, weights=pix_area, minlength=n_units + 1)
    for t in thresholds:
        is_forest = cov >= t
        out[f"forest_{t}"] += np.bincount(lab[is_forest], weights=pix_area[is_forest], minlength=n_units + 1)
        lost = is_forest & (yr > 0)
        key = lab[lost].astype(np.int64) * N_CODES + yr[lost]
        out[f"loss_{t}"] += np.bincount(key, weights=pix_area[lost],
                                        minlength=(n_units + 1) * N_CODES).reshape(n_units + 1, N_CODES)
    return out


def add_totals(a, b):
    """Element-wise sum of two accumulator dicts (a may be None)."""
    return b if a is None else {k: a[k] + b[k] for k in a}
