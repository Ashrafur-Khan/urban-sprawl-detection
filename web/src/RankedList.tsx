import type { ReactNode } from "react";
import type { Ranked } from "./rank";

type Props = {
  settlements: Ranked[];
  selectedId: string | undefined;
  onSelect: (id: string) => void;
};

export function RankedList({ settlements, selectedId, onSelect }: Props) {
  if (settlements.length === 0) return <p>No settlements in this file.</p>;
  const ranked = settlements.filter(({ rank }) => rank !== null);
  const unranked = settlements.filter(({ rank }) => rank === null);
  const list = (rows: Ranked[]) => (
    <ol className="ranked">
      {rows.map((row) => (
        <Row key={row.id} row={row} pressed={row.id === selectedId} onSelect={onSelect} />
      ))}
    </ol>
  );

  return (
    <>
      <Group title={`${ranked.length} probable settlements, highest priority first`}>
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

function Group({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section aria-label={title}>
      <h2>{title}</h2>
      {children}
    </section>
  );
}

type RowProps = { row: Ranked; pressed: boolean; onSelect: (id: string) => void };

function Row({ row, pressed, onSelect }: RowProps) {
  const { id, name, rank, priority, access_gap, outline_year, confidence } = row;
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
        </span>
      </button>
    </li>
  );
}
