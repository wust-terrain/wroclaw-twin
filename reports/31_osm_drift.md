# OSM change in the SUMO scope: 2024 reference date vs now (task 31)

Generated 2026-11-02 16:12 UTC by `src/31_osm_drift.py`. All tables are in `data/derived/osm_drift/`; the full list of changed objects (IDs only) is `/home/dominik/data/osm/derived/changed_objects.csv` (outside the repo).

> **Scope warning.** The analysis area is the union of the 11 RING 1 zones (6.73 km²), the only polygon available. RING 2 / SUMO scope does not exist yet; rerun with `area_geojson` set in `config/31_osm_drift.yaml` once it does.

## 1. Method and reproducibility

| item | value |
|---|---|
| history file | `/home/dominik/data/osm/dolnoslaskie-internal.osh.pbf` |
| size (bytes) | 626,838,129 |
| sha256 | `3250e6ca5ef896a92c3b80f734602d369138cc99ae98fef2092b77fc30bd6630` |
| osmium | osmium version 1.16.0 |
| N = last timestamp of the history file | 2026-10-26T00:48:46Z |
| area | union of the 11 RING 1 zones (stopgap, not RING 2), closed 0.2 m, simplified 0.5 m |
| area km² | 6.731 |
| extract | `osmium extract --with-history --strategy complete_ways -p area.geojson` once, then `osmium time-filter` four times (clip first: the history file is 627 MB, the clip 20 MB; complete_ways keeps whole ways so no segment is cut at the polygon, the in-area test is done afterwards on the segment midpoint) |
| netconvert | Eclipse SUMO netconvert 1.28.0 |
| ohsome API | 1.10.4, data until 2026-07-27T09:00Z |

Exact commands (from `data/derived/osm_drift/run_meta.json`, paths of the machine that ran them):

    osmium fileinfo -e /home/dominik/data/osm/dolnoslaskie-internal.osh.pbf
    osmium extract --with-history --strategy complete_ways -p /home/dominik/data/osm/derived/area.geojson -o /home/dominik/data/osm/derived/area_history.osh.pbf --overwrite /home/dominik/data/osm/dolnoslaskie-internal.osh.pbf
    osmium time-filter /home/dominik/data/osm/derived/area_history.osh.pbf 2024-03-25T00:00:00Z -o /home/dominik/data/osm/derived/snapshot_T_R2.osm.pbf --overwrite
    osmium time-filter /home/dominik/data/osm/derived/area_history.osh.pbf 2024-05-06T00:00:00Z -o /home/dominik/data/osm/derived/snapshot_T_R1.osm.pbf --overwrite
    osmium time-filter /home/dominik/data/osm/derived/area_history.osh.pbf 2025-01-01T00:00:00Z -o /home/dominik/data/osm/derived/snapshot_Y25.osm.pbf --overwrite
    osmium time-filter /home/dominik/data/osm/derived/area_history.osh.pbf 2026-10-26T00:48:46Z -o /home/dominik/data/osm/derived/snapshot_N.osm.pbf --overwrite
    netconvert --osm-files /home/dominik/data/osm/derived/snapshot_T_R1.osm -o /home/dominik/data/osm/derived/net_T_R1.net.xml --keep-edges.in-geo-boundary 17.015949,51.118103,17.018320,51.119926,17.017558,51.119076,17.017309,51.118345,17.017369,51.117970,17.018172,51.117720,17.018048,51.118406,17.018143,51.118913,17.018613,51.119442,17.020765,51.121095,17.021710,51.122453,17.022462,51.122113,17.024656,51.120537,17.025135,51.119969,17.025384,51.119460,17.025914,51.117755,17.026699,51.117835,17.026535,51.118306,17.026783,51.118014,17.031880,51.119414,17.036226,51.119750,17.041691,51.119702,17.050568,51.121158,17.054745,51.119377,17.054064,51.114825,17.055177,51.110002,17.054290,51.108397,17.053469,51.109443,17.053280,51.109482,17.051850,51.109146,17.052325,51.108383,17.053023,51.108279,17.053044,51.107942,17.053363,51.107555,17.053318,51.107224,17.052555,51.106024,17.052604,51.105901,17.052906,51.105890,17.052800,51.105694,17.055892,51.104826,17.057567,51.098975,17.045927,51.093625,17.026602,51.096734,17.021515,51.098689,17.018019,51.100808,17.018540,51.103402,17.017157,51.105873,17.016137,51.111408,17.015740,51.114020,17.015949,51.118103
    netconvert --osm-files /home/dominik/data/osm/derived/snapshot_N.osm -o /home/dominik/data/osm/derived/net_N.net.xml --keep-edges.in-geo-boundary 17.015949,51.118103,17.018320,51.119926,17.017558,51.119076,17.017309,51.118345,17.017369,51.117970,17.018172,51.117720,17.018048,51.118406,17.018143,51.118913,17.018613,51.119442,17.020765,51.121095,17.021710,51.122453,17.022462,51.122113,17.024656,51.120537,17.025135,51.119969,17.025384,51.119460,17.025914,51.117755,17.026699,51.117835,17.026535,51.118306,17.026783,51.118014,17.031880,51.119414,17.036226,51.119750,17.041691,51.119702,17.050568,51.121158,17.054745,51.119377,17.054064,51.114825,17.055177,51.110002,17.054290,51.108397,17.053469,51.109443,17.053280,51.109482,17.051850,51.109146,17.052325,51.108383,17.053023,51.108279,17.053044,51.107942,17.053363,51.107555,17.053318,51.107224,17.052555,51.106024,17.052604,51.105901,17.052906,51.105890,17.052800,51.105694,17.055892,51.104826,17.057567,51.098975,17.045927,51.093625,17.026602,51.096734,17.021515,51.098689,17.018019,51.100808,17.018540,51.103402,17.017157,51.105873,17.016137,51.111408,17.015740,51.114020,17.015949,51.118103
    netconvert --version
    netconvert --version

