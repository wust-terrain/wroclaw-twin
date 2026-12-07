"""Pipeline steps of task 31. Each step is idempotent: it skips outputs that already exist unless force=True."""

import json
import pathlib

import pandas as pd

from . import area as areamod
from . import extract, metrics, ohsome, snapshot
from .common import Journal, expand, log


class Ctx:
    """Paths, config and cached values shared by the steps."""

    def __init__(self, cfg, force=False):
        self.cfg = cfg
        self.force = force
        p = cfg["paths"]
        self.derived = expand(p["derived_dir"])
        self.derived.mkdir(parents=True, exist_ok=True)
        self.tables = expand(p["tables_dir"])
        self.tables.mkdir(parents=True, exist_ok=True)
        self.crs = cfg["crs_metric"]
        self.journal = Journal(self.tables / "run_meta.json")
        self.zones = areamod.load_zones(expand(p["zones_gpkg"]), p["zones_layer"], p["zone_field"], self.crs)
        ag = cfg.get("area_geojson")
        self.area, self.area_desc = areamod.build_area(self.zones, self.crs, expand(ag) if ag else None)
        self.area_geojson = self.derived / "area.geojson"
        self.clip = self.derived / "area_history.osh.pbf"

    def snap_path(self, name):
        return self.derived / f"snapshot_{name}.osm.pbf"

    def timestamps(self):
        ts = dict(self.cfg["snapshots"])
        ts["N"] = self.journal.data["N_timestamp"]
        return ts


def step_extract(ctx):
    cfg = ctx.cfg
    hist = expand(cfg["paths"]["history_pbf"])
    j = ctx.journal
    j.data["commands"] = []  # the journal lists the commands of the latest full run only
    last, info = extract.inspect_history(j, hist)
    j.set("N_timestamp", last)
    if "history_sha256" not in j.data or j.data.get("history_size") != hist.stat().st_size:
        j.set("history_sha256", extract.sha256(hist))
        j.set("history_size", hist.stat().st_size)
    j.set("history_path", str(hist))
    j.set("osmium_version", j.run(["osmium", "--version"]).stdout.splitlines()[0])
    j.set("area", ctx.area_desc)
    g = areamod.write_geojson(ctx.area, ctx.crs, ctx.area_geojson)
    j.set("area_km2", round(ctx.area.area / 1e6, 3))
    j.set("area_vertices", len(g.exterior.coords) if g.geom_type == "Polygon" else None)
    if ctx.force and ctx.clip.exists():
        ctx.clip.unlink()
    extract.clip_history(j, hist, ctx.area_geojson, ctx.clip, cfg["extract_strategy"])
    for name, ts in ctx.timestamps().items():
        out = ctx.snap_path(name)
        if ctx.force and out.exists():
            out.unlink()
        extract.time_filter(j, ctx.clip, ts, out)
    j.set("snapshots", ctx.timestamps())


def load_all(ctx, names):
    out = {}
    for n in names:
        out[n] = snapshot.load_snapshot(n, ctx.snap_path(n), ctx.crs, ctx.cfg, ctx.area, ctx.zones)
    return out


def _sig_selector(t):
    if t.get("highway") == "traffic_signals":
        return "junction_signal"
    if t.get("crossing") == "traffic_signals":
        return "crossing_signal"
    return None


def _node_selector(cfg, key, values):
    return lambda t: t.get(key) if t.get(key) in values else None


def _label(pair):
    return f"{pair[0]}->{pair[1]}"


