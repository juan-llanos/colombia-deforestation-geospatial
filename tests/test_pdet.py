import pandas as pd
import pytest

from deforestation.geo import norm
from deforestation.pdet import (DEPT_EXCEPTIONS, SUBREGION_DEPT, assign_department,
                                match_divipola, parse_table_rows, recover_missing)


def test_parse_table_rows_carries_the_merged_subregion_forward():
    rows = [
        ["CONVOCATORIA PARA LA CONFORMACIÓN"],                       # page title
        ["", "Sub-región", "", "Número", "", "Municipios"],         # header
        ["Alto Patía y\nNorte del Cauca", None, "1", None, "Argelia"],
        [None, None, "2", None, "Balboa"],
        ["Arauca", None, "25", None, "Arauquita"],
        [None, None, "26", None, "Fortul"],
    ]
    out = parse_table_rows(rows)
    assert out["pdet_number"].tolist() == [1, 2, 25, 26]
    assert out["subregion"].tolist() == ["Alto Patía y Norte del Cauca"] * 2 + ["Arauca"] * 2
    assert out["mpio_name_list"].tolist() == ["Argelia", "Balboa", "Arauquita", "Fortul"]


def test_recover_missing_finds_rows_in_plain_text_and_inherits_subregion():
    table = pd.DataFrame({
        "subregion": ["Montes de María", "Montes de María"],
        "pdet_number": [100, 102],
        "mpio_name_list": ["Morroa", "Palmito"],
    })
    text = "Montes de María 100 Morroa\n101 Ovejas\n102 Palmito"
    out = recover_missing(table, text, expected=102)
    row = out.loc[out["pdet_number"] == 101].iloc[0]
    assert row["mpio_name_list"] == "Ovejas"
    assert row["subregion"] == "Montes de María"
    assert row["source"] == "text"
    assert out.loc[out["pdet_number"] == 100, "source"].item() == "table"


@pytest.mark.parametrize("subregion, name, dept", [
    ("Alto Patía y Norte del Cauca", "Argelia", "19"),      # Cauca, not Valle
    ("Alto Patía y Norte del Cauca", "Florida", "76"),
    ("Alto Patía y Norte del Cauca", "Cumbitara", "52"),
    ("Sierra Nevada – Perijá – Zona Bananera", "Manaure", "20"),   # Cesar, not La Guajira
    ("Sierra Nevada – Perijá – Zona Bananera", "Ciénaga", "47"),
    ("Sur de Bolívar", "Yondó", "05"),
    ("Macarena – Guaviare", "Puerto Rico", "50"),
    ("Cuenca del Caguán y Piedemonte Caqueteño", "Puerto Rico", "18"),
])
def test_assign_department_handles_repeated_names(subregion, name, dept):
    assert assign_department(subregion, name) == dept


def test_every_exception_belongs_to_a_known_subregion():
    assert set(DEPT_EXCEPTIONS) <= set(SUBREGION_DEPT)
    for depts in DEPT_EXCEPTIONS.values():
        for names in depts.values():
            assert all(n == norm(n) for n in names)       # written already normalised


@pytest.fixture
def municipalities():
    mun = pd.DataFrame({
        "mpio_code": ["20443", "44560", "86573", "70508", "70523", "70823", "13212"],
        "dept_code": ["20", "44", "86", "70", "70", "70", "13"],
        "mpio_name": ["MANAURE BALCÓN DEL CESAR", "MANAURE", "PUERTO LEGUÍZAMO",
                      "OVEJAS", "PALMITO", "SAN JOSÉ DE TOLUVIEJO", "CÓRDOBA"],
    })
    mun["name_key"] = mun["mpio_name"].map(norm)
    return mun


def test_match_exact(municipalities):
    assert match_divipola("Córdoba", "13", municipalities) == ("13212", "exact")


def test_match_by_containment_inside_the_right_department(municipalities):
    # La Guajira has its own Manaure; the department keeps the match on the Cesar one
    assert match_divipola("Manaure", "20", municipalities) == ("20443", "contains")
    assert match_divipola("Leguízamo", "86", municipalities) == ("86573", "contains")
    assert match_divipola("Tolú Viejo", "70", municipalities) == ("70823", "contains")


def test_match_fails_cleanly(municipalities):
    assert match_divipola("Bogotá", "70", municipalities) == (None, "unmatched")
