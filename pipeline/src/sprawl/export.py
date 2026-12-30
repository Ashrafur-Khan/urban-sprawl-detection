"""Writes the three GeoJSON files the map reads."""

import json
from pathlib import Path

import geopandas as gpd

from .cells import approximate
from .schema import CELLS, SERVICES, SETTLEMENTS


def write(settlements: gpd.GeoDataFrame, services: gpd.GeoDataFrame, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    settlements = SETTLEMENTS.validate(settlements, lazy=True)
    services = SERVICES.validate(services, lazy=True)
    cells = CELLS.validate(approximate(settlements), lazy=True)
    _write(settlements, folder / "settlements.geojson")
    _write(cells, folder / "cells.geojson")
    _write(services, folder / "services.geojson")


def _write(table: gpd.GeoDataFrame, path: Path) -> None:
    """One feature per line, so a changed settlement is one changed line in git."""
    collection = json.loads(table.to_json(drop_id=True))
    features = ",\n".join(json.dumps(f, ensure_ascii=False) for f in collection["features"])
    path.write_text(f'{{"type": "FeatureCollection", "features": [\n{features}\n]}}\n')
