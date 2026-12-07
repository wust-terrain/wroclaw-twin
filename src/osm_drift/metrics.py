"""Diff metrics between two snapshots (existence, displacement, attributes, coverage, nodes, restrictions, ...).

Every function returns plain DataFrames in "long" form with a `zone` column; `add_all` appends the whole-area rows.
Objects (osm type + id) go to separate `objs_*` frames; they never contain user data.
"""

import numpy as np
import pandas as pd
import shapely
from scipy.spatial import cKDTree

from .snapshot import KINDS_HW, zone_of

HW_PRIORITY = ["drivable", "service", "other_hw", "constr"]


def add_all(df, keys, vals):
    """Append rows with zone == 'ALL': sums of `vals` grouped by `keys` (keys exclude zone)."""
    if df.empty:
        return df.assign(zone=df.get("zone", pd.Series(dtype=object)).astype(object))
    tot = df.groupby(keys, dropna=False)[vals].sum().reset_index()
    tot["zone"] = "ALL"
    d = df.copy()
    d["zone"] = d["zone"].astype(object)
    return pd.concat([tot, d], ignore_index=True)[["zone", *keys, *vals]]


def _sources(snap, kinds):
    s = snap.segs[snap.segs.kind.isin(kinds)].copy()
    s["_p"] = s.kind.map({k: i for i, k in enumerate(HW_PRIORITY)})
    return s.sort_values("_p").drop_duplicates(["a", "b"])[["a", "b", "kind"]].rename(columns={"kind": "other"})


def _lines(snap, df):
    c = snap.nodes
    a = c.loc[df.a, ["x", "y"]].to_numpy()
    b = c.loc[df.b, ["x", "y"]].to_numpy()
    return shapely.linestrings(np.stack([a, b], axis=1))


def _covered_km(df, own, ref, ref_kinds, buffer_m):
    """km of each segment of `df` (in snapshot `own`) lying within buffer_m of the `ref` snapshot's network of ref_kinds.

    Separates re-digitised geometry (same road, new nodes) from really new / really gone road.
    """
    if df.empty:
        return np.zeros(0)
    r = ref.segs[ref.segs.kind.isin(ref_kinds)]
    buf = shapely.union_all(shapely.buffer(_lines(ref, r), buffer_m))
    shapely.prepare(buf)
    ln = _lines(own, df)
    return shapely.length(shapely.intersection(ln, buf)) / 1000


def existence(old, new, buffer_m=5.0):
    """Segments added / removed by kind and class; moves between kinds are reclassifications, not additions."""
    recs, objs = [], []
    for kind in ("drivable", "service", "tram"):
        o = old.segs[old.segs.kind == kind]
        n = new.segs[new.segs.kind == kind]
        others = [k for k in KINDS_HW if k != kind] if kind != "tram" else ["constr"]
        for side, a, b, ref, tag in (("added", n, o, old, "from"), ("removed", o, n, new, "to")):
            m = a.merge(b[["a", "b"]], on=["a", "b"], how="left", indicator=True)
            m = m[m["_merge"] == "left_only"].drop(columns="_merge")
            src = _sources(ref, others)
            m = m.merge(src, on=["a", "b"], how="left")
            if side == "added":
                m["change"] = np.where(m.other.isna(), "added_new", "added_" + tag + "_" + m.other.fillna(""))
            else:
                m["change"] = np.where(m.other.isna(), "removed_gone", "removed_" + tag + "_" + m.other.fillna(""))
            m["kind"] = kind
            own = new if side == "added" else old
            m["cov_km"] = _covered_km(m, own, ref, ["tram"] if kind == "tram" else ["drivable", "service"], buffer_m)
            recs.append(m[["kind", "cls", "change", "zone", "way", "len", "cov_km"]])
    d = pd.concat(recs, ignore_index=True)
    d["km"] = d["len"] / 1000
    summ = d.groupby(["kind", "cls", "change", "zone"]).agg(n_seg=("len", "size"), n_ways=("way", "nunique"), km=("km", "sum"), km_covered=("cov_km", "sum")).reset_index()
    objs = d.groupby(["way", "kind", "cls", "change", "zone"]).agg(n_seg=("len", "size"), km=("km", "sum"), km_covered=("cov_km", "sum")).reset_index()
    objs.insert(0, "osm_type", "way")
    return summ, objs.rename(columns={"way": "osm_id"})


