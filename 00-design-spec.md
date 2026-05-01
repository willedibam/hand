# Bionic Hand — Design Specification

Single source of truth. Both handoff documents reference this file. Update parameters here, not in handoffs.

## 1. Scope and constraints

- **Geometry only.** No actuation, tendons, motors, electronics, or wiring.
- **Flexion only.** No abduction (finger spreading), no thumb opposition. Thumb CMC modelled as a single flexion hinge in the plane of the four fingers' flexion (i.e., thumb flexes "toward the pinkie" only, not orthogonally toward the palm).
- **Simulation target only.** No manufacturing tolerances; no print clearances. Mates in SolidWorks hold parts together; no retention features (clips, grooves) are modelled.
- **Right hand.** Mirror later if a left hand is needed.

## 2. Coordinate system and reference pose

- **Origin**: wrist centerline at the proximal edge of the palm.
- **+z**: distal direction (toward fingertips).
- **+x**: from pinkie side to thumb side (radial direction).
- **+y**: dorsal direction (out of the back of the hand).
- **Reference pose** ("neutral extension"): all joints at 0°. Palm lies in the xz plane (y = 0 mid-plane). Fingers extended in +z. Thumb in the xz plane, radially abducted such that the thumb's flexion plane is parallel to the four fingers' flexion plane.
- **Hinge axes**: every flexion hinge is aligned with the local x-axis. Flexion is positive rotation about +x bringing the distal segment toward −y (palmar side).

## 3. Global parameters

| Symbol | Value | Description |
|---|---|---|
| `D_pin`   | 3.0 mm     | Pin diameter, all hinges. |
| `L_pin`   | 15.0 mm    | Pin length. Flush with joint outer faces. |
| `W_male`  | 7.0 mm     | Male tab thickness, along hinge axis. |
| `W_loop`  | 4.0 mm     | Female loop thickness, each side. |
| `W_joint` | 15.0 mm    | Total joint width = `W_male + 2·W_loop`. |
| `W_finger`| 17.0165 mm | Finger envelope width. Joint envelope sits 1 mm inside on each side. |
| `D_phalanx_prox` | 14.0 mm | Phalanx cross-section width at proximal end (along x). |
| `D_phalanx_dist` | 12.0 mm | Phalanx cross-section width at distal end. |
| `H_phalanx`      | 14.0 mm | Phalanx cross-section height (palmar–dorsal, along y). |
| `R_corner`       | 3.0 mm  | Fillet radius on phalanx longitudinal corners. |

## 4. Anatomy

### 4.1 Finger lengths (Littler proportions)

Relative to middle finger length 62.88 mm.

| Finger | Ratio | Length (mm) |
|---|---|---|
| Index  | 0.92 | 57.85 |
| Middle | 1.00 | 62.88 |
| Ring   | 0.96 | 60.36 |
| Pinkie | 0.76 | 47.79 |

### 4.2 Phalanx subdivision per non-thumb finger

Golden-ratio approximation: proximal 0.500 L, middle 0.309 L, distal 0.191 L.

| Finger | Proximal | Middle | Distal |
|---|---|---|---|
| Index  | 28.93 | 17.88 | 11.05 |
| Middle | 31.44 | 19.43 | 12.01 |
| Ring   | 30.18 | 18.65 | 11.53 |
| Pinkie | 23.90 | 14.77 |  9.13 |

### 4.3 Thumb (2 phalanges)

| Phalanx | Length (mm) |
|---|---|
| Proximal | 25.0 |
| Distal   | 16.0 |

These are reasonable-looking values, not derived from a strict ratio. Adjust if anatomically critical.

### 4.4 Palm

| Dimension | Value |
|---|---|
| Length (z)                          | 94.32 mm |
| Width, 4-finger MCP zone (x)        | 74.066 mm = 4 × 17.0165 + 3 × 2 (2 mm gap between adjacent fingers) |
| Total width including thumb side    | 95 mm (proportional; commit to this) |
| Depth (y) at thickest (mid-palm)    | 18.52 mm |
| Depth (y) at MCP edge               | 12 mm (taper for visual realism) |
| Depth (y) at wrist                  | 14 mm |

## 5. Modular interface contract

### 5.1 Part inventory

- 1× palm (with integrated female sockets at 4 MCPs and 1 thumb CMC).
- 4× proximal phalanges (one per non-thumb finger). Female proximal, male distal.
- 4× middle phalanges. Female proximal, male distal.
- 4× distal phalanges (fingertips). Female proximal, hemispherical cap distal.
- 1× thumb proximal phalanx. Female proximal, male distal.
- 1× thumb distal phalanx. Female proximal, hemispherical cap distal.
- 5× pins (one per finger, reused at each joint of that finger; same pin geometry throughout, so really 1 part with 14 instances).

Total unique parts: 1 palm + 12 phalanges (or fewer if parameterised cleverly) + 1 pin = ~14 SLDPRT files. With parameterisation: 1 palm + 1 phalanx (parameterised) + 1 thumb-phalanx + 1 fingertip-cap + 1 pin = 5 unique geometries with multiple instances/configurations.

### 5.2 Convention

