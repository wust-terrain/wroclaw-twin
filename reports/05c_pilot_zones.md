# Task 02c': pilot sample inside the two frozen zones

Config: `config/26_pilot_zones.yaml`; script `src/26_pilot_zones.py`. Every number is `[PROPOSED]`. Reads the v2 packages, ownership tables and unit tables; changes none of them. Work areas, record columns and checklist names follow `docs/pilot/protocol.md`; the sample design follows the task text.

## Checks

| Check | Expected | Actual | Result |
|---|---|---|---|
| zone 3: package v2 sha256 equals the sidecar | 513d17da3fe612b492b0f380c4c8d9587723c2eeeaa98b787edfb96f81b14168 | 513d17da3fe612b492b0f380c4c8d9587723c2eeeaa98b787edfb96f81b14168 | PASS |
| zone 3: package_version | 2 | 2 | PASS |
| zone 4: package v2 sha256 equals the sidecar | ec2e03f55f0f1b9f670d8aa66910d34a195414b9047c4cc64768ed5d72ad2e1e | ec2e03f55f0f1b9f670d8aa66910d34a195414b9047c4cc64768ed5d72ad2e1e | PASS |
| zone 4: package_version | 2 | 2 | PASS |
| zone 3: rows of zone_3_units.csv | 671 | 671 | PASS |
| zone 3: all units have zone = 3 | 0 | 0 | PASS |
| zone 3: sites with member nodes and coordinates, consistent with ring1_sites.gpkg | 0 | 0 | PASS |
| zone 3: sites whose member nodes do not carry the site's site_id in ownership_nodes.csv (nodes taken from cluster_id) | 0 | 0 | PASS |
| zone 3: edge units with a geometry | 589 | 589 | PASS |
| zone 3: bridge groups owned by the zone, all edges are units of the zone | 0 | 0 | PASS |
| zone 3: kept units of the previous run found in the candidate tables | 0 | 0 | PASS |
| zone 3: calibration unit K301 = site 279 (site: small); fallback: none; smallest gap 56.5 m | 1 | 1 | PASS |
| zone 3: calibration unit K302 = site 27 (site: medium); fallback: none; smallest gap 18.3 m | 1 | 1 | PASS |
| zone 3: calibration unit K303 = edge 13491 (edge: B-core); fallback: none; smallest gap 89.0 m | 1 | 1 | PASS |
| zone 4: rows of zone_4_units.csv | 705 | 705 | PASS |
| zone 4: all units have zone = 4 | 0 | 0 | PASS |
| zone 4: sites with member nodes and coordinates, consistent with ring1_sites.gpkg | 0 | 0 | PASS |
| zone 4: sites whose member nodes do not carry the site's site_id in ownership_nodes.csv (nodes taken from cluster_id) | 0 | 1 | NOTE |
| zone 4: edge units with a geometry | 642 | 642 | PASS |
| zone 4: bridge groups owned by the zone, all edges are units of the zone | 0 | 0 | PASS |
| zone 4: kept units of the previous run found in the candidate tables | 0 | 0 | PASS |
| zone 4: calibration unit K401 = site 286 (site: small); fallback: none; smallest gap 19.9 m | 1 | 1 | PASS |
| zone 4: calibration unit K402 = site 257 (site: medium); fallback: (a) warm-up redraw: W42; smallest gap 14.1 m | 1 | 1 | PASS |
| zone 4: calibration unit K403 = edge 5276 (edge: B-core); fallback: none; smallest gap 22.4 m | 1 | 1 | PASS |
| zone 3: site: large drawn | 2 | 2 | PASS |
| zone 3: site: small drawn | 4 | 4 | PASS |
| zone 3: site: medium drawn | 3 | 3 | PASS |
| zone 3: bridge group drawn | 1 | 1 | PASS |
| zone 3: tram segment drawn | 2 | 2 | PASS |
| zone 3: edge: A drawn | 5 | 5 | PASS |
| zone 3: edge: B-core drawn | 3 | 3 | PASS |
| zone 3: edge: B-service drawn | 3 | 3 | PASS |
| zone 3: edge: C drawn | 3 | 3 | PASS |
| zone 3: min distance between work areas of the 29 units without a calibration (K) unit m | >= 20 | 24.5 | PASS |
| zone 3: smallest gap of K301 to any other unit m (rule of its slot) | >= 10 | 56.5 | PASS |
| zone 3: smallest gap of K302 to any other unit m (rule of its slot) | >= 10 | 18.3 | PASS |
| zone 3: smallest gap of K303 to any other unit m (rule of its slot) | >= 10 | 89.0 | PASS |
| zone 3: warm-up units | 0 | 0 | PASS |
| zone 3: overlap edge length m | >= 20 | [34.6] | PASS |
| zone 3: overlap units | 3 | 3 | PASS |
| zone 3: pilot_ids unique | 29 | 29 | PASS |
| zone 3: edge units belong to zone_3_units.csv | 0 | 0 | PASS |
| zone 4: site: large drawn | 1 | 1 | PASS |
| zone 4: site: small drawn | 4 | 4 | PASS |
| zone 4: site: medium drawn | 3 | 3 | PASS |
| zone 4: bridge group drawn | 0 | 0 | PASS |
| zone 4: tram segment drawn | 2 | 2 | PASS |
| zone 4: edge: A drawn | 5 | 5 | PASS |
| zone 4: edge: B-core drawn | 3 | 3 | PASS |
| zone 4: edge: B-service drawn | 3 | 3 | PASS |
| zone 4: edge: C drawn | 3 | 3 | PASS |
| zone 4: min distance between work areas of the 33 units without a calibration (K) unit m | >= 20 | 25.4 | PASS |
| zone 4: smallest gap of K401 to any other unit m (rule of its slot) | >= 10 | 19.9 | PASS |
| zone 4: smallest gap of K402 to any other unit m (rule of its slot) | >= 10 | 14.1 | PASS |
| zone 4: smallest gap of K403 to any other unit m (rule of its slot) | >= 10 | 22.4 | PASS |
| zone 4: warm-up units | 6 | 6 | PASS |
| zone 4: overlap edge length m | >= 20 | [108.9] | PASS |
| zone 4: overlap units | 3 | 3 | PASS |
| zone 4: pilot_ids unique | 33 | 33 | PASS |
| zone 4: edge units belong to zone_4_units.csv | 0 | 0 | PASS |
| R1: redraws of the overlap / visitor keys | <= 200 | 0 | PASS |
| R1: list = warm-up + own sample + visitor units | 32 | 32 | PASS |
| R1: visitor units | 3 | 3 | PASS |
| R1: warm-up units first | True | True | PASS |
| R1: INFO positions of the own `site: large` units in the measured list (projected cut 32 of 32; scan-average lower bound) | - | [3, 19] | INFO |
| R1: visitor units form one contiguous block (positions in the measured list) | consecutive | [13, 14, 15] | PASS |
| R1: first position of an overlap / visitor unit (key range from 0.2) | >= 6 | 8 | PASS |
| R1: overlap + visitor units within the first 70% of the measured list (max position fraction) | <= 0.7 | 0.625 | PASS |
| R2: redraws of the overlap / visitor keys | <= 200 | 1 | PASS |
| R2: list = warm-up + own sample + visitor units | 36 | 36 | PASS |
| R2: visitor units | 3 | 3 | PASS |
| R2: warm-up units first | True | True | PASS |
| R2: INFO positions of the own `site: large` units in the measured list (projected cut 30 of 30; scan-average lower bound) | - | [11] | INFO |
| R2: visitor units form one contiguous block (positions in the measured list) | consecutive | [15, 16, 17] | PASS |
| R2: first position of an overlap / visitor unit (key range from 0.2) | >= 6 | 9 | PASS |
| R2: overlap + visitor units within the first 70% of the measured list (max position fraction) | <= 0.7 | 0.567 | PASS |
| no dry-run unit (35) among the calibration (K) units | 0 | [] | PASS |
| no calibration (K) unit is a sample, warm-up or earlier overlap unit of either zone (both zones) | 0 | [] | PASS |
| every calibration (K) unit is unseen by R1 (not among the dry-run sample, warm-up or visitor units) | 0 | [] | PASS |
| zone 3: calibration composition (one small site with a signal, one medium site, one B-core edge >= 20 m) | ['edge: B-core', 'site: medium', 'site: small'] | ['edge: B-core', 'site: medium', 'site: small'] | PASS |
| zone 3: sample and warm-up identical to 02e (ids, units, strata; replaced warm-ups []), all former overlap flags false | 26 units | 26 present; identical True; flags True | PASS |
| zone 3: new ids are the calibration ids only | K301-03 | ['K301', 'K302', 'K303'] | PASS |
| zone 4: calibration composition (one small site with a signal, one medium site, one B-core edge >= 20 m) | ['edge: B-core', 'site: medium', 'site: small'] | ['edge: B-core', 'site: medium', 'site: small'] | PASS |
| zone 4: sample and warm-up identical to 02e (ids, units, strata; replaced warm-ups ['W42']), all former overlap flags false | 30 units | 30 present; identical True; flags True | PASS |
| zone 4: new ids are the calibration ids only | K401-03 | ['K401', 'K402', 'K403'] | PASS |
| retired ids = the warm-up units of R1 | ['W31', 'W32', 'W33', 'W34', 'W35', 'W36'] | ['W31', 'W32', 'W33', 'W34', 'W35', 'W36'] | PASS |
| R1: relative order of the units of 02e (own units; visitors of 02e dropped) | identical sequence | 26 units; equal: True | PASS |
| R2: relative order of the units of 02e (own units; visitors of 02e dropped) | identical sequence | 30 units; equal: True | PASS |
| whitelisted node 3438315710: sample and overlap units whose work area contains it | 0 | [] | PASS |
| R1/zone 3: areas .osm read back with pyosmium (ways written = read; closed, negative ids, tags) | 29 | 29 | PASS |
| R1/zone 3: areas .osm contains every pilot_id | 29 | 29 | PASS |
| R1/zone 4: areas .osm read back with pyosmium (ways written = read; closed, negative ids, tags) | 33 | 33 | PASS |
| R1/zone 4: areas .osm contains every pilot_id | 33 | 33 | PASS |
| R2/zone 3: areas .osm read back with pyosmium (ways written = read; closed, negative ids, tags) | 29 | 29 | PASS |
| R2/zone 3: areas .osm contains every pilot_id | 29 | 29 | PASS |
| R2/zone 4: areas .osm read back with pyosmium (ways written = read; closed, negative ids, tags) | 33 | 33 | PASS |
| R2/zone 4: areas .osm contains every pilot_id | 33 | 33 | PASS |

