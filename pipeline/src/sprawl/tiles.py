"""Writes one PMTiles file per flood map, which the browser reads in small pieces."""

from pathlib import Path

import geopandas as gpd
from shapely import make_valid

from .distance import METRIC

# The maps come from 30 m images, so closer zooms would add size and no detail.
MIN_ZOOM, MAX_ZOOM = 9, 13
LAYER = "flood"
MAX_LOSS = 0.1


def write_flood_tiles(floods: dict[str, gpd.GeoDataFrame], folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, flood_map in floods.items():
        path = folder / f"{name}.pmtiles"
        path.unlink(missing_ok=True)
        # Keep the shapes separate. Joined into one, GDAL drops a whole tile of them without a word
        # when it cannot simplify that one shape, which hid most of the 2007 flood when zoomed out.
        wet = flood_map[flood_map["class"] != "dry"]
        wet.to_file(path, driver="PMTiles", layer=LAYER, MINZOOM=MIN_ZOOM, MAXZOOM=MAX_ZOOM)
        check_tiles(path, wet)


def check_tiles(path: Path, wet: gpd.GeoDataFrame) -> None:
    """Stop if the widest view, where shapes are simplified most, has lost part of the map."""
    # GDAL cannot always cut the simplified shapes at tile edges, so accept their small overlap.
    tiles = gpd.read_file(path, ZOOM_LEVEL=MIN_ZOOM, CLIP="NO")
    drawn = gpd.GeoSeries(make_valid(tiles.geometry.array), crs=tiles.crs).to_crs(METRIC).area
    kept = drawn.groupby(tiles["class"]).sum() / wet.area.groupby(wet["class"]).sum()
    if not kept.ge(1 - MAX_LOSS).all():
        raise ValueError(f"{path.name} lost part of the map: {kept.round(2).to_dict()}")
