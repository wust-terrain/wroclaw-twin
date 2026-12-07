
## 14. Interpretation (judgement, not a result)

Written by hand after the run of 2026-11-02 and not regenerated: if the area or inputs change, re-read it against the tables above. Area = RING 1 only.

What the numbers show (T_R1 -> N, 903 days, whole area):

- **Geometry churn is large in count but small in extent.** 773 drivable segments (9.6 km) were added and 690 (9.5 km) removed on a 96 km network; 9.0 km of the added and 8.6 km of the removed length lies within 5 m of the other snapshot's network, i.e. mostly the same roads redrawn with new nodes. Net drivable length grew from 96.2 to 97.1 km; ohsome agrees on the totals within 0.4% at the three early dates. The rate of added+removed drivable segments per day is similar in the 42-day baseline (75 segments, 1.8/day) and in T_R1->N (1463 segments, 1.6/day), so this churn looks like a steady background rate, not a burst. The baseline is short and one edit session can dominate it.
- **The "tagging completeness improved" hypothesis is not supported by the four coverage measures in RING 1.** Share of drivable km with `lanes`: 90.8% -> 89.1%; with `maxspeed`: 83.1% -> 82.1%; with `oneway=yes`: 58.6% -> 55.5%; share of `lanes>=2` segments with `turn:lanes`: 23.0% -> 23.3% (by km 22.5% -> 21.9%). Tags were added on persisting segments (e.g. `turn:lanes*` 142 added vs 112 removed, `lanes` 57 vs 36, `cycleway*` 509 added, 632 changed), but new / reclassified segments (e.g. 0.8 km `service` -> `living_street` in zone 5, which moves its `lanes` share by -16.5 points) enter without them. Zone 5 is an outlier; other zones move by at most about 6 points.
- **Class relabelling matters for SUMO type maps.** 422 persisting segments (4.1 km) changed from `tertiary` to `secondary`; 112 from `service` to `living_street`. Both change default speed / priority in a `netconvert` import.
- **Tram:** 103 tram segments (0.8 km) became `railway=construction` and 10 ways are construction at N that were tram at T_R1; 6 ways construction at T_R1 are `disused` at N. At N part of the tram network is under works.
- **Signals and restrictions:** junction signal nodes 315 -> 310 inside the polygon (osmium count), restriction relations 398 -> 393; most signal-node changes are tag edits on pedestrian-crossing signals (accessibility tags: vibration, sound, button_operated, tactile_paving), not new or removed junctions. 53 restrictions were added and 58 removed, 63 changed (members or tags); a member change can be a way split rather than a change of the rule.
- **SUMO network effect:** with identical options the networks have the same number of TLS junctions (797), +1.0% lane-km (695.6 -> 702.6), +6.8% connections and +8.6% edges (mostly 1-lane edges, which is consistent with the default import keeping footways and paths; not verified here). 1846 T_R1 edges and 4775 N edges have no counterpart within 5 m and 30 degrees.

What the numbers do **not** show: whether any of this is a physical change or a mapping improvement. That needs the labelling sheet.

Implication for choosing T_R1 or N (judgement): the drivable geometry and signal inventory of RING 1 are close at both dates, so the choice is mostly about attributes. N carries newer lane, turn-lane, cycleway and class information but also the tram works and about 4 km of reclassified roads whose effect on the 2024 reference data (KBR 2024, ITS detectors) is unknown. If the labelled sample comes out mostly `physical_change`, T_R1 matches the reference year better; if mostly `mapping_completeness` or `correction`, N is the more accurate description of the 2024 network. These two outcomes are not decided by this run.

## 15. Things to do manually

1. Fill `human_label` (physical_change / mapping_completeness / correction / unclear) and `notes` in `data/derived/osm_drift/labelling_sheet.csv` (70 rows, ~10 per category, seed in config). `heuristic_hint` is a heuristic only (for segments the `covered_share >= 0.5` rule is arbitrary).
2. Provide the RING 2 / SUMO-scope polygon (EPSG:4326 GeoJSON), set `area_geojson` in `config/31_osm_drift.yaml`, and rerun `uv run python src/31_osm_drift.py --force`. Segments outside the 11 RING 1 zones get zone 0 in the per-zone tables. The ohsome step takes about 5 minutes.
3. Look at the largest items on osm.org history: the 422-segment `tertiary` -> `secondary` relabelling, the 103 tram segments that became `railway=construction`, and zone 5 (`service` -> `living_street`). Whether they are real works / reclassifications is outside what this data can say.
4. Decide the `netconvert` import configuration (open decision) and rerun step 5 with it; the edge counts here use default options.
5. Rerun after the nine non-pilot zones are re-partitioned (zones v0.2 are provisional).
6. `ruff` and `mypy` are not installed in the project environment, so the new code has not been linted or type-checked; approve adding them as dev dependencies (rule 4) or run them elsewhere.
7. Do not share `~/data/osm/derived/`: the snapshots and clipped history carry OSM user metadata. Nothing from it is in the repo; `data/derived/osm_drift/` and `reports/31_osm_drift.md` hold IDs and aggregates only.
8. Nothing is committed. New files: `src/31_osm_drift.py`, `src/osm_drift/`, `config/31_osm_drift.yaml`, `reports/31_osm_drift*.md`, `data/derived/osm_drift/`.
