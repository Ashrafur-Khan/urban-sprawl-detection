"""Made-up settlements and services, so the map can be built before the real data is checked.

The outlines are plain hexagons, every name starts with "Sample" and every record says
`synthetic: true`. None of them describes a real place.
"""

import math
import random

import geopandas as gpd
from shapely.geometry import Point, Polygon

from .distance import METRIC, WGS84, add_nearest, add_water_points
from .score import FLOOD_COLUMNS, add_scores

SEED = 2017
SETTLEMENTS = 24
SERVICES = {"health": 45, "shelter": 70, "water": 14}
WEST, SOUTH, EAST, NORTH = 90.345, 23.70, 90.445, 23.87
MIN_GAP_M = 1300


def settlements(rng: random.Random) -> gpd.GeoDataFrame:
    centres = _spread(rng, SETTLEMENTS)
    records = []
    for number, centre in enumerate(centres, start=1):
        base = rng.random()
        records.append(
            {
                "id": f"sample-{number:02}",
                "name": f"Sample settlement {number:02}",
                "outline_year": 2017,
                "synthetic": True,
                "mapped_places": 500,
                **{
                    column: round(min(1, max(0, base + rng.uniform(-0.3, 0.3))), 2)
                    for column in FLOOD_COLUMNS
                },
                "geometry": _hexagon(centre, rng.uniform(110, 420)),
            }
        )
    # Follow the real files: 2016 shows no flooding, and many settlements have none in any map.
    for number, record in enumerate(records):
        record["flood_2016"] = 0.0
        if number % 5 == 2:
            record.update(dict.fromkeys(FLOOD_COLUMNS, 0.0))
    # Show the awkward cases too: an area nobody has mapped, and flood maps that miss an outline.
    records[7]["mapped_places"] = 12
    records[4]["flood_2004"] = None
    records[10]["flood_2004"] = records[10]["flood_2007"] = None

    table = gpd.GeoDataFrame(records, crs=METRIC)
    table[FLOOD_COLUMNS] = table[FLOOD_COLUMNS].astype(float)
    table["area_ha"] = (table.area / 10_000).round(1)
    return _to_lonlat(table)


def services(rng: random.Random) -> gpd.GeoDataFrame:
    labels = {"health": "Sample clinic", "shelter": "Sample school", "water": "Sample water point"}
    records = [
        {
            "id": f"sample-{kind}-{number:02}",
            "kind": kind,
            "name": f"{labels[kind]} {number:02}",
            "added": 2014 + number % 12,
            "synthetic": True,
            "geometry": _random_point(rng),
        }
        for kind, count in SERVICES.items()
        for number in range(1, count + 1)
    ]
    return _to_lonlat(gpd.GeoDataFrame(records, crs=METRIC))


def build(seed: int = SEED) -> tuple[gpd.GeoDataFrame, gpd.GeoDataFrame]:
    rng = random.Random(seed)
    places, points = settlements(rng), services(rng)
    return add_scores(add_water_points(add_nearest(places, points), points)), points


def _to_lonlat(table: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    table = table.to_crs(WGS84)
    table.geometry = table.geometry.set_precision(1e-6)
    return table


def _random_point(rng: random.Random) -> Point:
    west, south, east, north = _bounds()
    return Point(rng.uniform(west, east), rng.uniform(south, north))


def _spread(rng: random.Random, count: int) -> list[Point]:
    chosen: list[Point] = []
    while len(chosen) < count:
        point = _random_point(rng)
        if all(point.distance(other) >= MIN_GAP_M for other in chosen):
            chosen.append(point)
    return chosen


def _hexagon(centre: Point, radius: float) -> Polygon:
    corners = (math.radians(60 * step) for step in range(6))
    return Polygon(
        (centre.x + radius * math.cos(angle), centre.y + radius * math.sin(angle))
        for angle in corners
    )


def _bounds() -> tuple[float, float, float, float]:
    corners = gpd.GeoSeries([Point(WEST, SOUTH), Point(EAST, NORTH)], crs=WGS84).to_crs(METRIC)
    return tuple(corners.total_bounds)