def displacement(old, new, thr, zones):
    kinds = ["drivable", "service", "tram"]

    def ids(s):
        d = s.segs[s.segs.kind.isin(kinds)]
        return pd.unique(np.concatenate([d.a.to_numpy(), d.b.to_numpy()]))

    shared = np.intersect1d(ids(old), ids(new))
    shared = shared[np.isin(shared, old.nodes.index) & np.isin(shared, new.nodes.index)]
    po, pn = old.nodes.loc[shared], new.nodes.loc[shared]
    dist = np.hypot(po.x.to_numpy() - pn.x.to_numpy(), po.y.to_numpy() - pn.y.to_numpy())
    zone = zone_of(pn.x.to_numpy(), pn.y.to_numpy(), zones)
    df = pd.DataFrame({"zone": zone, "displaced": dist > thr, "n": 1})
    summ = df.groupby("zone").agg(n_shared_nodes=("n", "sum"), n_displaced=("displaced", "sum")).reset_index()
    objs = pd.DataFrame({"osm_type": "node", "osm_id": shared[dist > thr], "dist_m": dist[dist > thr].round(1), "zone": zone[dist > thr]})
    return summ, objs


def attributes(old, new, families):
    """Per attribute family on persisting segments of the same kind: added / removed / changed."""
    names = [f[0] for f in families]
    recs = []
    for kind in ("drivable", "service"):
        o = old.segs[old.segs.kind == kind][["a", "b", "way", "cls", "len"]]
        n = new.segs[new.segs.kind == kind][["a", "b", "way", "cls", "len", "zone"]]
        m = o.merge(n, on=["a", "b"], suffixes=("_o", "_n"))
        for fam in names:
            so = m.way_o.map(lambda w, fam=fam: old.fam_sig[w].get(fam, ()))
            sn = m.way_n.map(lambda w, fam=fam: new.fam_sig[w].get(fam, ()))
            diff = so != sn
            if not diff.any():
                continue
            mo = so[diff].map(len) > 0
            mn = sn[diff].map(len) > 0
            change = np.where(~mo, "added", np.where(~mn, "removed", "changed"))
            r = m[diff][["way_o", "way_n", "cls_n", "len_n", "zone"]].copy()
            r["fam"], r["change"], r["kind"] = fam, change, kind
            recs.append(r)
    persisting = {k: len(old.segs[old.segs.kind == k].merge(new.segs[new.segs.kind == k][["a", "b"]], on=["a", "b"])) for k in ("drivable", "service")}
    if not recs:
        return pd.DataFrame(), pd.DataFrame(), persisting
    d = pd.concat(recs, ignore_index=True)
    d["km"] = d["len_n"] / 1000
    summ = d.groupby(["kind", "fam", "change", "zone"]).agg(n_seg=("km", "size"), n_ways=("way_n", "nunique"), km=("km", "sum")).reset_index()
    objs = d.groupby(["way_n", "kind", "fam", "change", "zone"]).agg(old_way=("way_o", "first"), cls=("cls_n", "first"), n_seg=("km", "size"), km=("km", "sum")).reset_index()
    objs = objs.rename(columns={"way_n": "osm_id"})
    objs.insert(0, "osm_type", "way")
    return summ, objs, persisting


def highway_transitions(old, new):
    """highway=* value old -> new on segments present in both snapshots (any highway kind), differing values only."""
    cols = ["a", "b", "cls", "zone", "len"]
    o = old.segs[old.segs.kind.isin(KINDS_HW) & (old.segs.kind != "constr")][cols].drop_duplicates(["a", "b"])
    n = new.segs[new.segs.kind.isin(KINDS_HW) & (new.segs.kind != "constr")][cols].drop_duplicates(["a", "b"])
    m = o.merge(n, on=["a", "b"], suffixes=("_old", "_new"))
    m = m[m.cls_old != m.cls_new]
    m["km"] = m.len_new / 1000
    return m.groupby(["cls_old", "cls_new", "zone_new"]).agg(n_seg=("km", "size"), km=("km", "sum")).reset_index().rename(columns={"zone_new": "zone"})


def coverage(snap):
    d = snap.segs[snap.segs.kind == "drivable"].copy()
    d["km"] = d["len"] / 1000
    d["ge2"] = d.lanes_n.fillna(0) >= 2
    rows = []
    for z, g in d.groupby("zone"):
        ge2 = g[g.ge2]
        rows.append({
            "zone": z, "n_seg": len(g), "km": g.km.sum(),
            "km_lanes": g.km[g.has_lanes].sum(), "km_maxspeed": g.km[g.has_maxspeed].sum(),
            "km_oneway_yes": g.km[g.oneway_yes].sum(),
            "n_seg_lanes_ge2": len(ge2), "n_seg_lanes_ge2_turn": int(ge2.turn.sum()),
            "km_lanes_ge2": ge2.km.sum(), "km_lanes_ge2_turn": ge2.km[ge2.turn].sum(),
        })
    return pd.DataFrame(rows)


