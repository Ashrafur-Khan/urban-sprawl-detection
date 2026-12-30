import { CAP_KM, FLOOD_YEARS, type ServiceKind, type Settlement } from "./data";

export const SERVICE_NAMES: Record<ServiceKind, string> = {
  health: "Health facility",
  shelter: "School or community centre",
  water: "Water point",
};

export function describeDistance(metres: number | null): string {
  if (metres === null) return `None mapped within ${CAP_KM} km`;
  return metres < 1000 ? `${Math.round(metres)} m` : `${(metres / 1000).toFixed(1)} km`;
}

export function describeFlood(share: number | null): string {
  return share === null ? "Not covered" : `${Math.round(share * 100)}%`;
}

/** What makes this settlement's scores less certain, in the same order as the pipeline's rule. */
export function doubts(settlement: Settlement): string[] {
  const missingYears = FLOOD_YEARS.filter((year) => settlement[`flood_${year}`] === null);
  const missingServices = (["health", "shelter"] as const).filter(
    (kind) => settlement[`${kind}_m`] === null,
  );
  return [
    missingYears.length > 0 &&
      `It is missing from the ${join(missingYears, "conjunction")} flood ${missingYears.length > 1 ? "maps" : "map"}.`,
    missingServices.length > 0 &&
      `No ${join(
        missingServices.map((kind) => SERVICE_NAMES[kind].toLowerCase()),
        "disjunction",
      )} is mapped nearby, which may be a gap in the map.`,
    settlement.in_2020_grid === false && "It does not appear in the map from about 2020.",
    settlement.in_2020_grid === null && "It has not been checked against the map from about 2020.",
  ].filter((doubt) => doubt !== false);
}

function join(words: readonly (string | number)[], type: "conjunction" | "disjunction"): string {
  return new Intl.ListFormat("en", { type }).format(words.map(String));
}
