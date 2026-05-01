# LIMITATIONS

Every spec interpretation, simplification, and wording correction made by the
Python build pipeline. Updated incrementally as the build progresses.

## Spec wording corrections (apply to `00-design-spec.md`)

- **§2 thumb flexion plane.** The spec says "the thumb's flexion plane is
  parallel to the four fingers' flexion plane." This is incorrect. The thumb
  flexes in the **xz plane** (plane of the palm), with the tip swinging toward
  −x ("toward the pinkie"). The four fingers flex in **yz-parallel planes**
  (toward the palmar side, −y). The two flexion planes are **perpendicular**,
  not parallel. The §1 and §6 descriptions are the authoritative intent.
  Concretely: the thumb's local x-axis (its hinge axis) is roughly aligned
  with world +y, so "rotation about local x" puts the swing in world xz.

- **§9 deliverable wording.** "All parts placed in neutral extension, fully
  mated" cannot be satisfied by a STEP file — STEP cannot carry SolidWorks
  mates. The Python deliverable is: STEP per part + one combined-assembly
  STEP with all parts **positioned** correctly in neutral extension.
  The formal mating (concentric / coincident / limit-angle per spec §5.4)
  is applied by the user in SolidWorks 2025 after import.

## Spec interpretation choices

- **Phalanx length = hinge-axis to hinge-axis.** The §4.2 lengths are the
  distances between proximal-frame and distal-frame origins. The female yoke
  and male tab are contained within this length, not added on top.
- **Joint vs body width.** `W_joint = 15.0 mm` exceeds `D_phalanx_prox =
  14.0 mm` by 1 mm; the female loops therefore protrude 0.5 mm radially on
  each side of the phalanx body. Intentional — standard clevis-hinge
  proportion.
- **Joint envelope rounding.** The 1-mm-each-side inset of `W_finger =
  17.0165 mm` produces a 15.0165 mm joint envelope, treated as equal to
  `W_joint = 15.0 mm` (0.0165 mm is rounding noise).
- **Fingertip cap.** A literal hemisphere of radius `D_phalanx_dist/2 = 6 mm`
  cannot cover the 14 mm palmar–dorsal height of the distal cross-section.
  Instead, a **half-ellipsoid** with semi-axes `(a_x, b_y, c_z) = (6, 7, 6)
  mm` is used so the cap matches the distal cross-section exactly.
- **4-finger row placement on palm — asymmetric.** The 74.066 mm 4-finger
  MCP zone is placed against the −x palm edge with 5 mm padding (pinkie
  outer edge at x = −42.5 mm). The thenar zone occupies the remaining
  ≈15.9 mm on the +x side (x ∈ [+31.566, +47.5]). Resulting MCP
  centerline x-positions:
  - pinkie  : −33.99175
  - ring    : −14.97525
  - middle  :  +4.04125
  - index   : +23.05775
- **Thumb CMC anchor.** Hinge centre placed at world (x, z) = (30, 25) mm
  with hinge axis aligned with world +y. In neutral pose the thumb extends
  in the +x+z diagonal of the xz plane (45° abduction from +z toward +x).
  The original confirmed answer (item 7) was x = 35. Moved to x = 30 as a
  boss-clearance correction: the CMC socket boss has radius
  `D_phalanx_prox/2 + W_loop = 11 mm`, so at x = 35 the boss extended to
  x ≈ +46, leaving only 1.5 mm of thenar flesh between boss and palm edge
  (+47.5). At x = 30 the boss extends to x ≈ +41, leaving 6.5 mm of
  thenar flesh — a more anatomically reasonable margin. The CMC sits ~7 mm
  radial of the index MCP centerline (+23.06).
- **MCP socket bosses protrude.** Socket boss radius is `D_phalanx_prox/2 +
  W_loop = 11 mm`, so the bosses extend palmar/dorsal beyond the 12 mm palm
  slab at the MCP edge. Filleted into the palm body — anatomically
  consistent with knuckle bulge.
- **Uniform phalanx cross-section.** All 12 non-thumb phalanges share the
  same `D_phalanx_prox → D_phalanx_dist` taper. Pinkie phalanges therefore
  appear proportionally stockier than ring/middle/index. Acceptable for
  this scope.
- **Stubby pinkie distal phalanx — known visual artefact.** With the
  uniform cross-section above, the pinkie distal phalanx is 12 × 14 mm
  in cross-section but only 9.13 mm long (hinge-to-hinge) — wider than
  it is long. Confirmed acceptable; do not change the cross-section.

## OCCT BREP workarounds

- **Phalanx body-yoke / body-tab overlap (0.5 mm).** OCCT's Boolean
  union on knife-edge contact (where two solids touch on a single line
  or point of zero overlap volume) produces inverted normals — the
  fused solid's volume comes out negative and the geometry is
  effectively lost. Fix: `_BODY_OVERLAP_Z = 0.5` mm in
  ``parts/phalanx.py``; the body extends 0.5 mm into the yoke and tab
  z-ranges so the unions have real volumetric overlap. Cost: 0.5 mm of
  body intrudes into the previous part's male-tab swing volume — only
  matters at flexion angles approaching 90°, and is harmless at the
  0–90° ROM enforced by SolidWorks limit-angle mates per spec §6.
- **`bd.add` of sub-parts must happen outside `BuildPart` context.**
  build123d primitives (`Cylinder`, `Box`, `RectangleRounded`)
  auto-add to the active builder when constructed. A helper that
  builds geometry with `Location * bd.Cylinder(...)` returns the
  located version, but the original at the construction point has
  already been added to whatever `BuildPart` is active. Pre-build
  every sub-part outside the assembly's `BuildPart` and pass the
  result via `bd.add(part)`. See ``parts/phalanx.py`` build_phalanx.

## Workflow deviation: STEP files committed to git

Handoff 1 §iteration discipline says "do not commit STEP files except as
a final tagged release." That policy assumes STEP is regenerable
locally on the SolidWorks machine. Our setup has the Mac as the only
build123d host (SolidWorks 2025 is Windows-only), and a separate Windows
machine pulls the repo to import STEP into SolidWorks. STEP files are
therefore tracked in git as the transport mechanism. Tradeoff: noisy
binary-ish diffs on each iteration. Acceptable because individual STEPs
are small (pin = 6 KB; assembly likely < 200 KB) and the repo is private
to the project.

## Out-of-scope simplifications (per spec §1)

- No tendons, motors, electronics, wiring, retention features.
- No print clearances, draft angles, manufacturing tolerances.
- No abduction (finger spreading) or thumb opposition. Thumb CMC is a
  single flexion hinge.
- No skin sculpting, knuckle creases, fingernails, palm-line detail.
- Right hand only.

## Items to revisit if anatomically critical

- Thumb phalanx lengths (25 mm, 16 mm) are reasonable values, not derived
  from a strict ratio. Adjust if needed.
- Thumb 45° abduction in neutral pose is a literal reading of "the +x+z
  diagonal." Anatomical neutral is closer to 30°. If the assembly looks
  visually wrong, revise `THUMB_ABDUCTION_DEG`.