`NOTE` = a finding, not a failure:

- zone 4: site 221: 1 of 1 member nodes (3438315710) do not carry site_id 221 in ownership_nodes.csv (site_id found: 97). Its member nodes are taken from `cluster_id`. `ownership_nodes.csv` is not changed; see section 9.

## 1. Sample size by zone and stratum

| zone | stratum | requested | eligible | drawn | redraws | status |
|---|---|---|---|---|---|---|
| 3 | site: large | all | 2 | 2 | 0 | OK |
| 3 | site: small | 4 | 27 | 4 | 0 | OK |
| 3 | site: medium | 3 | 6 | 3 | 0 | OK |
| 3 | bridge group | 1 | 6 | 1 | 0 | OK |
| 3 | tram segment | 2 | 51 | 2 | 0 | OK |
| 3 | edge: A | 5 | 131 | 5 | 0 | OK |
| 3 | edge: B-core | 3 | 74 | 3 | 0 | OK |
| 3 | edge: B-service | 3 | 80 | 3 | 0 | OK |
| 3 | edge: C | 3 | 158 | 3 | 0 | OK |
| 4 | site: large | all | 1 | 1 | 0 | OK |
| 4 | site: small | 4 | 29 | 4 | 0 | OK |
| 4 | site: medium | 3 | 6 | 3 | 0 | OK |
| 4 | bridge group | 0 | 0 | 0 | 0 | OK |
| 4 | tram segment | 2 | 20 | 2 | 0 | OK |
| 4 | edge: A | 5 | 100 | 5 | 0 | OK |
| 4 | edge: B-core | 3 | 83 | 3 | 0 | OK |
| 4 | edge: B-service | 3 | 120 | 3 | 0 | OK |
| 4 | edge: C | 3 | 257 | 3 | 0 | OK |

