"""Approximate shapes for the map's default view: whole cells of one fixed 250 m grid."""

import geopandas as gpd
import numpy as np
from shapely import area, box, intersection, union_all
from shapely.geometry.base import BaseGeometry

from .distance import METRIC, WGS84

CELL_M = 250


def approximate(settlements: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """One shape per settlement: the cell at its measuring point, plus every cell it half fills.

    Most outlines are smaller than a cell, so a rule on area alone would drop them.
    """
    outlines = settlements.geometry.to_crs(METRIC)
    shapes = [
        _cells(outline, point.x, point.y)
        for outline, point in zip(outlines, outlines.representative_point(), strict=True)
    ]
    table = gpd.GeoDataFrame({"id": settlements["id"].array}, geometry=shapes, crs=METRIC)
    table = table.to_crs(WGS84)
    return table.set_geometry(table.geometry.set_precision(1e-6))


def _cells(outline: BaseGeometry, x: float, y: float) -> BaseGeometry:
    west, south, east, north = (np.array(outline.bounds) // CELL_M).astype(int)
    columns, rows = np.meshgrid(np.arange(west, east + 1), np.arange(south, north + 1))
    grid = _square(columns.ravel(), rows.ravel())
    half_filled = area(intersection(grid, outline)) >= CELL_M**2 / 2
    return union_all([*grid[half_filled], _square(x // CELL_M, y // CELL_M)])


def _square(column, row):
    west, south = column * CELL_M, row * CELL_M
    return box(west, south, west + CELL_M, south + CELL_M)
