# Bionic hand — parametric CAD

Geometry-only parametric model of a right hand for SolidWorks 2025
simulation. Python / build123d → STEP. See [00-design-spec.md](00-design-spec.md)
for the source of truth and [LIMITATIONS.md](LIMITATIONS.md) for every
spec interpretation choice.

## Install

Requires **Python 3.11** specifically (build123d / OCP wheels are most
reliable on 3.11; 3.12+ may force a source build).

```bash
python3.11 -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

## Run

```bash
make show     # print all parameters and derived anatomy to stdout
make all      # build STEP files into out/
make test     # run pytest
make clean    # delete out/*.step
```

`make` auto-detects `.venv/bin/python` and falls back to system `python`.

## Build status

| Step | Module | Status |
|---|---|---|
| 1 | `params.py`, `anatomy.py` | done |
| 2 | `parts/pin.py` + `out/pin.step` | done |
| 3 | `parts/phalanx.py` + `out/phalanx_middle_middle.step` | canonical instance done; remaining 7 instances pending |
| 4 | `parts/fingertip.py` + `out/fingertip_middle_distal.step` | canonical instance done; remaining 3 instances pending |
| 5 | `parts/thumb_phalanx.py` | pending |
| 6 | `parts/palm.py` | pending |
| 7 | `assembly.py` | pending |

## Import to SolidWorks 2025

1. File → Open → select `out/<part>.step`.
2. **Units**: the STEP file declares millimetres
   (`SI_UNIT(.MILLI.,.METRE.)`). If your SolidWorks default template is
   inches, set the import option to "MMGS" or check the imported bbox
   matches the spec ± 0.1 mm — a 25.4× scale error means units were
   misinterpreted.
3. **Schema**: the export uses AP214 (`AUTOMOTIVE_DESIGN`). SolidWorks
   2025 supports AP214 and AP242 natively; no conversion needed.
4. **Axis convention**: parts are exported in the world frame defined in
   spec §2 — +z distal (toward fingertips), +y dorsal, +x from pinkie
   side to thumb side. The pin in particular lies along the **+x** axis.
5. For the (eventual) full-hand STEP, import as **assembly**, not
   multi-body part, so each component lands as a separate `.SLDPRT`.
   Then apply the mates per spec §5.4 (concentric pin–hole, coincident
   face, limit-angle for ROM per §6).

## Iteration

Edit Python → re-run `make` → re-import to SolidWorks. The Python source
is the single source of truth; do not edit STEP files directly.

If a part is geometrically wrong: report which part, which dimension,
which face. The fix lives in the corresponding `.py` file, not in
SolidWorks.

## Cross-platform workflow (Mac builds STEP, Windows runs SolidWorks)

build123d only runs on the Mac side (SolidWorks 2025 is Windows-only).
Generated STEP files travel via this git repo:

**On the Windows machine, one-time setup:**
1. Install [Git for Windows](https://git-scm.com/download/win).
2. `git clone <repo-url> hand`
3. Install SolidWorks 2025 SP5.0. (Education Edition is fine; saved
   files carry an "Educational Use" watermark, no functional impact.)
4. **No Python or build123d needed on Windows** — only the STEP files
   matter. They're committed under `out/`.

**Each iteration:**
1. Mac: edit `.py`, run `make all`, run `make test`, then
   `git add … && git commit -m … && git push`.
2. Windows: `git pull`. The updated `out/*.step` arrive with the pull.
3. Windows: File → Open → `out/<part>.step` in SolidWorks 2025.
   Verify per the spec acceptance criteria (bbox, axis alignment).
4. Windows: report any geometric problems back (which part, which
   dimension, which face). Mac-side fix → commit → push → pull → re-import.

Once all parts are verified, open `out/hand.step` as **assembly**
(not multi-body part). Each component lands as a separate `.SLDPRT`
in the SolidWorks tree, and you apply the mates per spec §5.4.

The user's Windows-side `.SLDPRT` and `.SLDASM` files are gitignored —
they're personal artefacts of the mating session, not pipeline outputs.
