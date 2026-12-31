import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";
import type { MapData } from "./data";
import { accessFile, mapData, settlement } from "./fixtures";

// The map needs a graphics card, so tests replace it and cover everything around it.
vi.mock("./MapView", () => ({
  MapView: ({ onSelect }: { onSelect: (id: string) => void }) => (
    <button type="button" data-testid="map" onClick={() => onSelect("s55")}>
      pick s55
    </button>
  ),
}));

const flooded = settlement("flooded", { exposure: 90, access_gap: 10 });
const remote = settlement("remote", { exposure: 10, access_gap: 70, water_m: null });

function serve({ outlines, cells, services }: MapData) {
  const access = accessFile(...outlines.features.map(({ properties }) => properties));
  const files = { settlements: outlines, access, cells, services };
  vi.stubGlobal("fetch", async (url: string) =>
    Response.json(Object.entries(files).find(([name]) => url.includes(name))?.[1]),
  );
}

beforeEach(() => serve(mapData(remote, flooded)));
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const listed = async () => {
  const list = await screen.findByRole("list", { name: "" });
  return within(list)
    .getAllByRole("button")
    .map(({ id }) => id);
};

describe("App", () => {
  it("lists settlements by priority, with the year of each outline", async () => {
    render(<App />);
    expect(await screen.findByText("2 probable settlements, highest priority first")).toBeTruthy();
    expect(await listed()).toEqual(["flooded", "remote"]);
    expect(screen.getAllByText(/2017 outline/)).toHaveLength(2);
  });

  it("re-ranks when a slider moves, and both sliders still add up to 100%", async () => {
    render(<App />);
    const access = await screen.findByLabelText<HTMLInputElement>("Distance to services");
    fireEvent.change(access, { target: { value: "80" } });
    expect(await listed()).toEqual(["remote", "flooded"]);
    expect(screen.getByLabelText<HTMLInputElement>("River and open-water flooding").value).toBe(
      "20",
    );

    fireEvent.click(screen.getByText("Back to equal weights"));
    expect(access.value).toBe("50");
    expect(await listed()).toEqual(["flooded", "remote"]);
  });

  it("opens a settlement, updates its rank with the sliders and returns to the list", async () => {
    render(<App />);
    fireEvent.click(await screen.findByRole("button", { name: /Sample remote/ }));
    const detail = screen.getByRole("region", { name: "Settlement details" });
    expect(detail.textContent).toContain("Rank 2 of 2");
    expect(detail.textContent).toContain("None mapped within 2 km");
    expect(document.activeElement?.textContent).toBe("Sample remote");
    expect(detail.textContent).toContain("Nothing reads higher than medium yet");

    fireEvent.change(screen.getByLabelText("River and open-water flooding"), {
      target: { value: "0" },
    });
    expect(detail.textContent).toContain("Rank 1 of 2");

    fireEvent.click(screen.getByText("Back to the list"));
    expect(screen.queryByRole("region", { name: "Settlement details" })).toBeNull();
    expect(document.activeElement?.id).toBe("remote");
  });

  it("keeps settlements with no mapped flooding apart and never calls them safe", async () => {
    const dry = settlement("dry", { exposure: 0, flood_mapped: false, access_gap: 95 });
    serve(mapData(dry, flooded));
    render(<App />);
    const group = await screen.findByRole("region", { name: "1 with no mapped flooding" });
    expect(within(group).getAllByRole("button")).toHaveLength(1);
    expect(screen.getByRole("region", { name: /^1 probable/ }).textContent).not.toContain("dry");

    fireEvent.click(within(group).getByRole("button"));
    const detail = screen.getByRole("region", { name: "Settlement details" });
    expect(detail.textContent).toContain("not known to be safe");
    expect(detail.textContent).not.toContain("Rank");
    expect(detail.textContent).not.toContain("Confidence");
  });

  it("counts mapped water points and never reads a gap as no water", async () => {
    serve(
      mapData(flooded, settlement("tapped", { water_points: 16, water_newest: 2015, exposure: 5 })),
    );
    render(<App />);
    const row = await screen.findByRole("button", { name: /Sample tapped/ });
    expect(row.textContent).toContain("16 water points");
    expect(screen.getByText(/^Water points are mapped in 1 of 2/).textContent).toContain(
      "does not mean they have no water",
    );
    expect(screen.getByRole("button", { name: /Sample flooded/ }).textContent).not.toContain(
      "water",
    );

    fireEvent.click(row);
    const detail = screen.getByRole("region", { name: "Settlement details" });
    expect(detail.textContent).toContain("Water points 16");
    expect(detail.textContent).toContain("about 2015, so much may have changed since");

    fireEvent.click(screen.getByRole("button", { name: /Sample flooded/ }));
    expect(detail.textContent).toContain("Water points Not mapped yet");
    expect(detail.textContent).toContain("not a sign that there is no water");
  });

  it("shows the first 50 of a long list, and adds the one picked on the map", async () => {
    const many = Array.from({ length: 60 }, (_, n) =>
      settlement(`s${n}`, { exposure: 90 - n, access_gap: 0 }),
    );
    serve(mapData(...many));
    render(<App />);
    expect(await listed()).toHaveLength(50);

    fireEvent.click(screen.getByText("pick s55"));
    expect((await listed()).slice(-2)).toEqual(["s49", "s55"]);
    expect(screen.getByText("Rank 56 of 60", { exact: false })).toBeTruthy();
    fireEvent.click(screen.getByText("Back to the list"));
    expect(document.activeElement?.textContent).toContain("60 probable settlements");

    fireEvent.click(screen.getByText("Show all 60"));
    expect(await listed()).toHaveLength(60);
    expect(screen.queryByText(/^Show all/)).toBeNull();
  });

  it("warns about made-up data, and only then", async () => {
    render(<App />);
    expect(await screen.findByText("Made-up data.")).toBeTruthy();
    expect(screen.getByText(/invented and placed at random/)).toBeTruthy();
    expect(screen.queryByText("First draft, not checked on the ground.")).toBeNull();
    cleanup();

    const real = settlement("real", { synthetic: false });
    serve(mapData(real));
    render(<App />);
    await screen.findByText(/1 probable settlement/);
    expect(screen.queryByText("Made-up data.")).toBeNull();
    expect(screen.queryByText(/invented and placed at random/)).toBeNull();
    expect(screen.getByText("First draft, not checked on the ground.")).toBeTruthy();
    expect(screen.getByText("A low rank does not mean safe.")).toBeTruthy();
    expect(screen.getByText("OpenStreetMap contributors")).toBeTruthy();
  });

  it("explains a failed load instead of showing an empty map", async () => {
    vi.stubGlobal("fetch", async () => new Response("[]"));
    render(<App />);
    expect((await screen.findByRole("alert")).textContent).toContain("is not a map file");
    expect(screen.queryByTestId("map")).toBeNull();
  });

  it("survives a file with no settlements in it", async () => {
    serve(mapData());
    render(<App />);
    expect(await screen.findByText("No settlements in this file.")).toBeTruthy();
  });
});
