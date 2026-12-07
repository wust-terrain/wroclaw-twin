"""Steps 4-6: human labelling sheet, netconvert comparison, report (the report lives in report.py)."""

import math
import xml.etree.ElementTree as ET
from collections import Counter

import geopandas as gpd
import numpy as np
import pandas as pd
import pyproj
import shapely
from scipy.spatial import cKDTree

from . import pipeline
from .common import expand, log

# ---------------------------------------------------------------- step 4: sample sheet

CATEGORIES = {
    "segments_added": lambda d: d[(d.domain == "segments") & d.change.str.startswith("added_") & d.kind.isin(["drivable", "service"])],
    "segments_removed": lambda d: d[(d.domain == "segments") & d.change.str.startswith("removed_") & d.kind.isin(["drivable", "service"])],
    "lanes_changes": lambda d: d[(d.domain == "attributes") & d.fam.isin(["lanes", "lanes:forward", "lanes:backward", "turn:lanes*", "change:lanes*"])],
    "maxspeed_value_changes": lambda d: d[(d.domain == "attributes") & (d.fam == "maxspeed") & (d.change == "changed")],
    "signals": lambda d: d[d.domain == "signals"],
    "restrictions": lambda d: d[d.domain == "restrictions"],
    "tram": lambda d: d[((d.domain == "segments") & (d.kind == "tram")) | d.domain.isin(["tram_stop", "tram_crossing"])],
}


def _stratum(d):
    if "kind" in d and d.kind.notna().any():
        base = d.kind.fillna("") + "/" + d.change.fillna("")
    else:
        base = d.change.fillna("")
    if "fam" in d and d.fam.notna().any():
        base = d.fam.fillna("") + "/" + base
    if "cls" in d and d.domain.isin(["signals", "restrictions", "tram_stop", "tram_crossing"]).any():
        base = d.cls.fillna("") + "/" + d.change.fillna("")
    return base


def allocate(sizes, n):
    """Proportional allocation of n over strata, at least 1 per stratum (while n allows), capped by stratum size."""
    tot = sum(sizes.values())
    if tot <= n:
        return dict(sizes)
    q = {k: min(v, max(1, round(n * v / tot))) for k, v in sizes.items()}
    while sum(q.values()) > n:
        k = max(q, key=lambda x: q[x])
        q[k] -= 1
    while sum(q.values()) < n:
        cand = [k for k in q if q[k] < sizes[k]]
        if not cand:
            break
        k = max(cand, key=lambda x: sizes[x] - q[x])
        q[k] += 1
    return q


def _fmt_tags(t):
    return "; ".join(f"{k}={v}" for k, v in sorted(t.items())) if t else ""


def _hint(r):
    c, fam = r.change, r.get("fam")
    if r.domain == "segments":
        if r.get("covered_share", 0) >= 0.5:
            return "geometry-redigitised-likely"
        return "reclassification" if ("_from_" in c or "_to_" in c) else "new-or-gone-segment"
    if r.domain == "attributes":
        return {"added": "completeness-likely (absent -> present)", "removed": "removal (unclear)", "changed": "value change (correction or physical)"}[c]
    if c in ("added_tag_on_existing_node",):
        return "completeness-likely (tag added on existing node)"
    if c in ("added_new_node", "added"):
        return "new object (unclear)"
    if c.startswith("removed"):
        return "removal (unclear)"
    return "unclear"


