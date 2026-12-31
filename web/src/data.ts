import type { Feature, FeatureCollection, MultiPolygon, Point, Polygon } from "geojson";

export const FLOOD_YEARS = [2004, 2007, 2014, 2016] as const;
/** 2016 is shown but not scored, because it marks almost no settlement as flooded. */
export const SCORED_FLOOD_YEARS: readonly FloodYear[] = [2004, 2007, 2014];
export const SERVICE_KINDS = ["health", "shelter", "water"] as const;
/** Distances are only recorded up to here. The pipeline uses the same cap. */
export const CAP_KM = 2;
/** With fewer places mapped nearby, confidence is always low. The pipeline uses the same number. */
export const MIN_PLACES = 100;
/** Water points added before this are drawn hollow, because much may have changed since. */
export const RECENT_SINCE = 2020;

/** Must match FROM_OSM in the pipeline's export: these come in a file of their own. */
type Access = {
  /** Places of any kind that OpenStreetMap has within the cap. */
  mapped_places: number;
  /** Mapped inside the outline. Zero means not mapped yet, never that there is no water. */
  water_points: number;
  /** About when the newest was added to OpenStreetMap. Null when there is none or nobody knows. */
  water_newest: number | null;
  access_gap: number;
  confidence: "low" | "medium";
} & Record<`${ServiceKind}_m`, number | null> &
  Record<`${ServiceKind}_id`, string | null>;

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
} & Record<`flood_${FloodYear}`, number | null> &
  Access;

export type Service = {
  id: string;
  kind: ServiceKind;
  name: string | null;
  /** About when it was added to OpenStreetMap, which is not when anyone last checked it. */
  added: number | null;
  synthetic: boolean;
};

export type Outlines = FeatureCollection<Polygon | MultiPolygon, Settlement>;
export type Services = FeatureCollection<Point, Service>;
/** The default shapes: whole 250 m cells that stand in for the exact outlines. */
export type Cells = FeatureCollection<Polygon | MultiPolygon, { id: string }>;
export type MapData = { outlines: Outlines; cells: Cells; services: Services };

export async function loadMapData(): Promise<MapData> {
  const [outlines, access, cells, services] = await Promise.all([
    loadFeatures("settlements.geojson", ["id", "name", "outline_year", "exposure", "flood_mapped"]),
    loadAccess(),
    loadFeatures("cells.geojson", ["id"]),
    loadFeatures("services.geojson", ["id", "kind"]),
  ]);
  for (const { properties } of outlines.features) {
    const row = access.get(properties?.id);
    if (!row) throw new Error(`access.json has no record for ${properties?.id}`);
    Object.assign(properties as object, row);
  }
  return {
    outlines: outlines as Outlines,
    cells: cells as Cells,
    services: services as Services,
  };
}

/** Where a data file lives, for a map in any folder of a static host. */
export function dataUrl(file: string): string {
  return new URL(`${import.meta.env.BASE_URL}data/${file}`, document.baseURI).href;
}

async function loadJson(file: string) {
  const response = await fetch(dataUrl(file));
  if (!response.ok) throw new Error(`${file} could not be loaded (${response.status})`);
  return response.json();
}

async function loadAccess(): Promise<Map<string, Access>> {
  const { rows } = await loadJson("access.json");
  if (!Array.isArray(rows)) throw new Error("access.json is not an access file");
  return new Map(rows.map((row) => [row.id, row]));
}

async function loadFeatures(file: string, required: string[]): Promise<FeatureCollection> {
  const collection: FeatureCollection = await loadJson(file);
  if (!Array.isArray(collection?.features)) throw new Error(`${file} is not a map file`);
  const broken = collection.features.find((feature) => !isComplete(feature, required));
  if (broken) throw new Error(`${file} has an incomplete record: ${broken.properties?.id}`);
  return collection;
}

function isComplete(feature: Feature, required: string[]): boolean {
  return Boolean(feature.geometry) && required.every((key) => feature.properties?.[key] != null);
}
