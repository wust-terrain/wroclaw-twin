"""Step 6: assemble reports/31_osm_drift.md from the tables written by the earlier steps."""

import datetime as dt
import json

import pandas as pd

from .common import expand, log, md_table

ALL = "ALL"


def _read(ctx, name):
    p = ctx.tables / f"{name}.csv"
    return pd.read_csv(p) if p.exists() and p.stat().st_size > 2 else pd.DataFrame()


def _f(v, d=1):
    return "" if pd.isna(v) else f"{v:,.{d}f}"


def _days(a, b):
    f = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00"))  # noqa: E731
    return (f(b) - f(a)).total_seconds() / 86400


def _all(df):
    return df[df.zone.astype(str) == ALL] if len(df) else df


def section_snapshots(ctx, meta):
    ts = ctx.timestamps()
    st = meta["snapshot_stats"]
    cov = _all(_read(ctx, "coverage"))
    rows = []
    for n in ("T_R2", "T_R1", "Y25", "N"):
        s = st[n]
        km = cov[cov.snapshot == n].km.sum()
        rows.append((n, ts[n], _f(_days(ts["T_R1"], ts[n]), 0), s["nodes"], s["ways"], s["segments_in_area"], _f(km, 1)))
    return md_table(["snapshot", "timestamp (UTC)", "days vs T_R1", "nodes in clip", "highway/railway ways in clip", "segments with midpoint in area", "drivable (non-service) km in area"], rows)


def section_ohsome(ctx, meta):
    ser, at = _read(ctx, "ohsome_series"), _read(ctx, "ohsome_at_snapshots")
    osm = _read(ctx, "osmium_at_snapshots")
    if at.empty:
        return "_ohsome step was not run._"
    ts = ctx.timestamps()
    until = meta["ohsome"]["data_until"][:10]
    rows = []
    for metric in ("drivable_ways", "drivable_length_m", "service_ways", "service_length_m", "signal_nodes", "restriction_relations"):
        for n in ("T_R2", "T_R1", "Y25", "N"):
            d = min(ts[n][:10], until)
            o = at[(at.metric == metric) & (at.date == d)].value
            m = osm[(osm.snapshot == n) & (osm.metric == metric)].value
            if o.empty or m.empty:
                continue
            ov, mv = float(o.iloc[0]), float(m.iloc[0])
            scale = 1000 if metric.endswith("_m") else 1
            rows.append((metric.replace("_m", "_km") if scale > 1 else metric, n, d, _f(ov / scale, 1 if scale > 1 else 0), _f(mv / scale, 1 if scale > 1 else 0), _f(100 * (mv - ov) / ov, 1) if ov else ""))
    t1 = md_table(["metric", "snapshot", "ohsome date", "ohsome", "osmium (this task)", "osmium vs ohsome, %"], rows)
    pv = ser.pivot(index="date", columns="metric", values="value")
    for c in ("drivable_length_m", "service_length_m"):
        if c in pv:
            pv[c] = pv[c] / 1000
    pv = pv.rename(columns={"drivable_length_m": "drivable_km", "service_length_m": "service_km"})
    t2 = md_table(["date", *pv.columns], [(d, *[_f(v, 1 if "km" in c else 0) for c, v in r.items()]) for d, r in pv.iterrows()])
    return t1 + "\n\nQuarterly ohsome series (whole area, no download; `data_until` of the API = " + until + "):\n\n" + t2


def section_existence(ctx, days):
    ex = _all(_read(ctx, "existence"))
    rows = []
    for pair in days:
        for kind in ("drivable", "service", "tram"):
            d = ex[(ex.pair == pair) & (ex.kind == kind)]
            if d.empty:
                continue
            g = lambda mask: d[mask]  # noqa: E731
            new = g(d.change == "added_new")
            gone = g(d.change == "removed_gone")
            ra = g(d.change.str.startswith("added_from"))
            rr = g(d.change.str.startswith("removed_to"))
            rows.append((pair, kind, f"{new.n_seg.sum()} / {_f(new.km.sum())}", f"{_f(new.km_covered.sum())}", f"{gone.n_seg.sum()} / {_f(gone.km.sum())}", f"{_f(gone.km_covered.sum())}", f"{ra.n_seg.sum()} / {rr.n_seg.sum()}", _f(new.km.sum() - new.km_covered.sum()), _f(gone.km.sum() - gone.km_covered.sum())))
    return md_table(["pair", "kind", "added_new: segments / km", "of which km within buffer of old network", "removed_gone: segments / km", "of which km within buffer of new network", "reclassified in / out (segments)", "added km NOT near old network", "removed km NOT near new network"], rows)


