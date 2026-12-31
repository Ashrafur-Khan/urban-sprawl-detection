import { describe, expect, it } from "vitest";

const files = import.meta.glob("../public/**/*", { query: "?raw", import: "default", eager: true });
const read = (name: string) => JSON.parse(files[`../public/data/${name}`] as string);
const idsOf = (name: string) =>
  read(name).features.map(({ properties }: { properties: { id: string } }) => properties.id);

// Everything in public/ goes on the public site, so the real ranking must never land there.
describe("the public folder", () => {
  it("holds the four sample files and nothing else", () => {
    expect(Object.keys(files).sort()).toEqual(
      ["access.json", "cells.geojson", "services.geojson", "settlements.geojson"].map(
        (name) => `../public/data/${name}`,
      ),
    );
  });

  it.each(["settlements.geojson", "services.geojson"])("marks all of %s as made up", (name) => {
    const { features } = read(name);
    expect(features.length).toBeGreaterThan(0);
    for (const { properties } of features) expect(properties.synthetic).toBe(true);
  });

  it("has only sample records in every file", () => {
    const ids = [
      ...idsOf("settlements.geojson"),
      ...idsOf("cells.geojson"),
      ...idsOf("services.geojson"),
      ...read("access.json").rows.map(({ id }: { id: string }) => id),
    ];
    expect(ids.filter((id) => !id.startsWith("sample-"))).toEqual([]);
  });
});
