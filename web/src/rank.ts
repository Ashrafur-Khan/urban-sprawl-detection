import type { Settlement } from "./data";

/** The default share given to flood exposure, in percent. */
export const EVEN_WEIGHT = 50;

export type Ranked = Settlement & { priority: number; rank: number };

/**
 * Orders settlements by priority, highest first. `floodWeight` is the percentage given to flood
 * exposure and the rest goes to the access gap. Equal priorities share a rank.
 */
export function rankSettlements(settlements: Settlement[], floodWeight: number): Ranked[] {
  const scored = settlements
    .map((settlement) => ({ settlement, priority: priorityOf(settlement, floodWeight) }))
    .sort((a, b) => b.priority - a.priority || a.settlement.id.localeCompare(b.settlement.id));

  let rank = 0;
  return scored.map(({ settlement, priority }, index) => {
    if (priority !== scored[index - 1]?.priority) rank = index + 1;
    return { ...settlement, priority, rank };
  });
}

/** Rounded to one decimal, so two scores that read the same also rank the same. */
function priorityOf({ exposure, access_gap }: Settlement, floodWeight: number): number {
  return Math.round((floodWeight * exposure + (100 - floodWeight) * access_gap) / 10) / 10;
}