## 2. Snapshots

| snapshot | timestamp (UTC) | days vs T_R1 | nodes in clip | highway/railway ways in clip | segments with midpoint in area | drivable (non-service) km in area |
|---|---|---|---|---|---|---|
| T_R2 | 2024-03-25T00:00:00Z | -42 | 224275 | 15841 | 56854 | 96.2 |
| T_R1 | 2024-05-06T00:00:00Z | 0 | 224079 | 15894 | 56642 | 96.2 |
| Y25 | 2025-01-01T00:00:00Z | 240 | 227139 | 16155 | 57261 | 96.7 |
| N | 2026-10-26T00:48:46Z | 903 | 237586 | 17388 | 60496 | 97.1 |

Pairs and elapsed time: T_R1->N = 903 days, T_R2->T_R1 = 42 days, T_R1->Y25 = 240 days, Y25->N = 663 days. The baseline pair T_R2->T_R1 is short, so compare per-day rates, not raw counts.

## 3. Cross-check against ohsome (step 1)

| metric | snapshot | ohsome date | ohsome | osmium (this task) | osmium vs ohsome, % |
|---|---|---|---|---|---|
| drivable_ways | T_R2 | 2024-03-25 | 1,816 | 1,808 | -0.4 |
| drivable_ways | T_R1 | 2024-05-06 | 1,824 | 1,816 | -0.4 |
| drivable_ways | Y25 | 2025-01-01 | 1,843 | 1,835 | -0.4 |
| drivable_ways | N | 2026-07-27 | 1,866 | 1,866 | 0.0 |
| drivable_length_km | T_R2 | 2024-03-25 | 96.6 | 96.2 | -0.4 |
| drivable_length_km | T_R1 | 2024-05-06 | 96.6 | 96.2 | -0.4 |
| drivable_length_km | Y25 | 2025-01-01 | 97.2 | 96.7 | -0.4 |
| drivable_length_km | N | 2026-07-27 | 97.2 | 97.1 | -0.1 |
| service_ways | T_R2 | 2024-03-25 | 2,968 | 2,957 | -0.4 |
| service_ways | T_R1 | 2024-05-06 | 2,976 | 2,965 | -0.4 |
| service_ways | Y25 | 2025-01-01 | 2,994 | 2,984 | -0.3 |
| service_ways | N | 2026-07-27 | 3,146 | 3,178 | 1.0 |
| service_length_km | T_R2 | 2024-03-25 | 100.0 | 100.2 | 0.2 |
| service_length_km | T_R1 | 2024-05-06 | 100.2 | 100.4 | 0.2 |
| service_length_km | Y25 | 2025-01-01 | 100.2 | 100.4 | 0.2 |
| service_length_km | N | 2026-07-27 | 102.1 | 102.7 | 0.6 |
| signal_nodes | T_R2 | 2024-03-25 | 315 | 315 | 0.0 |
| signal_nodes | T_R1 | 2024-05-06 | 315 | 315 | 0.0 |
| signal_nodes | Y25 | 2025-01-01 | 314 | 314 | 0.0 |
| signal_nodes | N | 2026-07-27 | 312 | 310 | -0.6 |
| restriction_relations | T_R2 | 2024-03-25 | 399 | 393 | -1.5 |
| restriction_relations | T_R1 | 2024-05-06 | 404 | 398 | -1.5 |
| restriction_relations | Y25 | 2025-01-01 | 403 | 398 | -1.2 |
| restriction_relations | N | 2026-07-27 | 410 | 393 | -4.1 |

