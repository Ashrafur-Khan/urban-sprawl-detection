import { useEffect, useRef } from "react";
import { FLOOD_YEARS, SCORED_FLOOD_YEARS, SERVICE_KINDS } from "./data";
import { describeDistance, describeFlood, describeWater, doubts, SERVICE_NAMES } from "./describe";
import { ServiceIcon } from "./icons";
import { LIST_ID } from "./RankedList";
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
  useEffect(() => () => focusRow(lastId.current), []);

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

      {priority === null ? (
        <p className="notice">
          <strong>No mapped flooding.</strong> The maps show almost no river or open-water flooding
          here, but they miss most water between buildings. It is not ranked, and not known to be
          safe.
        </p>
      ) : (
        <p className="headline">
          <strong>{Math.round(priority)}</strong>
          <span>
            priority out of 100
            <br />
            Rank {rank} of {total}
          </span>
        </p>
      )}

      <h3>
        River and open-water flooding <span>{Math.round(exposure)}</span>
      </h3>
      <p className="about">
        Share flooded in each map, counting 100 m around it. Water between buildings is mostly
        missed.
      </p>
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
                {!SCORED_FLOOD_YEARS.includes(year) && <small>Shown, not scored</small>}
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
        {SERVICE_KINDS.filter((kind) => kind !== "water").map((kind) => (
          <div key={kind}>
            <dt>
              <ServiceIcon kind={kind} /> {SERVICE_NAMES[kind]}
            </dt>
            <dd>{describeDistance(settlement[`${kind}_m`])}</dd>
          </div>
        ))}
      </dl>

      <h3>
        Water points <span>{settlement.water_points || "Not mapped yet"}</span>
      </h3>
      <p>{describeWater(settlement)}</p>
      <dl className="services">
        <div>
          <dt>
            <ServiceIcon kind="water" /> Nearest one mapped
          </dt>
          <dd>{describeDistance(settlement.water_m)}</dd>
        </div>
      </dl>
      <p className="about">
        Shown, not scored. A mapped point may not work today, be safe to drink from or be open to
        everyone.
      </p>

      {priority !== null && (
        <>
          <h3>
            Confidence <span>{confidence}</span>
          </h3>
          <Doubts reasons={doubts(settlement)} />
          {confidence === "medium" && (
            <p className="about">
              Nothing reads higher than medium yet, because OpenStreetMap has only about a third of
              the city's registered private hospitals and clinics.
            </p>
          )}
        </>
      )}
    </section>
  );
}

function focusRow(id: string): void {
  const row = document.getElementById(id) ?? document.getElementById(LIST_ID);
  row?.focus();
}

function Doubts({ reasons }: { reasons: string[] }) {
  if (reasons.length === 0) {
    return <p>All three scored flood maps cover it and services are mapped nearby.</p>;
  }
  return (
    <ul className="doubts">
      {reasons.map((reason) => (
        <li key={reason}>{reason}</li>
      ))}
    </ul>
  );
}
