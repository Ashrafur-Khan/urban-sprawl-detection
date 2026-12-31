import json

import pandera.errors
import pytest
from shapely.geometry import Polygon

from sprawl import export, sample
from sprawl.paths import SAMPLE_DATA


@pytest.fixture(scope="module")
def built():
    return sample.build()


def test_the_committed_files_match_the_code(built, tmp_path):
    export.write(*built, tmp_path)
    for name in ("settlements.geojson", "access.json", "cells.geojson", "services.geojson"):
        assert (tmp_path / name).read_text() == (SAMPLE_DATA / name).read_text(), (
            "run `sprawl sample`"
        )


def test_every_record_says_it_is_made_up(built):
    for table in built:
        assert table["synthetic"].all()
        assert table["name"].str.startswith("Sample ").all()


def test_it_shows_every_state_the_map_must_handle(built):
    settlements, _ = built
    assert set(settlements["confidence"]) == {"low", "medium"}
    assert settlements["flood_2004"].isna().any()
    assert set(settlements["flood_mapped"]) == {True, False}
    assert settlements["water_m"].isna().any()
    assert set(settlements["water_points"].gt(0)) == {True, False}
    assert settlements["health_m"].isna().any()


def test_empty_values_are_null_in_the_file(built, tmp_path):
    export.write(*built, tmp_path)
    for name in ("settlements.geojson", "access.json"):
        text = (tmp_path / name).read_text()
        json.loads(text, parse_constant=lambda bad: pytest.fail(f"{bad} is not valid JSON"))


def test_nothing_from_openstreetmap_reaches_the_settlement_file(built, tmp_path):
    export.write(*built, tmp_path)
    settlements = json.loads((tmp_path / "settlements.geojson").read_text())["features"]
    access = json.loads((tmp_path / "access.json").read_text())
    assert not set(export.FROM_OSM) & set(settlements[0]["properties"])
    assert access["licence"] == "ODbL 1.0"
    assert [row["id"] for row in access["rows"]] == [f["properties"]["id"] for f in settlements]


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("exposure", 101.0),
        ("access_gap", None),
        ("flood_2007", 1.5),
        ("health_m", -1.0),
        ("confidence", "high"),
        ("name", ""),
        ("area_ha", 0.0),
        ("id", "sample-02"),
        ("geometry", Polygon([(0, 0), (1, 1), (1, 0), (0, 1)])),
        ("geometry", None),
    ],
)
def test_a_bad_row_never_reaches_the_map(built, tmp_path, column, value):
    settlements, services = built
    broken = settlements.copy()
    broken.loc[0, column] = value
    with pytest.raises(pandera.errors.SchemaErrors):
        export.write(broken, services, tmp_path)
    assert not (tmp_path / "settlements.geojson").exists()


def test_an_unexpected_column_is_refused(built, tmp_path):
    settlements, services = built
    with pytest.raises(pandera.errors.SchemaErrors):
        export.write(settlements.assign(status="illegal"), services, tmp_path)
