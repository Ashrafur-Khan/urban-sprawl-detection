import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import services from "../public/data/services.geojson?raw";
import outlines from "../public/data/settlements.geojson?raw";
import { loadMapData } from "./data";
import { doubts } from "./describe";

const files: Record<string, Response> = {};

beforeEach(() => {
  files.settlements = new Response(outlines);
  files.services = new Response(services);
  vi.stubGlobal("fetch", async (url: string) =>
    url.includes("settlements") ? files.settlements : files.services,
  );
});
afterEach(() => vi.unstubAllGlobals());

describe("loadMapData", () => {
  it("loads the committed sample, whose confidence matches the doubts we list", async () => {
    const data = await loadMapData();
    expect(data.outlines.features).toHaveLength(24);
    for (const { properties } of data.outlines.features) {
      const expected = ["high", "medium", "low"][Math.min(doubts(properties).length, 2)];
      expect(properties.confidence, properties.id).toBe(expected);
    }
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
});