def step_diff(ctx):
    cfg = ctx.cfg
    names = ["T_R2", "T_R1", "Y25", "N"]
    snaps = load_all(ctx, names)
    ctx.journal.set("snapshot_stats", {n: s.stats for n, s in snaps.items()})
    fams = snapshot.make_families(cfg["attribute_keys"])
    T = ctx.tables
    thr = cfg["displacement_threshold_m"]
    tables: dict[str, list] = {k: [] for k in ("existence", "displacement", "attributes", "persisting", "signals", "signal_keys", "signal_replacements", "restrictions", "restriction_totals", "tram_stops", "tram_crossings", "pt_lanes", "hw_transitions")}
    objs = []

    def tag(df, lbl):
        return df.assign(pair=lbl)

    for pair in cfg["pairs"]:
        o, n = snaps[pair[0]], snaps[pair[1]]
        lbl = _label(pair)
        log.info("diff %s", lbl)
        s, ob = metrics.existence(o, n, cfg["rematch_buffer_m"])
        tables["existence"].append(tag(s, lbl))
        objs.append(tag(ob.assign(domain="segments"), lbl))
        s, ob = metrics.displacement(o, n, thr, ctx.zones)
        tables["displacement"].append(tag(s, lbl))
        objs.append(tag(ob.assign(domain="displacement", change="moved_gt_threshold"), lbl))
        s, ob, pers = metrics.attributes(o, n, fams)
        tables["attributes"].append(tag(s, lbl))
        tables["persisting"].append(pd.DataFrame([{"pair": lbl, "kind": k, "persisting_segments": v} for k, v in pers.items()]))
        objs.append(tag(ob.assign(domain="attributes"), lbl))
        s, ob, kc, rp = metrics.node_diff(o, n, _sig_selector, ctx.area, ctx.zones, cfg["signal_replace_radius_m"])
        tables["signals"].append(tag(s, lbl))
        tables["signal_replacements"].append(tag(rp, lbl))
        tables["signal_keys"].append(pd.DataFrame([{"pair": lbl, "key": k, "n_nodes": v} for k, v in sorted(kc.items(), key=lambda kv: -kv[1])]))
        objs.append(tag(ob.assign(domain="signals"), lbl))
        s, ob, _, _ = metrics.node_diff(o, n, _node_selector(cfg, "railway", cfg["tram_stop_values"]), ctx.area, ctx.zones)
        tables["tram_stops"].append(tag(s, lbl))
        objs.append(tag(ob.assign(domain="tram_stop"), lbl))
        s, ob, _, _ = metrics.node_diff(o, n, _node_selector(cfg, "railway", cfg["tram_crossing_values"]), ctx.area, ctx.zones)
        tables["tram_crossings"].append(tag(s, lbl))
        objs.append(tag(ob.assign(domain="tram_crossing"), lbl))
        s, ob, tot = metrics.restrictions(o, n, ctx.area, ctx.zones)
        tables["restrictions"].append(tag(s, lbl))
        tables["restriction_totals"].append(pd.DataFrame([{"pair": lbl, **tot}]))
        objs.append(tag(ob.assign(domain="restrictions"), lbl))
        tables["hw_transitions"].append(tag(metrics.highway_transitions(o, n), lbl))
        s, ob = metrics.pt_lanes(o, n)
        tables["pt_lanes"].append(tag(s, lbl))
        objs.append(tag(ob.assign(domain="pt_lanes"), lbl))

    cov = []
    cons = {}
    for nme, s in snaps.items():
        c = metrics.coverage(s)
        c["snapshot"] = nme
        cov.append(c)
        cons[nme] = metrics.construction(s)
    cov = pd.concat(cov, ignore_index=True)
    valcols = [c for c in cov.columns if c not in ("zone", "snapshot")]
    cov = metrics.add_all(cov, ["snapshot"], valcols)
    cov.to_csv(T / "coverage.csv", index=False, float_format="%.4f")

    cp = metrics.construction_pair(cons["T_R1"], cons["N"], snaps["T_R1"], snaps["N"])
    cp.to_csv(ctx.derived / "construction_objects.csv", index=False)
    cps = cp.groupby(["zone", "cls", "status"]).agg(n_ways=("osm_id", "size"), km=("km", "sum")).reset_index()
    metrics.add_all(cps, ["cls", "status"], ["n_ways", "km"]).to_csv(T / "construction.csv", index=False, float_format="%.4f")

    def dump(name, key, sums, valcols_):
        df = pd.concat([t for t in tables[key] if len(t)], ignore_index=True) if any(len(t) for t in tables[key]) else pd.DataFrame()
        if "zone" in df:
            df = metrics.add_all(df, sums, valcols_)
        df.to_csv(T / f"{name}.csv", index=False, float_format="%.4f")

    dump("existence", "existence", ["pair", "kind", "cls", "change"], ["n_seg", "n_ways", "km", "km_covered"])
    dump("displacement", "displacement", ["pair"], ["n_shared_nodes", "n_displaced"])
    dump("attributes", "attributes", ["pair", "kind", "fam", "change"], ["n_seg", "n_ways", "km"])
    dump("persisting", "persisting", [], [])
    dump("signals", "signals", ["pair", "cls", "change"], ["n"])
    dump("signal_replacements", "signal_replacements", ["pair", "cls"], ["n"])
    dump("signal_changed_keys", "signal_keys", [], [])
    dump("restrictions", "restrictions", ["pair", "cls", "change"], ["n"])
    dump("restriction_totals", "restriction_totals", [], [])
    dump("tram_stops", "tram_stops", ["pair", "cls", "change"], ["n"])
    dump("tram_crossings", "tram_crossings", ["pair", "cls", "change"], ["n"])
    dump("highway_transitions", "hw_transitions", ["pair", "cls_old", "cls_new"], ["n_seg", "km"])
    dump("pt_lanes", "pt_lanes", ["pair", "change"], ["n_seg", "km"])

    allobjs = pd.concat([o_ for o_ in objs if len(o_)], ignore_index=True)
    allobjs.to_csv(ctx.derived / "changed_objects.csv", index=False)
    log.info("changed objects: %d rows -> %s", len(allobjs), ctx.derived / "changed_objects.csv")


