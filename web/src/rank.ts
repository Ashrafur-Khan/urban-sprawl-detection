import type { Settlement } from "./data";

/** The default share given to flood exposure, in percent. */
export const EVEN_WEIGHT = 50;

/** Both are null for a settlement with no mapped flooding, which has nothing to rank it by. */
export type Ranked = Settlement & { priority: number | null; rank: number | null };

/**
 * Orders settlements by priority, highest first. `floodWeight` is the percentage given to flood
 * exposure and the rest goes to the access gap. Equal priorities share a rank. Settlements with no
 * mapped flooding come after all others, furthest from services first.
 */
export function rankSettlements(settlements: Settlement[], floodWeight: number): Ranked[] {
  const scored = settlements
    .filter((settlement) => settlement.flood_mapped)
    .map((settlement) => ({ settlement, priority: priorityOf(settlement, floodWeight) }))
    .sort((a, b) => b.priority - a.priority || byId(a.settlement, b.settlement));

  let rank = 0;
  const ranked = scored.map(({ settlement, priority }, index) => {
    if (priority !== scored[index - 1]?.priority) rank = index + 1;
    return { ...settlement, priority, rank };
  });
  const unranked = settlements
    .filter((settlement) => !settlement.flood_mapped)
    .sort((a, b) => b.access_gap - a.access_gap || byId(a, b))
    .map((settlement) => ({ ...settlement, priority: null, rank: null }));
  return [...ranked, ...unranked];
}

function byId(a: Settlement, b: Settlement): number {
  return a.id.localeCompare(b.id);
}

/** Rounded to one decimal, so two scores that read the same also rank the same. */
function priorityOf({ exposure, access_gap }: Settlement, floodWeight: number): number {
  return Math.round((floodWeight * exposure + (100 - floodWeight) * access_gap) / 10) / 10;
}