Quarterly ohsome series (whole area, no download; `data_until` of the API = 2026-07-27):

| date | drivable_km | drivable_ways | restriction_relations | service_km | service_ways | signal_nodes |
|---|---|---|---|---|---|---|
| 2023-01-01 | 96.0 | 1,756 | 392 | 97.2 | 2,823 | 315 |
| 2023-04-01 | 96.3 | 1,778 | 397 | 98.5 | 2,878 | 316 |
| 2023-07-01 | 95.9 | 1,780 | 398 | 98.2 | 2,896 | 316 |
| 2023-10-01 | 96.4 | 1,802 | 396 | 98.9 | 2,926 | 315 |
| 2024-01-01 | 96.3 | 1,802 | 395 | 99.1 | 2,936 | 315 |
| 2024-04-01 | 96.6 | 1,816 | 399 | 100.0 | 2,969 | 315 |
| 2024-07-01 | 96.8 | 1,827 | 406 | 100.0 | 2,975 | 315 |
| 2024-10-01 | 97.2 | 1,836 | 403 | 99.4 | 2,976 | 314 |
| 2025-01-01 | 97.2 | 1,843 | 403 | 100.2 | 2,994 | 314 |
| 2025-04-01 | 96.8 | 1,833 | 401 | 100.2 | 3,011 | 314 |
| 2025-07-01 | 97.8 | 1,867 | 419 | 98.8 | 2,997 | 314 |
| 2025-10-01 | 97.9 | 1,875 | 420 | 99.1 | 3,002 | 314 |
| 2026-01-01 | 97.3 | 1,863 | 423 | 99.8 | 3,048 | 310 |
| 2026-04-01 | 97.3 | 1,864 | 421 | 100.2 | 3,063 | 313 |
| 2026-07-01 | 97.2 | 1,864 | 412 | 101.8 | 3,130 | 312 |

## 4. Existence / topology (3a)

Segments = consecutive node pairs of ways, whole area. Moves between kinds (drivable <-> service <-> other highway <-> construction) are reclassifications, not additions.

