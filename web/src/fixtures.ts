import type { Feature, Polygon } from "geojson";
import type { MapData, Settlement } from "./data";

export function settlement(id: string, changes: Partial<Settlement> = {}): Settlement {
  return {
    id,
    name: `Sample ${id}`,
    outline_year: 2017,
    synthetic: true,
    area_ha: 5,
    lon: 90.4,
    lat: 23.8,
    flood_2004: 0.5,
    flood_2007: 0.5,
    flood_2014: 0.5,
    flood_2016: 0.5,
    health_m: 500,
    health_id: "h1",
    shelter_m: 1500,
    shelter_id: "s1",
    water_m: 900,
    water_id: "w1",
    water_points: 0,
    water_newest: null,
    mapped_places: 500,
    exposure: 50,
    flood_mapped: true,
    access_gap: 50,
    confidence: "medium",
    ...changes,
  };
}

/** What access.json holds. The loader joins it to the outlines by id. */
export function accessFile(...settlements: Settlement[]) {
  return { licence: "ODbL 1.0", source: "OpenStreetMap", rows: settlements };
}

export function mapData(...settlements: Settlement[]): MapData {
  return {
    outlines: { type: "FeatureCollection", features: settlements.map(triangle) },
    cells: { type: "FeatureCollection", features: settlements.map(triangle) },
    services: { type: "FeatureCollection", features: [] },
  };
}

function triangle(properties: Settlement): Feature<Polygon, Settlement> {
  const { lon, lat } = properties;
  const ring = [
    [lon, lat],
    [lon + 0.01, lat],
    [lon, lat + 0.01],
    [lon, lat],
  ];
  return { type: "Feature", properties, geometry: { type: "Polygon", coordinates: [ring] } };
}
