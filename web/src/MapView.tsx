import type { FeatureCollection, LineString } from "geojson";
import {
  type ExpressionSpecification,
  type GeoJSONSource,
  LngLatBounds,
  Map as MapLibre,
  NavigationControl,
  Popup,
  ScaleControl,
  type StyleSpecification,
  setWorkerUrl,
} from "maplibre-gl";
import workerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?url";
import { useEffect, useRef, useState } from "react";
import { type MapData, SERVICE_KINDS, type Settlement } from "./data";
import { mapIcon } from "./icons";
import type { Ranked } from "./rank";

setWorkerUrl(workerUrl);

/** OpenFreeMap needs no key and no account. Without it the settlements still draw, on blank ground. */
const BASEMAP = "https://tiles.openfreemap.org/styles/positron";
/** Extra room at the top keeps settlements clear of the outline switch. */
const PADDING_PX = { top: 88, right: 48, bottom: 48, left: 48 };
const BASEMAP_TIMEOUT_MS = 5000;
const BLANK: StyleSpecification = {
  version: 8,
  sources: {},
  layers: [{ id: "ground", type: "background", paint: { "background-color": "#e8ebe6" } }],
};
/** Below this zoom shapes are too small to tap, so each settlement is a dot and services hide. */
const CLOSE_UP_ZOOM = 12;
const TAPPABLE = ["dots", "shapes"];
const EMPTY: FeatureCollection = { type: "FeatureCollection", features: [] };
const EMPTY_LINES: FeatureCollection<LineString> = { type: "FeatureCollection", features: [] };

/** Priority 0 to 100, light to dark, and grey for no mapped flooding. The legend in style.css uses the same five steps. */
const PRIORITY_COLOUR = [
  "case",
  ["==", ["get", "priority"], null],
  "#8b979c",
  [
    "interpolate",
    ["linear"],
    ["get", "priority"],
    ...[10, "#f6d5bf", 30, "#e9a27f", 50, "#d2714f", 70, "#a8452b", 90, "#6f2413"],
  ],
] as unknown as ExpressionSpecification;

type Props = {
  data: MapData;
  ranked: Ranked[];
  selected: Ranked | undefined;
  onSelect: (id: string) => void;
};

export function MapView({ data, ranked, selected, onSelect }: Props) {
  const container = useRef<HTMLDivElement>(null);
  const [map, setMap] = useState<MapLibre>();
  const [hasBasemap, setHasBasemap] = useState(true);
  const [exact, setExact] = useState(false);

  useEffect(() => {
    let live: MapLibre | undefined;
    let cancelled = false;
    loadBasemap().then((basemap) => {
      if (cancelled) return;
      setHasBasemap(basemap !== undefined);
      live = createMap(container.current as HTMLDivElement, basemap ?? BLANK, data);
      live.on("click", TAPPABLE, ({ features }) => onSelect(features?.[0]?.properties.id));
      live.on("load", () => setMap(live));
    });
    return () => {
      cancelled = true;
      live?.remove();
      setMap(undefined);
    };
  }, [data, onSelect]);

  useEffect(() => {
    source(map, "shapes")?.setData(withPriority(exact ? data.outlines : data.cells, ranked));
    source(map, "centres")?.setData(centres(ranked));
  }, [map, data, ranked, exact]);

  const selectedId = selected?.id;
  // biome-ignore lint/correctness/useExhaustiveDependencies: re-ranking must not move the map.
  useEffect(() => {
    if (!map) return;
    map.setFilter("shape-selected", ["==", ["get", "id"], selectedId ?? ""]);
    const lines = selected ? linesToNearest(data, selected) : EMPTY_LINES;
    source(map, "nearest")?.setData(lines);
    const view = selected
      ? [centreOf(selected), ...lines.features.flatMap(({ geometry }) => geometry.coordinates)]
      : data.outlines.features.map(({ properties }) => centreOf(properties));
    map.resize(); // Opening the details narrows the map on a wide screen.
    map.fitBounds(boundsOf(view), { padding: PADDING_PX, maxZoom: 14 });
  }, [map, data, selectedId]);

  return (
    <div className="map">
      <section ref={container} className="map-canvas" aria-label="Map of settlements" />
      <div className="map-notes">
        <label>
          <input
            type="checkbox"
            id="exact-outlines"
            checked={exact}
            onChange={(event) => setExact(event.target.checked)}
          />
          Exact outlines
        </label>
        {!hasBasemap && <p>Background map unavailable</p>}
      </div>
    </div>
  );
}

async function loadBasemap(): Promise<StyleSpecification | undefined> {
  try {
    const response = await fetch(BASEMAP, { signal: AbortSignal.timeout(BASEMAP_TIMEOUT_MS) });
    return response.ok ? await response.json() : undefined;
  } catch {
    return undefined;
  }
}

