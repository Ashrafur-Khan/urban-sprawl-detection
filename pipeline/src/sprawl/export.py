"""Writes the files the map reads.

Everything measured from OpenStreetMap goes in files of its own, because its licence (ODbL) would
otherwise reach the settlement and flood data too.
"""

import json
from pathlib import Path

import geopandas as gpd
import pandas as pd

from .cells import approximate
from .distance import KINDS
from .schema import CELLS, SERVICES, SETTLEMENTS

FROM_OSM = [
    *(f"{kind}_{part}" for kind in KINDS for part in ("m", "id")),
    "water_points",
    "water_newest",
    "mapped_places",
    "access_gap",
    "confidence",
]


def write(settlements: gpd.GeoDataFrame, services: gpd.GeoDataFrame, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    settlements = SETTLEMENTS.validate(settlements, lazy=True)
    services = SERVICES.validate(services, lazy=True)
    cells = CELLS.validate(approximate(settlements), lazy=True)
    _write(settlements.drop(columns=FROM_OSM), folder / "settlements.geojson")
    _write_access(settlements[["id", *FROM_OSM]], folder / "access.json")
    _write(cells, folder / "cells.geojson")
    _write(services, folder / "services.geojson")


def _write_access(table: pd.DataFrame, path: Path) -> None:
    records = json.loads(table.to_json(orient="records"))
    rows = ",\n".join(json.dumps(record) for record in records)
    path.write_text(f'{{"licence": "ODbL 1.0", "source": "OpenStreetMap", "rows": [\n{rows}\n]}}\n')


def _write(table: gpd.GeoDataFrame, path: Path) -> None:
    """One feature per line, so a changed settlement is one changed line in git."""
    collection = json.loads(table.to_json(drop_id=True))
    features = ",\n".join(json.dumps(f, ensure_ascii=False) for f in collection["features"])
    path.write_text(f'{{"type": "FeatureCollection", "features": [\n{features}\n]}}\n')
