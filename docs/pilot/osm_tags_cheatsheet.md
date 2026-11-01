# OSM tags cheat sheet for the pilot raters

Read the entry before you change a tag. If you are not sure what a tag means, do not change it: write it in `notes`. Change a value only when you can confirm the real situation on imagery or on site, and never only to make a road look like its neighbours.

In JOSM set road tags with the Presets menu (Presets > Highways) where possible: presets show the allowed values with short explanations. The validator does not check values, so a wrong value passes silently.

## Roads

| Key | Meaning | Typical values | Careful |
|---|---|---|---|
| `highway` | class of the way by function | `motorway`, `trunk`, `primary`, `secondary`, `tertiary`, `unclassified`, `residential`, `living_street`, `service`; `cycleway` is a dedicated cycle path (a separate way), `footway` a footpath | Change the class only when it is clearly wrong. |
| `oneway` | direction of travel | `yes` (along the direction of the way), `no`, `-1` (against it) | A road with a physical divider between the two directions is drawn as two one-way ways, one per direction, like similar roads nearby. |
| `lanes` | number of lanes for motor vehicles (bus lanes included; cycle lanes and parking lanes are not counted); on a two-way road both directions together, on a one-way road the lanes of that direction | `2` | Count what you can see on the imagery. |
| `lanes:forward`, `lanes:backward` | lanes per direction on a two-way road when they differ | `2`, `1` | Must stay consistent with `lanes`. |
| `turn:lanes` | arrow of every lane, left to right in the direction of travel, lanes separated by `\|` | `left\|through\|through;right` | The number of entries equals the number of lanes. |
| `maxspeed` | posted speed limit in km/h, a number without a unit | `50` | `maxspeed:type=...` is only a hint and is not a speed. Do not guess a number: read the sign, or leave the road and note it as unverified. |
| `bicycle` | whether cycling on **this way** is allowed | `yes` (allowed), `no` (forbidden, normally with a prohibition sign such as B-9), `designated` (signposted for cyclists), `use_sidepath` (cyclists must use a parallel path), `dismount` | **`bicycle=no` does not mean that a cycle path exists. It forbids cycling on the road.** Never set `no` without a prohibition sign. |
| `cycleway` (also `cycleway:left`, `:right`, `:both`) | cycle infrastructure on or beside the road | `lane` (painted lane), `track` (separated track), `shared_busway`, `separate` (a separate way `highway=cycleway` runs beside the road), `no` | A dedicated cycle path drawn as its own way is `highway=cycleway`. Do not tag the road with `bicycle=no` for it. |
| `sidewalk` | footways beside the road | `both`, `left`, `right`, `no`, `separate` | Pedestrians are out of the model: do not spend time here. |
| `access`, `motor_vehicle`, `bus`, `bicycle` | who may use the way | `yes`, `no`, `destination`, `private`, `permissive` | Set a restriction only where a sign or a barrier shows it. |
| `junction=roundabout` | roundabout ways | | The way must run in the direction of traffic. |
| `bridge`, `tunnel`, `layer` | structure the way is on | `bridge=yes`, `layer=1` | Tag the deck ways. Approach ways have no `bridge` tag. |
| `highway=traffic_signals` (a node) | signal at a stop line | | A signalised pedestrian crossing is `highway=crossing` plus `crossing=traffic_signals`, a different thing. |

## Turn restrictions (relations with `type=restriction`)

- `restriction`: forbidden `no_left_turn`, `no_right_turn`, `no_straight_on`, `no_u_turn`; mandatory `only_left_turn`, `only_right_turn`, `only_straight_on`.
- Members and roles: `from` (a way), `via` (a node), `to` (a way). Write the roles exactly.
- A restriction applies only to its `from` and `to`. Add or change one only when a sign or the markings show it.
- When you change `restriction=`, update or delete the `name` tag so that it does not contradict it.
- Two relations with the same tags and members are a duplicate: remove one.

## Do not

- Change a value you do not understand.
- Remove tags only to tidy up (for example `source`, `surface`): check what depends on them.
- Copy a value from a similar road without checking it.
- Edit objects another zone owns (see `docs/pilot/protocol.md`, section 4).