def step_sample(ctx):
    cfg = ctx.cfg["sample"]
    pair = "->".join(cfg["pair"])
    objs = pd.read_csv(ctx.derived / "changed_objects.csv", low_memory=False)
    objs = objs[objs.pair == pair].copy()
    if "km_covered" in objs:
        objs["covered_share"] = (objs.km_covered / objs.km.where(objs.km > 0)).fillna(0).round(2)
    snaps = pipeline.load_all(ctx, cfg["pair"])
    old, new = snaps[cfg["pair"][0]], snaps[cfg["pair"][1]]
    rng = np.random.default_rng(cfg["seed"])
    rows = []
    for cat, sel in CATEGORIES.items():
        d = sel(objs).copy()
        d["stratum"] = _stratum(d)
        sizes = d.stratum.value_counts().to_dict()
        quota = allocate(sizes, cfg["per_category"])
        for st in sorted(quota):
            g = d[d.stratum == st].sort_values(["osm_type", "osm_id"])
            pick = g.iloc[rng.permutation(len(g))[: quota[st]]]
            for r in pick.itertuples():
                r = pd.Series(r._asdict())
                t, i = r.osm_type, int(r.osm_id)
                if t == "way":
                    ow = int(r.old_way) if pd.notna(r.get("old_way")) else i
                    before, after = old.ways.get(ow, {}), new.ways.get(i, {})
                    if str(r.change).startswith("removed"):
                        before, after = old.ways.get(i, {}), {}
                    elif str(r.change).startswith("added") and r.domain == "segments":
                        before, after = {}, new.ways.get(i, {})
                elif t == "node":
                    before, after = old.node_tags.get(i, {}), new.node_tags.get(i, {})
                else:
                    before = old.rels.get(i, ({}, []))
                    after = new.rels.get(i, ({}, []))
                    before = {**before[0], "_members": ",".join(f"{m[0]}{m[1]}:{m[2]}" for m in before[1])} if before[0] else {}
                    after = {**after[0], "_members": ",".join(f"{m[0]}{m[1]}:{m[2]}" for m in after[1])} if after[0] else {}
                rows.append({
                    "category": cat, "stratum": st, "pair": pair, "osm_type": t, "osm_id": i,
                    "osm_url": f"https://www.openstreetmap.org/{t}/{i}",
                    "n_seg": r.get("n_seg"), "km": round(r.get("km"), 3) if pd.notna(r.get("km")) else None,
                    "covered_share": r.get("covered_share"),
                    "before_tags": _fmt_tags(before), "after_tags": _fmt_tags(after),
                    "heuristic_hint": _hint(r), "human_label": "", "notes": "",
                })
    out = pd.DataFrame(rows)
    out["category_universe"] = out.category.map({c: len(sel(objs)) for c, sel in CATEGORIES.items()})
    out.to_csv(ctx.tables / "labelling_sheet.csv", index=False)
    log.info("labelling sheet: %d rows %s", len(out), out.category.value_counts().to_dict())


# ---------------------------------------------------------------- step 5: netconvert comparison


def _poly_arg(ctx):
    g = gpd.GeoSeries([ctx.area.simplify(ctx.cfg["netconvert"]["polygon_simplify_m"])], crs=ctx.crs).to_crs(4326).iloc[0]
    return ",".join(f"{x:.6f},{y:.6f}" for x, y in g.exterior.coords)


def parse_net(path):
    loc = None
    edges, junc_tl, n_conn = {}, 0, 0
    lane_km = 0.0
    cur = None
    for ev, el in ET.iterparse(path, events=("start", "end")):
        if ev == "start" and el.tag == "edge":
            cur = {"id": el.get("id"), "internal": el.get("function") == "internal", "lanes": 0, "shape": None}
        elif ev == "end":
            if el.tag == "location":
                loc = el.attrib
            elif el.tag == "lane" and cur is not None:
                cur["lanes"] += 1
                if not cur["internal"]:
                    lane_km += float(el.get("length")) / 1000
                    if cur["shape"] is None:
                        cur["shape"] = [tuple(map(float, p.split(","))) for p in el.get("shape").split()]
            elif el.tag == "edge":
                if cur and not cur["internal"]:
                    edges[cur["id"]] = cur
                cur = None
                el.clear()
            elif el.tag == "junction":
                if el.get("type", "").startswith("traffic_light"):
                    junc_tl += 1
                el.clear()
            elif el.tag == "connection":
                n_conn += 1
    ox, oy = (float(v) for v in loc["netOffset"].split(","))
    return {"edges": edges, "lane_km": lane_km, "tls_junctions": junc_tl, "connections": n_conn, "offset": (ox, oy), "proj": loc["projParameter"]}