def node_table(snap, selector, area, zones):
    """In-area nodes selected by `selector(tags) -> class | None`."""
    rows = [(i, c, t) for i, t in snap.node_tags.items() if (c := selector(t))]
    df = pd.DataFrame(rows, columns=["id", "cls", "tags"])
    if df.empty:
        return df.assign(x=[], y=[], zone=[])
    ok = df.id.isin(snap.nodes.index)
    df = df[ok].copy()
    df["x"] = snap.nodes.loc[df.id, "x"].to_numpy()
    df["y"] = snap.nodes.loc[df.id, "y"].to_numpy()
    df = df[shapely.contains_xy(area, df.x.to_numpy(), df.y.to_numpy())].copy()
    df["zone"] = zone_of(df.x.to_numpy(), df.y.to_numpy(), zones)
    return df.set_index("id")


def node_diff(old, new, selector, area, zones, replace_radius=None):
    """Added / removed / class-changed / tag-changed nodes of a feature class.

    Returns (summary, objects, changed-key counter, replacement-pairs per zone).
    """
    to, tn = node_table(old, selector, area, zones), node_table(new, selector, area, zones)
    recs = []
    keys_changed: dict = {}
    for i in tn.index.difference(to.index):
        if i not in old.nodes.index:
            ch = "added_new_node"
        elif shapely.contains_xy(area, old.nodes.at[i, "x"], old.nodes.at[i, "y"]):
            ch = "added_tag_on_existing_node"
        else:
            ch = "added_moved_into_area"
        recs.append((i, tn.at[i, "cls"], ch, tn.at[i, "zone"]))
    for i in to.index.difference(tn.index):
        if i not in new.nodes.index:
            ch = "removed_node_gone"
        elif shapely.contains_xy(area, new.nodes.at[i, "x"], new.nodes.at[i, "y"]):
            ch = "removed_tag_on_existing_node"
        else:
            ch = "removed_moved_out_of_area"
        recs.append((i, to.at[i, "cls"], ch, to.at[i, "zone"]))
    for i in tn.index.intersection(to.index):
        if to.at[i, "cls"] != tn.at[i, "cls"]:
            recs.append((i, f"{to.at[i, 'cls']}->{tn.at[i, 'cls']}", "class_changed", tn.at[i, "zone"]))
        elif to.at[i, "tags"] != tn.at[i, "tags"]:
            recs.append((i, tn.at[i, "cls"], "tag_changed", tn.at[i, "zone"]))
            a, b = to.at[i, "tags"], tn.at[i, "tags"]
            for k in set(a) | set(b):
                if a.get(k) != b.get(k):
                    keys_changed[k] = keys_changed.get(k, 0) + 1
    objs = pd.DataFrame(recs, columns=["osm_id", "cls", "change", "zone"])
    objs.insert(0, "osm_type", "node")
    summ = objs.groupby(["cls", "change", "zone"]).size().rename("n").reset_index() if len(objs) else pd.DataFrame(columns=["cls", "change", "zone", "n"])
    repl = pd.DataFrame(columns=["cls", "zone", "n"])
    if replace_radius and len(objs):
        a = objs[objs.change == "added_new_node"]
        r = objs[objs.change == "removed_node_gone"]
        rows = []
        for cls in set(a.cls) & set(r.cls):
            aa, rr = a[a.cls == cls], r[r.cls == cls]
            pa = tn.loc[aa.osm_id, ["x", "y"]].to_numpy()
            pr = to.loc[rr.osm_id, ["x", "y"]].to_numpy()
            dist, _ = cKDTree(pr).query(pa)
            for z, hit in zip(aa.zone, dist <= replace_radius, strict=True):
                rows.append((cls, z, int(hit)))
        if rows:
            repl = pd.DataFrame(rows, columns=["cls", "zone", "n"]).groupby(["cls", "zone"]).n.sum().reset_index()
    return summ, objs, keys_changed, repl


def restriction_table(snap, area, zones):
    rows = []
    unlocated = 0
    for rid, (tags, mem) in snap.rels.items():
        pos = None
        for typ, ref, role in sorted(mem, key=lambda m: m[2] != "via"):
            if typ == "n" and ref in snap.nodes.index:
                pos = (snap.nodes.at[ref, "x"], snap.nodes.at[ref, "y"])
            elif typ == "w" and ref in snap.refs and snap.refs[ref][0] in snap.nodes.index:
                n0 = snap.refs[ref][0]
                pos = (snap.nodes.at[n0, "x"], snap.nodes.at[n0, "y"])
            if pos:
                break
        if pos is None:
            unlocated += 1
            continue
        rows.append((rid, tags, frozenset(mem), pos[0], pos[1]))
    df = pd.DataFrame(rows, columns=["id", "tags", "members", "x", "y"])
    df = df[shapely.contains_xy(area, df.x.to_numpy(), df.y.to_numpy())].copy()
    df["zone"] = zone_of(df.x.to_numpy(), df.y.to_numpy(), zones)
    df["cls"] = df.tags.map(lambda t: t.get("type", "") + ":" + t.get("restriction", t.get("restriction:hgv", "?")))
    return df.set_index("id"), unlocated


