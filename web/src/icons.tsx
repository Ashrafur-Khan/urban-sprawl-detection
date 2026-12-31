import type { ServiceKind } from "./data";

/** Shapes, not colours, tell the services apart. Each path fills a 24 by 24 box. */
const PATHS: Record<ServiceKind, string> = {
  health: "M9 4h6v5h5v6h-5v5H9v-5H4V9h5z",
  shelter: "M12 3 3 11h3v9h12v-9h3z",
  water: "M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-6 6-11z",
};
const INK = "#14232b";
const MAP_ICON_PX = 44;

type IconProps = { kind: ServiceKind; hollow?: boolean };

export function ServiceIcon({ kind, hollow = false }: IconProps) {
  return (
    <svg
      className={`service-icon${hollow ? " hollow" : ""}`}
      viewBox="0 0 24 24"
      aria-hidden="true"
    >
      <path d={PATHS[kind]} />
    </svg>
  );
}

/** The same shape on a white disc, as pixels for the map to draw at half size. */
export function mapIcon(kind: ServiceKind, hollow = false): ImageData {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = MAP_ICON_PX;
  const context = canvas.getContext("2d") as CanvasRenderingContext2D;
  context.beginPath();
  context.arc(MAP_ICON_PX / 2, MAP_ICON_PX / 2, MAP_ICON_PX / 2 - 2, 0, 2 * Math.PI);
  context.fillStyle = "#fff";
  context.fill();
  context.lineWidth = 2;
  context.strokeStyle = INK;
  context.stroke();
  context.translate(9, 9);
  context.scale(26 / 24, 26 / 24);
  context.fillStyle = INK;
  if (hollow) context.stroke(new Path2D(PATHS[kind]));
  else context.fill(new Path2D(PATHS[kind]));
  return context.getImageData(0, 0, MAP_ICON_PX, MAP_ICON_PX);
}
