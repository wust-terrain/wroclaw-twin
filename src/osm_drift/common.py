"""Small shared helpers: config, logging, markdown tables, command runner with a command journal."""

import json
import logging
import pathlib
import subprocess
import time

import yaml

log = logging.getLogger("osm_drift")
ROOT = pathlib.Path(__file__).resolve().parents[2]


def load_yaml(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def expand(path):
    """Resolve '~' explicitly; relative paths are relative to the repo root."""
    p = pathlib.Path(str(path)).expanduser()
    return p if p.is_absolute() else ROOT / p


def setup_logging(path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(path, mode="a"), logging.StreamHandler()],
    )


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


class Journal:
    """Records every external command (exact argv, duration) for the reproducibility section."""

    def __init__(self, path):
        self.path = pathlib.Path(path)
        self.data = json.loads(self.path.read_text()) if self.path.exists() else {}
        self.data.setdefault("commands", [])

    def set(self, key, value):
        self.data[key] = value
        self.save()

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2, sort_keys=True))

    def run(self, argv, **kw):
        argv = [str(a) for a in argv]
        log.info("run: %s", " ".join(argv))
        t0 = time.time()
        r = subprocess.run(argv, capture_output=True, text=True, **kw)
        dt = round(time.time() - t0, 1)
        self.data["commands"].append({"argv": argv, "seconds": dt, "returncode": r.returncode})
        self.save()
        if r.returncode:
            log.error("command failed (%s): %s", r.returncode, r.stderr[-2000:])
            raise RuntimeError(f"{argv[0]} failed")
        return r
