# Urban sprawl detection

A map that ranks Dhaka's known informal settlements by flood exposure and distance to services. It uses published data and trains no models.

**Status:** a working shell on made-up settlements. Eight of the nine real files have been opened and checked, but none is on the map yet. See [what they show](docs/data-findings.md).

## Run the map

```bash
cd web
npm ci
npm run dev
```

## Get and check the data

Needs [uv](https://docs.astral.sh/uv/). The full download is about 420 MB, most of it the OpenStreetMap extract.

```bash
cd pipeline
uv run sprawl fetch --pin   # download every source and record any missing checksum
uv run sprawl audit         # write docs/data-audit.md
```

Once a checksum is recorded, `uv run sprawl fetch` verifies each file and refuses one that has changed. To accept a new version, set that source's `retrieved`, `bytes` and `sha256` to `null` in `data/sources.json` and run with `--pin` again.

`uv run sprawl sample` rebuilds the made-up settlements.

## Layout

| Folder | Holds |
| --- | --- |
| `pipeline/` | Python: download, audit, score, export |
| `web/` | React and MapLibre map, built to static files |
| `data/` | The source manifest. Downloads go to `data/raw/`, which git ignores |
| `docs/` | The data audit and what it means |

## The draft score

Both parts run from 0 to 100, and sliders set how much each counts.

- **River and open-water flooding:** share of the settlement's area flooded, averaged over the 2004, 2007 and 2014 maps. The 2016 map is shown but not scored, because it marks almost no settlement as flooded.
- **Access gap:** straight-line distance to the nearest health facility and nearest shelter, each capped at 2 km, averaged. Schools and community centres stand in for shelter for now.

The 2 km cap and the equal weights are our own starting values. The score ranks settlements against each other. It does not predict damage or count people in danger.

Settlements with under 1% flooded in every scored map go in a "no mapped flooding" group instead of the ranking. The maps miss most water between buildings, so that group is not known to be safe.

A settlement gets high confidence when all three scored flood maps cover it and both services are mapped within the cap.

Water points are shown but not scored, because most slum households share a tap in their own compound and distance hides the real problems.

The map draws each settlement as whole 250 m cells, with a switch for the exact outlines.

## Checks

```bash
cd pipeline && uv run ruff check && uv run pytest
cd web && npm run lint && npm test && npm run build
```

## Licence

Code is MIT. Each data source keeps its own licence, listed in `data/sources.json`. The background map is [OpenFreeMap](https://openfreemap.org), drawn from OpenStreetMap.
