"""Writes the two GeoJSON files the map reads."""

import json
from pathlib import Path

import geopandas as gpd

from .schema import SERVICES, SETTLEMENTS


def write(settlements: gpd.GeoDataFrame, services: gpd.GeoDataFrame, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    _write(SETTLEMENTS.validate(settlements, lazy=True), folder / "settlements.geojson")
    _write(SERVICES.validate(services, lazy=True), folder / "services.geojson")


def _write(table: gpd.GeoDataFrame, path: Path) -> None:
    """One feature per line, so a changed settlement is one changed line in git."""
    collection = json.loads(table.to_json(drop_id=True))
    features = ",\n".join(json.dumps(f, ensure_ascii=False) for f in collection["features"])
    path.write_text(f'{{"type": "FeatureCollection", "features": [\n{features}\n]}}\n')