def section_existence_class(ctx, pair):
    ex = _all(_read(ctx, "existence"))
    d = ex[(ex.pair == pair) & ex.kind.isin(["drivable", "service"]) & ex.change.isin(["added_new", "removed_gone"])]
    pv = d.pivot_table(index=["kind", "cls"], columns="change", values=["n_seg", "km", "km_covered"], aggfunc="sum").fillna(0)
    rows = []
    for (kind, cls), r in pv.iterrows():
        rows.append((kind, cls, int(r.get(("n_seg", "added_new"), 0)), _f(r.get(("km", "added_new"), 0)), _f(r.get(("km_covered", "added_new"), 0)), int(r.get(("n_seg", "removed_gone"), 0)), _f(r.get(("km", "removed_gone"), 0)), _f(r.get(("km_covered", "removed_gone"), 0))))
    return md_table(["kind", "highway", "added segs", "added km", "added km near old", "removed segs", "removed km", "removed km near new"], rows)


def section_displacement(ctx, days):
    d = _all(_read(ctx, "displacement"))
    rows = [(r.pair, r.n_shared_nodes, r.n_displaced, _f(100 * r.n_displaced / r.n_shared_nodes, 2)) for r in d.itertuples()]
    return md_table(["pair", "shared nodes (in highway/tram segments of both snapshots)", "moved > threshold", "%"], rows)


def section_transitions(ctx, pair, top=10):
    h = _all(_read(ctx, "highway_transitions"))
    h = h[h.pair == pair].sort_values("n_seg", ascending=False).head(top)
    return md_table(["highway old", "highway new", "segments", "km"], [(r.cls_old, r.cls_new, r.n_seg, _f(r.km)) for r in h.itertuples()])


def section_attributes(ctx, days, kind):
    a = _all(_read(ctx, "attributes"))
    pers = _read(ctx, "persisting")
    a = a[a.kind == kind]
    fams = sorted(a.fam.unique())
    rows = []
    for f in fams:
        row = [f]
        for pair in days:
            d = a[(a.pair == pair) & (a.fam == f)]
            cell = []
            for ch in ("added", "removed", "changed"):
                x = d[d.change == ch]
                cell.append(str(int(x.n_seg.sum())) if len(x) else "0")
            row.append(" / ".join(cell))
        rows.append(row)
    base = ["persisting segments"]
    for pair in days:
        p = pers[(pers.pair == pair) & (pers.kind == kind)].persisting_segments
        base.append(str(int(p.iloc[0])) if len(p) else "")
    rows.append(base)
    return md_table(["attribute family (segments: added / removed / changed)", *[f"{p} ({days[p]:.0f} d)" for p in days]], rows)


def section_coverage(ctx):
    c = _all(_read(ctx, "coverage"))
    rows = []
    for n in ("T_R2", "T_R1", "Y25", "N"):
        r = c[c.snapshot == n].iloc[0]
        rows.append((n, _f(r.km), _f(100 * r.km_lanes / r.km), _f(100 * r.km_maxspeed / r.km), _f(100 * r.km_oneway_yes / r.km), int(r.n_seg_lanes_ge2), _f(100 * r.n_seg_lanes_ge2_turn / r.n_seg_lanes_ge2), _f(100 * r.km_lanes_ge2_turn / r.km_lanes_ge2)))
    return md_table(["snapshot", "drivable non-service km", "% km with lanes", "% km with maxspeed", "% km oneway=yes", "segments with lanes>=2", "% of those with turn:lanes (segments)", "% of those with turn:lanes (km)"], rows)


def section_signals(ctx, days):
    s = _all(_read(ctx, "signals"))
    pv = s.pivot_table(index=["cls", "change"], columns="pair", values="n", aggfunc="sum").fillna(0).astype(int)
    pv = pv[[p for p in days if p in pv.columns]]
    t = md_table(["class", "change", *pv.columns], [(c, ch, *r.tolist()) for (c, ch), r in pv.iterrows()])
    rp = _all(_read(ctx, "signal_replacements"))
    rp = rp[rp.pair == "T_R1->N"] if len(rp) else rp
    t2 = md_table(["class", "added_new_node with a removed_node_gone of the same class within radius (T_R1->N)"], [(r.cls, r.n) for r in rp.itertuples()]) if len(rp) else ""
    k = _read(ctx, "signal_changed_keys")
    k = k[k.pair == "T_R1->N"].head(12) if len(k) else k
    t3 = md_table(["tag key that differs (T_R1->N, tag_changed nodes)", "nodes"], [(r.key, r.n_nodes) for r in k.itertuples()]) if len(k) else ""
    return t + "\n\n" + t2 + "\n\n" + t3