| pair | kind | added_new: segments / km | of which km within buffer of old network | removed_gone: segments / km | of which km within buffer of new network | reclassified in / out (segments) | added km NOT near old network | removed km NOT near new network |
|---|---|---|---|---|---|---|---|---|
| T_R1->N | drivable | 773 / 9.6 | 9.0 | 690 / 9.5 | 8.6 | 132 / 38 | 0.7 | 0.9 |
| T_R1->N | service | 1504 / 15.7 | 9.8 | 796 / 12.3 | 10.6 | 47 / 158 | 5.9 | 1.8 |
| T_R1->N | tram | 516 / 4.9 | 4.9 | 538 / 7.0 | 4.8 | 0 / 103 | 0.0 | 2.2 |
| T_R2->T_R1 | drivable | 42 / 0.6 | 0.6 | 33 / 0.6 | 0.6 | 0 / 2 | 0.0 | 0.0 |
| T_R2->T_R1 | service | 61 / 0.7 | 0.5 | 33 / 0.4 | 0.4 | 0 / 6 | 0.2 | 0.0 |
| T_R2->T_R1 | tram | 35 / 0.3 | 0.3 | 31 / 0.3 | 0.3 | 0 / 0 | 0.0 | 0.0 |
| T_R1->Y25 | drivable | 191 / 2.6 | 2.5 | 189 / 2.4 | 2.4 | 18 / 0 | 0.1 | 0.1 |
| T_R1->Y25 | service | 236 / 2.8 | 1.3 | 178 / 2.5 | 1.8 | 1 / 10 | 1.5 | 0.7 |
| T_R1->Y25 | tram | 78 / 0.5 | 0.4 | 19 / 0.3 | 0.3 | 39 / 0 | 0.2 | 0.0 |
| Y25->N | drivable | 594 / 7.3 | 6.8 | 516 / 7.5 | 6.7 | 123 / 44 | 0.5 | 0.8 |
| Y25->N | service | 1308 / 13.4 | 8.9 | 650 / 10.3 | 9.1 | 48 / 158 | 4.5 | 1.1 |
| Y25->N | tram | 486 / 4.7 | 4.7 | 602 / 7.4 | 4.7 | 0 / 107 | 0.0 | 2.7 |

T_R1->N by highway class (whole area):

| kind | highway | added segs | added km | added km near old | removed segs | removed km | removed km near new |
|---|---|---|---|---|---|---|---|
| drivable | living_street | 134 | 1.7 | 1.5 | 49 | 1.0 | 1.0 |
| drivable | residential | 179 | 2.6 | 2.4 | 141 | 2.4 | 2.3 |
| drivable | secondary | 135 | 1.7 | 1.6 | 64 | 1.2 | 1.1 |
| drivable | secondary_link | 8 | 0.1 | 0.0 | 59 | 0.2 | 0.2 |
| drivable | tertiary | 268 | 3.3 | 3.1 | 322 | 4.2 | 3.6 |
| drivable | tertiary_link | 2 | 0.0 | 0.0 | 23 | 0.1 | 0.1 |
| drivable | unclassified | 47 | 0.3 | 0.3 | 32 | 0.4 | 0.4 |
| service | service | 1504 | 15.7 | 9.8 | 796 | 12.3 | 10.6 |

Shared nodes displaced by more than the threshold:

| pair | shared nodes (in highway/tram segments of both snapshots) | moved > threshold | % |
|---|---|---|---|
| T_R1->N | 20855 | 195 | 0.94 |
| T_R1->Y25 | 21639 | 31 | 0.14 |
| T_R2->T_R1 | 21743 | 8 | 0.04 |
| Y25->N | 21096 | 180 | 0.85 |

highway=* value changes on segments present in both snapshots (T_R1->N, top 10):

| highway old | highway new | segments | km |
|---|---|---|---|
| tertiary | secondary | 422 | 4.1 |
| service | living_street | 112 | 1.0 |
| residential | unclassified | 91 | 0.8 |
| unclassified | residential | 88 | 1.1 |
| path | footway | 81 | 0.5 |
| footway | path | 80 | 0.6 |
| residential | tertiary | 70 | 0.6 |
| tertiary | unclassified | 54 | 0.5 |
| footway | pedestrian | 46 | 0.3 |
| secondary_link | secondary | 38 | 0.4 |

