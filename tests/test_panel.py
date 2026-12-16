import numpy as np
import pytest

from deforestation.panel import annualized_rate, build_panel, forest_trajectory
from deforestation.zonal import N_CODES


def test_forest_start_subtracts_loss_from_previous_years_only():
    loss = np.array([[10.0, 20.0, 30.0]])
    forest_start, rate = forest_trajectory(loss, [100.0])
    assert forest_start.tolist() == [[100.0, 90.0, 70.0]]
    assert rate[0].tolist() == pytest.approx([0.10, 20 / 90, 30 / 70])


def test_rate_is_nan_without_forest():
    _, rate = forest_trajectory(np.array([[0.0, 0.0]]), [0.0])
    assert np.isnan(rate).all()


def test_build_panel_shapes_and_units():
    n_units, years = 2, np.arange(2001, 2026)
    totals = {"land": np.array([0, 2e8, 1e8]), "forest_30": np.array([0, 1e8, 5e7])}
    loss = np.zeros((n_units + 1, N_CODES))
    loss[1, 17] = 1e6                       # 100 ha lost in 2017 by the first unit
    totals["loss_30"] = loss
    municipal, panel = build_panel(totals, ["05001", "05002"], years, [30])

    assert municipal["land_ha"].tolist() == [20000.0, 10000.0]
    assert municipal["forest2000_ha_tc30"].tolist() == [10000.0, 5000.0]
    assert len(panel) == n_units * len(years)
    row = panel[(panel["mpio_code"] == "05001") & (panel["year"] == 2017)].iloc[0]
    assert row["loss_ha_tc30"] == 100
    assert row["loss_rate_tc30"] == pytest.approx(0.01)
    after = panel[(panel["mpio_code"] == "05001") & (panel["year"] == 2018)].iloc[0]
    assert after["forest_start_ha_tc30"] == 9900


def test_annualized_rate_compounds():
    # losing 19% of the forest in 2 years is a 10% yearly rate
    assert annualized_rate(100.0, 19.0, 2) == pytest.approx(0.10)
    assert annualized_rate(100.0, 0.0, 6) == 0
    assert np.isnan(annualized_rate(0.0, 0.0, 6))