def section_restrictions(ctx, days):
    s = _all(_read(ctx, "restrictions"))
    pv = s.pivot_table(index="change", columns="pair", values="n", aggfunc="sum").fillna(0).astype(int)
    pv = pv[[p for p in days if p in pv.columns]]
    t = md_table(["change", *pv.columns], [(ch, *r.tolist()) for ch, r in pv.iterrows()])
    tot = _read(ctx, "restriction_totals")
    t2 = md_table(["pair", "restrictions in area (old)", "(new)", "unlocated old", "unlocated new"], [(r.pair, r.old_in_area, r.new_in_area, r.unlocated_old, r.unlocated_new) for r in tot.itertuples()])
    return t + "\n\n" + t2


def section_tram(ctx, days):
    parts = []
    for name, title in (("tram_stops", "railway=tram_stop nodes"), ("tram_crossings", "tram crossing nodes")):
        s = _all(_read(ctx, name))
        if s.empty:
            parts.append(f"{title}: no changes in any pair.")
            continue
        pv = s.pivot_table(index="change", columns="pair", values="n", aggfunc="sum").fillna(0).astype(int)
        pv = pv[[p for p in days if p in pv.columns]]
        parts.append(f"**{title}**\n\n" + md_table(["change", *pv.columns], [(ch, *r.tolist()) for ch, r in pv.iterrows()]))
    p = _all(_read(ctx, "pt_lanes"))
    if len(p):
        pv = p.pivot_table(index="change", columns="pair", values="n_seg", aggfunc="sum").fillna(0).astype(int)
        pv = pv[[c for c in days if c in pv.columns]]
        parts.append("**PT-lane tagged segments (segments)**\n\n" + md_table(["change", *pv.columns], [(ch, *r.tolist()) for ch, r in pv.iterrows()]))
    return "\n\n".join(parts)


def section_construction(ctx):
    c = _all(_read(ctx, "construction"))
    if c.empty:
        return "No construction / proposed ways."
    return md_table(["class", "status (T_R1 vs N)", "ways", "km"], [(r.cls, r.status, r.n_ways, _f(r.km, 2)) for r in c.itertuples()])


def section_zones(ctx):
    pair = "T_R1->N"
    ex = _read(ctx, "existence")
    ex = ex[(ex.pair == pair) & (ex.kind == "drivable") & ex.zone.astype(str).ne(ALL)]
    at = _read(ctx, "attributes")
    at = at[(at.pair == pair) & (at.kind == "drivable") & at.zone.astype(str).ne(ALL)]
    sg = _read(ctx, "signals")
    sg = sg[(sg.pair == pair) & sg.zone.astype(str).ne(ALL)]
    rs = _read(ctx, "restrictions")
    rs = rs[(rs.pair == pair) & rs.zone.astype(str).ne(ALL)]
    cov = _read(ctx, "coverage")
    cov = cov[cov.zone.astype(str).ne(ALL)]
    zones = sorted(ctx.zones.zone.tolist())
    rows = []
    for z in zones:
        e = ex[ex.zone.astype(str) == str(z)]
        new, gone = e[e.change == "added_new"], e[e.change == "removed_gone"]
        a = at[(at.zone.astype(str) == str(z)) & at.fam.isin(["lanes", "lanes:forward", "lanes:backward", "turn:lanes*", "maxspeed", "oneway"])]
        cz = cov[cov.zone.astype(str) == str(z)]
        t = cz[cz.snapshot == "T_R1"]
        n = cz[cz.snapshot == "N"]
        dl = (100 * (n.km_lanes.iloc[0] / n.km.iloc[0] - t.km_lanes.iloc[0] / t.km.iloc[0])) if len(t) and len(n) else float("nan")
        rows.append((z, f"{_f(new.km.sum())} / {_f(new.km_covered.sum())}", f"{_f(gone.km.sum())} / {_f(gone.km_covered.sum())}", int(a.n_seg.sum()), int(sg[sg.zone.astype(str) == str(z)].n.sum()), int(rs[rs.zone.astype(str) == str(z)].n.sum()), _f(dl, 1)))
    return md_table(["zone", "drivable added km / near old", "drivable removed km / near new", "segment-level changes in lanes, lanes:*, turn:lanes*, maxspeed, oneway", "signal node changes", "restriction changes", "Δ % km with lanes (N - T_R1), points"], rows)


def section_netconvert(ctx):
    pth = ctx.tables / "netconvert_compare.csv"
    n = pd.read_csv(pth, dtype=str) if pth.exists() else pd.DataFrame()
    if n.empty:
        return "_netconvert step was not run._"
    return md_table(list(n.columns), [tuple(r) for r in n.itertuples(index=False)])


def section_commands(meta):
    return "\n".join("    " + " ".join(c["argv"]) for c in meta["commands"] if c["argv"][0] != "osmium" or c["argv"][1] != "--version") if meta.get("commands") else ""


LIMITATIONS = """\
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
"""


