"""Load one snapshot (.osm.pbf, a single version per object) into tables.

Segments are node-pair pieces of ways (consecutive node ids), identified by the unordered pair (a, b),
so that way splitting / merging does not change the identity of a road piece.
"""

from dataclasses import dataclass, field

import numpy as np
import osmium
import pandas as pd
import pyproj
import shapely

from .common import log

KINDS_HW = ("drivable", "service", "other_hw", "constr")


@dataclass
class Snapshot:
    name: str
    nodes: pd.DataFrame  # index id: x, y (crs_m)
    node_tags: dict  # id -> tags of every tagged node
    ways: dict  # id -> tags (ways with highway or railway)
    refs: dict  # id -> node id list
    rels: dict  # id -> (tags, members) of restriction relations
    segs: pd.DataFrame = field(default_factory=pd.DataFrame)
    stats: dict = field(default_factory=dict)


def _tags(o):
    return {t.k: t.v for t in o.tags}


def read_pbf(path, crs_m):
    ids, lons, lats, node_tags = [], [], [], {}
    ways, refs, rels = {}, {}, {}
    for o in osmium.FileProcessor(path):
        if o.is_node():
            ids.append(o.id)
            lons.append(o.location.lon)
            lats.append(o.location.lat)
            if o.tags:
                node_tags[o.id] = _tags(o)
        elif o.is_way():
            if "highway" in o.tags or "railway" in o.tags:
                ways[o.id] = _tags(o)
                refs[o.id] = [n.ref for n in o.nodes]
        elif o.is_relation():
            t = _tags(o)
            if t.get("type", "").startswith("restriction"):
                rels[o.id] = (t, [(m.type, m.ref, m.role) for m in o.members])
    tr = pyproj.Transformer.from_crs(4326, crs_m, always_xy=True)
    x, y = tr.transform(np.array(lons), np.array(lats))
    nodes = pd.DataFrame({"x": x, "y": y}, index=pd.Index(ids, name="id"))
    return nodes, node_tags, ways, refs, rels


def way_kind(tags, cfg):
    """List of (kind, class) a way contributes: highway kinds and/or tram / construction railway."""
    out = []
    hw, rw = tags.get("highway"), tags.get("railway")
    drivable = set(cfg["drivable"])
    if cfg.get("drivable_links"):
        drivable |= {d + "_link" for d in cfg["drivable"] if d in ("motorway", "trunk", "primary", "secondary", "tertiary")}
    if hw:
        if hw in cfg["construction_values"] + ["construction"]:
            out.append(("constr", f"highway={hw}"))
        elif hw in drivable:
            out.append(("drivable", hw))
        elif hw in cfg["service"]:
            out.append(("service", hw))
        else:
            out.append(("other_hw", hw))
    if rw:
        if rw == "tram":
            out.append(("tram", rw))
        elif rw in cfg["construction_values"] + ["construction"]:
            out.append(("constr", f"railway={rw}"))
    return out


def _prefixed(keys):
    exact = {k for k in keys if not k.endswith("*")}
    pref = tuple(k[:-1] for k in keys if k.endswith("*"))
    return exact, pref


def family_of(key, families):
    """Return the family name a tag key belongs to (exact name wins), or None."""
    for name, exact, pref in families:
        if key in exact or (pref and key.startswith(pref)):
            return name
    return None


def make_families(keys):
    fams = []
    for k in keys:
        e, p = _prefixed([k])
        fams.append((k, e, p))
    return fams


def way_signature(tags, families):
    """{family: sorted tuple of (key, value)} for non-empty families of one way."""
    sig = {}
    for k, v in tags.items():
        for name, exact, pref in families:
            if k in exact or (pref and k.startswith(pref)):
                sig.setdefault(name, []).append((k, v))
    return {n: tuple(sorted(items)) for n, items in sig.items()}


def _lanes_n(v):
    try:
        return int(float(v.split(";")[0]))
    except (ValueError, AttributeError):
        return None