Redraws = candidates rejected because their work area is closer than 20 m to an already accepted one. Eligible = units of the zone in the stratum; edge strata reuse the 02a filters (A: inside_through, length >= 20 m; B-core, B-service: inside_through; C: dead_end_spur, inside_through, isolated; tram segment: length >= 30 m). Large sites: all of them. Bridge edges are also ordinary edge units and stay eligible in the edge strata; the disjointness rule keeps them apart from a drawn bridge group.

- Zone 3: site redraws (whole site phase repeated until the constraints hold): 0 (limit 200).
- Zone 4: site redraws (whole site phase repeated until the constraints hold): 0 (limit 200).

- Zone 3: B-service redraw attempt 0 (0 = first draw already satisfied the composition rule); release level `kept from the previous run (02e)`; warm-up strata redrawn: none (forced by the forbidden node: none; **cannot be redrawn, kept**: none); new warm-up units (stratum: edge or site id): none.
- Zone 4: B-service redraw attempt 0 (0 = first draw already satisfied the composition rule); release level `kept from the previous run (02e)`; warm-up strata redrawn: none (forced by the forbidden node: none; **cannot be redrawn, kept**: none); new warm-up units (stratum: edge or site id): none.

### B-service composition

Eligible = B-service edges of the zone after the 02a filter (`inside_through`); sample = the 3 drawn units. Rule: at least one `service` and one `path` unit per zone when both types have at least 10 eligible units.

