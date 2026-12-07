"""Step 1: sanity time series from the ohsome API (the only network access of this task, approved by the user)."""

import json
import urllib.error
import urllib.parse
import urllib.request

import pandas as pd

from .common import log

FILTERS = {
    "drivable_ways": ("elements/count", "type:way and highway in ({hw})"),
    "drivable_length_m": ("elements/length", "type:way and highway in ({hw})"),
    "service_ways": ("elements/count", "type:way and highway=service"),
    "service_length_m": ("elements/length", "type:way and highway=service"),
    "signal_nodes": ("elements/count", "type:node and highway=traffic_signals"),
    "restriction_relations": ("elements/count", "type:relation and type=restriction"),
}


def _post(url, data, timeout):
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=body, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ohsome {e.code} for {url}: {e.read().decode()[:600]}") from e


def metadata(base, timeout):
    with urllib.request.urlopen(base + "/metadata", timeout=timeout) as r:
        m = json.load(r)
    return m["apiVersion"], m["extractRegion"]["temporalExtent"]["toTimestamp"]


def query(base, polygon_geojson, cfg, times, timeout):
    """One value per (metric, timestamp). `times` is the ohsome `time` string."""
    hw = ",".join(cfg["drivable"] + [d + "_link" for d in cfg["drivable"] if d in ("motorway", "trunk", "primary", "secondary", "tertiary")])
    bpolys = json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"id": "area"}, "geometry": polygon_geojson}]})
    rows = []
    for name, (ep, flt) in FILTERS.items():
        r = _post(f"{base}/{ep}", {"bpolys": bpolys, "filter": flt.format(hw=hw), "time": times}, timeout)
        for it in r["result"]:
            rows.append((name, it["timestamp"][:10], it["value"]))
        log.info("ohsome %s: %d values", name, len(r["result"]))
    return pd.DataFrame(rows, columns=["metric", "date", "value"])
