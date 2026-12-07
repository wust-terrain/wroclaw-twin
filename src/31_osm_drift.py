"""Task 31: how much did OSM change in the SUMO scope between the 2024 reference date and the latest state?

Steps (default: all): extract, diff, ohsome, osmstats, sample, netconvert, report.
Usage: uv run python src/31_osm_drift.py [--config config/31_osm_drift.yaml] [--steps extract,diff] [--force]
Logic lives in src/osm_drift/. Raw / intermediate OSM data stay in paths.derived_dir (outside the repo).
"""

import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from osm_drift import common, pipeline  # noqa: E402

STEPS = ["extract", "diff", "ohsome", "osmstats", "sample", "netconvert", "report"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/31_osm_drift.yaml")
    ap.add_argument("--steps", default=",".join(STEPS))
    ap.add_argument("--force", action="store_true", help="recompute existing snapshots / extracts")
    a = ap.parse_args()
    cfg = common.load_yaml(common.expand(a.config))
    common.setup_logging(common.expand(cfg["paths"]["log"]))
    ctx = pipeline.Ctx(cfg, force=a.force)
    for s in a.steps.split(","):
        if s not in STEPS:
            sys.exit(f"unknown step {s}")
        common.log.info("=== step %s", s)
        pipeline.run_step(ctx, s)


if __name__ == "__main__":
    main()
