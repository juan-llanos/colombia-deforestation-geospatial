"""Parsing the PDET list and matching it to DIVIPOLA codes."""

import difflib
import re

import pandas as pd

from .geo import norm

SUBREGION_DEPT = {               # default department code per subregion
    "ALTO PATIA Y NORTE DEL CAUCA": "19",
    "ARAUCA": "81",
    "BAJO CAUCA Y NORDESTE ANTIOQUENO": "05",
    "CATATUMBO": "54",
    "CHOCO": "27",
    "CUENCA DEL CAGUAN Y PIEDEMONTE CAQUETENO": "18",
    "MACARENA GUAVIARE": "50",
    "MONTES DE MARIA": "70",
    "PACIFICO MEDIO": "19",
    "PACIFICO Y FRONTERA NARINENSE": "52",
    "PUTUMAYO": "86",
    "SIERRA NEVADA PERIJA ZONA BANANERA": "20",
    "SUR DE BOLIVAR": "13",
    "SUR DE CORDOBA": "23",
    "SUR DEL TOLIMA": "73",
    "URABA ANTIOQUENO": "05",
}

DEPT_EXCEPTIONS = {              # subregion -> {department code: municipalities outside the default}
    "ALTO PATIA Y NORTE DEL CAUCA": {
        "52": ["CUMBITARA", "EL ROSARIO", "LEIVA", "LOS ANDES", "POLICARPA"],
        "76": ["FLORIDA", "PRADERA"],
    },
    "CHOCO": {"05": ["MURINDO", "VIGIA DEL FUERTE"]},
    "CUENCA DEL CAGUAN Y PIEDEMONTE CAQUETENO": {"41": ["ALGECIRAS"]},
    "MACARENA GUAVIARE": {"95": ["CALAMAR", "EL RETORNO", "MIRAFLORES", "SAN JOSE DEL GUAVIARE"]},
    "MONTES DE MARIA": {"13": ["CORDOBA", "EL CARMEN DE BOLIVAR", "EL GUAMO", "MARIA LA BAJA",
                               "SAN JACINTO", "SAN JUAN NEPOMUCENO", "ZAMBRANO"]},
    "PACIFICO MEDIO": {"76": ["BUENAVENTURA"]},
    "SIERRA NEVADA PERIJA ZONA BANANERA": {
        "44": ["DIBULLA", "FONSECA", "SAN JUAN DEL CESAR"],
        "47": ["ARACATACA", "CIENAGA", "FUNDACION", "SANTA MARTA"],
    },
    "SUR DE BOLIVAR": {"05": ["YONDO"]},
}


def clean_cell(cell):
    return re.sub(r"\s+", " ", cell).strip() if cell else ""


def parse_table_rows(rows):
    """Turn the raw rows of the PDF table into (subregion, pdet_number, mpio_name_list).

    The subregion is a merged cell that only appears on the first row of each group,
    so the last one seen is carried forward. Rows without a 1-3 digit number are headers.
    """
    records, current = [], None
    for row in rows:
        cells = [clean_cell(c) for c in row]
        idx = next((i for i, c in enumerate(cells) if re.fullmatch(r"\d{1,3}", c)), None)
        if idx is None:
            continue
        before = " ".join(c for c in cells[:idx] if c)
        after = " ".join(c for c in cells[idx + 1:] if c)
        if before:
            current = before
        records.append({"subregion": current, "pdet_number": int(cells[idx]), "mpio_name_list": after})
    return pd.DataFrame(records, columns=["subregion", "pdet_number", "mpio_name_list"])


def recover_missing(pdet, text, expected=170):
    """Add the numbers missing from the table parse by searching the plain text of the PDF.

    Recovered rows take the subregion of the row before them, which is only valid when
    they do not open a group. Returns the completed table sorted by number.
    """
    pdet = pdet.assign(source="table")
    missing = sorted(set(range(1, expected + 1)) - set(pdet["pdet_number"]))
    recovered = []
    for n in missing:
        m = re.search(rf"(?m)(?:^|\s){n}\s+([^\d\n]+?)\s*$", text)
        if m:
            recovered.append({"subregion": None, "pdet_number": n,
                              "mpio_name_list": m.group(1).strip(), "source": "text"})
    out = (pd.concat([pdet, pd.DataFrame(recovered, columns=pdet.columns)], ignore_index=True)
           .sort_values("pdet_number").reset_index(drop=True))
    out["subregion"] = out["subregion"].ffill()
    return out


def assign_department(subregion, mpio_name):
    """Department code of a PDET municipality: the subregion default unless listed as an exception."""
    sub_key, name = norm(subregion), norm(mpio_name)
    for dept, names in DEPT_EXCEPTIONS.get(sub_key, {}).items():
        if name in names:
            return dept
    return SUBREGION_DEPT[sub_key]


def match_divipola(name, dept, mun):
    """Find the DIVIPOLA code of `name` inside department `dept`.

    `mun` needs columns mpio_code, dept_code and name_key (normalised name). Tries an
    exact match, then a containment match that must be unique, then a fuzzy match
    with similarity >= 0.85. Returns (code, method), with (None, "unmatched") on failure.
    """
    cands = mun[mun["dept_code"] == dept]
    key = norm(name)

    hit = cands[cands["name_key"] == key]
    if len(hit) == 1:
        return hit.iloc[0]["mpio_code"], "exact"

    compact = key.replace(" ", "")
    cand_compact = cands["name_key"].str.replace(" ", "", regex=False)
    hit = cands[cand_compact.apply(lambda c: compact in c or c in compact)]
    if len(hit) == 1:
        return hit.iloc[0]["mpio_code"], "contains"

    close = difflib.get_close_matches(key, cands["name_key"].tolist(), n=1, cutoff=0.85)
    if close:
        return cands.loc[cands["name_key"] == close[0], "mpio_code"].iloc[0], "fuzzy"

    return None, "unmatched"