def restrictions(old, new, area, zones):
    to, uo = restriction_table(old, area, zones)
    tn, un = restriction_table(new, area, zones)
    recs = []
    for i in tn.index.difference(to.index):
        recs.append((i, tn.at[i, "cls"], "added", tn.at[i, "zone"]))
    for i in to.index.difference(tn.index):
        recs.append((i, to.at[i, "cls"], "removed", to.at[i, "zone"]))
    for i in tn.index.intersection(to.index):
        t = to.at[i, "tags"] != tn.at[i, "tags"]
        m = to.at[i, "members"] != tn.at[i, "members"]
        if t or m:
            recs.append((i, tn.at[i, "cls"], "tags_and_members_changed" if t and m else "tags_changed" if t else "members_changed", tn.at[i, "zone"]))
    objs = pd.DataFrame(recs, columns=["osm_id", "cls", "change", "zone"])
    objs.insert(0, "osm_type", "relation")
    summ = objs.groupby(["cls", "change", "zone"]).size().rename("n").reset_index() if len(objs) else pd.DataFrame(columns=["cls", "change", "zone", "n"])
    totals = {"old_in_area": len(to), "new_in_area": len(tn), "unlocated_old": uo, "unlocated_new": un}
    return summ, objs, totals


def pt_lanes(old, new):
    """Segments carrying PT-lane tags (bus:lanes, psv:lanes, busway, highway=busway): flag added / removed."""
    kinds = ["drivable", "service", "other_hw"]
    o = old.segs[old.segs.kind.isin(kinds) & old.segs.pt].drop_duplicates(["a", "b"])
    n = new.segs[new.segs.kind.isin(kinds) & new.segs.pt].drop_duplicates(["a", "b"])
    recs = []
    anyold = old.segs[old.segs.kind.isin(KINDS_HW)][["a", "b"]].drop_duplicates()
    anynew = new.segs[new.segs.kind.isin(KINDS_HW)][["a", "b"]].drop_duplicates()
    for side, a, b, other in (("pt_added", n, o, anyold), ("pt_removed", o, n, anynew)):
        m = a.merge(b[["a", "b"]], on=["a", "b"], how="left", indicator=True)
        m = m[m["_merge"] == "left_only"]
        m = m.merge(other.assign(ex=1), on=["a", "b"], how="left")
        m["change"] = side + np.where(m.ex.notna(), "_flag_on_existing_segment", "_new_or_gone_segment")
        recs.append(m[["change", "zone", "way", "len"]])
    d = pd.concat(recs, ignore_index=True)
    d["km"] = d["len"] / 1000
    summ = d.groupby(["change", "zone"]).agg(n_seg=("km", "size"), km=("km", "sum")).reset_index()
    objs = d.groupby(["way", "change", "zone"]).agg(n_seg=("km", "size"), km=("km", "sum")).reset_index().rename(columns={"way": "osm_id"})
    objs.insert(0, "osm_type", "way")
    return summ, objs


def construction(snap):
    d = snap.segs[snap.segs.kind == "constr"].copy()
    d["km"] = d["len"] / 1000
    g = d.groupby(["way", "cls"]).agg(n_seg=("km", "size"), km=("km", "sum"), zone=("zone", "first")).reset_index()
    g["construction"] = g.way.map(lambda w: snap.ways[w].get("construction", ""))
    return g


def construction_pair(t, n, snap_t, snap_n):
    """Join construction / proposed ways at T and N by way id; what became of the ones that vanished."""
    m = t.merge(n, on="way", how="outer", suffixes=("_T", "_N"), indicator="src")
    rows = []
    for r in m.itertuples():
        w = r.way
        if r.src == "both":
            status = "in_both"
            cls = r.cls_N
            zone = r.zone_N
            km = r.km_N
        elif r.src == "left_only":
            tg = snap_n.ways.get(w)
            status = "only_T_now_" + (tg.get("highway") or tg.get("railway") or "other" if tg else "absent")
            cls, zone, km = r.cls_T, r.zone_T, r.km_T
        else:
            tg = snap_t.ways.get(w)
            status = "only_N_was_" + (tg.get("highway") or tg.get("railway") or "other" if tg else "absent_at_T")
            cls, zone, km = r.cls_N, r.zone_N, r.km_N
        rows.append((w, cls, status, int(zone), km))
    return pd.DataFrame(rows, columns=["osm_id", "cls", "status", "zone", "km"])
