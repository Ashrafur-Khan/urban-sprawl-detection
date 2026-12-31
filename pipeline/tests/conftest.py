import json
import zipfile

import geopandas as gpd
import numpy as np
import pytest
import rasterio
from shapely.geometry import box, mapping

from sprawl.distance import METRIC
from sprawl.sources import Source

# A corner in central Dhaka, in metres, so fixtures are easy to reason about.
X, Y = 235_000, 2_630_000


@pytest.fixture
def make_source():
    def make(name="thing", format="zip", **changes):
        fields = {
            "title": "A thing",
            "used_for": "Testing",
            "page": "https://example.org",
            "url": "https://example.org/thing.zip",
            "licence": "CC0",
            "published": "2026",
            "retrieved": None,
            "bytes": None,
            "sha256": None,
        }
        return Source(name=name, format=format, **(fields | changes))

    return make


@pytest.fixture
def square():
    """A square polygon, given its offset and size in metres."""
    return lambda x, y, size: box(X + x, Y + y, X + x + size, Y + y + size)


@pytest.fixture
def zip_vector(tmp_path):
    """Write shapes to a zipped shapefile, the way the World Bank publishes them."""

    def write(path, shapes, crs=METRIC, **columns):
        stem = tmp_path / f"build-{path.stem}"
        stem.mkdir()
        gpd.GeoDataFrame(columns, geometry=shapes, crs=crs).to_file(stem / "layer.shp")
        with zipfile.ZipFile(path, "w") as archive:
            for part in stem.iterdir():
                archive.write(part, part.name)

    return write


@pytest.fixture
def zip_raster(tmp_path):
    """Write one 10 m raster per array, each with its top-left corner at the given offset."""

    def write(path, *arrays, offsets=((0, 1000),), nodata=None):
        with zipfile.ZipFile(path, "w") as archive:
            for number, (array, (x, y)) in enumerate(zip(arrays, offsets, strict=True)):
                tile = tmp_path / f"{path.stem}-{number}.tif"
                height, width = array.shape
                with rasterio.open(
                    tile,
                    "w",
                    driver="GTiff",
                    height=height,
                    width=width,
                    count=1,
                    dtype=np.uint8,
                    crs=METRIC,
                    transform=rasterio.transform.from_origin(X + x, Y + y, 10, 10),
                    nodata=nodata,
                ) as raster:
                    raster.write(array.astype(np.uint8), 1)
                archive.write(tile, tile.name)

    return write


@pytest.fixture
def zip_export(tmp_path):
    """Write places to a zipped GeoJSON beside a readme, the way HOT publishes OpenStreetMap."""

    def write(name, *places):
        path = tmp_path / f"{name}.zip"
        features = [
            {
                "type": "Feature",
                "geometry": geometry and mapping(geometry),
                "properties": {"name": None, "amenity": None} | tags,
            }
            for geometry, tags in places
        ]
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("README.txt", "about")
            archive.writestr(
                "places.geojson", json.dumps({"type": "FeatureCollection", "features": features})
            )
        return path

    return write
