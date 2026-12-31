import {
  CAP_KM,
  MIN_PLACES,
  RECENT_SINCE,
  SCORED_FLOOD_YEARS,
  type ServiceKind,
  type Settlement,
} from "./data";

export const SERVICE_NAMES: Record<ServiceKind, string> = {
  health: "Hospital or clinic",
  shelter: "School or community centre",
  water: "Water point",
};

export function describeDistance(metres: number | null): string {
  if (metres === null) return `None mapped within ${CAP_KM} km`;
  return metres < 1000 ? `${Math.round(metres)} m` : `${(metres / 1000).toFixed(1)} km`;
}

export function describeFlood(share: number | null): string {
  if (share === null) return "Not covered";
  // The same 1% decides whether a settlement has mapped flooding, so never round up to it.
  return share > 0 && share < 0.01 ? "Under 1%" : `${Math.round(share * 100)}%`;
}

export function describeWater({ water_points, water_newest }: Settlement): string {
  if (water_points === 0) {
    return "Nobody has mapped one inside this outline. That is a gap in the map, not a sign that there is no water.";
  }
  const added = `${water_points > 1 ? "The newest was" : "It was"} added to OpenStreetMap`;
  const isOld = water_newest !== null && water_newest < RECENT_SINCE;
  return `${added} ${describeAdded(water_newest)}${isOld ? ", so much may have changed since" : ""}.`;
}

export function describeAdded(year: number | null | undefined): string {
  return year ? `about ${year}` : "at an unknown date";
}

/** What makes this settlement's scores less certain, in the same order as the pipeline's rule. */
export function doubts(settlement: Settlement): string[] {
  const missingYears = SCORED_FLOOD_YEARS.filter((year) => settlement[`flood_${year}`] === null);
  const missingServices = (["health", "shelter"] as const).filter(
    (kind) => settlement[`${kind}_m`] === null,
  );
  return [
    settlement.mapped_places < MIN_PLACES &&
      `Places of any kind mapped within ${CAP_KM} km: ${settlement.mapped_places}. That is too few to trust the distances.`,
    missingYears.length > 0 &&
      `It is missing from the ${join(missingYears, "conjunction")} flood ${missingYears.length > 1 ? "maps" : "map"}.`,
    missingServices.length > 0 &&
      `No ${join(
        missingServices.map((kind) => SERVICE_NAMES[kind].toLowerCase()),
        "disjunction",
      )} is mapped nearby, which may be a gap in the map.`,
  ].filter((doubt) => doubt !== false);
}

function join(words: readonly (string | number)[], type: "conjunction" | "disjunction"): string {
  return new Intl.ListFormat("en", { type }).format(words.map(String));
}