| zone | set | n | highway=service | highway=path | other |
|---|---|---|---|---|---|
| 3 | eligible | 80 | 19 | 61 | 0 |
| 3 | sample | 3 | 1 | 2 | 0 |
| 4 | eligible | 120 | 93 | 27 | 0 |
| 4 | sample | 3 | 2 | 1 | 0 |

By the `service` tag:

| zone | set | service tag (count) |
|---|---|---|
| 3 | eligible | (no service tag) 80 |
| 3 | sample | (no service tag) 3 |
| 4 | eligible | (no service tag) 120 |
| 4 | sample | (no service tag) 3 |

## 2. Bridge groups owned by the zones

Zone 3:

| group | name | edges | length m | eligible (<= 6 edges) | drawn |
|---|---|---|---|---|---|
| 1 | Most Piaskowy | 3 | 141 | yes |  |
| 6 | Kardynała Stefana Wyszyńskiego | 7 | 1458 | no |  |
| 7 | most Grunwaldzki | 5 | 792 | yes |  |
| 9 | Wyspa Słodowa | 1 | 32 | yes |  |
| 10 | Most Tumski | 1 | 68 | yes | yes |
| 11 | Most Młyński Północny | 6 | 238 | yes |  |
| 12 |  | 1 | 85 | yes |  |

Zone 4: no bridge groups.

## 3. Units

### Zone 3

| pilot_id | stratum | unit | flags | area m2 |
|---|---|---|---|---|
| P301 | site: large | site 23: signal+complex+tram, 11 unit(s), 19 nodes |  | 13049.0 |
| P302 | site: large | site 24: signal+complex+tram, 13 unit(s), 15 nodes |  | 15728.6 |
| P303 | site: small | site 41: signal+complex, 2 unit(s), 9 nodes |  | 7275.5 |
| P304 | site: small | site 42: complex, 1 unit(s), 1 nodes |  | 2809.3 |
| K301 | site: small | site 279: signal, 1 unit(s), 1 nodes | overlap | 2809.3 |
| P305 | site: small | site 335: tram, 1 unit(s), 1 nodes |  | 2809.3 |
| P306 | site: small | site 339: tram, 1 unit(s), 1 nodes |  | 2809.3 |
| K302 | site: medium | site 27: signal+complex, 4 unit(s), 16 nodes | overlap | 11081.9 |
| P307 | site: medium | site 44: signal+complex, 6 unit(s), 12 nodes |  | 10569.1 |
| P308 | site: medium | site 46: signal+complex, 6 unit(s), 15 nodes |  | 9129.6 |
| P309 | site: medium | site 185: complex+tram, 3 unit(s), 7 nodes |  | 6584.1 |
| P310 | bridge group | bridge group 10 'Most Tumski': 1 edge(s), 68 m |  | 2753.5 |
| P311 | tram segment | edge -275: tram, 192 m, kind isolated |  | 6464.7 |
| P312 | tram segment | edge -251: tram, 121 m, kind isolated |  | 4343.5 |
| P313 | edge: A | edge 462: tertiary, 21 m, kind inside_through |  | 1346.1 |
| P314 | edge: A | edge 13900: tertiary, 34 m, kind inside_through |  | 1710.9 |
| P315 | edge: A | edge 19482: tertiary, 108 m, kind inside_through |  | 3948.3 |
| P316 | edge: A | edge 28088: tertiary, 52 m, kind inside_through |  | 2255.5 |
| P317 | edge: A | edge 46318: cycleway, 40 m, kind inside_through |  | 1887.5 |
| P318 | edge: B-core | edge 965: living_street, 52 m, kind inside_through |  | 2262.3 |
| P319 | edge: B-core | edge 2963: unclassified, 91 m, kind inside_through |  | 3420.1 |
| K303 | edge: B-core | edge 13491: unclassified, 35 m, kind inside_through | overlap | 1741.0 |
| P320 | edge: B-core | edge 29118: residential, 36 m, kind inside_through |  | 1792.1 |
| P321 | edge: B-service | edge 14165: path, 156 m, kind inside_through |  | 5356.0 |
| P322 | edge: B-service | edge 30806: path, 89 m, kind inside_through |  | 3368.8 |
| P323 | edge: B-service | edge 32956: service, 89 m, kind inside_through |  | 3365.0 |
| P324 | edge: C | edge 25200: service, 42 m, kind inside_through |  | 1955.7 |
| P325 | edge: C | edge 42918: service, 59 m, kind dead_end_spur |  | 2448.0 |
| P326 | edge: C | edge 60637: service, 13 m, kind inside_through |  | 1078.3 |

