import pytest
from shapely.geometry import Point, box

from sprawl.osm import read_services

INSIDE = (90.3, 23.7, 90.5, 23.9)


def place(number, lon=90.4, **tags):
    return Point(lon, 23.8), {"id": f"node/{number}"} | tags


@pytest.fixture
def services(zip_export):
    def read(*places, second=()):
        paths = [zip_export("osm_health", *places)]
        if second:
            paths.append(zip_export("osm_points_of_interest", *second))
        return read_services(paths, INSIDE).set_index("id")

    return read


def test_reads_each_kind_and_ignores_the_rest(services):
    found = services(
        place(1, amenity="hospital", name="City Hospital"),
        place(2, healthcare="clinic"),
        place(3, amenity="community_centre"),
        place(4, man_made="water_tap"),
        place(5, amenity="restaurant"),
        place(6, lon=91.4, amenity="hospital"),
        place(7, amenity="pharmacy"),
        place(8, amenity="shelter"),
    )
    assert found["kind"].to_dict() == {
        "node/1": "health",
        "node/2": "health",
        "node/3": "shelter",
        "node/4": "water",
    }
    assert found.loc["node/1", "name"] == "City Hospital"
    assert not found["synthetic"].any()


def test_a_place_in_both_exports_or_with_two_tags_counts_once(services):
    both = place(1, amenity="hospital", healthcare="hospital")
    mixed = place(2, amenity="school", man_made="water_well")
    found = services(both, second=[both, mixed])
    assert found["kind"].to_dict() == {"node/1": "health", "node/2": "shelter"}


def test_a_school_drawn_as_a_compound_becomes_one_point_inside_it(services):
    compound = box(90.40, 23.80, 90.41, 23.81)
    found = services((compound, {"id": "way/9", "amenity": "school"}))
    assert found.geom_type.tolist() == ["Point"]
    assert compound.contains(found.geometry.iloc[0])


def test_a_place_with_no_shape_is_skipped(services):
    found = services(place(1, amenity="clinic"), (None, {"id": "way/2", "amenity": "clinic"}))
    assert found.index.tolist() == ["node/1"]


def test_nothing_found_is_an_empty_table_not_an_error(services):
    found = services(place(1))
    assert found.empty
    assert "kind" in found