def _edge_geo(net, crs_m):
    tr = pyproj.Transformer.from_crs(net["proj"], f"EPSG:{crs_m}", always_xy=True)
    ox, oy = net["offset"]
    ids, mid, head = [], [], []
    for e in net["edges"].values():
        sh = e["shape"]
        if not sh or len(sh) < 2:
            continue
        xs, ys = tr.transform([p[0] - ox for p in sh], [p[1] - oy for p in sh])
        line = shapely.linestrings(np.column_stack([xs, ys]))
        m = shapely.line_interpolate_point(line, 0.5, normalized=True)
        ids.append(e["id"])
        mid.append((m.x, m.y))
        head.append(math.degrees(math.atan2(ys[-1] - ys[0], xs[-1] - xs[0])))
    return ids, np.array(mid), np.array(head)


def _unmatched(a, b, radius, hdeg):
    """Edges of geo-tuple `a` with no edge of `b` within radius metres and heading within hdeg."""
    ia, ma, ha = a
    ib, mb, hb = b
    tree = cKDTree(mb)
    out = []
    for k, (p, h) in enumerate(zip(ma, ha, strict=True)):
        ok = False
        for j in tree.query_ball_point(p, radius):
            dh = abs((h - hb[j] + 180) % 360 - 180)
            if dh <= hdeg:
                ok = True
                break
        if not ok:
            out.append(ia[k])
    return out


def _base(eid):
    return eid.lstrip("-").split("#")[0]


def step_netconvert(ctx):
    nc = ctx.cfg["netconvert"]
    j = ctx.journal
    poly = _poly_arg(ctx)
    nets = {}
    for name in nc["snapshots"]:
        osm = ctx.derived / f"snapshot_{name}.osm"
        net = ctx.derived / f"net_{name}.net.xml"
        if not osm.exists():
            j.run(["osmium", "cat", ctx.snap_path(name), "-o", osm, "--overwrite"])
        if not net.exists() or ctx.force:
            j.run(["netconvert", "--osm-files", osm, "-o", net, *nc["options"], poly])
        nets[name] = parse_net(net)
    j.set("netconvert_version", j.run(["netconvert", "--version"]).stdout.splitlines()[0])
    j.set("netconvert_options", nc["options"] + ["<area polygon, simplified, lon/lat>"])
    a, b = nets[nc["snapshots"][0]], nets[nc["snapshots"][1]]
    rows = []
    for k, label in (("tls_junctions", "TLS junctions"), ("connections", "connections")):
        rows.append((label, a[k], b[k]))
    rows += [("edges (non-internal)", len(a["edges"]), len(b["edges"])), ("lane-km", round(a["lane_km"], 2), round(b["lane_km"], 2))]
    la, lb = Counter(e["lanes"] for e in a["edges"].values()), Counter(e["lanes"] for e in b["edges"].values())
    for n in sorted(set(la) | set(lb)):
        rows.append((f"edges with {n} lane(s)", la[n], lb[n]))
    ba, bb = {_base(e) for e in a["edges"]}, {_base(e) for e in b["edges"]}
    rows.append(("OSM way ids (edge id base) only in this network", len(ba - bb), len(bb - ba)))
    ga, gb = _edge_geo(a, ctx.crs), _edge_geo(b, ctx.crs)
    ua = _unmatched(ga, gb, nc["match_radius_m"], nc["match_heading_deg"])
    ub = _unmatched(gb, ga, nc["match_radius_m"], nc["match_heading_deg"])
    rows.append((f"edges with no counterpart within {nc['match_radius_m']} m and {nc['match_heading_deg']} deg", len(ua), len(ub)))
    fmt = lambda v: str(v) if isinstance(v, int) else f"{v:.2f}"  # noqa: E731
    rows = [(m, fmt(x), fmt(y)) for m, x, y in rows]
    out = pd.DataFrame(rows, columns=["metric", nc["snapshots"][0], nc["snapshots"][1]])
    out.to_csv(ctx.tables / "netconvert_compare.csv", index=False)
    log.info("netconvert comparison:\n%s", out.to_string())
from .report import step_report  # noqa: E402,F401
