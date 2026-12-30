import { useCallback, useEffect, useMemo, useState } from "react";
import { Detail } from "./Detail";
import { loadMapData, type MapData, SERVICE_KINDS } from "./data";
import { SERVICE_NAMES } from "./describe";
import { ServiceIcon } from "./icons";
import { MapView } from "./MapView";
import { RankedList } from "./RankedList";
import { EVEN_WEIGHT, rankSettlements } from "./rank";
import { Weights } from "./Weights";

export function App() {
  const [data, setData] = useState<MapData>();
  const [error, setError] = useState<string>();

  useEffect(() => {
    loadMapData().then(setData, (reason: Error) => setError(reason.message));
  }, []);

  return (
    <>
      <header>
        <h1>Dhaka flood and services map</h1>
        <p>Ranked by flooding and distance to services</p>
      </header>
      {error && (
        <p role="alert" className="message">
          The map data did not load. {error}.
        </p>
      )}
      {!error && !data && <p className="message">Loading the map…</p>}
      {data && <Explorer data={data} />}
    </>
  );
}

function Explorer({ data }: { data: MapData }) {
  const [floodWeight, setFloodWeight] = useState(EVEN_WEIGHT);
  const [selectedId, setSelectedId] = useState<string>();
  const settlements = useMemo(() => data.outlines.features.map((f) => f.properties), [data]);
  const ranked = useMemo(
    () => rankSettlements(settlements, floodWeight),
    [settlements, floodWeight],
  );
  const selected = ranked.find(({ id }) => id === selectedId);
  const close = useCallback(() => setSelectedId(undefined), []);

  return (
    <>
      {settlements.some(({ synthetic }) => synthetic) && (
        <p className="made-up">
          <strong>Made-up data.</strong> None of these places are real.
        </p>
      )}
      <main className={selected ? "has-selection" : undefined}>
        <MapView data={data} ranked={ranked} selected={selected} onSelect={setSelectedId} />
        <div className="browse">
          <Weights floodWeight={floodWeight} onChange={setFloodWeight} />
          <Legend />
          <RankedList ranked={ranked} selectedId={selectedId} onSelect={setSelectedId} />
          <p className="limits">
            The score ranks these mapped settlements against each other. It does not predict damage
            or count people in danger, and the flood maps mostly miss flooded streets. Squares show
            roughly where a settlement is.
          </p>
        </div>
        {selected && <Detail settlement={selected} total={ranked.length} onClose={close} />}
      </main>
    </>
  );
}

function Legend() {
  return (
    <ul className="legend" aria-label="Map symbols">
      <li>
        <span className="ramp" /> Lower to higher priority
      </li>
      {SERVICE_KINDS.map((kind) => (
        <li key={kind}>
          <ServiceIcon kind={kind} /> {SERVICE_NAMES[kind]}
        </li>
      ))}
    </ul>
  );
}
