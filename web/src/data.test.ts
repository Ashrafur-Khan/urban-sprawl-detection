import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import access from "../public/data/access.json?raw";
import cells from "../public/data/cells.geojson?raw";
import services from "../public/data/services.geojson?raw";
import outlines from "../public/data/settlements.geojson?raw";
import { loadMapData, MIN_PLACES } from "./data";
import { doubts } from "./describe";

const files: Record<string, Response> = {};

beforeEach(() => {
  files.settlements = new Response(outlines);
  files.access = new Response(access);
  files.cells = new Response(cells);
  files.services = new Response(services);
  vi.stubGlobal(
    "fetch",
    async (url: string) => files[Object.keys(files).find((name) => url.includes(name)) ?? ""],
  );
});
afterEach(() => vi.unstubAllGlobals());

describe("loadMapData", () => {
  it("loads the committed sample, whose confidence matches the doubts we list", async () => {
    const data = await loadMapData();
    expect(data.outlines.features).toHaveLength(24);
    for (const { properties } of data.outlines.features) {
      const expected =
        properties.mapped_places < MIN_PLACES
          ? "low"
          : ["high", "medium", "low"][doubts(properties).length];
      expect(properties.confidence, properties.id).toBe(expected);
    }
  });

  it("has one approximate shape for every settlement", async () => {
    const { outlines, cells } = await loadMapData();
    const ids = (features: { properties: { id: string } }[]) =>
      features.map((f) => f.properties.id);
    expect(ids(cells.features)).toEqual(ids(outlines.features));
  });

  it("points every nearest service at a service in the file", async () => {
    const data = await loadMapData();
    const known = new Set(data.services.features.map(({ properties }) => properties.id));
    for (const { properties } of data.outlines.features) {
      for (const id of [properties.health_id, properties.shelter_id, properties.water_id]) {
        if (id !== null) expect(known).toContain(id);
      }
    }
  });

  it.each([
    ["a missing file", new Response("", { status: 404 }), "could not be loaded (404)"],
    ["a file that is not a map", new Response("[]"), "is not a map file"],
    [
      "a record without a score",
      new Response(
        JSON.stringify({
          type: "FeatureCollection",
          features: [{ geometry: { type: "Point" }, properties: { id: "x" } }],
        }),
      ),
      "incomplete record: x",
    ],
  ])("explains %s", async (_, response, message) => {
    files.settlements = response;
    await expect(loadMapData()).rejects.toThrow(message);
  });

  it.each([
    ["one settlement short", '{"rows": []}', "no record for sample-01"],
    ["something else", "[]", "is not an access file"],
  ])("refuses an access file that is %s", async (_, body, message) => {
    files.access = new Response(body);
    await expect(loadMapData()).rejects.toThrow(message);
  });
});
