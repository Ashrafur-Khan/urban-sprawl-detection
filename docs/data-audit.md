# Data audit

10 of 10 files opened. Written by `sprawl audit`; do not edit.

Overlap is the share of 2017 settlement area that the layer covers.

| File | Layer | Rows or size | Projection | Bounds (W, S, E, N) | Overlap |
| --- | --- | --- | --- | --- | --- |
| settlements_2017 | EO4SD_DHAKA_INFORMAL_2017 | 1624 rows | EPSG:32646 | 90.337, 23.671, 90.511, 23.897 | 100% |
| flood_2004 | EO4SD_DHAKA_FLOOD_2004 | 3410 rows | EPSG:32646 | 90.292, 23.628, 90.555, 23.945 | 100% |
| flood_2007 | EO4SD_DHAKA_FLOOD_2007 | 3625 rows | EPSG:32646 | 90.292, 23.628, 90.555, 23.945 | 100% |
| flood_2014 | EO4SD_DHAKA_FLOOD_2014 | 3073 rows | EPSG:32646 | 90.292, 23.628, 90.555, 23.945 | 100% |
| flood_2016 | EO4SD_DHAKA_FLOOD_2016 | 4543 rows | EPSG:32646 | 90.292, 23.628, 90.555, 23.945 | 100% |
| eo4sd_report | document |  |  |  |  |
| settlement_grid_2020 | PIS_UL_089.4359E_29.1129N | 61940x65536, 8.98315e-05x8.98315e-05 per pixel | EPSG:4326 | 89.436, 23.226, 95.000, 29.113 | 100% (marked: 0%) |
| settlement_grid_2020 | 66 rasters |  |  | outside Dhaka | 0% |
| flood_depth_2050 | Scenario 1 | 200 rows, 12 columns |  |  |  |
| flood_depth_2050 | Scenario 2 | 173 rows, 34 columns |  |  |  |
| flood_depth_2050 | Scenario 3 | 200 rows, 46 columns |  |  |  |
| flood_depth_2050 | Scenario 4 | 174 rows, 12 columns |  |  |  |
| flood_depth_2050 | Scenario 5 | 158 rows, 12 columns |  |  |  |
| osm_health | health | 727 mapped in Dhaka | EPSG:4326 | 90.337, 23.671, 90.511, 23.897 | points |
| osm_health | shelter | 0 mapped in Dhaka | EPSG:4326 | 90.337, 23.671, 90.511, 23.897 | points |
| osm_health | water | 0 mapped in Dhaka | EPSG:4326 | 90.337, 23.671, 90.511, 23.897 | points |
| osm_points_of_interest | health | 718 mapped in Dhaka | EPSG:4326 | 90.337, 23.671, 90.511, 23.897 | points |
| osm_points_of_interest | shelter | 1533 mapped in Dhaka | EPSG:4326 | 90.337, 23.671, 90.511, 23.897 | points |
| osm_points_of_interest | water | 693 mapped in Dhaka | EPSG:4326 | 90.337, 23.671, 90.511, 23.897 | points |

## Fields and values

