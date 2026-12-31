"""What every settlement must have before it can reach the map."""

import pandera.pandas as pa
from pandera.engines.geopandas_engine import Geometry

from .distance import KINDS, WGS84
from .score import CAP_M, FLOOD_COLUMNS


def _distance() -> pa.Column:
    return pa.Column(float, pa.Check.in_range(0, CAP_M), nullable=True)


def _score() -> pa.Column:
    return pa.Column(float, pa.Check.in_range(0, 100))


def _year_added() -> pa.Column:
    return pa.Column(float, pa.Check.in_range(2005, 2100), nullable=True, coerce=True)


def _outline() -> pa.Column:
    return pa.Column(
        Geometry(crs=WGS84),
        pa.Check(
            lambda shapes: (
                shapes.is_valid
                & ~shapes.is_empty
                & shapes.geom_type.isin(["Polygon", "MultiPolygon"])
            ),
            error="valid polygon",
        ),
    )


SETTLEMENTS = pa.DataFrameSchema(
    {
        "id": pa.Column(str, pa.Check.str_length(min_value=1), unique=True),
        "name": pa.Column(str, pa.Check.str_length(min_value=1)),
        "outline_year": pa.Column(int, pa.Check.in_range(2000, 2100)),
        "synthetic": pa.Column(bool),
        "area_ha": pa.Column(float, pa.Check.gt(0)),
        **{
            column: pa.Column(float, pa.Check.in_range(0, 1), nullable=True)
            for column in FLOOD_COLUMNS
        },
        "lon": pa.Column(float, pa.Check.in_range(-180, 180)),
        "lat": pa.Column(float, pa.Check.in_range(-90, 90)),
        **{f"{kind}_m": _distance() for kind in KINDS},
        **{f"{kind}_id": pa.Column(object, nullable=True) for kind in KINDS},
        "water_points": pa.Column(int, pa.Check.ge(0)),
        "water_newest": _year_added(),
        "mapped_places": pa.Column(int, pa.Check.ge(0)),
        "exposure": _score(),
        "flood_mapped": pa.Column(bool),
        "access_gap": _score(),
        "confidence": pa.Column(str, pa.Check.isin(["low", "medium"])),
        "geometry": _outline(),
    },
    strict=True,
)

SERVICES = pa.DataFrameSchema(
    {
        "id": pa.Column(str, unique=True),
        "kind": pa.Column(str, pa.Check.isin(KINDS)),
        "name": pa.Column(str, nullable=True),
        "added": _year_added(),
        "synthetic": pa.Column(bool),
        "geometry": pa.Column(
            Geometry(crs=WGS84), pa.Check(lambda shapes: shapes.geom_type == "Point", error="point")
        ),
    },
    strict=True,
)

CELLS = pa.DataFrameSchema({"id": pa.Column(str, unique=True), "geometry": _outline()}, strict=True)