### Zone 4

| pilot_id | stratum | unit | flags | area m2 |
|---|---|---|---|---|
| P401 | site: large | site 8: signal+complex+tram, 11 unit(s), 17 nodes |  | 9419.1 |
| P402 | site: small | site 208: complex, 1 unit(s), 6 nodes |  | 4163.1 |
| P403 | site: small | site 213: complex, 1 unit(s), 2 nodes |  | 3160.8 |
| P404 | site: small | site 224: complex, 1 unit(s), 3 nodes |  | 3903.1 |
| P405 | site: small | site 280: signal, 1 unit(s), 12 nodes |  | 9720.1 |
| K401 | site: small | site 286: signal, 1 unit(s), 3 nodes | overlap | 3572.4 |
| P406 | site: medium | site 22: signal+complex, 3 unit(s), 8 nodes |  | 6738.4 |
| P407 | site: medium | site 223: signal+complex+tram, 5 unit(s), 9 nodes |  | 4626.8 |
| P408 | site: medium | site 236: complex+tram, 3 unit(s), 5 nodes |  | 4032.4 |
| K402 | site: medium | site 257: signal+complex, 4 unit(s), 7 nodes | overlap | 6568.3 |
| P409 | tram segment | edge -1299: tram, 160 m, kind isolated |  | 5516.5 |
| P410 | tram segment | edge -300: tram, 61 m, kind isolated |  | 2540.4 |
| P411 | edge: A | edge 11507: path, 46 m, kind inside_through |  | 2077.0 |
| P412 | edge: A | edge 15640: secondary, 24 m, kind inside_through |  | 1419.6 |
| P413 | edge: A | edge 16669: secondary, 66 m, kind inside_through |  | 2695.4 |
| P414 | edge: A | edge 21214: secondary, 87 m, kind inside_through |  | 3308.2 |
| P415 | edge: A | edge 41442: tertiary, 107 m, kind inside_through |  | 3918.3 |
| K403 | edge: B-core | edge 5276: living_street, 109 m, kind inside_through | overlap | 3969.0 |
| P416 | edge: B-core | edge 5282: residential, 15 m, kind inside_through |  | 1161.9 |
| P417 | edge: B-core | edge 49429: living_street, 25 m, kind inside_through |  | 1466.5 |
| P418 | edge: B-core | edge 64229: residential, 2 m, kind inside_through |  | 755.3 |
| P419 | edge: B-service | edge 25988: service, 40 m, kind inside_through |  | 1907.0 |
| P420 | edge: B-service | edge 36819: service, 26 m, kind inside_through |  | 1494.0 |
| P421 | edge: B-service | edge 38578: path, 124 m, kind inside_through |  | 4420.8 |
| P422 | edge: C | edge 50573: service, 36 m, kind dead_end_spur |  | 1790.6 |
| P423 | edge: C | edge 59236: service, 94 m, kind inside_through |  | 2479.1 |
| P424 | edge: C | edge 67238: service, 26 m, kind dead_end_spur |  | 1464.9 |
| W41 | edge: C | edge 48702: service, 75 m, kind dead_end_spur | warmup | 2905.5 |
| W42 | edge: B-core | edge 5231: residential, 21 m, kind inside_through | warmup | 1336.3 |
| W43 | tram segment | edge -1447: tram, 82 m, kind isolated | warmup | 3171.0 |
| W44 | edge: A | edge 51991: cycleway, 124 m, kind inside_through | warmup | 4407.1 |
| W45 | site: small | site 176: complex, 1 unit(s), 2 nodes | warmup | 3621.3 |
| W46 | site: medium | site 129: signal+complex, 3 unit(s), 8 nodes | warmup | 6432.3 |

