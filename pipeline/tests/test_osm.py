import pytest

from sprawl.osm import read_services

INSIDE = (90.3, 23.7, 90.5, 23.9)


def node(number, lon, lat, **tags):
    tag_lines = "".join(f'<tag k="{k}" v="{v}"/>' for k, v in tags.items())
    return f'<node id="{number}" version="1" lat="{lat}" lon="{lon}">{tag_lines}</node>'


@pytest.fixture
def osm_file(tmp_path):
    def write(*nodes, ways=""):
        path = tmp_path / "extract.osm"
        path.write_text(f'<osm version="0.6">{"".join(nodes)}{ways}</osm>')
        return path

    return write


def test_reads_each_kind_and_ignores_the_rest(osm_file):
    path = osm_file(
        node(1, 90.40, 23.80, amenity="hospital", name="City Hospital"),
        node(2, 90.41, 23.80, healthcare="clinic"),
        node(3, 90.42, 23.80, amenity="community_centre"),
        node(4, 90.43, 23.80, man_made="water_tap"),
        node(5, 90.44, 23.80, amenity="restaurant"),
        node(6, 91.40, 23.80, amenity="hospital"),
        node(7, 90.45, 23.80, amenity="pharmacy"),
        node(8, 90.46, 23.80, amenity="shelter"),
        node(9, 90.47, 23.80, social_facility="shelter"),
    )
    services = read_services(path, INSIDE).set_index("id")
    assert services["kind"].to_dict() == {
        "n1": "health",
        "n2": "health",
        "n3": "shelter",
        "n4": "water",
        "n9": "shelter",
    }
    assert services.loc["n1", "name"] == "City Hospital"


def test_a_place_with_two_matching_tags_counts_once(osm_file):
    path = osm_file(node(1, 90.40, 23.80, amenity="hospital", healthcare="hospital"))
    assert len(read_services(path, INSIDE)) == 1


def test_a_school_drawn_as_a_building_becomes_one_point(osm_file):
    corners = [(90.40, 23.80), (90.41, 23.80), (90.41, 23.81), (90.40, 23.81)]
    nodes = [node(number, *corner) for number, corner in enumerate(corners, start=1)]
    refs = "".join(f'<nd ref="{ref}"/>' for ref in (1, 2, 3, 4, 1))
    way = f'<way id="9" version="1">{refs}<tag k="amenity" v="school"/></way>'
    services = read_services(osm_file(*nodes, ways=way), INSIDE)
    assert services[["id", "kind"]].values.tolist() == [["w9", "shelter"]]
    assert services.geom_type.tolist() == ["Point"]


def test_nothing_found_is_an_empty_table_not_an_error(osm_file):
    services = read_services(osm_file(node(1, 90.40, 23.80)), INSIDE)
    assert services.empty
    assert "kind" in services
