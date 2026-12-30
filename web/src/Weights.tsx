import { EVEN_WEIGHT } from "./rank";

type Props = { floodWeight: number; onChange: (floodWeight: number) => void };

/** Two sliders that always add up to 100%, so no setting can leave the score undefined. */
export function Weights({ floodWeight, onChange }: Props) {
  return (
    <fieldset className="weights">
      <legend>What matters more?</legend>
      <Slider
        id="flood-weight"
        label="River and open-water flooding"
        value={floodWeight}
        onChange={(value) => onChange(value)}
      />
      <Slider
        id="access-weight"
        label="Distance to services"
        value={100 - floodWeight}
        onChange={(value) => onChange(100 - value)}
      />
      <button
        type="button"
        className="quiet"
        disabled={floodWeight === EVEN_WEIGHT}
        onClick={() => onChange(EVEN_WEIGHT)}
      >
        Back to equal weights
      </button>
    </fieldset>
  );
}

type SliderProps = {
  id: string;
  label: string;
  value: number;
  onChange: (value: number) => void;
};

function Slider({ id, label, value, onChange }: SliderProps) {
  return (
    <div className="slider">
      <label htmlFor={id}>{label}</label>
      <output htmlFor={id}>{value}%</output>
      <input
        id={id}
        type="range"
        min={0}
        max={100}
        step={5}
        value={value}
        onChange={(event) => onChange(Number(event.target.value))}
      />
    </div>
  );
}