- **Proximal end of each phalanx**: female (yoke / clevis). Two parallel loops of thickness `W_loop` separated by an axial gap of `W_male`, each with a coaxial through-hole of diameter `D_pin`. The hole axis is the local hinge axis (x).
- **Distal end of each non-tip phalanx**: male tab. A single rectangular boss of thickness `W_male`, with a coaxial through-hole of diameter `D_pin`. The end profile is a half-circle of radius `H_phalanx / 2`.
- **Distal end of fingertip phalanges**: hemispherical cap of radius `D_phalanx_dist / 2` (no male tab).
- **Pin**: separate part, cylinder Ø `D_pin` × `L_pin`. One pin per joint.
- **Palm**: integrated female sockets at each MCP. Same female geometry as a phalanx-proximal female, blended into the palm body with fillets at the base.

### 5.3 Local frames

Every phalanx exposes two named local coordinate frames defined deterministically by its geometry:

- `proximal_frame`: origin at the centre of the proximal hinge axis (midpoint of the through-hole). +z points outward from the female socket (away from the part body, into the next part proximally). +x along the hinge axis.
- `distal_frame`: origin at the centre of the distal hinge axis. +z points outward from the male tab (away from the part body, into the next part distally). +x along the hinge axis.

For the palm, expose a `socket_frame[finger]` per MCP, oriented like a phalanx's `distal_frame` (+z outward, +x along hinge axis). For the thumb CMC, the same convention but rotated to align with the thumb's flexion plane.

### 5.4 Mating protocol

Per joint:
1. Concentric mate: pin axis ↔ female-loop hole axis ↔ male-tab hole axis (single concentric mate spans all three).
2. Coincident mate: distal face of male-bearing part ↔ inner face of one female loop (or median-plane mate if implemented as a planar coincidence).
3. Limit-angle mate: face of parent segment ↔ face of child segment. Min angle = 0°, max angle from §6.

Stacking in neutral extension: distal_frame of segment N coincides with proximal_frame of segment N+1, with +z aligned (anti-parallel by the convention above) such that the segments lie collinear.

## 6. Range of motion

| Joint | Min | Max | Direction |
|---|---|---|---|
| Non-thumb MCP (palm – proximal phalanx) | 0° | 90° | flexion toward palmar side (−y) |
| Non-thumb PIP (proximal – middle)       | 0° | 90° | flexion toward palmar side |
| Non-thumb DIP (middle – distal)         | 0° | 90° | flexion toward palmar side |
| Thumb CMC (palm – proximal)             | 0° | 60° | flexion toward pinkie (−x in thumb-local frame) |
| Thumb IP  (proximal – distal)           | 0° | 80° | flexion in same plane |

Angles are local: 0° = collinear with parent segment. ROM is enforced by SolidWorks limit-angle mates, not by mechanical hard stops in geometry.

## 7. Geometry style

**Permitted**: extrudes, lofts, sweeps, fillets, chamfers, shells.

**Suggested per part**:
- **Phalanx body**: rounded-rectangle cross-section using `R_corner` fillets, slight taper from `D_phalanx_prox` at proximal to `D_phalanx_dist` at distal.
- **Palm**: 3-section loft. Section 1 (wrist, z = 0): rounded rectangle ~70 × 14 mm. Section 2 (mid-palm, z = 50): rounded rectangle ~95 × 18.5 mm with thumb-side bulge (thenar). Section 3 (MCP edge, z = 94.32): rounded rectangle ~95 × 12 mm. Tangent loft, fillets at top and bottom edges (~3 mm).
- **Fingertip**: hemisphere of radius `D_phalanx_dist / 2` capping the distal phalanx.
- **MCP sockets on palm**: two cylindrical bosses (radius = local phalanx half-width + `W_loop`) blended into the palm with fillets, each pierced by a Ø `D_pin` through-hole.

**Avoid**: organic skin sculpting, knuckle creases, fingernail details, parting lines, internal channels, threads, parting features, draft angles.

## 8. Naming convention

- Parts: `palm`, `phalanx_<finger>_<position>` (e.g. `phalanx_index_proximal`), `thumb_phalanx_proximal`, `thumb_phalanx_distal`, `pin`.
- Sketches and features inside each part use snake_case: `sk_yoke_loop`, `ft_extrude_body`, `ft_fillet_corners`.
- Assembly file: `hand.SLDASM` (VBA route) or `hand.step` / `hand.glb` (Python route).

## 9. Outputs and acceptance criteria

Per handoff method, the workflow must produce:
- All unique parts as standalone files (Python: `.step` per part; VBA: `.SLDPRT` per part).
- One assembly file with all parts placed in neutral extension, fully mated.
- A `LIMITATIONS.md` listing every spec interpretation choice and every simplification, calibrated.
- Tests or visual checks confirming: bounding-box dimensions match spec ± 0.1 mm; through-holes coaxial; fingers stack without interference in neutral pose.

## 10. Open items (flag, do not silently decide)

If any of the following are encountered, report and ask:
- Anatomical inconsistencies between this spec and any reference image provided later.
- Cases where a feature exceeds the LLM's reliable VBA/Python output and a simpler approximation is needed.
- Parameter values that lead to interference or zero-thickness geometry given the constraints in §3.