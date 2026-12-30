import geopandas as gpd
import pytest
from conftest import X, Y

from sprawl.cells import CELL_M, approximate
from sprawl.distance import METRIC

# conftest places squares relative to (X, Y), which is a corner of the 250 m grid.
assert X % CELL_M == Y % CELL_M == 0


@pytest.fixture
def cells(square):
    """The approximate shape of one outline, in metres."""

    def build(*outlines):
        table = gpd.GeoDataFrame(
            {"id": [str(n) for n in range(len(outlines))]}, geometry=[*outlines]
        )
        return approximate(table.set_crs(METRIC)).to_crs(METRIC).geometry

    return build


def count(shape):
    return round(shape.area / CELL_M**2, 2)


def test_a_small_outline_fills_one_cell_and_hides_its_exact_place(cells, square):
    first, second = cells(square(10, 10, 20), square(200, 180, 30))
    assert count(first) == count(second) == 1
    assert first.symmetric_difference(second).area < 100


def test_a_small_outline_across_four_cells_still_shows_once(cells, square):
    assert count(cells(square(240, 240, 20))[0]) == 1


def test_a_large_outline_keeps_the_cells_it_half_fills(cells, square):
    assert count(cells(square(0, 0, 600))[0]) == 4
    assert count(cells(square(0, 0, 700))[0]) == 9


def test_every_outline_gets_a_shape(cells, square):
    ring = square(0, 0, 700).difference(square(20, 20, 660))
    assert (cells(ring, square(0, 0, 1)).area > 0).all()
