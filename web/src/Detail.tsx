import { useEffect, useRef } from "react";
import { FLOOD_YEARS, SERVICE_KINDS } from "./data";
import { describeDistance, describeFlood, doubts, SERVICE_NAMES } from "./describe";
import { ServiceIcon } from "./icons";
import type { Ranked } from "./rank";

type Props = { settlement: Ranked; total: number; onClose: () => void };

export function Detail({ settlement, total, onClose }: Props) {
  const heading = useRef<HTMLHeadingElement>(null);
  const { id, name, outline_year, area_ha, rank, priority, exposure, access_gap, confidence } =
    settlement;

  // biome-ignore lint/correctness/useExhaustiveDependencies: move focus once per settlement.
  useEffect(() => heading.current?.focus(), [id]);
  // Closing returns to the same place in the list, which a phone hides while this is open.
  const lastId = useRef(id);
  lastId.current = id;
  useEffect(() => () => document.getElementById(lastId.current)?.focus(), []);

  return (
    <section className="detail" aria-label="Settlement details">
      <button type="button" className="quiet" onClick={onClose}>
        Back to the list
      </button>
      <h2 ref={heading} tabIndex={-1}>
        {name}
      </h2>
      <p className="about">
        Outline from {outline_year}, {area_ha} hectares
      </p>

      <p className="headline">
        <strong>{Math.round(priority)}</strong>
        <span>
          priority out of 100
          <br />
          Rank {rank} of {total}
        </span>
      </p>

      <h3>
        Flood exposure <span>{Math.round(exposure)}</span>
      </h3>
      <p className="about">Share of its area flooded in each map</p>
      <dl className="floods">
        {FLOOD_YEARS.map((year) => {
          const share = settlement[`flood_${year}`];
          return (
            <div key={year}>
              <dt>{year}</dt>
              <dd>
                <span className="bar">
                  <span style={{ width: `${(share ?? 0) * 100}%` }} />
                </span>
                {describeFlood(share)}
              </dd>
            </div>
          );
        })}
      </dl>

      <h3>
        Distance to services <span>{Math.round(access_gap)}</span>
      </h3>
      <p className="about">
        Straight line from the middle of the outline to the nearest one mapped
      </p>
      <dl className="services">
        {SERVICE_KINDS.map((kind) => (
          <div key={kind}>
            <dt>
              <ServiceIcon kind={kind} /> {SERVICE_NAMES[kind]}
              {kind === "water" && <small>Shown, not scored</small>}
            </dt>
            <dd>{describeDistance(settlement[`${kind}_m`])}</dd>
          </div>
        ))}
      </dl>

      <h3>
        Confidence <span>{confidence}</span>
      </h3>
      <Doubts reasons={doubts(settlement)} />
    </section>
  );
}

function Doubts({ reasons }: { reasons: string[] }) {
  if (reasons.length === 0) {
    return (
      <p>
        All four flood maps cover it, services are mapped nearby, and it still appears in the map
        from about 2020.
      </p>
    );
  }
  return (
    <ul className="doubts">
      {reasons.map((reason) => (
        <li key={reason}>{reason}</li>
      ))}
    </ul>
  );
}