## 5. Attribute changes on persisting segments (3b)

**Drivable (non-service)**

| attribute family (segments: added / removed / changed) | T_R1->N (903 d) | T_R2->T_R1 (42 d) | T_R1->Y25 (240 d) | Y25->N (663 d) |
|---|---|---|---|---|
| access | 10 / 51 / 0 | 0 / 1 / 0 | 0 / 53 / 0 | 10 / 0 / 0 |
| bus | 18 / 0 / 26 | 0 / 0 / 0 | 18 / 6 / 26 | 1 / 1 / 0 |
| bus:lanes* | 54 / 24 / 13 | 0 / 0 / 0 | 32 / 0 / 9 | 32 / 25 / 7 |
| busway* | 0 / 29 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 29 / 0 |
| change:lanes* | 1 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 1 / 0 / 0 |
| cycleway* | 509 / 99 / 632 | 0 / 0 / 0 | 83 / 35 / 423 | 460 / 71 / 273 |
| highway | 0 / 0 / 928 | 0 / 0 / 0 | 0 / 0 / 580 | 0 / 0 / 634 |
| junction | 19 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 19 / 0 / 0 |
| lanes | 57 / 36 / 237 | 0 / 0 / 0 | 1 / 32 / 78 | 68 / 17 / 187 |
| lanes:backward | 53 / 4 / 0 | 0 / 0 / 0 | 17 / 0 / 0 | 38 / 4 / 0 |
| lanes:forward | 70 / 11 / 7 | 0 / 0 / 0 | 26 / 0 / 2 | 48 / 11 / 9 |
| maxspeed | 22 / 38 / 103 | 20 / 8 / 50 | 10 / 21 / 22 | 12 / 17 / 83 |
| motor_vehicle | 7 / 0 / 4 | 0 / 0 / 0 | 0 / 0 / 4 | 7 / 0 / 0 |
| oneway | 39 / 57 / 98 | 0 / 1 / 3 | 14 / 32 / 10 | 25 / 26 / 93 |
| psv | 0 / 57 / 0 | 0 / 0 / 0 | 0 / 62 / 0 | 0 / 0 / 0 |
| psv:lanes* | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 8 / 0 | 0 / 0 / 0 |
| turn:lanes* | 142 / 112 / 136 | 0 / 0 / 0 | 19 / 7 / 7 | 125 / 114 / 135 |
| vehicle | 31 / 14 / 0 | 0 / 0 / 0 | 26 / 5 / 7 | 5 / 9 / 0 |
| persisting segments | 8167 | 8853 | 8706 | 8355 |

**Service**

| attribute family (segments: added / removed / changed) | T_R1->N (903 d) | T_R2->T_R1 (42 d) | T_R1->Y25 (240 d) | Y25->N (663 d) |
|---|---|---|---|---|
| access | 149 / 29 / 40 | 14 / 6 / 1 | 37 / 5 / 0 | 120 / 27 / 40 |
| bus | 243 / 4 / 8 | 50 / 0 / 0 | 268 / 0 / 13 | 13 / 4 / 0 |
| cycleway* | 0 / 1 / 0 | 0 / 0 / 0 | 0 / 1 / 0 | 0 / 0 / 0 |
| junction | 0 / 38 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 38 / 0 |
| lanes | 3 / 0 / 0 | 14 / 0 / 0 | 4 / 2 / 0 | 0 / 0 / 0 |
| maxspeed | 120 / 0 / 6 | 0 / 0 / 0 | 21 / 0 / 0 | 99 / 0 / 6 |
| motor_vehicle | 24 / 0 / 0 | 0 / 0 / 0 | 8 / 0 / 0 | 16 / 0 / 0 |
| oneway | 18 / 9 / 35 | 0 / 0 / 0 | 1 / 4 / 25 | 19 / 11 / 10 |
| psv | 0 / 230 / 0 | 9 / 55 / 3 | 0 / 268 / 0 | 0 / 0 / 0 |
| vehicle | 41 / 9 / 0 | 2 / 0 / 0 | 2 / 4 / 0 | 39 / 5 / 0 |
| persisting segments | 8477 | 9370 | 9243 | 8672 |

