"""Snapshot extraction from the history file with osmium (clip once, then time-filter)."""

import hashlib
import re

from .common import log


def sha256(path, chunk=1 << 24):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(chunk):
            h.update(b)
    return h.hexdigest()


def inspect_history(journal, path):
    """osmium fileinfo -e: confirm a history file, return (last timestamp, info text)."""
    r = journal.run(["osmium", "fileinfo", "-e", path])
    txt = r.stdout
    if "With history: yes" not in txt or "Multiple versions of same object: yes" not in txt:
        raise RuntimeError("input is not a history file (stop and tell the user)")
    last = re.search(r"Last:\s*(\S+)", txt).group(1)
    return last, txt


def clip_history(journal, history, polygon_geojson, out, strategy):
    if out.exists():
        log.info("clip exists, skipping: %s", out)
        return
    journal.run(
        ["osmium", "extract", "--with-history", "--strategy", strategy,
         "-p", polygon_geojson, "-o", out, "--overwrite", history]
    )


def time_filter(journal, clipped, ts, out):
    if out.exists():
        log.info("snapshot exists, skipping: %s", out)
        return
    journal.run(["osmium", "time-filter", clipped, ts, "-o", out, "--overwrite"])
