import geopandas as gpd
import pandas as pd
import pytest
from conftest import X, Y
from shapely.geometry import Point

from sprawl.distance import METRIC, WGS84, add_nearest, add_water_points, count_places


@pytest.fixture
def settlement(square):
    """One 200 m square whose centre is 100 m along each axis."""
    return gpd.GeoDataFrame(geometry=[square(0, 0, 200)], crs=METRIC)


def points(*places):
    return gpd.GeoDataFrame(
        {"id": [name for name, *_ in places], "kind": [kind for _, kind, *_ in places]},
        geometry=[Point(X + 100 + east, Y + 100) for *_, east in places],
        crs=METRIC,
    )


def test_picks_the_nearest_of_each_kind(settlement):
    row = add_nearest(
        settlement, points(("far", "health", 900), ("near", "health", -300), ("s", "shelter", 50))
    ).iloc[0]
    assert (row.health_id, row.health_m) == ("near", 300)
    assert (row.shelter_id, row.shelter_m) == ("s", 50)


def test_nothing_mapped_and_too_far_both_read_as_empty(settlement):
    row = add_nearest(settlement, points(("far", "health", 2001))).iloc[0]
    assert row[["health_id", "water_id"]].tolist() == [None, None]
    assert row[["health_m", "water_m"]].isna().all()


def test_a_service_exactly_at_the_cap_counts(settlement):
    assert add_nearest(settlement, points(("edge", "health", 2000))).iloc[0].health_m == 2000


def test_a_tie_gives_one_row(settlement):
    result = add_nearest(settlement, points(("a", "water", 100), ("b", "water", -100)))
    assert len(result) == 1
    assert result.iloc[0].water_m == 100


def test_works_from_longitude_and_latitude(settlement):
    services = points(("a", "health", 400)).to_crs(WGS84)
    row = add_nearest(settlement.to_crs(WGS84), services).iloc[0]
    assert row.health_m == pytest.approx(400, abs=1)
    assert (row.lon, row.lat) == pytest.approx((90.4, 23.77), abs=0.1)


def test_a_bent_outline_is_measured_from_inside_it(square):
    bent = square(0, 0, 300).difference(square(100, 100, 200))
    row = add_nearest(gpd.GeoDataFrame(geometry=[bent], crs=METRIC), points()).iloc[0]
    centre = gpd.GeoSeries([Point(row.lon, row.lat)], crs=WGS84).to_crs(METRIC).iloc[0]
    assert bent.contains(centre)


def test_water_points_count_only_inside_the_outline(settlement, square):
    both = gpd.GeoDataFrame(geometry=[square(50_000, 0, 200), square(0, 0, 200)], crs=METRIC)
    services = points(
        ("old", "water", -50), ("new", "water", 50), ("out", "water", 150), ("h", "health", 0)
    ).assign(added=[2015, 2024, 2026, 2026])
    result = add_water_points(both, services)
    assert result["water_points"].tolist() == [0, 2]
    assert result["water_newest"].isna().tolist() == [True, False]
    assert result["water_newest"].iloc[1] == 2024


def test_a_water_point_of_unknown_age_still_counts(settlement):
    row = add_water_points(settlement, points(("a", "water", 0)).assign(added=None)).iloc[0]
    assert row.water_points == 1
    assert pd.isna(row.water_newest)


def test_places_of_any_kind_are_counted_up_to_the_cap(settlement, square):
    both = gpd.GeoDataFrame(geometry=[square(50_000, 0, 200), square(0, 0, 200)], crs=METRIC)
    places = points(("a", "cafe", 10), ("b", "shop", 1990), ("c", "shop", 2010)).geometry
    assert count_places(both, places).tolist() == [0, 2]
    assert count_places(settlement, places.iloc[:0]).tolist() == [0]
