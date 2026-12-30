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
});

describe("doubts", () => {
  it("has none when everything is known, even without a water point", () => {
    expect(doubts(settlement("a", { water_m: null }))).toEqual([]);
  });

  it("names each missing flood map", () => {
    expect(doubts(settlement("a", { flood_2004: null }))).toEqual([
      "It is missing from the 2004 flood map.",
    ]);
    expect(doubts(settlement("a", { flood_2004: null, flood_2016: null }))).toEqual([
      "It is missing from the 2004 and 2016 flood maps.",
    ]);
  });

  it("says a missing service may be a gap in the map, never that none exists", () => {
    const [doubt] = doubts(settlement("a", { health_m: null, shelter_m: null }));
    expect(doubt).toBe(
      "No health facility or school or community centre is mapped nearby, which may be a gap in the map.",
    );
  });

  it("keeps gone from the 2020 map apart from never checked", () => {
    expect(doubts(settlement("a", { in_2020_grid: false }))[0]).toContain("does not appear");
    expect(doubts(settlement("a", { in_2020_grid: null }))[0]).toContain("not been checked");
  });
});
