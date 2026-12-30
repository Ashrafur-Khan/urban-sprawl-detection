import { describe, expect, it } from "vitest";
import { describeDistance, describeFlood, doubts } from "./describe";
import { settlement } from "./fixtures";

describe("describeDistance", () => {
  it.each([
    [0, "0 m"],
    [999, "999 m"],
    [1000, "1.0 km"],
    [2000, "2.0 km"],
    [null, "None mapped within 2 km"],
  ])("reads %s as %s", (metres, text) => {
    expect(describeDistance(metres)).toBe(text);
  });
});

describe("describeFlood", () => {
  it("keeps no flooding apart from no map", () => {
    expect(describeFlood(0)).toBe("0%");
    expect(describeFlood(null)).toBe("Not covered");
  });

  it("never rounds up to the 1% that counts as mapped flooding", () => {
    expect(describeFlood(0.0099)).toBe("Under 1%");
    expect(describeFlood(0.01)).toBe("1%");
  });
});

describe("doubts", () => {
  it("has none when everything scored is known", () => {
    expect(doubts(settlement("a", { water_m: null, flood_2016: null }))).toEqual([]);
  });

  it("names each missing flood map", () => {
    expect(doubts(settlement("a", { flood_2004: null }))).toEqual([
      "It is missing from the 2004 flood map.",
    ]);
    expect(doubts(settlement("a", { flood_2004: null, flood_2014: null }))).toEqual([
      "It is missing from the 2004 and 2014 flood maps.",
    ]);
  });

  it("says when too little is mapped nearby to trust a distance", () => {
    expect(doubts(settlement("a", { mapped_places: 99 }))).toEqual([
      "Places of any kind mapped within 2 km: 99. That is too few to trust the distances.",
    ]);
    expect(doubts(settlement("a", { mapped_places: 100 }))).toEqual([]);
  });

  it("says a missing service may be a gap in the map, never that none exists", () => {
    const [doubt] = doubts(settlement("a", { health_m: null, shelter_m: null }));
    expect(doubt).toBe(
      "No hospital or clinic or school or community centre is mapped nearby, which may be a gap in the map.",
    );
  });
});
