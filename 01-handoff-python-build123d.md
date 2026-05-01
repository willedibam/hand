# Handoff 1 — Python / build123d → STEP

## Why this route first

Try this before the VBA route. Reasons:
- **Faster iteration.** Edit `.py`, regenerate STEP, re-import to SolidWorks. No SolidWorks restart per change.
- **Better LLM fit.** Claude Code is markedly stronger at Python than at the SolidWorks VBA API. Training-data abundance is the dominant factor.
- **Sufficient for sim.** Parametric STEP imports as a multi-body part or assembly. SolidWorks can mate, run motion studies, and run sim on the imported geometry.

**Trade-off.** Imported STEP bodies are not parametric inside SolidWorks. To change a dimension, edit Python and re-import. SolidWorks-native parametric drawings, design tables, and parametric FEA studies are not available; only sim on the imported solid.

If the unit grades on a SolidWorks-native feature tree, jump to Handoff 2.

## Tool stack

- **Python 3.11** specifically. `build123d` and the OCP wheels are most reliable on 3.11; 3.12+ may force a source build.
- `build123d` (latest) via pip.
- `cadquery-ocp` is a transitive dependency; installs automatically.
- Output: STEP (AP214) per part + one combined assembly STEP. Optional GLB for quick web preview, URDF for free if joint kinematics need documentation.
- SolidWorks 2025 is consumer-side only (import-only).

## Project layout

```
hand_cad/
  pyproject.toml
  Makefile                    # `make` regenerates outputs
  README.md                   # install + run + import-to-SolidWorks instructions
  00-design-spec.md           # the spec; copy in
  src/
    hand/
      __init__.py
      params.py               # all global parameters from spec §3
      anatomy.py              # finger ratios, phalanx subdivisions (spec §4)
      frames.py               # proximal_frame / distal_frame helpers
      parts/
        __init__.py
        phalanx.py            # parameterised non-thumb phalanx
        thumb_phalanx.py      # thumb variant
        fingertip.py          # distal phalanx with hemispherical cap
        palm.py               # palm body with integrated MCP sockets
        pin.py                # hinge pin (trivial)
      assembly.py             # places all parts in neutral extension
      export.py               # writes STEP per part + combined STEP
  out/                        # generated STEP files (gitignored)
  tests/
    test_dimensions.py        # asserts geometric invariants
    test_assembly.py          # asserts no interference in neutral pose
```

## Behavioural instructions for Claude Code

These match the project's working conventions. Internalise them, do not just acknowledge.

1. **Read `00-design-spec.md` end-to-end before writing any code.** Then restate, in your own words: (a) the modular interface contract from §5, (b) the parameter list from §3, (c) the file structure from this document. Flag every spec inconsistency, ambiguity, or missing parameter you find. **Do not begin implementation until the user confirms.**

2. **No sycophancy.** If a spec choice is suboptimal or there is a higher-payoff route requiring more human work, state it explicitly before proceeding. Be objective and direct. Calibrated uncertainty over false confidence. If you genuinely don't know how to do something cleanly in build123d, say so and propose alternatives.

3. **Parameterise everything.** Every dimension lives in `params.py` or is derived in `anatomy.py`. Zero magic numbers in part files. If you need a new parameter, add it to `params.py` and document it.

4. **Single mating convention.** Implement the proximal-female / distal-male contract from spec §5 strictly. Each part exposes `proximal_frame()` and `distal_frame()` methods (or equivalents) returning `Location` objects. The assembly composes parts by stacking these frames; **no hardcoded positions in `assembly.py`**.

5. **Validate as you build.** For each part, write a corresponding `tests/test_<part>.py` asserting:
   - Bounding-box dimensions match spec ± 0.1 mm.
   - Through-holes are coaxial at the expected positions and radii.
   - Volume is within an expected range (a coarse sanity check against silently-empty geometry).
   Run tests after every part. If a test fails, stop and fix before moving on.

6. **Build order**:
   1. `params.py` and `anatomy.py`. No geometry yet. Print derived quantities to stdout to confirm against spec §4.
   2. `pin.py`. Trivial, validates the pipeline (Python → STEP → opens in SolidWorks).
   3. `phalanx.py`. Parameterised by `(length, has_male_distal=True/False)`. Instantiate the middle-finger middle phalanx as the canonical test case first.
   4. `fingertip.py`. Either a `phalanx(has_male_distal=False)` with a hemispherical cap union, or a separate file — your call. Document the choice.
   5. `thumb_phalanx.py`. Same convention as `phalanx`, separate file because thumb dimensions are not derived from middle-finger ratios.
   6. `palm.py`. Loft + integrated MCP sockets.
   7. `assembly.py` and `export.py`.
   8. STEP exports. Open in SolidWorks 2025 to verify visually.

7. **Iteration loop**: After each part renders correctly in SolidWorks, commit. If an issue surfaces in SolidWorks (interference, wrong dimension, mate failure), report it back precisely (which part, which dimension, which face). Do not regenerate everything silently.

## Iteration discipline (human-in-the-loop)

- The user generates STEP files locally with `make`. Open the assembly STEP in SolidWorks 2025 (File → Open → STEP file → import as **assembly**, not multi-body part, so each component is a separate `.SLDPRT`).
- The user applies mates in SolidWorks: concentric pin–hole, coincident face, limit-angle for ROM (per spec §6).
- If a part is geometrically wrong: the user reports which part, which dimension, which face. You respond with a targeted fix in the corresponding `.py` file. No global rewrites.
- The Python source is the source of truth. Do not edit STEP files directly. Do not commit STEP files except as a final tagged release.

## What to deliver

- The full `hand_cad/` repo scaffold above, fully implemented.
- `make all` regenerates `out/*.step` from a clean state in under 60 seconds.
- `README.md`: install instructions (Python 3.11 venv, `pip install -e .`), how to run, how to import to SolidWorks 2025, known limitations.
- `LIMITATIONS.md`: every spec interpretation choice and every simplification, calibrated. Examples: "thumb opposition is approximated as a single flexion hinge", "phalanx cross-section is a rounded rectangle, not anatomically accurate", "fingernails not modelled".

## Do not

- Do not invent abduction DOFs, opposition DOFs, tendon channels, motor mounts, or any actuation features. They are out of scope per spec §1.
- Do not add manufacturing clearances, print tolerances, or draft angles. Sim only.
- Do not use `from build123d import *` in library code (only in scripts). Use `import build123d as bd`. Spec rationale: maintainable codebase.
- Do not write organic surface geometry (sculpted skin, knuckle creases, fingernails, palm-line detail).
- Do not use BREP-fragile features (zero-thickness shells, micro-fillets below 0.1 mm, lofts through coincident profiles).

## Stop and ask if

- A loft or sweep fails repeatedly with OpenCASCADE errors. Propose an alternative (e.g., extrude + chain of fillets) before persisting.
- The interface contract from spec §5 cannot be implemented as written for a specific part. Report the conflict and propose a spec amendment.
- Bounding-box tests fail by more than 1 mm. Geometry is structurally wrong; do not "fix" by adjusting tolerances.