def step_ohsome(ctx):
    cfg = ctx.cfg
    oc = cfg["ohsome"]
    ver, to = ohsome.metadata(oc["url"], oc["timeout_s"])
    ctx.journal.set("ohsome", {"api_version": ver, "data_until": to, "url": oc["url"]})
    poly = json.loads(ctx.area_geojson.read_text())["geometry"]
    to_day = to[:10]
    series = ohsome.query(oc["url"], poly, cfg, f"{oc['start']}/{to_day}/{oc['period']}", oc["timeout_s"])
    series.to_csv(ctx.tables / "ohsome_series.csv", index=False)
    ts = ctx.timestamps()
    dates = sorted({min(v[:10], to_day) for v in ts.values()})
    snap_vals = ohsome.query(oc["url"], poly, cfg, ",".join(dates), oc["timeout_s"])
    snap_vals.to_csv(ctx.tables / "ohsome_at_snapshots.csv", index=False)


def osmium_way_stats(ctx):
    """Way count and km of the same filters from our snapshots, for the ohsome comparison."""
    snaps = load_all(ctx, ["T_R2", "T_R1", "Y25", "N"])
    rows = []
    for nme, s in snaps.items():
        d = s.segs
        for kind, key in (("drivable", "drivable"), ("service", "service")):
            x = d[d.kind == kind]
            rows.append((nme, f"{key}_ways", x.way.nunique()))
            rows.append((nme, f"{key}_length_m", x.len.sum()))
        rows.append((nme, "signal_nodes", len(metrics.node_table(s, lambda t: "s" if t.get("highway") == "traffic_signals" else None, ctx.area, ctx.zones))))
        rows.append((nme, "restriction_relations", len(metrics.restriction_table(s, ctx.area, ctx.zones)[0])))
    df = pd.DataFrame(rows, columns=["snapshot", "metric", "value"])
    df.to_csv(ctx.tables / "osmium_at_snapshots.csv", index=False)
    return df


def md5_free(path):
    return pathlib.Path(path).stat().st_size


def run_step(ctx, name):
    fn = {
        "extract": step_extract,
        "diff": step_diff,
        "ohsome": step_ohsome,
        "osmstats": osmium_way_stats,
    }.get(name)
    if fn is None:
        from . import extra  # sample / netconvert / report

        fn = getattr(extra, f"step_{name}")
    fn(ctx)
