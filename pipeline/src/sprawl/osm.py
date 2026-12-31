"""Reads health facilities, shelters and water points out of the OpenStreetMap exports.

The tags follow research Q5. Pharmacies are left out because they would make nearly every
settlement look well served. Schools and community centres stand in for shelter, because no
official list of flood shelters in Dhaka was found.

The exports keep only some tags, so a place tagged `social_facility=shelter` or `disused=yes`
cannot be told apart here.
"""

import zipfile
from bisect import bisect_right
from collections.abc import Iterable
from pathlib import Path

import geopandas as gpd
import pandas as pd

from .distance import WGS84

EXPORTS = ("osm_health", "osm_points_of_interest")
TAGS = {
    "health": {"amenity": ("hospital", "clinic"), "healthcare": ("hospital", "clinic", "centre")},
    "shelter": {"amenity": ("school", "college", "community_centre")},
    "water": {
        "amenity": ("drinking_water", "water_point"),
        "man_made": ("water_tap", "water_well"),
    },
}
COLUMNS = ["id", "kind", "name", "added", "synthetic", "geometry"]

# Roughly the first node number of each year from 2012. OpenStreetMap numbers nodes in the order
# they are added, and the exports carry no dates. Checked against the dates of eight Dhaka nodes.
FIRST_YEAR = 2012
FIRST_NODES = tuple(
    int(millions * 1e6)
    for millions in (
        1570, 2090, 2610, 3270, 3920, 4583, 5310, 6170,
        7090, 8290, 9340, 10_550, 11_480, 12_450, 13_450,
    )
)  # fmt: skip


def read_services(
    paths: Iterable[Path], bbox: tuple[float, float, float, float]
) -> gpd.GeoDataFrame:
    """Every tagged point, plus one point inside every tagged building or compound.

    A hospital is in both exports, so repeats are dropped. A place with tags of two kinds keeps
    the first kind in `TAGS`. Water points lose their name, which can be a person's.
    """
    found = [gpd.GeoDataFrame(columns=COLUMNS, geometry="geometry", crs=WGS84)]
    for path in paths:
        places = _read(path, bbox)
        for kind, tags in TAGS.items():
            rows = places[_tagged(places, tags)]
            if not rows.empty:
                found.append(
                    rows.assign(
                        kind=kind,
                        name=None if kind == "water" else rows["name"],
                        added=rows["id"].map(year_added),
                        synthetic=False,
                        geometry=rows.representative_point(),
                    ).reindex(columns=COLUMNS)
                )
    services = pd.concat(found[1:] or found, ignore_index=True)
    return services.drop_duplicates("id", ignore_index=True)


def year_added(osm_id: str) -> int | None:
    """About when a node was added, give or take a year. That is not when anyone last checked it.

    Unknown for buildings and compounds, whose numbers run on a scale of their own.
    """
    kind, _, number = osm_id.partition("/")
    if kind != "node":
        return None
    years_in = bisect_right(FIRST_NODES, int(number))
    return FIRST_YEAR + years_in - 1 if years_in else None


def read_places(path: Path, bbox: tuple[float, float, float, float]) -> gpd.GeoSeries:
    """One point for every place of any kind, which shows how well an area is mapped."""
    return _read(path, bbox).representative_point()


def _read(path: Path, bbox: tuple[float, float, float, float]) -> gpd.GeoDataFrame:
    """Unzips in memory first, because GDAL seeks through a zipped GeoJSON very slowly."""
    with zipfile.ZipFile(path) as archive:
        member = next(name for name in archive.namelist() if name.endswith(".geojson"))
        places = gpd.read_file(archive.read(member), bbox=bbox)
    return places[places.geometry.notna() & ~places.is_empty]


def _tagged(places: gpd.GeoDataFrame, tags: dict[str, tuple[str, ...]]) -> pd.Series:
    matches = pd.Series(False, index=places.index)
    for key, values in tags.items():
        if key in places:
            matches |= places[key].isin(values)
    return matches
