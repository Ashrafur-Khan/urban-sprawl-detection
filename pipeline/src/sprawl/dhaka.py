"""Joins the real files into the settlements and services the map shows."""

from pathlib import Path

import geopandas as gpd
from shapely.geometry import box

from .distance import METRIC, WGS84, add_nearest, add_water_points, count_places
from .flood import flooded_share, read_flood_map
from .osm import EXPORTS, read_places, read_services
from .score import CAP_M, FLOOD_COLUMNS, add_scores


def read_outlines(path: Path) -> gpd.GeoDataFrame:
    """The 2017 outlines. The file has no names, so each goes by its number and ward."""
    table = gpd.read_file(path).to_crs(METRIC)
    wards = table["AL3_NAMEF"].str.replace(" - ", " ").str.replace(r"\b0(?=\d)", "", regex=True)
    return gpd.GeoDataFrame(
        {
            "id": table["ID"].map("{:04}".format),
            "name": "Settlement " + table["ID"].astype(str) + ", " + wards,
            "outline_year": 2017,
            "synthetic": False,
            "area_ha": (table.area / 10_000).round(2),
        },
        geometry=table.geometry,
    )


def build(
    raw: Path, floods: dict[str, gpd.GeoDataFrame]
) -> tuple[gpd.GeoDataFrame, gpd.GeoDataFrame]:
    settlements = read_outlines(raw / "settlements_2017.zip")
    for column, flood_map in floods.items():
        settlements[column] = flooded_share(settlements.geometry, flood_map)

    # Look past the outlines by the cap, so a clinic just outside the area still counts.
    area = gpd.GeoSeries([box(*settlements.total_bounds).buffer(CAP_M)], crs=METRIC)
    bbox = tuple(area.to_crs(WGS84).total_bounds)
    services = read_services([raw / f"{name}.zip" for name in EXPORTS], bbox)
    places = read_places(raw / "osm_points_of_interest.zip", bbox)
    settlements["mapped_places"] = count_places(settlements, places)
    settlements = settlements.to_crs(WGS84)
    settlements.geometry = settlements.geometry.set_precision(1e-6)
    settlements = add_water_points(add_nearest(settlements, services), services)
    return add_scores(settlements), services


def read_floods(raw: Path) -> dict[str, gpd.GeoDataFrame]:
    return {column: read_flood_map(raw / f"{column}.zip") for column in FLOOD_COLUMNS}
