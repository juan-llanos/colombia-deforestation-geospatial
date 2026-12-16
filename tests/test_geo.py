from types import SimpleNamespace

import numpy as np
import pytest

from deforestation.geo import GEOD, norm, row_areas_m2, tile_grid, tile_id

# Hansen grid: 0.00025 degree pixels, rows going south from the top edge
PIXEL = 0.00025


def hansen_transform(top):
    return SimpleNamespace(a=PIXEL, e=-PIXEL, f=top)


@pytest.mark.parametrize("raw, expected", [
    ("Cajibío", "CAJIBIO"),
    ("Nariño", "NARINO"),
    ("Magüí", "MAGUI"),
    ("Piendamó - Tunía", "PIENDAMO TUNIA"),
    ("  San   José del Guaviare ", "SAN JOSE DEL GUAVIARE"),
    ("Macarena – Guaviare", "MACARENA GUAVIARE"),
])
def test_norm_removes_accents_punctuation_and_extra_spaces(raw, expected):
    assert norm(raw) == expected


@pytest.mark.parametrize("corner, expected", [
    ((10, -80), "10N_080W"),
    ((0, -70), "00N_070W"),
    ((20, -90), "20N_090W"),
    ((-10, 20), "10S_020E"),
])
def test_tile_id_follows_hansen_naming(corner, expected):
    assert tile_id(*corner) == expected


def test_tile_grid_covers_colombia_bounding_box():
    corners = tile_grid(-81.736, -4.229, -66.847, 13.395)
    names = {tile_id(*c) for c in corners}
    for needed in ("20N_090W", "10N_080W", "10N_070W", "00N_080W", "00N_070W"):
        assert needed in names
    # every cell must overlap the box
    for lat_top, lon_left in corners:
        assert lat_top > -4.229 and lat_top - 10 < 13.395
        assert lon_left < -66.847 and lon_left + 10 > -81.736


def test_pixel_area_near_equator_is_smaller_than_nominal_30m():
    area = row_areas_m2(hansen_transform(0.0), 0, 1)[0]
    assert 765 < area < 772          # 0.00025 deg is about 27.8 m, not 30 m
    assert area < 900


def test_pixel_area_shrinks_towards_the_poles():
    tf = hansen_transform(10.0)
    rows = [0, 8000, 16000, 24000, 32000, 39999]     # from 10N down to the equator
    areas = [row_areas_m2(tf, r, r + 1)[0] for r in rows]
    assert all(np.diff(areas) > 0)


def test_pixel_areas_add_up_to_the_geodesic_area_of_the_cell():
    # a 0.1 x 0.1 degree cell at 4N, made of 400 x 400 pixels
    tf = hansen_transform(4.1)
    rows = row_areas_m2(tf, 0, 400)
    total = rows.sum() * 400
    lons, lats = [0, 0.1, 0.1, 0], [4.1, 4.1, 4.0, 4.0]
    expected = abs(GEOD.polygon_area_perimeter(lons, lats)[0])
    assert total == pytest.approx(expected, rel=1e-6)