- **settlements_2017 / EO4SD_DHAKA_INFORMAL_2017**: Polygon; 0 invalid, 0 empty
  - Area in hectares: smallest 0.03, median 0.55, largest 167.08; 374 under 0.25 ha, 577 under 0.4 ha
  - DW_MSIZE: 1267 values, 0 to 99.99
  - DW_NMB: 407 values, 0 to 17003
  - DW_ROOF: 156 values, 0 to 0.255
  - DW_MDIR: 1619 values, 0 to 150.92
  - NB_BHOMOG: 1056 values, 0 to 99.44
  - NB_BUDENS: 101 values, 0 to 1
  - NB_GLCMENT: 1624 values, 8.60708 to 9.74154
  - NB_GLCMHM: 1624 values, 0.0381275 to 0.104057
  - NB_GRDENS: 100 values, 0 to 1
  - NB_OPDENS: 41 values, 0 to 0.58
  - NB_THICKN: 1268 values, 8.91148 to 1778
  - DIST_ROAD: 253 values, 0 to 1032
  - DIST_ROADC: 615 values, 2 to 2555
  - DIST_CBD: 1517 values, 298 to 16262
  - DIST_RAIL: 1424 values, 0 to 7127
  - DIST_CN: 896 values, 18 to 2748
  - DIST_SHORE: 853 values, 8 to 1728
  - DIST_TECH: 437 values, 0 to 1423
  - DIST_BSTA: 1196 values, 34 to 6322
  - DIST_RSTA: 1410 values, 87 to 7417
  - NB_AREA: 1545 values, 0.00029 to 1.67082
  - NB_PERIM: 1623 values, 0.076636 to 39.2392
  - NB_CMPTNS: 1270 values, 0.2164 to 1
  - LULC_111: 1412 values, 0 to 99.5474
  - LULC_112: 1065 values, 0 to 88.9466
  - LULC_113: 795 values, 0 to 73.4383
  - LULC_115: 166 values, 0 to 63.3706
  - LULC_120: 1326 values, 0 to 76.8906
  - LULC_121: 1162 values, 0 to 76.5819
  - LULC_122: 1170 values, 0 to 21.4844
  - LULC_123: 37 values, 0 to 44.2356
  - LULC_130: 420 values, 0 to 54.4426
  - LULC_131: 175 values, 0 to 56.5594
  - LULC_132: 627 values, 0 to 35.2439
  - LULC_141: 676 values, 0 to 32.1885
  - LULC_142: 343 values, 0 to 74.1887
  - LULC_200: 553 values, 0 to 83.225
  - LULC_310: 32 values, 0 to 8.2396
  - LULC_320: 746 values, 0 to 36.4826
  - LULC_330: 0.0 (2390.3 ha), 1.3014 (1.6 ha), 0.6475 (0.4 ha), 1.0003 (1.5 ha), 0.9452 (0.6 ha)
  - LULC_500: 1231 values, 0 to 56.2223
  - NB_SHANON: 77 values, 0 to 0.76
  - NB_DISSIMI: 51 values, 0 to 0.5
  - NB_HERFHIR: 1615 values, 0 to 9909.68
  - RD_CSUM_b4: 624 values, 0 to 2409
  - RD_CTOT_b4: 359 values, 0 to 783
  - RD_ETOT_b4: 54 values, 0 to 145
  - RD_LCNR_b4: 263 values, 0 to 0.75
  - MOTW_12: 192 values, 0 to 100
  - PRIM_12: 387 values, 0 to 77.8689
  - SEC_12: 993 values, 0 to 100
  - TERT_12: 458 values, 0 to 100
  - LOC_12: 1284 values, 0 to 100
  - LIV_12: 212 values, 0 to 100
  - RD_DENS_b4: 1600 values, 0 to 873.736
  - RD_IDX_b40: 1587 values, 0 to 97.98
  - NB_SURRND: 1 (78.5 ha), 0 (2315.9 ha)
  - NB_LOCTYP: Pocket (78.5 ha), High density (1721.2 ha), Linear along railway (2.3 ha), Low density (582.8 ha), Linear along rivers (9.7 ha)
  - NB_UF_b400: 1356 values, 12.6765 to 100
  - AL4_ID: 1624 values, 2168 to 3844
  - AL3_ID: 99 values, 3606 to 4710
  - AL4_NAME: 1624 values, such as 2168, 2169, 2170
  - AL4_NAMEF: 1624 values, such as 2168, 2169, 2170
  - AL3_NAMEF: 99 values, such as Shampur, Ward - 89, Ward - 79
  - AL2_NAMEF: Core City (2394.4 ha)
  - AL1_NAMEF: Dhaka - Area of Interest (2394.4 ha)
  - AREA1: 710068965.397 (2394.4 ha)
  - AREA2: 305837472.998 (2394.4 ha)
  - AREA3: 99 values, 224342 to 2.06676e+07
  - AREA4: 1624 values, 290.166 to 1.67082e+06
  - ID: 1624 values, 1 to 1624
  - AREA: 1624 values, 290.166 to 1.67082e+06
