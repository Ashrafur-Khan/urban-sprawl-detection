"""Measures how much of each settlement, plus the 100 m around it, a flood map marks as flooded."""

from pathlib import Path

import geopandas as gpd
import pandas as pd
import shapely
from shapely import box, make_valid

from .distance import METRIC

# About three pixels of the source images, which cannot see water between buildings.
REACH_M = 100
CLASSES = {"Flooded": "flooded", "Water body": "water", "Non-flooded": "dry"}


def read_flood_map(path: Path) -> gpd.GeoDataFrame:
    """The three classes of a flood map, as `class`.

    `HazardCode` is not used, because in 2014 it marks dry ground as flooded. In 2007 some rows
    hold their class in `watertype_` instead of `WATERTYPE`.
    """
    table = gpd.read_file(path).to_crs(METRIC)
    names = table["WATERTYPE"]
    if "watertype_" in table:
        names = names.fillna(table["watertype_"])
    classes = names.map(CLASSES)
    if classes.isna().any():
        raise ValueError(f"{path.name}: unknown class {names[classes.isna()].unique().tolist()}")
    return gpd.GeoDataFrame(
        {"class": classes}, geometry=make_valid(table.geometry.array), crs=METRIC
    )


def flooded_share(outlines: gpd.GeoSeries, flood_map: gpd.GeoDataFrame) -> pd.Series:
    """Flooded share, 0 to 1, of each outline plus its reach. Empty where the map misses part of it.

    Permanent water stays in the area that is divided by, but never counts as flooded.
    """
    reach = outlines.to_crs(METRIC).buffer(REACH_M)
    flooded = flood_map.geometry[flood_map["class"] == "flooded"]
    row, polygon = flooded.sindex.query(reach, predicate="intersects")
    pieces = shapely.intersection(reach.array[row], flooded.array[polygon])
    # Some flood polygons overlap, so join the pieces before measuring them.
    wet = pd.Series(pieces, index=reach.index[row], dtype=object).groupby(level=0)
    areas = wet.agg(lambda shapes: shapely.union_all(shapes).area).astype(float)
    share = areas.reindex(reach.index, fill_value=0) / reach.area
    covered = box(*flood_map.total_bounds).covers(reach.array)
    return share.clip(upper=1).round(4).where(covered)
