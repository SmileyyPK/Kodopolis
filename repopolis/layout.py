"""Układ miasta: każde repozytorium to dzielnica, każdy plik to budynek.

Budynki w dzielnicy stoją w kwadratowej siatce, pogrupowane według folderów (pliki z jednego folderu
są obok siebie), największe najpierw. Dzielnice są układane rzędami („na półkach”) od największej,
a całe miasto jest wyśrodkowane w punkcie (0, 0). Wysokość i kolor liczy strona (city.js), bo zależą
od ustawień; tutaj trafiają surowe liczby: linie i zmiany, oraz „ciepło” 0–1.
"""

from __future__ import annotations

import math
from typing import Iterable

from .analyze import RepoStats

CELL = 1.6  # odstęp między środkami budynków
FOOTPRINT = 1.0  # szerokość budynku
DISTRICT_PADDING = 1.4  # chodnik dookoła budynków dzielnicy
STREET = 3.5  # ulica między dzielnicami


def heat(changes: int, max_changes: int) -> float:
    """0 = plik prawie się nie zmieniał, 1 = najczęściej zmieniany plik w całym mieście."""
    if max_changes <= 0:
        return 0.0
    return round(math.log1p(changes) / math.log1p(max_changes), 4)


def _district(repo: RepoStats) -> dict:
    files = sorted(repo.files, key=lambda f: (f.path.rsplit("/", 1)[0] if "/" in f.path else "", -f.lines))
    cols = max(1, math.ceil(math.sqrt(len(files))))
    rows = max(1, math.ceil(len(files) / cols))
    width = cols * CELL + 2 * DISTRICT_PADDING
    depth = rows * CELL + 2 * DISTRICT_PADDING
    buildings = []
    for i, f in enumerate(files):
        col, row = i % cols, i // cols
        buildings.append({
            "path": f.path, "lines": f.lines, "changes": f.changes,
            "x": round(DISTRICT_PADDING + CELL / 2 + col * CELL, 3),
            "z": round(DISTRICT_PADDING + CELL / 2 + row * CELL, 3),
        })
    return {"name": repo.name, "language": repo.language, "stars": repo.stars, "commits": repo.commits,
            "lines": repo.lines, "description": repo.description,
            "width": round(width, 3), "depth": round(depth, 3), "buildings": buildings}


def build_city(user: str, repos: Iterable[RepoStats], generated: str = "") -> dict:
    districts = [_district(r) for r in repos if r.files]
    districts.sort(key=lambda d: d["width"] * d["depth"], reverse=True)

    # Półki: rząd dzielnic do zadanej szerokości, potem nowy rząd.
    area = sum((d["width"] + STREET) * (d["depth"] + STREET) for d in districts)
    row_limit = max(math.sqrt(area) * 1.15, max((d["width"] for d in districts), default=0))
    x = z = row_depth = 0.0
    for d in districts:
        if x > 0 and x + d["width"] > row_limit:
            x, z, row_depth = 0.0, z + row_depth + STREET, 0.0
        d["x"], d["z"] = x, z
        x += d["width"] + STREET
        row_depth = max(row_depth, d["depth"])

    # Środek miasta w (0, 0).
    if districts:
        min_x = min(d["x"] for d in districts)
        max_x = max(d["x"] + d["width"] for d in districts)
        min_z = min(d["z"] for d in districts)
        max_z = max(d["z"] + d["depth"] for d in districts)
        cx, cz = (min_x + max_x) / 2, (min_z + max_z) / 2
        size = max(max_x - min_x, max_z - min_z)
    else:
        cx = cz = size = 0.0
    max_changes = max((b["changes"] for d in districts for b in d["buildings"]), default=0)
    max_lines = max((b["lines"] for d in districts for b in d["buildings"]), default=0)
    for d in districts:
        d["x"] = round(d["x"] - cx, 3)
        d["z"] = round(d["z"] - cz, 3)
        for b in d["buildings"]:
            b["heat"] = heat(b["changes"], max_changes)
    return {
        "user": user, "generated": generated, "size": round(size, 3),
        "maxLines": max_lines, "maxChanges": max_changes,
        "totalLines": sum(d["lines"] for d in districts),
        "totalFiles": sum(len(d["buildings"]) for d in districts),
        "footprint": FOOTPRINT, "districts": districts,
    }