Warm-up draws (right after the sample draw of the same stratum): . Warm-up units are ordered by assumed minutes of the stratum, then size (easy to hard); they are real work but excluded from the analysis.

## 4. Overlap and visitor units

| pilot_id | zone (owner) | stratum | processed by (own) | visitor |
|---|---|---|---|---|
| K301 | 3 | site: small | R1 | R2 |
| K302 | 3 | site: medium | R1 | R2 |
| K303 | 3 | edge: B-core | R1 | R2 |
| K401 | 4 | site: small | R2 | R1 |
| K402 | 4 | site: medium | R2 | R1 |
| K403 | 4 | edge: B-core | R2 | R1 |

## 5. Prefix balance (count per stratum in the first 25/50/75% of the measured list)

Warm-up excluded; own overlap and visitor units are counted in their own stratum. Last column: max over strata of |count - proportional share of the full list|. Prefix length = round(fraction x list length). Columns: `s:` site, `e:` edge.

| rater | prefix | n | s:large | s:small | s:medium | bridge | tram | e:A | e:B-core | e:B-service | e:C | max dev |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | 25% | 8 | 1 | 1 | 2 | 1 | 1 | 1 | 0 | 0 | 1 | 1.25 |
| R1 | 50% | 16 | 1 | 4 | 3 | 1 | 1 | 2 | 2 | 1 | 1 | 1.00 |
| R1 | 75% | 24 | 2 | 5 | 5 | 1 | 1 | 3 | 4 | 2 | 1 | 1.25 |
| R2 | 25% | 8 | 0 | 2 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 0.47 |
| R2 | 50% | 15 | 1 | 4 | 3 | 0 | 1 | 1 | 3 | 1 | 1 | 1.50 |
| R2 | 75% | 23 | 1 | 5 | 4 | 0 | 2 | 3 | 4 | 2 | 2 | 0.83 |

Largest deviation: 1.50 units.

## 6. Planning projection (a GUESS)

Minutes per unit: **2.24** for every unit = R1's dry run, 65 measured minutes for 29 units, **scan only** (no fixes). This is a **LOWER BOUND**: the budget of the measured part also goes to fixes, which are not measured yet, so the real cut will be much earlier. It replaces the unmeasured `assumed_minutes` of the stratum (kept in the config, not used). Nothing here is a result. Visitor units are assumed to cost the same as the owner's. Budget for measured units = 5 h - 1 h warm-up = 240 min. Cut = number of measured units whose cumulative expected minutes fit the budget (`order_index` of the last one = cut + number of warm-up units).

| rater | measured units | total expected min | cut (measured position) | cut (order_index) | share of list | warm-up expected min | first unit past the budget | overlap/visitor @ measured position | of which before the cut |
|---|---|---|---|---|---|---|---|---|---|
| R1 | 32 | 71 | 32 | 32 | 100% | 0 | - | K302@8, K303@11, K401@13, K402@14, K403@15, K301@20 | 6 |
| R2 | 30 | 67 | 30 | 36 | 100% | 13 | - | K403@9, K402@12, K401@14, K301@15, K302@16, K303@17 | 6 |

Cumulative expected minutes (every 5th position, the cut and the end):

| rater | position | unit | cum. min |  |
|---|---|---|---|---|
| R1 | 5 | P304 | 11 |  |
| R1 | 10 | P315 | 22 |  |
| R1 | 15 | K403 | 33 |  |
| R1 | 20 | K301 | 44 |  |
| R1 | 25 | P325 | 56 |  |
| R1 | 30 | P306 | 67 |  |
| R1 | 32 | P316 | 71 | <- cut |
| R2 | 5 | P411 | 11 |  |
| R2 | 10 | P417 | 22 |  |
| R2 | 15 | K301 | 33 |  |
| R2 | 20 | P419 | 44 |  |
| R2 | 25 | P416 | 56 |  |
| R2 | 30 | P413 | 67 | <- cut |

## 9. Sites whose member nodes do not carry the site's `site_id`

All 341 sites of `ring1_sites.gpkg`; 309 have member nodes that can be identified (nodes of their junction clusters via `cluster_id`, and their tram crossing nodes); the others consist of signal clusters only, whose ids are not node ids, and are not checkable. A node counts when `site_id` in `ownership_nodes.csv` is empty or names another site. Found: 1. No table is changed. List: `data/derived/pilot_site_id_gaps.csv`.

