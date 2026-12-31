import geopandas as gpd
import pytest
from shapely.geometry import Point

from sprawl import export
from sprawl.dhaka import build, read_floods
from sprawl.distance import METRIC, WGS84
from sprawl.score import FLOOD_COLUMNS


@pytest.fixture
def built(tmp_path, zip_vector, zip_export, square):
    """Two settlements: one under water beside a clinic, one dry and far from everything."""
    zip_vector(
        tmp_path / "settlements_2017.zip",
        [square(0, 0, 200), square(9000, 0, 200)],
        ID=[7, 1300],
        AL3_NAMEF=["Ward - 07", "Sultanganj (Kamrangirchar)"],
    )
    for column in FLOOD_COLUMNS:
        zip_vector(
            tmp_path / f"{column}.zip",
            [square(-500, -500, 1500), square(-20_000, -20_000, 40_000)],
            WATERTYPE=["Flooded", "Non-flooded"],
        )
    clinic = square(500, 50, 100).centroid
    lonlat = _lonlat(clinic)
    zip_export("osm_health", (lonlat, {"id": "node/1", "amenity": "clinic"}))
    zip_export("osm_points_of_interest", (lonlat, {"id": "node/2", "amenity": "school"}))
    return build(tmp_path, read_floods(tmp_path))


def _lonlat(point: Point) -> Point:
    return gpd.GeoSeries([point], crs=METRIC).to_crs(WGS84).iloc[0]


def test_floods_and_distances_reach_the_right_settlement(built):
    wet, dry = (row for _, row in built[0].iterrows())
    assert (wet.id, wet["name"], wet.exposure, wet.flood_mapped) == (
        "0007",
        "Settlement 7, Ward 7",
        100,
        True,
    )
    assert wet.health_m == pytest.approx(450, abs=2)
    assert (wet.health_id, wet.shelter_id, wet.confidence) == ("node/1", "node/2", "low")
    assert (wet.mapped_places, dry.mapped_places) == (1, 0)
    assert (wet.water_points, dry.water_points) == (0, 0)
    assert (dry["name"], dry.exposure, dry.flood_mapped) == (
        "Settlement 1300, Sultanganj (Kamrangirchar)",
        0,
        False,
    )
    assert (dry.health_id, dry.access_gap, dry.confidence) == (None, 100, "low")


def test_the_real_tables_pass_the_checks_and_say_they_are_real(built, tmp_path):
    export.write(*built, tmp_path / "out")
    assert not any(table["synthetic"].any() for table in built)