## 6. Tag coverage at each snapshot (3c)

| snapshot | drivable non-service km | % km with lanes | % km with maxspeed | % km oneway=yes | segments with lanes>=2 | % of those with turn:lanes (segments) | % of those with turn:lanes (km) |
|---|---|---|---|---|---|---|---|
| T_R2 | 96.2 | 90.7 | 82.8 | 58.5 | 5991 | 23.1 | 22.5 |
| T_R1 | 96.2 | 90.8 | 83.1 | 58.6 | 5998 | 23.0 | 22.5 |
| Y25 | 96.7 | 90.4 | 82.9 | 58.3 | 6014 | 23.3 | 22.6 |
| N | 97.1 | 89.1 | 82.1 | 55.5 | 6035 | 23.3 | 21.9 |

## 7. Signals (3d)

| class | change | T_R1->N | T_R2->T_R1 | T_R1->Y25 | Y25->N |
|---|---|---|---|---|---|
| crossing_signal | added_new_node | 34 | 6 | 10 | 23 |
| crossing_signal | added_tag_on_existing_node | 33 | 1 | 1 | 33 |
| crossing_signal | removed_node_gone | 13 | 7 | 2 | 11 |
| crossing_signal | removed_tag_on_existing_node | 17 | 0 | 1 | 16 |
| crossing_signal | tag_changed | 174 | 6 | 19 | 177 |
| junction_signal | added_new_node | 6 | 0 | 0 | 6 |
| junction_signal | added_tag_on_existing_node | 3 | 0 | 1 | 2 |
| junction_signal | removed_node_gone | 4 | 0 | 1 | 3 |
| junction_signal | removed_tag_on_existing_node | 10 | 0 | 1 | 9 |
| junction_signal | tag_changed | 14 | 0 | 0 | 14 |

| class | added_new_node with a removed_node_gone of the same class within radius (T_R1->N) |
|---|---|
| crossing_signal | 7 |
| junction_signal | 1 |

| tag key that differs (T_R1->N, tag_changed nodes) | nodes |
|---|---|
| traffic_signals:vibration | 76 |
| traffic_signals:sound | 71 |
| button_operated | 39 |
| check_date:traffic_signals:vibration | 34 |
| crossing:markings | 33 |
| tactile_paving | 32 |
| bicycle | 16 |
| traffic_signals:off | 9 |
| check_date:traffic_signals:sound | 9 |
| traffic_signals:direction | 7 |
| crossing:island | 7 |
| footway:crossing:markings | 7 |

## 8. Turn restrictions (3e)

| change | T_R1->N | T_R2->T_R1 | T_R1->Y25 | Y25->N |
|---|---|---|---|---|
| added | 53 | 6 | 11 | 42 |
| members_changed | 30 | 3 | 13 | 28 |
| removed | 58 | 1 | 11 | 47 |
| tags_and_members_changed | 29 | 2 | 4 | 26 |
| tags_changed | 4 | 2 | 0 | 4 |

| pair | restrictions in area (old) | (new) | unlocated old | unlocated new |
|---|---|---|---|---|
| T_R1->N | 398 | 393 | 1 | 2 |
| T_R2->T_R1 | 393 | 398 | 1 | 1 |
| T_R1->Y25 | 398 | 398 | 1 | 1 |
| Y25->N | 398 | 393 | 1 | 2 |

## 9. Tram and PT (3f)