| site_id | zone | member nodes | nodes lacking | owner_basis of those nodes | site_id found on them | owner_zone of them | site_zone_conflict flag | units |
|---|---|---|---|---|---|---|---|---|
| 221 | 4 | 1 | 1 | cluster:1 | 97 | 4 | 3 | junction_cluster_complex:13901 |

## 10. Whitelisted nodes (`shared_editable_nodes.csv`) inside pilot work areas

Node(s) [3438315710] must not lie in any sample or overlap work area (checked). Warm-up units that contain a whitelisted node are reported only (W36 was accepted by decision); the pilot rule is the note below.

| node | zones allowed | reason | pilot units whose work area contains it |
|---|---|---|---|
| 173178354 | 3;10 | site 46 (zone 3) and junction cluster 371 (zone 10); owner 10 | P308 (sample) |
| 312606382 | 3;10 | site 27 (zone 3) and junction cluster 3121 (zone 10); owner 10 | K302 (sample) |
| 1297337833 | 8;10 | site 21 (zone 10) and junction cluster 6435 (zone 8); owner 8 | none |
| 1299373989 | 8;9 | site 51 (zone 8) and junction cluster 6436 (zone 9); owner 9 | none |
| 2428025531 | 3;10 | site 46 (zone 3) and junction cluster 371 (zone 10); owner 10 | P308 (sample) |
| 3438315710 | 3;4 | site 97 (zone 3) and junction cluster 13901 (zone 4); owner 4 | none |
| 5042243602 | 8;10 | site 291 (zone 10) and junction cluster 18346 (zone 8); owner 8 | none |

Notes written to the Units sheet (column `note`) and to the README of both kits:

| pilot_id | note |
|---|---|
| K302 | Whitelisted node 312606382 (owner zone 10, not active in the pilot) may be edited when the checklist requires it; the ownership check will print a warning, which is expected; mention it in notes. |
| P308 | Whitelisted nodes 173178354 and 2428025531 (owner zone 10, not active in the pilot) may be edited when the checklist requires it; the ownership check will print a warning, which is expected; mention it in notes. |

## 11. Calibration (overlap) units K and the 02g decisions

Sample and warm-up of both zones stay as in the 02e run (ids, units, strata); the six former overlap units are ordinary sample units (P303, P307, P320, P405, P407, P417); R1's warm-up units W31, W32, W33, W34, W35, W36 are retired. New overlap units K<zone>01-03 are drawn outside the samples from units that no rater has seen (not among the 35 dry-run units, not a sample, warm-up or earlier overlap unit of either zone), with `calibration.gap_m` = 10 m to every other pilot unit of the zone (samples keep `areas.gap_m` = 20 m).

| id | zone | stratum | unit | area m2 | unseen candidates | smallest gap m | nearest pilot unit | fallback / note |
|---|---|---|---|---|---|---|---|---|
| K301 | 3 | site: small | site 279: signal, 1 unit(s), 1 nodes | 2809.3 | 22 | 56.5 | P302 (56.5 m) | none |
| K302 | 3 | site: medium | site 27: signal+complex, 4 unit(s), 16 nodes | 11081.9 | 2 | 18.3 | P308 (18.3 m) | none |
| K303 | 3 | edge: B-core | edge 13491: unclassified, 35 m, kind inside_through | 1741.0 | 50 | 89.0 | P301 (89.0 m) | none |
| K401 | 4 | site: small | site 286: signal, 1 unit(s), 3 nodes | 3572.4 | 23 | 19.9 | P404 (19.9 m) | none |
| K402 | 4 | site: medium | site 257: signal+complex, 4 unit(s), 7 nodes | 6568.3 | 2 | 14.1 | P407 (14.1 m) | (a) warm-up redraw: W42 |
| K403 | 4 | edge: B-core | edge 5276: living_street, 109 m, kind inside_through | 3969.0 | 60 | 22.4 | W44 (22.4 m) | none |

Steps tried per unit (candidates considered at each step):

- K301: normal (10 m): 22 unseen candidates, 3 free
- K302: normal (10 m): 2 unseen candidates, 1 free
- K303: normal (10 m): 50 unseen candidates, 18 free
- K401: normal (10 m): 23 unseen candidates, 8 free
- K402: normal (10 m): 2 unseen candidates, 0 free ; (a) warm-up redraw: 1 candidates blocked only by warm-up units (['W42'])
- K403: normal (10 m): 60 unseen candidates, 18 free

