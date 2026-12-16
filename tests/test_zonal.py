import numpy as np
import pytest

from deforestation.zonal import N_CODES, add_totals, strip_sums

THRESHOLDS = [30, 50]


@pytest.fixture
def strip():
    # 2 rows x 4 cols; unit 1 on the left, unit 2 on the right, column 0 outside
    labels = np.array([[0, 1, 2, 2],
                       [0, 1, 2, 2]], dtype=np.int16)
    cover = np.array([[90, 80, 40, 10],
                      [90, 20, 60, 60]], dtype=np.uint8)
    year = np.array([[5, 17, 17, 3],
                     [5, 9, 0, 25]], dtype=np.uint8)
    row_areas = np.array([100.0, 200.0])          # m2 per pixel in each row
    return labels, cover, year, row_areas


def test_land_counts_every_pixel_inside_a_unit(strip):
    out = strip_sums(*strip, n_units=2, thresholds=THRESHOLDS)
    assert out["land"].tolist() == [0, 300, 600]   # id 0 never accumulates


def test_forest_depends_on_the_threshold(strip):
    out = strip_sums(*strip, n_units=2, thresholds=THRESHOLDS)
    assert out["forest_30"].tolist() == [0, 100, 500]     # unit 2: 40, 60, 60 pass 30
    assert out["forest_50"].tolist() == [0, 100, 400]     # unit 2: only the 60s pass 50


def test_loss_only_inside_2000_forest_and_by_year(strip):
    out = strip_sums(*strip, n_units=2, thresholds=THRESHOLDS)
    loss30 = out["loss_30"]
    assert loss30.shape == (3, N_CODES)
    assert loss30[1, 17] == 100        # unit 1, 2017, forest pixel
    assert loss30[1, 9] == 0           # unit 1, 2009, but cover 20 < 30
    assert loss30[2, 17] == 100        # unit 2, 2017, cover 40
    assert loss30[2, 3] == 0           # unit 2, cover 10, not forest
    assert loss30[2, 25] == 200        # unit 2, 2025, cover 60
    assert loss30[0].sum() == 0        # pixels outside units ignored
    assert out["loss_50"][2, 17] == 0  # cover 40 is not forest at 50


def test_no_pixels_inside_returns_zeros(strip):
    labels, cover, year, row_areas = strip
    out = strip_sums(np.zeros_like(labels), cover, year, row_areas, n_units=2, thresholds=THRESHOLDS)
    assert out["land"].sum() == 0 and out["loss_30"].sum() == 0


def test_add_totals_sums_strips(strip):
    a = strip_sums(*strip, n_units=2, thresholds=THRESHOLDS)
    total = add_totals(add_totals(None, a), a)
    assert total["land"].tolist() == [0, 600, 1200]
    assert total["loss_30"][2, 25] == 400