Tram way segments added / removed are the `tram` rows of the existence table in section 4.

**railway=tram_stop nodes**

| change | T_R1->N | T_R2->T_R1 | T_R1->Y25 | Y25->N |
|---|---|---|---|---|
| added_new_node | 1 | 0 | 1 | 0 |
| added_tag_on_existing_node | 1 | 0 | 0 | 1 |
| removed_tag_on_existing_node | 2 | 0 | 0 | 2 |
| tag_changed | 16 | 18 | 6 | 10 |

**tram crossing nodes**

| change | T_R1->N | T_R2->T_R1 | T_R1->Y25 | Y25->N |
|---|---|---|---|---|
| added_new_node | 32 | 0 | 19 | 20 |
| added_tag_on_existing_node | 18 | 0 | 1 | 17 |
| removed_node_gone | 1 | 4 | 1 | 3 |
| removed_tag_on_existing_node | 22 | 1 | 2 | 24 |
| tag_changed | 2 | 0 | 0 | 2 |

**PT-lane tagged segments (segments)**

| change | T_R1->N | T_R1->Y25 | Y25->N |
|---|---|---|---|
| pt_added_flag_on_existing_segment | 56 | 29 | 31 |
| pt_added_new_or_gone_segment | 33 | 7 | 27 |
| pt_removed_flag_on_existing_segment | 27 | 5 | 25 |
| pt_removed_new_or_gone_segment | 27 | 6 | 23 |

## 10. Construction / proposed (3g)

| class | status (T_R1 vs N) | ways | km |
|---|---|---|---|
| highway=construction | only_N_was_absent_at_T | 4 | 0.12 |
| highway=construction | only_N_was_path | 2 | 0.51 |
| highway=construction | only_N_was_residential | 2 | 0.02 |
| highway=construction | only_N_was_service | 1 | 0.10 |
| highway=construction | only_N_was_tertiary | 5 | 0.19 |
| highway=construction | only_N_was_tertiary_link | 1 | 0.03 |
| highway=construction | only_T_now_absent | 8 | 0.36 |
| highway=construction | only_T_now_residential | 1 | 0.31 |
| highway=construction | only_T_now_secondary | 1 | 0.08 |
| highway=construction | only_T_now_service | 1 | 0.02 |
| highway=proposed | in_both | 2 | 0.04 |
| highway=proposed | only_N_was_absent_at_T | 1 | 0.00 |
| railway=construction | only_N_was_absent_at_T | 2 | 0.13 |
| railway=construction | only_N_was_tram | 10 | 0.71 |
| railway=construction | only_T_now_disused | 6 | 0.47 |

## 11. Per-zone breakdown (T_R1->N)

Zones v0.2 of `data/interim/ring1_zones_v02.gpkg` (provisional). Full per-zone tables for every pair are in the CSV files (`zone` column; `ALL` = whole area).

| zone | drivable added km / near old | drivable removed km / near new | segment-level changes in lanes, lanes:*, turn:lanes*, maxspeed, oneway | signal node changes | restriction changes | Δ % km with lanes (N - T_R1), points |
|---|---|---|---|---|---|---|
| 1 | 1.3 / 1.1 | 1.3 / 1.1 | 195 | 47 | 28 | -5.9 |
| 2 | 0.5 / 0.5 | 0.6 / 0.5 | 68 | 32 | 10 | 0.1 |
| 3 | 0.5 / 0.5 | 0.6 / 0.6 | 73 | 25 | 39 | -1.8 |
| 4 | 1.0 / 1.0 | 1.0 / 0.9 | 71 | 26 | 6 | 0.1 |
| 5 | 2.0 / 1.7 | 1.1 / 1.0 | 88 | 25 | 5 | -16.5 |
| 6 | 1.1 / 1.1 | 1.6 / 1.3 | 241 | 36 | 21 | 0.6 |
| 7 | 1.0 / 0.9 | 1.0 / 1.0 | 61 | 22 | 17 | -0.0 |
| 8 | 0.6 / 0.6 | 0.5 / 0.5 | 92 | 38 | 16 | 2.0 |
| 9 | 0.8 / 0.7 | 0.8 / 0.7 | 159 | 26 | 19 | 1.8 |
| 10 | 0.4 / 0.4 | 0.4 / 0.4 | 66 | 22 | 3 | -0.6 |
| 11 | 0.6 / 0.6 | 0.6 / 0.6 | 108 | 9 | 10 | 0.3 |

