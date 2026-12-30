import type { Feature, FeatureCollection, MultiPolygon, Point, Polygon } from "geojson";

export const FLOOD_YEARS = [2004, 2007, 2014, 2016] as const;
/** 2016 is shown but not scored, because it marks almost no settlement as flooded. */
export const SCORED_FLOOD_YEARS: readonly FloodYear[] = [2004, 2007, 2014];
export const SERVICE_KINDS = ["health", "shelter", "water"] as const;
/** Distances are only recorded up to here. The pipeline uses the same cap. */
export const CAP_KM = 2;

export type FloodYear = (typeof FLOOD_YEARS)[number];
export type ServiceKind = (typeof SERVICE_KINDS)[number];

/** One settlement as the pipeline exports it. Null means unknown or none mapped, never zero. */
export type Settlement = {
  id: string;
  name: string;
  outline_year: number;
  synthetic: boolean;
  area_ha: number;
  lon: number;
  lat: number;
  exposure: number;
  /** False when no scored flood map shows water in the outline. That does not mean it is safe. */
  flood_mapped: boolean;
  access_gap: number;
  confidence: "low" | "medium" | "high";
} & Record<`flood_${FloodYear}`, number | null> &
  Record<`${ServiceKind}_m`, number | null> &
  Record<`${ServiceKind}_id`, string | null>;

export type Service = { id: string; kind: ServiceKind; name: string | null; synthetic: boolean };

export type Outlines = FeatureCollection<Polygon | MultiPolygon, Settlement>;
export type Services = FeatureCollection<Point, Service>;
/** The default shapes: whole 250 m cells that stand in for the exact outlines. */
export type Cells = FeatureCollection<Polygon | MultiPolygon, { id: string }>;
export type MapData = { outlines: Outlines; cells: Cells; services: Services };

export async function loadMapData(): Promise<MapData> {
  const [outlines, cells, services] = await Promise.all([
    loadFeatures("settlements.geojson", [
      "id",
      "name",
      "outline_year",
      "exposure",
      "flood_mapped",
      "access_gap",
    ]),
    loadFeatures("cells.geojson", ["id"]),
    loadFeatures("services.geojson", ["id", "kind"]),
  ]);
  return {
    outlines: outlines as Outlines,
    cells: cells as Cells,
    services: services as Services,
  };
}

async function loadFeatures(file: string, required: string[]): Promise<FeatureCollection> {
  const response = await fetch(`${import.meta.env.BASE_URL}data/${file}`);
  if (!response.ok) throw new Error(`${file} could not be loaded (${response.status})`);
  const collection: FeatureCollection = await response.json();
  if (!Array.isArray(collection?.features)) throw new Error(`${file} is not a map file`);
  const broken = collection.features.find((feature) => !isComplete(feature, required));
  if (broken) throw new Error(`${file} has an incomplete record: ${broken.properties?.id}`);
  return collection;
}

function isComplete(feature: Feature, required: string[]): boolean {
  return Boolean(feature.geometry) && required.every((key) => feature.properties?.[key] != null);
}
