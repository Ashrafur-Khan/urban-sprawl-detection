# Urban sprawl detection

A map that ranks Dhaka's known informal settlements by flood exposure and distance to services. It uses published data and trains no models.

**Status:** the 1,624 real settlements are scored and on the map, as a first draft. The repository holds made-up settlements only, because the real ranking stays private until a review of the harm it could do. See [what the files show](docs/data-findings.md) and [how steady the ranking is](docs/stability.md).

## Run the map

```bash
cd web
npm ci
npm run dev        # made-up settlements
npm run dev:real   # the real ones, once the pipeline has built them
```

`npm run build:real` builds into `dist-real/`. Git ignores that folder and `web/real/`, so an ordinary build cannot carry the real ranking.

## The public sample

Each merge to `main` that changes `web/` publishes the made-up settlements to <https://ashrafur-khan.github.io/urban-sprawl-detection/>. Anything on that site can be downloaded, so a test fails if `web/public/` holds anything but the sample. GitHub Pages must be on, with [its source](https://github.com/Ashrafur-Khan/urban-sprawl-detection/settings/pages) set to GitHub Actions.

## Get and check the data

Needs [uv](https://docs.astral.sh/uv/). The full download is about 90 MB.

```bash
cd pipeline
uv run sprawl fetch --pin   # download every source and record any missing checksum
uv run sprawl audit         # write docs/data-audit.md
uv run sprawl build         # score the real settlements into web/real/ and write docs/stability.md
```

Once a checksum is recorded, `uv run sprawl fetch` verifies each file and refuses one that has changed. To accept a new version, set that source's `retrieved`, `bytes` and `sha256` to `null` in `data/sources.json` and run with `--pin` again. The OpenStreetMap exports need that about once a month, because HOT replaces them under the same link.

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

- **River and open-water flooding:** share of the settlement, plus the 100 m around it, that is flooded, averaged over the 2004, 2007 and 2014 maps. The 2016 map is shown but not scored, because it marks almost no settlement as flooded.
- **Access gap:** straight-line distance to the nearest hospital or clinic and nearest shelter, each capped at 2 km, averaged. Schools and community centres stand in for shelter for now.

The 100 m reach, the 2 km cap and the equal weights are our own starting values. [The stability test](docs/stability.md) shows how much they matter. The score ranks settlements against each other. It does not predict damage or count people in danger.

Settlements with under 1% flooded in every scored map go in a "no mapped flooding" group instead of the ranking. The maps miss most water between buildings, so that group is not known to be safe.

Confidence stops at medium for now, because OpenStreetMap has only about a third of the city's registered private hospitals and clinics. It is low when a scored flood map misses the settlement and a service is not mapped within the cap. It is always low where OpenStreetMap has fewer than 100 places of any kind within 2 km, because distances there say more about the map than the services.

Water points are shown but not scored, because most slum households share a tap in their own compound and distance hides the real problems. The map gives the number mapped inside each outline and about when the newest was added to OpenStreetMap. That year is estimated from the point's number, because the exports carry no dates. A settlement with none is not mapped yet, which does not mean it has no water.

The map draws each settlement as whole 250 m cells, with a switch for the exact outlines.

## Checks

```bash
cd pipeline && uv run ruff check && uv run pytest
cd web && npm run lint && npm test && npm run build
```

## Licence

Code is MIT. Each data source keeps its own licence, listed in `data/sources.json`. Distances come from OpenStreetMap, so they sit in their own file, `access.json`, under the ODbL. The background map is [OpenFreeMap](https://openfreemap.org), drawn from OpenStreetMap.
