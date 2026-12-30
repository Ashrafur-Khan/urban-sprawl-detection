# What the real files show

Read on 30 December 2026. The numbers per file are in [data-audit.md](data-audit.md). Definitions come from the project's own operations report (`eo4sd_report` in the manifest).

## Gate A

Met, with one decision to make first. The settlement and flood files open, share one projection, and overlap fully. Every flood class has a definition.

**The decision is what to do with 2016.** That map marks 8,688 ha as flooded, but only 0.01% of settlement area. Averaging it in gives every settlement a near-zero year, so exposure tops out at 75 and flooding counts for less than the sliders say. The recommendation is to show 2016 and leave it out of the average.

## Settlements, 2017

- 1,624 outlines, 2,394 ha in total, inside Dhaka's 306 km² core city only.
- The median is 0.55 ha and the largest is 167 ha. 374 are under 0.25 ha.
- The report calls them "probable" informal settlements. They were drawn from what is visible in satellite images, and the report says local checks are needed to confirm them. Its own accuracy figure is 89%.
- **They have no names.** The file gives each one a number and one of 99 wards or areas.
- There is no 2006 or 2010 layer in the file, although the report says those years were mapped.

## Floods

| Map | Settlement area flooded | Settlements at least half flooded |
| --- | --- | --- |
| 2004 | 12.6% | 197 |
| 2007 | 9.5% | 153 |
| 2014 | 16.0% | 254 |
| 2016 | 0.01% | 0 |

- `WATERTYPE` has three classes: water body, flooded and non-flooded. Only "Flooded" may count. The files cover the whole area, dry land included, so counting any class would score every settlement 100.
- Do not use `HazardCode`. In 2014 it marks one large non-flooded polygon as flooded.
- In 2007, 61 rows hold their class in `watertype_` instead of `WATERTYPE`.
- 890 of the 1,624 settlements have under 1% of their area flooded in every map, so they tie at the bottom on flooding, and distance to services will decide their order.
- The maps come from 30 m optical images. The report says they miss water in dense built-up areas, and that cloudy parts were filled in by hand from earlier floods and the terrain. It gives no exact dates, only years.

## Settlement grid, about 2020

It cannot be used for Dhaka. The tile that covers the city marks no settlement at all, there or in the 80 by 90 km box around it. The confidence label no longer uses it.

## Flood depth in 2050

The workbook opens, with five scenarios. It is background for a later task and has not been studied.

## OpenStreetMap

Not opened. Geofabrik's server drops the connection from the cloud machine that ran this. Running `uv run sprawl fetch --pin osm_bangladesh` on another computer should work.