function createMap(container: HTMLElement, style: StyleSpecification, data: MapData): MapLibre {
  const map = new MapLibre({
    container,
    style,
    bounds: boundsOf(data.outlines.features.map(({ properties }) => centreOf(properties))),
    fitBoundsOptions: { padding: PADDING_PX },
    dragRotate: false,
    pitchWithRotate: false,
    attributionControl: { compact: true },
  });
  map.touchZoomRotate.disableRotation();
  map.addControl(new NavigationControl({ showCompass: false }), "top-right");
  map.addControl(new ScaleControl(), "bottom-left");
  map.on("load", () => addLayers(map, data));
  addTooltip(map);
  return map;
}

function addLayers(map: MapLibre, data: MapData): void {
  for (const kind of SERVICE_KINDS) map.addImage(kind, mapIcon(kind), { pixelRatio: 2 });
  map.addSource("shapes", { type: "geojson", data: EMPTY });
  map.addSource("centres", { type: "geojson", data: EMPTY });
  map.addSource("services", { type: "geojson", data: data.services });
  map.addSource("nearest", { type: "geojson", data: EMPTY });

  const firstLabel = map.getStyle().layers.find(({ type }) => type === "symbol")?.id;
  map.addLayer(
    {
      id: "shapes",
      type: "fill",
      source: "shapes",
      paint: { "fill-color": PRIORITY_COLOUR, "fill-opacity": 0.9 },
    },
    firstLabel,
  );
  map.addLayer(
    {
      id: "shape-edges",
      type: "line",
      source: "shapes",
      paint: { "line-color": "#fff", "line-width": 1.5 },
    },
    firstLabel,
  );
  map.addLayer({
    id: "nearest",
    type: "line",
    source: "nearest",
    paint: { "line-color": "#14232b", "line-width": 2, "line-dasharray": [2, 1.5] },
  });
  map.addLayer({
    id: "shape-selected",
    type: "line",
    source: "shapes",
    filter: ["==", ["get", "id"], ""],
    paint: { "line-color": "#14232b", "line-width": 3.5 },
  });
  map.addLayer({
    id: "services",
    type: "symbol",
    source: "services",
    minzoom: CLOSE_UP_ZOOM,
    layout: { "icon-image": ["get", "kind"], "icon-allow-overlap": true },
  });
  map.addLayer({
    id: "dots",
    type: "circle",
    source: "centres",
    maxzoom: CLOSE_UP_ZOOM,
    paint: {
      "circle-color": PRIORITY_COLOUR,
      "circle-radius": 9,
      "circle-stroke-color": "#fff",
      "circle-stroke-width": 2,
    },
  });
}

function addTooltip(map: MapLibre): void {
  const popup = new Popup({ closeButton: false, closeOnClick: false, offset: 8 });
  map.on("mousemove", TAPPABLE, ({ features, lngLat }) => {
    map.getCanvas().style.cursor = "pointer";
    const { name, rank } = features?.[0]?.properties ?? {};
    popup
      .setLngLat(lngLat)
      .setText(rank ? `${name}, rank ${rank}` : `${name}, no mapped flooding`)
      .addTo(map);
  });
  map.on("mouseleave", TAPPABLE, () => {
    map.getCanvas().style.cursor = "";
    popup.remove();
  });
}

function source(map: MapLibre | undefined, id: string): GeoJSONSource | undefined {
  return map?.getSource<GeoJSONSource>(id);
}

type Position = [number, number];

function centreOf({ lon, lat }: Settlement): Position {
  return [lon, lat];
}

function boundsOf(positions: number[][]): LngLatBounds {
  const bounds = new LngLatBounds();
  for (const position of positions) bounds.extend(position as Position);
  return bounds;
}

/** Lowest priority first, so the dots that matter most are drawn on top. */
function centres(ranked: Ranked[]): FeatureCollection {
  return {
    type: "FeatureCollection",
    features: ranked.toReversed().map((settlement) => ({
      type: "Feature",
      properties: settlement,
      geometry: { type: "Point", coordinates: centreOf(settlement) },
    })),
  };
}

/** Joins scores to shapes, lowest priority first, so shared cells show the settlement on top. */
function withPriority(shapes: MapData["cells"], ranked: Ranked[]): FeatureCollection {
  const byId = new Map(shapes.features.map((shape) => [shape.properties.id, shape.geometry]));
  return {
    type: "FeatureCollection",
    features: ranked.toReversed().flatMap((settlement) => {
      const geometry = byId.get(settlement.id);
      return geometry ? [{ type: "Feature", properties: settlement, geometry }] : [];
    }),
  };
}

function linesToNearest({ services }: MapData, from: Ranked): FeatureCollection<LineString> {
  const nearest = new Set(SERVICE_KINDS.map((kind) => from[`${kind}_id`]));
  return {
    type: "FeatureCollection",
    features: services.features
      .filter(({ properties }) => nearest.has(properties.id))
      .map(({ geometry, properties }) => ({
        type: "Feature",
        properties: { kind: properties.kind },
        geometry: {
          type: "LineString",
          coordinates: [centreOf(from), geometry.coordinates],
        },
      })),
  };
}
