import numpy as np
import openpyxl
import pytest
from shapely.geometry import Polygon

from sprawl.audit import OUTLINES, report


@pytest.fixture
def audit(tmp_path, make_source, zip_vector, square):
    """Audit one file beside a settlement layer of two 100 m squares."""
    zip_vector(
        tmp_path / f"{OUTLINES}.zip",
        [square(0, 0, 100), square(500, 0, 100)],
        kind=["slum", "slum"],
    )

    def run(name="layer", format="zip"):
        manifest = {OUTLINES: make_source(OUTLINES), name: make_source(name, format)}
        return report(manifest, tmp_path)

    return run


def row(text, name):
    return next(line for line in text.splitlines() if line.startswith(f"| {name} |"))


def test_a_missing_file_is_named_and_nothing_is_invented(tmp_path, make_source):
    text = report({OUTLINES: make_source(OUTLINES)}, tmp_path)
    assert "0 of 1 files opened" in text
    assert "not downloaded" in row(text, OUTLINES)


def test_vector_rows_projection_and_overlap(audit, tmp_path, zip_vector, square):
    zip_vector(tmp_path / "layer.zip", [square(0, 0, 100), square(0, 0, 100)], level=["a", "b"])
    line = row(audit(), "layer")
    assert "2 rows" in line
    assert "EPSG:32646" in line
    assert "| 50% |" in line, "stacked polygons must not count twice"


def test_long_lists_become_a_range_and_gaps_are_counted(audit, tmp_path, zip_vector, square):
    shapes = [square(200 * number, 0, 100) for number in range(20)]
    names = [None, *(f"Ward {number}" for number in range(19))]
    zip_vector(tmp_path / "layer.zip", shapes, depth=[*range(20)], ward=names)
    text = audit()
    assert "depth: 20 values, 0 to 19" in text
    assert "ward: 19 values, such as Ward 0, Ward 1, Ward 2; empty in 1 rows" in text


def test_classes_are_listed_with_their_area_and_small_shapes_counted(
    audit, tmp_path, zip_vector, square
):
    shapes = [square(0, 0, 100), square(200, 0, 100), square(400, 0, 40)]
    zip_vector(tmp_path / "layer.zip", shapes, level=["deep", "deep", "shallow"])
    text = audit()
    assert "level: deep (2.0 ha, 50.0% of outlines), shallow (0.2 ha, 0.0% of outlines)" in text
    assert "smallest 0.16, median 1.00, largest 1.00; 1 under 0.25 ha, 1 under 0.4 ha" in text


@pytest.mark.filterwarnings("ignore:'crs' was not provided")
def test_a_layer_without_a_projection_is_flagged(audit, tmp_path, zip_vector, square):
    zip_vector(tmp_path / "layer.zip", [square(0, 0, 100)], crs=None, level=["a"])
    line = row(audit(), "layer")
    assert "**none**" in line
    assert "unknown" in line


def test_broken_shapes_are_counted_and_do_not_stop_the_report(audit, tmp_path, zip_vector, square):
    corners = [*square(0, 0, 100).exterior.coords][:4]
    bow_tie = Polygon([corners[0], corners[2], corners[1], corners[3]])
    zip_vector(tmp_path / "layer.zip", [bow_tie], level=["a|b"])
    text = audit()
    assert "1 invalid" in text
    assert "a\\|b" in text


def test_raster_reports_data_and_marked_pixels_apart(audit, tmp_path, zip_raster):
    pixels = np.zeros((100, 100))
    pixels[90:, :10] = 1
    pixels[90:, 50:60] = 255
    zip_raster(tmp_path / "layer.zip", pixels, nodata=255)
    line = row(audit(), "layer")
    assert "100x100, 10x10 per pixel" in line
    assert "50% (marked: 50%)" in line


def test_a_raster_that_ends_early_covers_only_its_part(audit, tmp_path, zip_raster):
    zip_raster(tmp_path / "layer.zip", np.ones((100, 20)))
    assert "50% (marked: 50%)" in row(audit(), "layer")


def test_rasters_outside_dhaka_are_counted_not_listed(audit, tmp_path, zip_raster):
    tile = np.ones((10, 10))
    offsets = ((0, 100), (900_000, 0), (0, -900_000))
    zip_raster(tmp_path / "layer.zip", tile, tile, tile, offsets=offsets)
    assert "| layer | 2 rasters |" in audit()


def test_spreadsheet_sheets_are_listed(audit, tmp_path):
    book = openpyxl.Workbook()
    book.active.title = "Wards"
    book.active.append(["ward", "depth"])
    book.active.append([1, 0.4])
    book.save(tmp_path / "layer.xlsx")
    assert "| Wards | 2 rows, 2 columns |" in audit(format="xlsx")


@pytest.mark.parametrize("content", [b"PK\x03\x04 cut off", b""])
def test_an_unreadable_file_does_not_hide_the_others(audit, tmp_path, content):
    (tmp_path / "layer.zip").write_bytes(content)
    text = audit()
    assert "could not be opened" in row(text, "layer")
    assert "2 rows" in row(text, OUTLINES)


def test_a_zip_with_no_map_in_it_says_so(audit, tmp_path):
    import zipfile

    with zipfile.ZipFile(tmp_path / "layer.zip", "w") as archive:
        archive.writestr("readme.txt", "nothing here")
    assert "no map layer found" in row(audit(), "layer")
