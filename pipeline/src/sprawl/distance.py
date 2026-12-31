"""Straight-line distance from each settlement to the nearest mapped service."""

import geopandas as gpd
import numpy as np
import pandas as pd

from .score import CAP_M

WGS84 = "EPSG:4326"
METRIC = "EPSG:32646"  # UTM zone 46N, metres. Distances in Dhaka are true to about 0.1%.
KINDS = ("health", "shelter", "water")


def count_places(settlements: gpd.GeoDataFrame, places: gpd.GeoSeries) -> pd.Series:
    """How many places of any kind are mapped within the cap of each measuring point."""
    reach = settlements.geometry.to_crs(METRIC).representative_point().buffer(CAP_M)
    row, _ = places.to_crs(METRIC).sindex.query(reach, predicate="intersects")
    counts = np.bincount(row, minlength=len(settlements))
    return pd.Series(counts, index=settlements.index)


def add_water_points(settlements: gpd.GeoDataFrame, services: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Add how many water points are mapped inside each outline, and the year of the newest.

    Zero means nobody has mapped one there. It never means that there is no water.
    """
    points = services.loc[services["kind"] == "water", ["added", "geometry"]].to_crs(METRIC)
    outlines = settlements[["geometry"]].to_crs(METRIC)
    inside = outlines.sjoin(points, predicate="intersects").groupby(level=0)["added"]
    return settlements.assign(
        water_points=inside.size().reindex(settlements.index, fill_value=0),
        water_newest=inside.max().reindex(settlements.index).astype(float),
    )


def add_nearest(settlements: gpd.GeoDataFrame, services: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Add the measuring point, and the distance and id of the nearest service of each kind.

    Distances start from a point inside the outline. They stay empty when nothing is mapped
    within the cap, because a gap in the map is not proof that nothing is there.
    """
    centres = settlements.geometry.to_crs(METRIC).representative_point()
    lonlat = centres.to_crs(WGS84)
    result = settlements.assign(lon=lonlat.x.round(6), lat=lonlat.y.round(6))

    origins = gpd.GeoDataFrame(geometry=centres)
    targets = services.to_crs(METRIC)
    for kind in KINDS:
        nearest = origins.sjoin_nearest(
            targets.loc[targets["kind"] == kind, ["id", "geometry"]],
            max_distance=CAP_M,
            distance_col="metres",
        )
        nearest = nearest[~nearest.index.duplicated()].reindex(result.index)
        result[f"{kind}_m"] = nearest["metres"].astype(float).round()
        result[f"{kind}_id"] = nearest["id"].astype(object).where(nearest["id"].notna(), None)
    return result