### Replaced warm-up units (fallback (a); id and stratum kept, new unit under the same rules)

| warm-up id | stratum | old unit | new unit | reason |
|---|---|---|---|---|
| W42 | edge: B-core | edge 5228 | edge 5231 | blocked K402 (site: medium, 257) |

### Dry-run proximity (information)

Distance of each K unit's work area to the work areas of the 35 dry-run units of its zone (R1 saw those units; the K units themselves are unseen): K301 0.0 m; K302 0.0 m; K303 0.0 m; K401 38.6 m; K402 14.1 m; K403 115.5 m.

### Auxiliary pairs from the dry run

P405, P407 and P417 are ordinary R2 sample units. In the dry run R1 processed them once as visitor (first pass, scan only, aerial imagery, older protocol): 3 min (P405), 5 min (P407), 1 min (P417); R2's own pass is not measured yet. These are **auxiliary pairs**; they do **not** enter the rater-factor estimate (conditions differ), the K units do.

### Earlier blocked attempts (folded from the 05d reports)

02f (fresh zone 3 sample with the 35 dry-run units excluded) was dropped: zone 3 has only two large sites (23, 24), both seen in the dry run, and only two unseen medium sites. 02g first stopped in zone 4: the two unseen medium sites (230: overlaps P407 and P412, 8.5 m to P401; 257: 5.1 m to the warm-up W42) were blocked at 10 m, so the standing fallback (a) redraws the blocking warm-up.

## 7. Output hashes (sha256)

| file | sha256 | same as previous run |
|---|---|---|
| data/derived/pilot_zone_units.csv | c210009bb12fd230813dd28e082fae0a4afb93c4a9ea59d4d4134a551c7f0072 | yes |
| data/derived/pilot_assignments.csv | c3c148c132aadc307375f95ef56b919363f37c03cfcd0cb23c7633b948735f81 | yes |
| docs/pilot/record_sheet.csv | 4641c127e3d4f65f682f50bc18a58f58cc16fca9deb0312ae421d6736ced1c1b | yes |
| data/derived/pilot_site_id_gaps.csv | b282dbb450da8bf5f236d9c49c50fc5bbf58ac1b7f5451f25d5dd6a3f216aea9 | yes |
| data/derived/pilot_kit/R1/pilot_areas_zone_3.osm | 2e88c998494544f5629eb1ecd00aef95abc3d0f67b930c38d4c106f1e6374096 | yes |
| data/derived/pilot_kit/R1/pilot_areas_zone_4.osm | c01ec2e21068fbd11892b084b48c8228a63ab4824b05931e3f06884e166f4b2d | yes |
| data/derived/pilot_kit/R2/pilot_areas_zone_3.osm | 2e88c998494544f5629eb1ecd00aef95abc3d0f67b930c38d4c106f1e6374096 | yes |
| data/derived/pilot_kit/R2/pilot_areas_zone_4.osm | c01ec2e21068fbd11892b084b48c8228a63ab4824b05931e3f06884e166f4b2d | yes |

| xlsx | file sha256 | same | cell-content sha256 | same |
|---|---|---|---|---|
| data/derived/pilot_kit/R1/units_R1.xlsx | 16f595899fd6f98fc702c57d92218914f82b3da52d72d5131caffd68add382ce | no | 86631f24e73282790dd18a41b64b04c13402ada1a4df8b2cb14ffe0a83a1d6a3 | yes |
| data/derived/pilot_kit/R2/units_R2.xlsx | 89714391ff2a3bff75fdf7d66606fe23869084d09ed71f608bdbff923dd3aeb5 | no | 13dcd20dfe556668f1e5db547601b80ca4d494457011a5936f8fd7bafcc0679a | yes |

Inputs (unchanged): `zone_3.osm` `513d17da3fe6`, `zone_4.osm` `ec2e03f55f0f`, `ownership_nodes.csv` `751af5fc263a`, `ownership_ways.csv` `4a27743850fd`.

## 8. Outputs

- `data/derived/pilot_zone_units.csv`, `data/derived/pilot_assignments.csv`, `data/derived/pilot_zones.gpkg` (layer `pilot_areas`, EPSG:2177)
- `data/derived/pilot_kit/R1`, `data/derived/pilot_kit/R2` (`units_<R>.xlsx`, `README.md`, `pilot_areas_zone_<N>.osm`), `data/derived/pilot_kit/<R>/pilot_areas_zone_<N>.osm`
- `docs/pilot/record_sheet.csv` (header only)
