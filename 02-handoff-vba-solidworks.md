# Handoff 2 — VBA macro → SolidWorks 2025 native

Hand this prompt, together with `00-design-spec.md`, to Claude Code in a fresh VSCode project. Use **after** Handoff 1 if a SolidWorks-native feature tree is required. Skip if Handoff 1 output is sufficient for sim.

## When to use this route

VBA preserves the SolidWorks feature tree. Each part is built from named sketches and features that remain editable in SolidWorks. This matters when:
- The unit grades on a clean SolidWorks feature tree.
- Parametric drawings with auto-updating dimensions are required.
- FEA on parametric features (not just imported solids) is required.
- Design tables / configurations driven by SolidWorks itself are required.

**Trade-off.** Claude Code is weaker at SolidWorks VBA than at Python. The SolidWorks API is verbose, COM-based, and version-sensitive; training-data is sparse. Expect more iteration cycles. Lofts and sweeps are particularly error-prone.

## Tool stack

- **SolidWorks 2025** (Windows). Macros run in-process via Tools → Macro → Run.
- **Language**: VBA (`.swp` files; SolidWorks' VBA dialect). One `.swp` invokes multiple `.bas` modules.
- **Optional**: Python 3.11 + `pywin32` to drive the same API externally (`win32com.client.Dispatch("SldWorks.Application.33")` for SW 2025; the version code is year − 1992). Useful for batch parameter sweeps; adds a debug layer. Recommend pure VBA for the first pass.
- **API reference**: https://help.solidworks.com/2025/english/api/sldworksapiprogguide/Welcome.htm — pin to 2025; the API changes meaningfully across versions.

## File layout

```
hand_cad_vba/
  README.md
  00-design-spec.md
  macros/
    BuildHand.swp                   # top-level: builds all parts and assembly
    parts/
      BuildPhalanx.bas              # parameterised: finger + position
      BuildThumbPhalanx.bas
      BuildFingertip.bas
      BuildPalm.bas
      BuildPin.bas
    assembly/
      BuildAssembly.bas             # places parts, applies mates
    common/
      Params.bas                    # global Const values (D_pin, W_male, etc.)
      Anatomy.bas                   # finger ratios, phalanx tables
      Frames.bas                    # local-frame helper functions and named planes
      Utils.bas                     # selection, naming, save, error helpers
  out/
    parts/                          # *.SLDPRT (generated)
    assembly/                       # *.SLDASM (generated)
```

`Params.bas` holds module-level `Const` values matching spec §3 exactly. Every part macro references these constants. **No literals in part code**.

## Behavioural instructions for Claude Code

1. **Read `00-design-spec.md` end-to-end before writing any VBA.** Restate, in your own words: (a) the interface contract from §5, (b) the parameter list from §3. Flag every inconsistency. **Do not begin coding until the user confirms.**

2. **No sycophancy.** If VBA cannot accomplish a feature cleanly (e.g., a particular loft profile, a chained fillet), say so explicitly and propose a workaround (split into multiple features, simplify the profile) rather than producing fragile code that almost works. If the SolidWorks 2025 API has a known bug or quirk affecting a feature, document it.

3. **Use SolidWorks API best practices**:
   - Sketches first, then features. **Name every sketch and feature deterministically** (`sk_yoke_loop`, `sk_body_profile`, `ft_extrude_body`, `ft_fillet_corners`) so they can be referenced later by `SelectByID2`.
   - Use `IFeatureManager` for feature creation, not deprecated `IModelDoc::CreateExtrusion`-style calls.
   - Use `SelectByID2` with explicit type strings (`"FACE"`, `"EDGE"`, `"PLANE"`, `"SKETCH"`).
   - Set units to MMGS at the start of every macro before any geometry:
     ```vb
     swModel.Extension.SetUserPreferenceInteger _
       swUserPreferenceIntegerValue_e.swUnitsLinear, _
       swDetailingNoOptionSpecified, swMM
     ```
   - Save parts with explicit filenames and version flags via `SaveAs3`. Do not rely on default save behaviour.

4. **Macro-record skeleton, then refactor.** For complex features (lofts, sweeps, multi-edge fillets), the user will record the action manually in SolidWorks first and paste the recorded VBA into the relevant `.bas`. Refactor recorded VBA to use parameters from `Params.bas` and named-feature references instead of indices. Document the recording provenance in a comment.

5. **Build order**:
   1. `Params.bas` and `Anatomy.bas`. Compile-only check (no SolidWorks calls yet).
   2. `BuildPin.bas`. Trivial; validates API plumbing (connect to SolidWorks, create part, extrude cylinder, save).
   3. `BuildPhalanx.bas`. Canonical test case: middle-finger middle phalanx. Validate, then parameterise.
   4. `BuildFingertip.bas`.
   5. `BuildThumbPhalanx.bas`.
   6. `BuildPalm.bas`. Most error-prone; expect record-and-refactor here.
   7. `BuildAssembly.bas`.

6. **Mating in `BuildAssembly.bas`**: insert each part with `IAssemblyDoc::AddComponent5`. Apply mates via `IAssemblyDoc::AddMate3`. Required mate types per joint:
   - **Concentric**: pin axis ↔ female-loop hole axis (one mate spans pin + both loops + male tab through-hole because all four are coaxial when in correct relative position).
   - **Coincident or median-plane**: align male-tab middle face with the gap between female loops.
   - **Limit-angle**: parent-segment longitudinal face ↔ child-segment longitudinal face. Min 0°, max from spec §6.

7. **Validate after each macro** by running it manually in SolidWorks 2025 from a clean state and visually inspecting the result. Report failures with API line number, function name, and `swFunctionFailed`-style return code.

## Known pitfalls (call out in code comments where applicable)

- **`SelectByID2` `Mark` parameter**: from VBA, pass `Nothing` for the callout argument. From Python via `pywin32`, pass `pythoncom.Empty` or `win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)`.
- **COM versioning**: SolidWorks 2025 is `SldWorks.Application.33` (year − 1992 = 33). Hardcoding `"SldWorks.Application"` works only if exactly one version is installed; fragile.
- **Loft and sweep**: most error-prone macros. Always record-and-refactor. Loft profiles must have the same number of guide curves and consistent orientation.
- **`IFeatureManager::FeatureFillet3`**: 12+ parameters, signature changes across versions. Pin to 2025 docs and pass every parameter explicitly; do not rely on optional-parameter defaults.
- **Coordinate frame ambiguity**: SolidWorks parts have a default coordinate system, but custom-named coordinate systems must be created explicitly via `IFeatureManager::CreateCoordinateSystem`. Use these for `proximal_frame` / `distal_frame` so they are visible in the feature tree.
- **Sketch plane selection**: use named planes (`Front Plane`, `Top Plane`, `Right Plane`) or explicitly created reference planes named via `IModelDoc2::SetEntityName`. Do not rely on auto-generated names like `Plane1`, `Plane2`.

## What to deliver

- All `.bas` files implemented per the layout above.
- A top-level `BuildHand.swp` that, when run from File → Macro → Run, generates all parts and the assembly into `out/` from a clean state, idempotently.
- A `README.md`: how to load the macro in SolidWorks 2025, how to run, how to inspect the result, known limitations.
- A `LIMITATIONS.md`: every API workaround used, every spec interpretation choice, every feature where loft/sweep had to be replaced with extrude + fillet. Calibrated.

## Do not

- Do not write VBA from memory of pre-2025 SolidWorks versions; check the 2025 API docs before each non-trivial call.
- Do not silently swallow API errors. Every API call returns a status; check it and fail loudly with the line number and the parameters that were passed.
- Do not mix coordinate-system conventions between parts.
- Do not invent features outside spec §1 (no actuation, no abduction, no opposition).
- Do not commit `.SLDPRT` or `.SLDASM` binary files to git. The macro is the source of truth; binaries regenerate.

## Stop and ask if

- A loft fails repeatedly. Propose an extrude + fillet substitution before persisting.
- The 2025 API has changed for a function you're calling and the change affects the result. Report the change and ask which behaviour to target.
- Mate creation fails because two faces are not co-planar / not concentric. Geometry is structurally wrong upstream; do not loosen mate types to make it work.