def build_segments(snap, cfg, area, zones):
    """Segment table of the in-area pieces of all highway / tram / construction ways."""
    fams = make_families(cfg["attribute_keys"])
    pt_e, pt_p = _prefixed(cfg["pt_lane_keys"])
    turn_e, turn_p = _prefixed(cfg["coverage_turn_keys"])
    coords = snap.nodes[["x", "y"]]
    rows = []
    missing = 0
    for wid, tags in snap.ways.items():
        kinds = way_kind(tags, cfg)
        if not kinds:
            continue
        ref = snap.refs[wid]
        sig = way_signature(tags, fams)
        pt = bool(
            tags.get("highway") == "busway"
            or any(k in pt_e or (pt_p and k.startswith(pt_p)) for k in tags)
        )
        turn = any(k in turn_e or (turn_p and k.startswith(turn_p)) for k in tags)
        ln = _lanes_n(tags.get("lanes"))
        for i in range(len(ref) - 1):
            a, b = ref[i], ref[i + 1]
            if a == b:
                continue
            if a not in coords.index or b not in coords.index:
                missing += 1
                continue
            lo, hi = (a, b) if a < b else (b, a)
            for kind, cls in kinds:
                rows.append((lo, hi, wid, kind, cls, pt, turn, ln))
    df = pd.DataFrame(rows, columns=["a", "b", "way", "kind", "cls", "pt", "turn", "lanes_n"])
    xa = coords.loc[df["a"], ["x", "y"]].to_numpy()
    xb = coords.loc[df["b"], ["x", "y"]].to_numpy()
    df["len"] = np.hypot(*(xa - xb).T)
    mid = (xa + xb) / 2
    df["mx"], df["my"] = mid[:, 0], mid[:, 1]
    inside = shapely.contains_xy(area, df["mx"].to_numpy(), df["my"].to_numpy())
    n_before = len(df)
    df = df[inside].copy()
    df["zone"] = zone_of(df["mx"].to_numpy(), df["my"].to_numpy(), zones)
    n_dup = int(df.duplicated(["a", "b", "kind"]).sum())
    df = df.sort_values(["kind", "a", "b", "way"]).drop_duplicates(["a", "b", "kind"]).reset_index(drop=True)
    tg = df["way"].map(snap.ways)
    df["has_lanes"] = tg.map(lambda t: "lanes" in t)
    df["has_maxspeed"] = tg.map(lambda t: "maxspeed" in t)
    df["oneway_yes"] = tg.map(lambda t: t.get("oneway") == "yes")
    snap.segs = df
    snap.stats = {
        "segments_in_area": len(df),
        "segments_outside_area_dropped": n_before - int(inside.sum()),
        "duplicate_pairs_collapsed": n_dup,
        "segments_with_missing_nodes": missing,
        "nodes": len(snap.nodes),
        "ways": len(snap.ways),
        "restriction_relations_loaded": len(snap.rels),
    }
    log.info("%s: %s", snap.name, snap.stats)
    snap.fam_sig = {w: way_signature(t, fams) for w, t in snap.ways.items()}
    return snap


def zone_of(x, y, zones, tolerance_m=1.0):
    """Zone number per point (0 = outside all zones); boundary / gap points within tolerance_m go to the nearest zone."""
    out = np.zeros(len(x), dtype=int)
    for z, g in zip(zones["zone"], zones.geometry, strict=True):
        m = (out == 0) & shapely.contains_xy(g, x, y)
        out[m] = z
    rest = np.where(out == 0)[0]  # on a shared boundary / numerical gap: nearest zone within tolerance_m
    if len(rest):
        pts = shapely.points(x[rest], y[rest])
        d = np.column_stack([shapely.distance(g, pts) for g in zones.geometry])
        near = d.min(axis=1) <= tolerance_m
        out[rest[near]] = zones["zone"].to_numpy()[d.argmin(axis=1)][near]
    return out


def load_snapshot(name, path, crs_m, cfg, area, zones):
    nodes, node_tags, ways, refs, rels = read_pbf(str(path), crs_m)
    snap = Snapshot(name, nodes, node_tags, ways, refs, rels)
    return build_segments(snap, cfg, area, zones)
