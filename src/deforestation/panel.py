"""From zonal sums to the municipality-year panel, and period loss rates."""

import numpy as np
import pandas as pd


def forest_trajectory(loss_ha, forest2000_ha):
    """Forest standing at the start of each year and the annual loss rate.

    loss_ha        array (units, years): hectares lost each year
    forest2000_ha  array (units,): forest in 2000
    The forest at the start of year t is the 2000 forest minus all loss before t.
    The rate is NaN where no forest is left.
    """
    loss_ha = np.asarray(loss_ha, dtype=float)
    forest2000 = np.asarray(forest2000_ha, dtype=float)[:, None]
    lost_before = np.cumsum(loss_ha, axis=1) - loss_ha
    forest_start = forest2000 - lost_before
    rate = np.divide(loss_ha, forest_start, out=np.full_like(loss_ha, np.nan), where=forest_start > 0)
    return forest_start, rate


def build_panel(totals, codes, years, thresholds):
    """Municipal forest table and municipality-year panel, in hectares.

    `totals` holds the zonal sums in m2 with unit id 0 in the first row (dropped here).
    """
    codes = np.asarray(codes)
    years = np.asarray(years)
    municipal = pd.DataFrame({
        "mpio_code": codes,
        "land_ha": totals["land"][1:] / 1e4,
        **{f"forest2000_ha_tc{t}": totals[f"forest_{t}"][1:] / 1e4 for t in thresholds},
    })

    panel = None
    for t in thresholds:
        loss_ha = totals[f"loss_{t}"][1:, 1:] / 1e4
        forest_start, rate = forest_trajectory(loss_ha, totals[f"forest_{t}"][1:] / 1e4)
        part = pd.DataFrame({
            "mpio_code": np.repeat(codes, len(years)),
            "year": np.tile(years, len(codes)),
            f"loss_ha_tc{t}": loss_ha.ravel(),
            f"forest_start_ha_tc{t}": forest_start.ravel(),
            f"loss_rate_tc{t}": rate.ravel(),
        })
        panel = part if panel is None else panel.merge(part, on=["mpio_code", "year"])
    return municipal, panel


def annualized_rate(forest_start, lost, n_years):
    """Constant yearly rate that turns forest_start into forest_start - lost in n_years.

    1 - ((F_start - lost) / F_start) ** (1 / n). NaN where there is no starting forest.
    """
    forest_start = np.asarray(forest_start, dtype=float)
    lost = np.asarray(lost, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        rate = 1 - ((forest_start - lost) / forest_start) ** (1 / n_years)
    return np.where(forest_start > 0, rate, np.nan)
