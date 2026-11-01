# Pilot onboarding (raters R1 and R2)

R1 edits zone 3 (visitor in zone 4), R2 edits zone 4 (visitor in zone 3). Nothing here needs SUMO or `netconvert`.

**Supported systems:** Ubuntu 24.04, natively or in WSL2 or a VM (JOSM needs a desktop session; WSLg works). Other systems are untested.
`osmium` must be exactly **1.16.0** and Java **21**. If `apt` offers another version, stop and ask the project owner.

**Windows users:** use WSL2 with Ubuntu 24.04 and keep the repository and **all** work files (`zone_<N>_edit*.osm`, `submissions/`, the kit `.xlsx` copies you edit) on the Linux file system, for example `~/wroclaw-twin`. Do **not** put them under `/mnt/c/...` and do **not** use a OneDrive folder (or any other synced folder): OneDrive locks and syncs files while JOSM and the scripts write them, which can corrupt a save or create conflicting copies (`file-DESKTOP-1.osm`). To get a file to Windows (for example the record sheet to send), copy it out of WSL: `cp units_R1.xlsx /mnt/c/Users/<you>/Desktop/` or open `\\wsl$\Ubuntu-24.04\home\<you>\wroclaw-twin` in Windows Explorer and copy from there. To get a file in (the handoff zip), copy it to `~/` first (`cp /mnt/c/Users/<you>/Downloads/handoff_R1.zip ~/`) and unzip it in the repository root. Edit the record sheet either in Windows Excel on a **copy** that you copy back to WSL when you are done, or with LibreOffice inside WSLg; never let two programs write the same file.

**Time:** setup takes 30-40 minutes (mostly downloads). It is outside the 5 h pilot budget; do not count it in any record.

## 1. Prerequisites (one-off)

| # | Step | Time |
|---|---|---|
| 1 | `sudo apt-get install git unzip python3` (3.12) | 2 min |
| 2 | uv (tested: 0.11.2): https://docs.astral.sh/uv/ (see also `docs/SETUP.md`) | 3 min |
| 3 | `sudo apt-get install osmium-tool`; `osmium --version` must show 1.16.0 | 2 min |
| 4 | `sudo apt-get install openjdk-21-jre`; `java -version` must show 21 | 5 min |

## 2. Repository and Python environment (about 5 min)

```
git clone https://github.com/wust-terrain/wroclaw-twin && cd wroclaw-twin
git checkout banacchini/sumo-setup   # the pilot branch; do not stay on main
uv sync --only-group pilot      # minimal environment (pyyaml, pyproj, shapely); no pymetis, geopandas, ...
```

Check out **the branch `banacchini/sumo-setup`**, not `main`. The pilot tag named in `docs/pilot/pilot_tag.txt` is on this branch, not on `main`. Once the owner has created it, check out the tag instead: `git fetch --tags && git checkout "$(grep -v '^#' docs/pilot/pilot_tag.txt | head -1)"` (a detached HEAD, which is fine). Update **only when told**: `git pull --ff-only` on the branch, or the same two tag commands once a new tag is announced. Do not run a plain `uv sync`.
`uv sync --only-group pilot` is the command for uv 0.11.2: it installs the `pilot` group of `pyproject.toml` without the project dependencies.

## 3. Handoff data (about 1 min)

You receive `handoff_R1.zip` or `handoff_R2.zip` (zone packages, ownership tables, your kit; not in git). Unzip it in the **repository root**, paths are preserved:

```
unzip -o ~/Downloads/handoff_R1.zip      # from the repository root
sha256sum -c SHA256SUMS                  # every line must say OK
```

## 4. Check (about 1 min)

```
scripts/check_setup.sh R1                # or R2
```

It prints a PASS/FAIL/WARN table and ends with `ALL CHECKS PASSED`. The last row is a dry run of `scripts/submit_edits.sh` on an unchanged copy of your
zone package (expected: `changed objects: 0`). Fix every FAIL before you start (a WARN for a missing `pilot_tag.txt` is not yours to fix; tell the owner). Until the owner has created the tag named in `pilot_tag.txt`, the row "pilot tag" reports FAIL ("tag not found"): this is expected on the branch, tell the owner, and do not treat it as a setup error.

## 5. JOSM (about 5 min)

Take the jar `josm-tested.jar` (JOSM 19613) from the handoff channel, **not from the internet**, and save it as `~/tools/josm-tested.jar` (`mkdir -p ~/tools`).
`check_setup.sh` compares its sha256 with `docs/pilot/josm.sha256`; other JOSM versions were not tested. Another path: `JOSM_JAR=/path/to.jar`.
`scripts/josm_pilot.sh` runs `java --add-exports=java.base/sun.security.action=ALL-UNNAMED --add-exports=java.desktop/com.sun.imageio.plugins.jpeg=ALL-UNNAMED --add-exports=java.desktop/com.sun.imageio.spi=ALL-UNNAMED -jar ~/tools/josm-tested.jar --offline=osm_api <files>`.
Always start JOSM through this script (no downloads, no uploads).
Remote control (Edit > Preferences > Remote Control): enable it, tick **only** "Change the viewport" and "Read protocol version".

## 6. First session

Follow `docs/pilot/protocol.md` section 3 (session routine: start JOSM only with the script, copy the package once to `zone_<N>_edit.osm`, never use Update data)
and section 10 (recording in the kit and submission with `scripts/submit_edits.sh <zone> zone_<N>_edit.osm`). Start with the warm-up units of your kit.
Everything you create (`zone_<N>_edit*.osm`, `submissions/`) stays untracked; do not commit or push.

## 7. What to send after each session

To: `DISCORD: #josm-files`. Send **two files**: the zip that `scripts/submit_edits.sh` prints on its last line (`Send this file: submissions/zone_<N>/<date>/zone_<N>_<time>.zip`; it holds the `.osc` and its `.meta.json`) and your record-sheet `units_<R>.xlsx`.
Do not send the `.osm` files and do not paste file contents into a message. No zip is written for a `--dry-run` or when the check reports violations (exit 1): fix them and submit again.