- **flood_2004 / EO4SD_DHAKA_FLOOD_2004**: Polygon; 0 invalid, 0 empty
  - Area in hectares: smallest 0.00, median 0.65, largest 19443.14; 1037 under 0.25 ha, 1396 under 0.4 ha
  - HazardCode: 0.0 (3916.7 ha, 0.1% of outlines), 1.0 (31178.9 ha, 12.6% of outlines); empty in 544 rows
  - AREA: 3408 values, 3.05964e-05 to 1.94254e+08
  - WATERCODE: 0 (3916.7 ha, 0.1% of outlines), 1 (31251.1 ha, 12.6% of outlines), 2 (35862.1 ha, 87.3% of outlines)
  - WATERTYPE: Water body (3916.7 ha, 0.1% of outlines), Flooded (31251.1 ha, 12.6% of outlines), Non-flooded (35862.1 ha, 87.3% of outlines)
  - ID: 3410 values, 1 to 3410
- **flood_2007 / EO4SD_DHAKA_FLOOD_2007**: Polygon; 1 invalid, 0 empty
  - Area in hectares: smallest 0.00, median 0.71, largest 20742.04; 1071 under 0.25 ha, 1452 under 0.4 ha
  - HazardCode: 0.0 (3916.7 ha, 0.1% of outlines), 1.0 (26209.1 ha, 9.5% of outlines); empty in 478 rows
  - AREA: 3555 values, 1.29371e-06 to 2.07231e+08; empty in 61 rows
  - WATERCODE: 2.0 (40805.4 ha, 90.4% of outlines), 0.0 (3916.7 ha, 0.1% of outlines), 1.0 (26209.1 ha, 9.5% of outlines); empty in 61 rows
  - WATERTYPE: Non-flooded (40805.4 ha, 90.4% of outlines), Water body (3916.7 ha, 0.1% of outlines), Flooded (26209.1 ha, 9.5% of outlines); empty in 61 rows
  - ID: 3555 values, 1 to 3616; empty in 61 rows
  - hazardco_1: 1.0 (75.8 ha, 0.0% of outlines); empty in 3582 rows
  - area_2: 61 values, 10339.6 to 53494; empty in 3564 rows
  - watercode_: 2.0 (32.8 ha, 0.0% of outlines), 1.0 (75.8 ha, 0.0% of outlines); empty in 3564 rows
  - watertype_: Non-flooded (32.8 ha, 0.0% of outlines), Flooded (75.8 ha, 0.0% of outlines); empty in 3564 rows
  - id_2: 61 values, 217 to 3614; empty in 3564 rows
- **flood_2014 / EO4SD_DHAKA_FLOOD_2014**: Polygon; 0 invalid, 0 empty
  - Area in hectares: smallest 0.00, median 0.82, largest 17808.98; 765 under 0.25 ha, 1118 under 0.4 ha
  - HazardCode: 0.0 (3916.7 ha, 0.1% of outlines), 1.0 (49694.6 ha, 87.3% of outlines); empty in 575 rows
  - AREA: 3073 values, 0.000553963 to 1.77925e+08
  - WATERCODE: 2 (35250.5 ha, 83.9% of outlines), 0 (3916.7 ha, 0.1% of outlines), 1 (31885.6 ha, 16.0% of outlines)
  - WATERTYPE: Non-flooded (35250.5 ha, 83.9% of outlines), Water body (3916.7 ha, 0.1% of outlines), Flooded (31885.6 ha, 16.0% of outlines)
  - ID: 3073 values, 0 to 3072
- **flood_2016 / EO4SD_DHAKA_FLOOD_2016**: Polygon; 0 invalid, 0 empty
  - Area in hectares: smallest 0.00, median 0.18, largest 34569.12; 2437 under 0.25 ha, 2837 under 0.4 ha
  - HazardCode: 0 (62318.6 ha, 100.0% of outlines), 1 (8688.3 ha, 0.0% of outlines)
  - AREA: 4543 values, 8.28733e-05 to 3.45378e+08
  - WATERCODE: 2 (58401.9 ha, 99.9% of outlines), 0 (3916.7 ha, 0.1% of outlines), 1 (8688.3 ha, 0.0% of outlines)
  - WATERTYPE: Non-flooded (58401.9 ha, 99.9% of outlines), Water body (3916.7 ha, 0.1% of outlines), Flooded (8688.3 ha, 0.0% of outlines)
  - ID: 4543 values, 1 to 4543
- **PIS_UL_089.4359E_29.1129N** over Dhaka, no data = None: 0 (4885272 px)
