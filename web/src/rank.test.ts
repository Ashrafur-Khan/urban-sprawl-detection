import { describe, expect, it } from "vitest";
import { settlement } from "./fixtures";
import { rankSettlements } from "./rank";

const flooded = settlement("flooded", { exposure: 90, access_gap: 10 });
const remote = settlement("remote", { exposure: 10, access_gap: 70 });
const ids = (ranked: { id: string }[]) => ranked.map(({ id }) => id);

describe("rankSettlements", () => {
  it("averages the two scores at equal weights", () => {
    expect(rankSettlements([remote, flooded], 50)).toMatchObject([
      { id: "flooded", priority: 50, rank: 1 },
      { id: "remote", priority: 40, rank: 2 },
    ]);
  });

  it("uses only one score at either end of the slider", () => {
    expect(rankSettlements([flooded, remote], 0)).toMatchObject([
      { id: "remote", priority: 70 },
      { id: "flooded", priority: 10 },
    ]);
    expect(rankSettlements([flooded, remote], 100)).toMatchObject([
      { id: "flooded", priority: 90 },
      { id: "remote", priority: 10 },
    ]);
  });

  it("gives equal priorities the same rank and skips the next one", () => {
    const ranked = rankSettlements(
      [settlement("c", { exposure: 0 }), settlement("b"), settlement("a")],
      50,
    );
    expect(ranked.map(({ id, rank }) => [id, rank])).toEqual([
      ["a", 1],
      ["b", 1],
      ["c", 3],
    ]);
  });

  it("does not let invisible decimals decide a rank", () => {
    const ranked = rankSettlements(
      [settlement("a", { exposure: 50.01 }), settlement("b", { exposure: 50.03 })],
      50,
    );
    expect(ranked.map(({ rank }) => rank)).toEqual([1, 1]);
  });

  it("ranks settlements that score zero on everything", () => {
    const ranked = rankSettlements([settlement("a", { exposure: 0, access_gap: 0 })], 50);
    expect(ranked).toMatchObject([{ priority: 0, rank: 1 }]);
  });

  it("puts settlements with no mapped flooding last, unranked and furthest first", () => {
    const near = settlement("near", { flood_mapped: false, exposure: 0, access_gap: 20 });
    const far = settlement("far", { flood_mapped: false, exposure: 0, access_gap: 100 });
    const ranked = rankSettlements([near, far, flooded], 0);
    expect(ranked).toMatchObject([
      { id: "flooded", rank: 1 },
      { id: "far", rank: null, priority: null },
      { id: "near", rank: null, priority: null },
    ]);
  });

  it("keeps the order of its input untouched and accepts an empty list", () => {
    const input = [remote, flooded];
    rankSettlements(input, 50);
    expect(ids(input)).toEqual(["remote", "flooded"]);
    expect(rankSettlements([], 50)).toEqual([]);
  });
});
