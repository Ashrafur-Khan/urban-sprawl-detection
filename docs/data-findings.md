# What the real files show

Read on 30 December 2026. The numbers per file are in [data-audit.md](data-audit.md). Definitions come from the project's own operations report (`eo4sd_report` in the manifest).

## Gate A

Met. The settlement and flood files open, share one projection, and overlap fully. Every flood class has a definition.

## Rules the join must follow

Agreed on 30 December 2026 and still to be built, apart from the last two, which `score.py` already applies.

1. Count only the "Flooded" class of `WATERTYPE`. In the 2007 file, read `watertype_` where `WATERTYPE` is empty.
2. Measure flooding over the outline **plus 100 m around it**, because the maps cannot see water between buildings.
3. Treat a map as missing only where it does not cover the settlement. The files do not mark cloud, so there is no cloud rule.
4. Look for settlement names in another source, such as OpenStreetMap.
5. Score 2004, 2007 and 2014. Show 2016 without scoring it.
6. Put settlements with under 1% flooded in every scored map in a "no mapped flooding" group. They are not ranked and must not look safe.

## Settlements, 2017

- 1,624 outlines, 2,394 ha in total, inside Dhaka's 306 km² core city only.
- The median is 0.55 ha and the largest is 167 ha. 374 are under 0.25 ha.
- The report calls them "probable" informal settlements, and so does the map. They were drawn from what is visible in satellite images, and the report says local checks are needed to confirm them. Its own accuracy figure is 89%.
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
- 2016 marks 8,688 ha as flooded, but almost none of it touches a settlement. Averaging it in would cap every flood score at 75.
- 890 of the 1,624 settlements have under 1% of their area flooded in every map. The research found that counting 100 m around each outline brings that down to 627.
- The maps come from 30 m optical images. The report says they miss water in dense built-up areas, and that cloudy parts were filled in by hand from earlier floods and the terrain. It gives no exact dates, only years.

## Settlement grid, about 2020

It cannot be used for Dhaka. The tile that covers the city marks no settlement at all, there or in the 80 by 90 km box around it. The confidence label no longer uses it.

## Flood depth in 2050

The workbook opens, with five scenarios. It is background for a later task and has not been studied.

## OpenStreetMap

Not opened. Geofabrik's server drops the connection from the cloud machine that ran this. Running `uv run sprawl fetch --pin osm_bangladesh` on another computer should work.