## 12. SUMO network effect (step 5)

| metric | T_R1 | N |
|---|---|---|
| TLS junctions | 797 | 797 |
| connections | 108143 | 115526 |
| edges (non-internal) | 39853 | 43289 |
| lane-km | 695.59 | 702.60 |
| edges with 1 lane(s) | 37855 | 41233 |
| edges with 2 lane(s) | 1497 | 1508 |
| edges with 3 lane(s) | 435 | 469 |
| edges with 4 lane(s) | 65 | 79 |
| edges with 5 lane(s) | 1 | 0 |
| OSM way ids (edge id base) only in this network | 383 | 1801 |
| edges with no counterpart within 5 m and 30 deg | 1846 | 4775 |

## 13. Limitations

- OSM cannot separate physical change from mapping improvement. This report counts edits; it does not classify them. The labelling sheet exists for that.
- Segments are identified by node-id pairs. Re-digitising a road (new nodes, same place) appears as one removal plus one addition; the columns "km within buffer of the other network" (buffer = `rematch_buffer_m`) quantify how much of the added / removed length lies on top of the other snapshot's network. The buffer value is a parameter, not a verdict; results for other values are not computed.
- Area = union of the 11 RING 1 zones (zones v0.2, provisional: only zones 3 and 4 are frozen), morphologically closed by 0.2 m and simplified by 0.5 m so that it stays valid in EPSG:4326. It is **not** the RING 2 / SUMO scope. Everything here describes RING 1 only.
- Clipping boundary: the history was clipped with `osmium extract --with-history --strategy complete_ways`, so ways are kept whole and many nodes lie outside the polygon. Segments are assigned to the area by the midpoint of the segment, and nodes / relations by their own (via) location. Objects that move across the boundary between snapshots show up as added / removed (`added_moved_into_area`, `removed_moved_out_of_area`).
- Segments shared by several ways (duplicates, a few per snapshot) are collapsed to the way with the lowest id; their attributes are those of that way.
- Zone assignment of segments uses the segment midpoint and the zone polygons; boundary points within 1 m of a zone go to the nearest zone, anything further out gets zone 0. It is not the ownership rule of decision D8.
- A segment keeps its identity only while both end nodes persist. Attribute comparisons (b) use only persisting segments, so tag changes on re-digitised roads are invisible (they appear in the existence table instead).
- Relations are located by their `via` member (node, or the first node of a via way); relations whose members are all missing from the clip are not counted (the `unlocated` columns).
- Signals: `highway=traffic_signals` (also with `crossing=traffic_signals`) = junction signal class; `crossing=traffic_signals` without `highway=traffic_signals` = crossing signal class. Nodes with `crossing:signals=yes` and other newer crossing tagging schemes are not counted.
- ohsome counts ways intersecting the polygon and clips their length at the polygon; our counts use the segment-midpoint rule on a clip that was cut from the internal history file. Differences are expected from this alone; they also depend on how deleted / hidden history is treated in the internal file. The API data ends before N, so N cannot be compared at the same date.
- netconvert is run with default options plus the area boundary (docs/SETUP.md 6b); the import configuration is an open team decision. Edge matching between networks is geometric (midpoint distance + heading) and approximate.
- Construction / proposed: ways tagged `highway=construction|proposed`, `railway=construction|proposed` only.
- The history file is the internal Geofabrik file; user metadata was never read into any table or file written here.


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
