"""Reads health facilities, shelters and water points out of an OpenStreetMap file.

The tags follow research Q5. Pharmacies are left out because they would make nearly every
settlement look well served. Schools and community centres stand in for shelter, because no
official list of flood shelters in Dhaka was found.
"""

from pathlib import Path

import geopandas as gpd
import pandas as pd

from .distance import WGS84

TAGS = {
    "health": {"amenity": ("hospital", "clinic"), "healthcare": ("hospital", "clinic", "centre")},
    "shelter": {
        "amenity": ("school", "college", "community_centre"),
        "social_facility": ("shelter",),
    },
    "water": {
        "amenity": ("drinking_water", "water_point"),
        "man_made": ("water_tap", "water_well"),
    },
}
# GDAL gives these tags a column of their own and leaves the rest in other_tags.
OWN_COLUMN = {"points": {"man_made"}, "multipolygons": {"amenity", "man_made"}}
LAYERS = tuple(OWN_COLUMN)


def read_services(path: Path, bbox: tuple[float, float, float, float]) -> gpd.GeoDataFrame:
    """Every tagged point, plus one point inside every tagged building or compound."""
    found = []
    for kind, tags in TAGS.items():
        for layer in LAYERS:
            table = gpd.read_file(
                path, layer=layer, bbox=bbox, where=_where(tags, OWN_COLUMN[layer])
            )
            if table.empty:
                continue
            ids = table["osm_id"]
            if "osm_way_id" in table:
                ids = ("r" + ids).fillna("w" + table["osm_way_id"].astype("string"))
            else:
                ids = "n" + ids
            found.append(
                gpd.GeoDataFrame(
                    {
                        "id": ids.astype(str),
                        "kind": kind,
                        "name": table["name"],
                        "synthetic": False,
                    },
                    geometry=table.representative_point(),
                    crs=table.crs,
                )
            )
    if not found:
        return gpd.GeoDataFrame(
            columns=["id", "kind", "name", "synthetic", "geometry"], geometry="geometry", crs=WGS84
        )
    return pd.concat(found, ignore_index=True)


def _where(tags: dict[str, tuple[str, ...]], own_columns: set[str]) -> str:
    return " OR ".join(
        f"{key} = '{value}'"
        if key in own_columns
        else f"""other_tags LIKE '%"{key}"=>"{value}"%'"""
        for key, values in tags.items()
        for value in values
    )
