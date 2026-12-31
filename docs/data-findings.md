# What the real files show

Read on 30 December 2026. The numbers per file are in [data-audit.md](data-audit.md). Definitions come from the project's own operations report (`eo4sd_report` in the manifest).

## Gate A

Met. The settlement and flood files open, share one projection, and overlap fully. Every flood class has a definition.

## Rules the join must follow

Agreed on 30 December 2026. All are built except the fourth.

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

## Settlements with 100 m around them

With the 100 m reach and 2016 left out, 995 settlements have mapped flooding and 629 do not. The mean flood score is 16.4 and the median is 5.0.

In the 2004 file some flood shapes overlap, by 23 ha in total, so the join merges them before measuring.

## OpenStreetMap

Two national exports by the Humanitarian OpenStreetMap Team replace the Geofabrik file, whose server drops the connection. They date from 1 December 2026.

- 746 hospitals and clinics, and 1,593 schools, colleges and community centres, lie in the box around the settlements plus 2 km.
- The typical settlement is about 500 m from a mapped hospital or clinic and 290 m from a school or community centre.
- **Only about a third of the core city's registered private hospitals and clinics are mapped.** In a sample of 154, 49 were found by name, and the likely range is 25% to 45%. Real distances to care are probably shorter than ours. The similar totals for the district, 794 mapped and 827 registered, are a coincidence.
- Taking two thirds of the clinics away at random still leaves 90 of the top 100 in place on average. That test spreads the gaps evenly, and the next point shows that real gaps are not even.
- **Coverage is uneven, and that shapes the top of the ranking.** The typical ranked settlement has about 650 mapped places of any kind within 2 km. The typical top 20 settlement has 22. Seventeen of the top 20 have no hospital or clinic mapped within 2 km, which may only mean that nobody has mapped one.
- 694 water points lie in the same box, and 480 of them fall inside 28 of the 1,624 settlements. Three settlements hold 346 of those, all added by about 2018. Everywhere else nobody has mapped one, so the map says "not mapped yet".
- The exports leave out the `social_facility` and `disused` tags, so shelters tagged that way are missing and closed places may be counted.
- About 30 areas carry a name with "slum" or "bosti". Only six outlines match a usefully named area by more than half in both directions, so the map still shows numbers and wards.
