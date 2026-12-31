"""Opens every download and reports rows, projection, coverage and overlap in one page."""

import zipfile
from collections import Counter
from pathlib import Path

import geopandas as gpd
import numpy as np
import openpyxl
import pandas as pd
import pyogrio
import rasterio
from pyproj import CRS
from rasterio.features import geometry_mask
from rasterio.warp import transform_bounds
from rasterio.windows import Window, from_bounds
from shapely import make_valid

from .distance import KINDS, METRIC, WGS84
from .osm import EXPORTS, read_services
from .sources import Source

OUTLINES = "settlements_2017"
DHAKA = (90.30, 23.65, 90.55, 23.95)
VECTOR_SUFFIXES = {".shp", ".gpkg", ".geojson"}
RASTER_SUFFIXES = {".tif", ".tiff"}
MAX_VALUES = 12
# The smallest areas that the 2017 and 2006/2010 mapping programmes say they kept.
SMALL_HA = (0.25, 0.4)

Bounds = tuple[float, float, float, float]


def report(manifest: dict[str, Source], raw: Path) -> str:
    present = {name: raw / source.filename for name, source in manifest.items()}
    present = {name: path for name, path in present.items() if path.exists()}
    outlines = _outlines(present.get(OUTLINES))
    area = DHAKA if outlines is None else tuple(outlines.to_crs(WGS84).total_bounds)

    lines = [
        "# Data audit",
        "",
        f"{len(present)} of {len(manifest)} files opened. Written by `sprawl audit`; do not edit.",
        "",
        "Overlap is the share of 2017 settlement area that the layer covers.",
        "",
        "| File | Layer | Rows or size | Projection | Bounds (W, S, E, N) | Overlap |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    details = []
    for name, source in manifest.items():
        if name not in present:
            lines.append(_row(name, "**not downloaded**", "", "", "", ""))
            continue
        try:
            rows, notes = _describe(source, present[name], outlines, area)
        except Exception as error:  # one unreadable file must not hide the rest of the report
            rows, notes = [_row(name, f"**could not be opened**: {error}", "", "", "", "")], []
        lines += rows
        details += notes
    if details:
        lines += ["", "## Fields and values", "", *details]
    return "\n".join(lines) + "\n"


def _describe(
    source: Source, path: Path, outlines: gpd.GeoDataFrame | None, area: Bounds
) -> tuple[list[str], list[str]]:
    if source.format == "pdf":
        return [_row(source.name, "document", "", "", "", "")], []
    if source.format == "xlsx":
        return _spreadsheet(source.name, path), []
    if source.name in EXPORTS:
        return _osm(source.name, path, area)
    return _archive(source.name, path, outlines, area)


def _archive(name, path, outlines, area):
    rows, notes, elsewhere = [], [], 0
    vectors, rasters = _members(path)
    for member in vectors:
        for layer in pyogrio.list_layers(member)[:, 0]:
            table = gpd.read_file(member, layer=layer)
            rows.append(
                _row(
                    name,
                    layer,
                    f"{len(table)} rows",
                    _crs(table.crs),
                    _bounds(table),
                    _vector_overlap(table, outlines),
                )
            )
            shares = None if name == OUTLINES else _share_of_outlines(table, outlines)
            notes += _fields(f"{name} / {layer}", table, shares)
    for member in rasters:
        with rasterio.open(member) as raster:
            window = _window(raster, area)
            if window is None:
                elsewhere += 1
                continue
            values, counts = np.unique(raster.read(1, window=window), return_counts=True)
            pixel = "x".join(f"{size:g}" for size in raster.res)
            rows.append(
                _row(
                    name,
                    Path(member).stem,
                    f"{raster.width}x{raster.height}, {pixel} per pixel",
                    _crs(raster.crs),
                    _format_bounds(_lonlat_bounds(raster)),
                    _raster_overlap(raster, outlines),
                )
            )
            counted = sorted(zip(counts.tolist(), values.tolist(), strict=True), reverse=True)
            shown = ", ".join(f"{value:g} ({count} px)" for count, value in counted[:MAX_VALUES])
            notes.append(
                f"- **{_text(Path(member).stem)}** over Dhaka, no data = {raster.nodata}: {shown}"
            )
    if elsewhere:
        rows.append(_row(name, f"{elsewhere} rasters", "", "", "outside Dhaka", "0%"))
    if not rows:
        rows.append(_row(name, "**no map layer found in the zip**", "", "", "", ""))
    return rows, notes


def _members(path: Path) -> tuple[list[str], list[str]]:
    with zipfile.ZipFile(path) as archive:
        names = sorted(n for n in archive.namelist() if not n.startswith("__MACOSX/"))
    prefix = f"/vsizip/{path.resolve()}/"
    vectors = [prefix + n for n in names if Path(n).suffix.lower() in VECTOR_SUFFIXES]
    rasters = [prefix + n for n in names if Path(n).suffix.lower() in RASTER_SUFFIXES]
    return vectors, rasters


def _outlines(path: Path | None) -> gpd.GeoDataFrame | None:
    if path is None:
        return None
    vectors, _ = _members(path)
    if not vectors:
        return None
    table = gpd.read_file(vectors[0])
    return _repaired(table) if table.crs and len(table) else None


def _repaired(table: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    table = table[table.geometry.notna()].to_crs(METRIC)
    return table.set_geometry(make_valid(table.geometry.array))


def _vector_overlap(table: gpd.GeoDataFrame, outlines: gpd.GeoDataFrame | None) -> str:
    if outlines is None or table.crs is None or table.empty:
        return "unknown"
    if not _has_polygons(table):
        return "not polygons"
    settled = outlines.union_all()
    return f"{settled.intersection(_repaired(table).union_all()).area / settled.area:.0%}"


def _raster_overlap(raster, outlines: gpd.GeoDataFrame | None) -> str:
    """Share of settlement area on pixels that hold data, and on pixels above zero."""
    if outlines is None or raster.crs is None:
        return "unknown"
    shapes = outlines.to_crs(raster.crs).geometry
    window = _window(raster, tuple(outlines.to_crs(WGS84).total_bounds))
    if window is None:
        return "0%"
    mask_shape = (window.height, window.width)
    inside = ~geometry_mask(shapes, mask_shape, raster.window_transform(window))
    if not inside.any():
        return "0%"
    band = raster.read(1, window=window, masked=True)
    # Outlines may run past the edge of the raster, so measure against their full area.
    pixel_area = abs(raster.res[0] * raster.res[1])
    settled = shapes.union_all().area / pixel_area
    held = min(1, (inside & ~np.ma.getmaskarray(band)).sum() / settled)
    marked = min(1, (inside & (band.filled(0) > 0)).sum() / settled)
    return f"{held:.0%} (marked: {marked:.0%})"


def _window(raster, area: Bounds) -> Window | None:
    """The part of the raster over `area`, or None if they do not meet."""
    if raster.crs is None:
        return None
    west, south, east, north = transform_bounds(WGS84, raster.crs, *area)
    if west >= raster.bounds.right or east <= raster.bounds.left:
        return None
    if south >= raster.bounds.top or north <= raster.bounds.bottom:
        return None
    window = from_bounds(west, south, east, north, raster.transform)
    row_stop = min(raster.height, int(np.ceil(window.row_off + window.height)))
    col_stop = min(raster.width, int(np.ceil(window.col_off + window.width)))
    row, col = max(0, int(window.row_off)), max(0, int(window.col_off))
    return Window(col, row, col_stop - col, row_stop - row)


def _osm(name: str, path: Path, area: Bounds) -> tuple[list[str], list[str]]:
    services = read_services([path], area)
    kinds = Counter(services["kind"])
    rows = [
        _row(
            name,
            kind,
            f"{kinds[kind]} mapped in Dhaka",
            "EPSG:4326",
            _format_bounds(area),
            "points",
        )
        for kind in KINDS
    ]
    return rows, []


def _spreadsheet(name: str, path: Path) -> list[str]:
    book = openpyxl.load_workbook(path, read_only=True)
    try:
        return [
            _row(name, sheet.title, f"{sheet.max_row} rows, {sheet.max_column} columns", "", "", "")
            for sheet in book.worksheets
        ]
    finally:
        book.close()


def _fields(
    title: str, table: gpd.GeoDataFrame, on_settlements: pd.Series | None = None
) -> list[str]:
    shapes = table.geometry
    kinds = ", ".join(sorted(shapes.geom_type.dropna().unique())) or "no shapes"
    broken = int((~shapes.is_valid & shapes.notna()).sum())
    lines = [f"- **{_text(title)}**: {kinds}; {broken} invalid, {int(shapes.isna().sum())} empty"]
    hectares = None
    if _has_polygons(table):
        hectares = shapes.to_crs(METRIC).area / 10_000
        small = ", ".join(f"{int((hectares < size).sum())} under {size} ha" for size in SMALL_HA)
        lines.append(
            f"  - Area in hectares: smallest {hectares.min():.2f}, median {hectares.median():.2f}, "
            f"largest {hectares.max():.2f}; {small}"
        )
    for column in table.columns.drop(shapes.name):
        lines.append(f"  - {_text(column)}: {_values(table[column], hectares, on_settlements)}")
    return lines


def _values(column: pd.Series, hectares: pd.Series | None, on_settlements: pd.Series | None) -> str:
    """The range of a measure, or each value of what is probably a class, with its area."""
    values = column.dropna().unique()
    if len(values) == 0:
        return "always empty"
    gaps = f"; empty in {column.isna().sum()} rows" if column.isna().any() else ""
    if len(values) > MAX_VALUES:
        if pd.api.types.is_numeric_dtype(column):
            return f"{len(values)} values, {column.min():g} to {column.max():g}{gaps}"
        return f"{len(values)} values, such as {', '.join(_text(v) for v in values[:3])}{gaps}"
    if hectares is None:
        return ", ".join(_text(value) for value in values) + gaps

    def measure(value) -> str:
        rows = column == value
        share = "" if on_settlements is None else f", {on_settlements[rows].sum():.1%} of outlines"
        return f"{_text(value)} ({hectares[rows].sum():.1f} ha{share})"

    return ", ".join(measure(value) for value in values) + gaps


def _share_of_outlines(
    table: gpd.GeoDataFrame, outlines: gpd.GeoDataFrame | None
) -> pd.Series | None:
    """How much of all settlement area each row covers."""
    if outlines is None or not _has_polygons(table):
        return None
    rows = _repaired(table)[["geometry"]].rename_axis("row").reset_index()
    pieces = rows.overlay(outlines[["geometry"]], how="intersection", keep_geom_type=True)
    shares = pieces.area.groupby(pieces["row"]).sum() / outlines.area.sum()
    return shares.reindex(table.index, fill_value=0)


def _has_polygons(table: gpd.GeoDataFrame) -> bool:
    return table.crs is not None and table.geom_type.isin(["Polygon", "MultiPolygon"]).any()


def _lonlat_bounds(raster) -> Bounds:
    return transform_bounds(raster.crs, WGS84, *raster.bounds)


def _bounds(table: gpd.GeoDataFrame) -> str:
    if table.crs is None or table.empty:
        return "unknown"
    return _format_bounds(table.to_crs(WGS84).total_bounds)


def _format_bounds(bounds) -> str:
    return ", ".join(f"{edge:.3f}" for edge in bounds)


def _crs(crs) -> str:
    if crs is None:
        return "**none**"
    crs = CRS.from_user_input(crs)
    return f"EPSG:{crs.to_epsg()}" if crs.to_epsg() else _text(crs.name)


def _row(*cells: str) -> str:
    return "| " + " | ".join(_text(cell) for cell in cells) + " |"


def _text(value) -> str:
    """Values come from other people's files, so keep them from breaking the table."""
    return " ".join(str(value).split()).replace("|", "\\|")[:200]