def build(ctx):
    meta = json.loads((ctx.tables / "run_meta.json").read_text())
    ts = ctx.timestamps()
    days = {f"{a}->{b}": _days(ts[a], ts[b]) for a, b in ctx.cfg["pairs"]}
    out = [
        "# OSM change in the SUMO scope: 2024 reference date vs now (task 31)",
        "",
        f"Generated {dt.datetime.now(dt.UTC):%Y-%m-%d %H:%M} UTC by `src/31_osm_drift.py`. All tables are in `data/derived/osm_drift/`; the full list of changed objects (IDs only) is `{ctx.derived}/changed_objects.csv` (outside the repo).",
        "",
        "> **Scope warning.** The analysis area is the union of the 11 RING 1 zones (%.2f km²), the only polygon available. RING 2 / SUMO scope does not exist yet; rerun with `area_geojson` set in `config/31_osm_drift.yaml` once it does." % meta["area_km2"],
        "",
        "## 1. Method and reproducibility",
        "",
        md_table(["item", "value"], [
            ("history file", f"`{meta['history_path']}`"), ("size (bytes)", f"{meta['history_size']:,}"), ("sha256", f"`{meta['history_sha256']}`"),
            ("osmium", meta["osmium_version"]), ("N = last timestamp of the history file", meta["N_timestamp"]),
            ("area", meta["area"]), ("area km²", meta["area_km2"]), ("extract", "`osmium extract --with-history --strategy complete_ways -p area.geojson` once, then `osmium time-filter` four times (clip first: the history file is 627 MB, the clip 20 MB; complete_ways keeps whole ways so no segment is cut at the polygon, the in-area test is done afterwards on the segment midpoint)"),
            ("netconvert", meta.get("netconvert_version", "n/a")), ("ohsome API", f"{meta['ohsome']['api_version']}, data until {meta['ohsome']['data_until']}"),
        ]),
        "",
        "Exact commands (from `data/derived/osm_drift/run_meta.json`, paths of the machine that ran them):",
        "",
        section_commands(meta),
        "",
        "## 2. Snapshots",
        "",
        section_snapshots(ctx, meta),
        "",
        "Pairs and elapsed time: " + ", ".join(f"{p} = {d:.0f} days" for p, d in days.items()) + ". The baseline pair T_R2->T_R1 is short, so compare per-day rates, not raw counts.",
        "",
        "## 3. Cross-check against ohsome (step 1)",
        "",
        section_ohsome(ctx, meta),
        "",
        "## 4. Existence / topology (3a)",
        "",
        "Segments = consecutive node pairs of ways, whole area. Moves between kinds (drivable <-> service <-> other highway <-> construction) are reclassifications, not additions.",
        "",
        section_existence(ctx, days),
        "",
        f"T_R1->N by highway class (whole area):",
        "",
        section_existence_class(ctx, "T_R1->N"),
        "",
        "Shared nodes displaced by more than the threshold:",
        "",
        section_displacement(ctx, days),
        "",
        "highway=* value changes on segments present in both snapshots (T_R1->N, top 10):",
        "",
        section_transitions(ctx, "T_R1->N"),
        "",
        "## 5. Attribute changes on persisting segments (3b)",
        "",
        "**Drivable (non-service)**",
        "",
        section_attributes(ctx, days, "drivable"),
        "",
        "**Service**",
        "",
        section_attributes(ctx, days, "service"),
        "",
        "## 6. Tag coverage at each snapshot (3c)",
        "",
        section_coverage(ctx),
        "",
        "## 7. Signals (3d)",
        "",
        section_signals(ctx, days),
        "",
        "## 8. Turn restrictions (3e)",
        "",
        section_restrictions(ctx, days),
        "",
        "## 9. Tram and PT (3f)",
        "",
        "Tram way segments added / removed are the `tram` rows of the existence table in section 4.",
        "",
        section_tram(ctx, days),
        "",
        "## 10. Construction / proposed (3g)",
        "",
        section_construction(ctx),
        "",
        "## 11. Per-zone breakdown (T_R1->N)",
        "",
        "Zones v0.2 of `data/interim/ring1_zones_v02.gpkg` (provisional). Full per-zone tables for every pair are in the CSV files (`zone` column; `ALL` = whole area).",
        "",
        section_zones(ctx),
        "",
        "## 12. SUMO network effect (step 5)",
        "",
        section_netconvert(ctx),
        "",
        "## 13. Limitations",
        "",
        LIMITATIONS,
    ]
    return "\n".join(out)


def step_report(ctx):
    text = build(ctx)
    judgement = expand("reports/31_osm_drift_judgement.md")
    if judgement.exists():
        text += "\n" + judgement.read_text()
    path = expand(ctx.cfg["paths"]["report"])
    path.write_text(text)
    log.info("report: %s", path)
