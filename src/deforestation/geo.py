"""Place names, Hansen tile names and pixel areas."""

import math
import re
import unicodedata

import numpy as np
from pyproj import Geod

GEOD = Geod(ellps="WGS84")


def norm(text):
    """Upper case, no accents, no punctuation, single spaces. Used to compare place names."""
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(c for c in text if not unicodedata.combining(c)).upper()
    text = re.sub(r"[^A-Z0-9 ]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def tile_id(lat_top, lon_left):
    """Hansen tile name from its top-left corner, e.g. (10, -80) -> '10N_080W'."""
    lat = f"{abs(lat_top):02d}{'N' if lat_top >= 0 else 'S'}"
    lon = f"{abs(lon_left):03d}{'E' if lon_left >= 0 else 'W'}"
    return f"{lat}_{lon}"


def tile_grid(minx, miny, maxx, maxy, size=10):
    """Top-left corners (lat_top, lon_left) of every size x size degree cell that covers a bounding box."""
    lat_tops = range(math.ceil(maxy / size) * size, math.floor(miny / size) * size, -size)
    lon_lefts = range(math.floor(minx / size) * size, math.ceil(maxx / size) * size, size)
    return [(lat, lon) for lat in lat_tops for lon in lon_lefts]


def row_areas_m2(transform, row_start, row_stop):
    """Ground area (m2) of one pixel in each row of the window [row_start, row_stop).

    `transform` is an affine transform with north-up rows (transform.e < 0). Pixel
    area depends only on latitude, so one value per row is enough.
    """
    dx, dy = transform.a, transform.e
    tops = transform.f + dy * np.arange(row_start, row_stop)
    areas = np.empty(len(tops))
    for i, top in enumerate(tops):
        lons = [0.0, dx, dx, 0.0]
        lats = [top, top, top + dy, top + dy]
        areas[i] = abs(GEOD.polygon_area_perimeter(lons, lats)[0])
    return areas
