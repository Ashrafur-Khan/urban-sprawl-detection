import type { Ranked } from "./rank";

type Props = {
  ranked: Ranked[];
  selectedId: string | undefined;
  onSelect: (id: string) => void;
};

export function RankedList({ ranked, selectedId, onSelect }: Props) {
  if (ranked.length === 0) return <p>No settlements in this file.</p>;
  return (
    <section aria-label="Ranked settlements">
      <h2>{ranked.length} mapped settlements, highest priority first</h2>
      <ol className="ranked">
        {ranked.map(({ id, name, rank, priority, outline_year, confidence }) => (
          <li key={id}>
            <button
              type="button"
              id={id}
              aria-pressed={id === selectedId}
              onClick={() => onSelect(id)}
            >
              <span className="rank">{rank}</span>
              <span className="name">{name}</span>
              <span className="priority">{Math.round(priority)}</span>
              <span className="bar">
                <span style={{ width: `${priority}%` }} />
              </span>
              <span className="about">
                {outline_year} outline, {confidence} confidence
              </span>
            </button>
          </li>
        ))}
      </ol>
    </section>
  );
}
