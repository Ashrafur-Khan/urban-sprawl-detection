import geopandas as gpd
import pytest
from conftest import X, Y
from shapely.geometry import box

from sprawl.distance import METRIC, WGS84
from sprawl.flood import flooded_share, read_flood_map
from sprawl.tiles import check_tiles, write_flood_tiles

EVERYWHERE = box(X - 5000, Y - 5000, X + 5000, Y + 5000)


def flood_map(*rows):
    """A dry map of 10 km by 10 km, with the given shapes laid over it."""
    classes, shapes = zip(("dry", EVERYWHERE), *rows, strict=True)
    return gpd.GeoDataFrame({"class": classes}, geometry=[*shapes], crs=METRIC)


@pytest.fixture
def share(square):
    """Flooded share of one 200 m square."""
    outline = gpd.GeoSeries([square(0, 0, 200)], crs=METRIC)
    return lambda *rows: flooded_share(outline, flood_map(*rows)).iloc[0]


def test_dry_ground_and_permanent_water_are_not_flooding(share):
    assert share() == 0
    assert share(("water", EVERYWHERE)) == 0


def test_water_all_round_is_one(share):
    assert share(("flooded", EVERYWHERE)) == 1


def test_flooding_counts_up_to_100_m_away_and_no_further(share):
    near, far = box(X + 250, Y, X + 300, Y + 200), box(X + 301, Y, X + 900, Y + 200)
    reach = 200**2 + 4 * 200 * 100 + 3.1365 * 100**2  # the square, its sides and round corners
    assert share(("flooded", near)) == pytest.approx(50 * 200 / reach, abs=1e-3)
    assert share(("flooded", far)) == 0


def test_overlapping_flood_shapes_count_once(share):
    half = box(X - 500, Y - 500, X + 100, Y + 500)
    assert share(("flooded", half), ("flooded", half)) == pytest.approx(0.5, abs=1e-3)


def test_a_map_that_misses_part_of_the_reach_gives_no_answer(square):
    edge = 5000 - 200
    outlines = gpd.GeoSeries([square(edge, 0, 100), square(edge + 50, 0, 100)], crs=METRIC)
    shares = flooded_share(outlines, flood_map(("flooded", EVERYWHERE)))
    assert shares.notna().tolist() == [True, False]


def test_rows_keep_their_order_and_projection_does_not_matter(square):
    outlines = gpd.GeoSeries([square(3000, 0, 100), square(0, 0, 100)], index=[7, 3], crs=METRIC)
    shares = flooded_share(outlines.to_crs(WGS84), flood_map(("flooded", square(-500, -500, 1100))))
    assert shares.to_dict() == {7: 0, 3: 1}


class TestReading:
    @pytest.fixture
    def path(self, tmp_path):
        return tmp_path / "flood.zip"

    def test_2007_takes_the_class_from_the_spare_column(self, path, zip_vector, square):
        shapes = [square(0, 0, 100), square(100, 0, 100), square(200, 0, 100)]
        names = {
            "WATERTYPE": ["Water body", None, None],
            "watertype_": [None, "Flooded", "Non-flooded"],
        }
        zip_vector(path, shapes, HazardCode=[1, 0, 1], **names)
        assert read_flood_map(path)["class"].tolist() == ["water", "flooded", "dry"]

    @pytest.mark.parametrize("name", ["Cloud", None])
    def test_an_unknown_class_stops_the_run(self, path, zip_vector, square, name):
        zip_vector(path, [square(0, 0, 100)] * 2, WATERTYPE=["Flooded", name])
        with pytest.raises(ValueError, match="unknown class"):
            read_flood_map(path)


class TestTiles:
    @pytest.fixture
    def wet(self, square):
        return flood_map(("flooded", square(0, 0, 3000)), ("water", square(4000, 0, 900)))

    def test_they_hold_flooding_and_water_but_no_dry_ground(self, tmp_path, wet):
        for _ in range(2):  # A second run replaces the file.
            write_flood_tiles({"flood_2004": wet}, tmp_path)
        tiles = gpd.read_file(tmp_path / "flood_2004.pmtiles")
        assert set(tiles["class"]) == {"flooded", "water"}

    @pytest.mark.parametrize("missing", ["part", "all"])
    def test_tiles_that_lost_flooding_stop_the_run(self, tmp_path, wet, square, missing):
        write_flood_tiles({"flood_2004": wet}, tmp_path)
        extra = [("flooded", square(0, 3500, 1500))] if missing == "part" else []
        source = flood_map(*wet[["class", "geometry"]].values.tolist()[1:], *extra)[1:]
        if missing == "all":
            source["class"] = source["class"].replace("water", "deep water")
        with pytest.raises(ValueError, match="lost part of the map"):
            check_tiles(tmp_path / "flood_2004.pmtiles", source)
