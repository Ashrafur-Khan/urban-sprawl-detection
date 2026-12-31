import { type ReactNode, useState } from "react";
import type { Ranked } from "./rank";

/** Where focus goes when the settlement just closed is further down than the list shows. */
export const LIST_ID = "ranked-list";
/** The real file holds 1,624, so each group starts short. */
const FIRST_ROWS = 50;

type Props = {
  settlements: Ranked[];
  selectedId: string | undefined;
  onSelect: (id: string) => void;
};

export function RankedList({ settlements, selectedId, onSelect }: Props) {
  if (settlements.length === 0) return <p>No settlements in this file.</p>;
  const ranked = settlements.filter(({ rank }) => rank !== null);
  const unranked = settlements.filter(({ rank }) => rank === null);
  const list = (rows: Ranked[]) => <Rows {...{ rows, selectedId, onSelect }} />;

  return (
    <>
      <Group id={LIST_ID} title={`${ranked.length} probable settlements, highest priority first`}>
        {list(ranked)}
      </Group>
      {unranked.length > 0 && (
        <Group title={`${unranked.length} with no mapped flooding`}>
          <p className="about">
            Not ranked, and not known to be safe: the maps miss most water between buildings.
            Furthest from services first.
          </p>
          {list(unranked)}
        </Group>
      )}
    </>
  );
}

type RowsProps = { rows: Ranked[]; selectedId: string | undefined; onSelect: Props["onSelect"] };

function Rows({ rows, selectedId, onSelect }: RowsProps) {
  const [all, setAll] = useState(false);
  // A settlement picked on the map joins the end of the short list, so its row is never missing.
  const shown = all
    ? rows
    : rows.filter(({ id }, index) => index < FIRST_ROWS || id === selectedId);
  return (
    <>
      <ol className="ranked">
        {shown.map((row) => (
          <Row key={row.id} row={row} pressed={row.id === selectedId} onSelect={onSelect} />
        ))}
      </ol>
      {!all && rows.length > FIRST_ROWS && (
        <button type="button" className="quiet" onClick={() => setAll(true)}>
          Show all {rows.length}
        </button>
      )}
    </>
  );
}

function Group({ id, title, children }: { id?: string; title: string; children: ReactNode }) {
  return (
    <section aria-label={title}>
      <h2 id={id} tabIndex={-1}>
        {title}
      </h2>
      {children}
    </section>
  );
}

type RowProps = { row: Ranked; pressed: boolean; onSelect: (id: string) => void };

function Row({ row, pressed, onSelect }: RowProps) {
  const { id, name, rank, priority, access_gap, outline_year, confidence, water_points } = row;
  return (
    <li>
      <button type="button" id={id} aria-pressed={pressed} onClick={() => onSelect(id)}>
        <span className="rank">{rank}</span>
        <span className="name">{name}</span>
        {priority !== null && (
          <>
            <span className="priority">{Math.round(priority)}</span>
            <span className="bar">
              <span style={{ width: `${priority}%` }} />
            </span>
          </>
        )}
        <span className="about">
          {priority === null
            ? `${outline_year} outline, distance to services ${Math.round(access_gap)}`
            : `${outline_year} outline, ${confidence} confidence`}
          {water_points > 0 && `, ${water_points} water ${water_points > 1 ? "points" : "point"}`}
        </span>
      </button>
    </li>
  );
}
