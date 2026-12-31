import { useCallback, useEffect, useMemo, useState } from "react";
import { Detail } from "./Detail";
import { dataUrl, loadMapData, type MapData, RECENT_SINCE, SERVICE_KINDS } from "./data";
import { SERVICE_NAMES } from "./describe";
import { ServiceIcon } from "./icons";
import { MapView } from "./MapView";
import { RankedList } from "./RankedList";
import { EVEN_WEIGHT, rankSettlements } from "./rank";
import { Weights } from "./Weights";

const ISSUES = "https://github.com/Ashrafur-Khan/urban-sprawl-detection/issues";
const SETTLEMENT_SOURCE =
  "https://energydata.info/dataset/dhaka-bangladesh-informal-settlements-esa-eo4sd-urban";
const FLOOD_SOURCE =
  "https://datacatalog.worldbank.org/search/dataset/0042071/dhaka-bangladesh-flood-maps-esa-eo4sd-urban";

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
      {!madeUp && settlements.length > 0 && <Disclaimer />}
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
          {madeUp ? <SampleLimits /> : <Sources />}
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

/** Shown above the real map, folded, so nobody sees the ranking without its limits. */
function Disclaimer() {
  return (
    <details className="disclaimer">
      <summary>
        <strong>First draft, not checked on the ground.</strong> Do not use it alone to decide
        anything about a place or the people there. <u>Read the limits</u>
      </summary>
      <ul>
        <li>
          <strong>The settlements are probable, not confirmed.</strong> They were drawn from 2017
          satellite images. Some may be wrong, changed or gone, and others are missing.
        </li>
        <li>
          <strong>A low rank does not mean safe.</strong> The flood maps are from 2004, 2007, 2014
          and 2016. They miss most water between buildings, so "no mapped flooding" does not mean no
          flooding.
        </li>
        <li>
          <strong>The order depends on our choices.</strong> Reasonable changes to the weights or
          the distance limit can replace half or more of the top 20.
        </li>
        <li>
          <strong>Many services are not mapped.</strong> In a sample, OpenStreetMap had only about a
          third of the city's registered private hospitals and clinics, so real distances are
          probably shorter. A high rank can mean a gap in the map.
        </li>
        <li>
          <strong>It does not predict damage or count people in danger.</strong> It only compares
          settlements with each other.
        </li>
        <li>
          <strong>It says nothing about anyone's right to live there.</strong> It is not evidence
          for evictions, clearance or enforcement.
        </li>
      </ul>
      <p>
        Something wrong, or a place that should not be shown? <a href={ISSUES}>Tell us on GitHub</a>
        . Anything posted there is public.
      </p>
    </details>
  );
}

function Sources() {
  return (
    <>
      <p className="limits">
        Settlements and flood maps: <a href={SETTLEMENT_SOURCE}>settlements</a> and{" "}
        <a href={FLOOD_SOURCE}>floods</a> by ESA EO4SD-Urban, published by the World Bank under{" "}
        <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. We changed them: we
        measured flooding, added scores and drew approximate squares. Neither body endorses this
        map.
      </p>
      <p className="limits">
        Services and distances: ©{" "}
        <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>, under the{" "}
        <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL</a>. Our files made from it,{" "}
        <a href={dataUrl("access.json")}>distances</a> and{" "}
        <a href={dataUrl("services.geojson")}>services</a>, carry the same licence.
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
