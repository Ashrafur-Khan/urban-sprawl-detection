import { useCallback, useEffect, useMemo, useState } from "react";
import { Detail } from "./Detail";
import { loadMapData, type MapData, RECENT_SINCE, SERVICE_KINDS } from "./data";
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
  const madeUp = settlements.some(({ synthetic }) => synthetic);
  const close = useCallback(() => setSelectedId(undefined), []);

  return (
    <>
      {madeUp && (
        <p className="made-up">
          <strong>Made-up data.</strong> None of these settlements, scores or services are real.
        </p>
      )}
      <main className={selected ? "has-selection" : undefined}>
        <MapView data={data} ranked={ranked} selected={selected} onSelect={setSelectedId} />
        <div className="browse">
          <Weights floodWeight={floodWeight} onChange={setFloodWeight} />
          <Legend />
          <p className="water-note">
            Water points are mapped in{" "}
            {settlements.filter(({ water_points }) => water_points > 0).length} of{" "}
            {settlements.length.toLocaleString("en")} settlements. The rest are not mapped yet,
            which does not mean they have no water.
          </p>
          <RankedList settlements={ranked} selectedId={selectedId} onSelect={setSelectedId} />
          {madeUp ? <SampleLimits /> : <Limits />}
        </div>
        {selected && (
          <Detail
            settlement={selected}
            total={ranked.filter(({ rank }) => rank !== null).length}
            onClose={close}
          />
        )}
      </main>
    </>
  );
}

function SampleLimits() {
  return (
    <p className="limits">
      This sample shows how the map works. The settlements, flood figures, services and distances
      are invented and placed at random over a real map of Dhaka, so nothing here describes the
      neighbourhood underneath.
    </p>
  );
}

function Limits() {
  return (
    <>
      <p className="limits">
        These are probable settlements, drawn from satellite images and not confirmed on the ground.
        The score is a first draft: it ranks them against each other. It does not predict damage or
        count people in danger. Squares show roughly where a settlement is.
      </p>
      <p className="limits">
        Distances and water points come from{" "}
        <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> (ODbL). In a sample, it
        had only about a third of the city's registered private hospitals and clinics, so real
        distances are probably shorter and no settlement reads high confidence yet.
      </p>
    </>
  );
}

function Legend() {
  return (
    <ul className="legend" aria-label="Map symbols">
      <li>
        <span className="ramp" /> Lower to higher priority
      </li>
      <li>
        <span className="unranked" /> No mapped flooding
      </li>
      {SERVICE_KINDS.map((kind) => (
        <li key={kind}>
          <ServiceIcon kind={kind} /> {SERVICE_NAMES[kind]}
          {kind === "water" && `, added since ${RECENT_SINCE}`}
        </li>
      ))}
      <li>
        <ServiceIcon kind="water" hollow /> Older water point
      </li>
    </ul>
  );
}
