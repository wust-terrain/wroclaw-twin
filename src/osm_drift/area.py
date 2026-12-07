"""Analysis area and zones: build the polygon files used by osmium and the in-area tests."""

import json

import geopandas as gpd
from shapely.geometry import mapping


def load_zones(gpkg, layer, zone_field, crs_m):
    z = gpd.read_file(gpkg, layer=layer).to_crs(crs_m)
    z = z.rename(columns={zone_field: "zone"})[["zone", "geometry"]]
    z["zone"] = z["zone"].astype(int)
    return z.sort_values("zone").reset_index(drop=True)


def build_area(zones, crs_m, area_geojson=None, close_m=0.2, simplify_m=0.5):
    """Return (area polygon in crs_m, description). Stopgap: union of the zones.

    The raw zone union has slivers that turn into a self-intersection after reprojection to EPSG:4326
    (ohsome rejects it), so it is morphologically closed by close_m and simplified by simplify_m
    (changes ~0.02% of the area).
    """
    if area_geojson:
        g = gpd.read_file(area_geojson).to_crs(crs_m).union_all()
        desc = f"file {area_geojson}"
    else:
        g = zones.union_all()
        desc = "union of the 11 RING 1 zones (stopgap, not RING 2)"
    g = g.buffer(close_m).buffer(-close_m).simplify(simplify_m, preserve_topology=True)
    return g, desc + f", closed {close_m} m, simplified {simplify_m} m"


def write_geojson(geom_m, crs_m, path):
    """Write one Feature polygon in EPSG:4326 (the form accepted by `osmium extract -p`)."""
    g = gpd.GeoSeries([geom_m], crs=crs_m).to_crs(4326).iloc[0]
    if not g.is_valid:
        raise ValueError("area polygon is invalid in EPSG:4326")
    feat = {"type": "Feature", "properties": {}, "geometry": mapping(g)}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(feat))
    return g
