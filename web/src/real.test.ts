import { describe, expect, it } from "vitest";
import { FLOOD_YEARS } from "./data";

const listed = Object.keys(import.meta.glob("../real/**/*"));
const texts = import.meta.glob("../real/data/*.{json,geojson}", {
  query: "?raw",
  import: "default",
  eager: true,
});
const read = (name: string) => JSON.parse(texts[`../real/data/${name}`] as string);

// The public site shows this folder, so it must be whole and must not mix in made-up places.
describe("the real data", () => {
  it("holds the files the map reads and nothing else", () => {
    expect(listed.sort()).toEqual(
      [
        "access.json",
        "cells.geojson",
        "services.geojson",
        "settlements.geojson",
        ...FLOOD_YEARS.map((year) => `flood_${year}.pmtiles`),
      ]
        .map((name) => `../real/data/${name}`)
        .sort(),
    );
  });

  it("has all 1,624 settlements in every file, and none made up", () => {
    const settlements = read("settlements.geojson").features;
    const ids = settlements.map((f: { properties: { id: string } }) => f.properties.id);
    expect(new Set(ids).size).toBe(1624);
    expect(read("access.json").rows.map(({ id }: { id: string }) => id)).toEqual(ids);
    expect(
      read("cells.geojson").features.map((f: { properties: { id: string } }) => f.properties.id),
    ).toEqual(ids);
    for (const { properties } of [...settlements, ...read("services.geojson").features]) {
      expect(properties.synthetic).toBe(false);
    }
  });

  it("carries the water points added after the first draft", () => {
    for (const row of read("access.json").rows) expect(row.water_points).toBeGreaterThanOrEqual(0);
  });
});
