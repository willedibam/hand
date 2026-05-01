"""
Derived anatomical quantities. Pure data, no geometry. All numbers come from
``params.py`` via simple arithmetic; nothing magic lives here.

Convention for phalanx lengths: hinge-axis to hinge-axis distance, i.e. the
straight-line span from the proximal-frame origin to the distal-frame origin
of that segment (answer item 2).
"""
from __future__ import annotations

from dataclasses import dataclass

from . import params as p


FINGERS = ("pinkie", "ring", "middle", "index")  # ordered −x → +x along the palm


@dataclass(frozen=True)
class Phalanx:
    finger: str
    position: str  # "proximal" | "middle" | "distal"
    length: float  # mm, hinge-axis to hinge-axis (or hinge to fingertip cap origin
                   # for distal phalanges — see note in fingertip module)


def finger_total_length(finger: str) -> float:
    """Tip-to-MCP-hinge length for one of the four non-thumb fingers."""
    return p.FINGER_RATIOS[finger] * p.L_MIDDLE


def phalanx_length(finger: str, position: str) -> float:
    """Hinge-to-hinge length of one phalanx."""
    return finger_total_length(finger) * p.PHALANX_FRACTIONS[position]


def all_phalanges() -> list[Phalanx]:
    out: list[Phalanx] = []
    for f in FINGERS:
        for pos in ("proximal", "middle", "distal"):
            out.append(Phalanx(f, pos, phalanx_length(f, pos)))
    return out


# --- MCP positions on the palm --------------------------------------------
#
# Per answer item 6: pinkie outer edge sits 5 mm inboard of the −x palm edge.
# Each finger envelope is W_FINGER wide, 2 mm gap between adjacent envelopes.
# Palm spans x ∈ [−PALM_WIDTH_TOTAL/2, +PALM_WIDTH_TOTAL/2] with centerline x=0.

def mcp_centerline_x(finger: str) -> float:
    """x-coordinate of the MCP hinge centre for the given finger."""
    palm_left_x = -p.PALM_WIDTH_TOTAL / 2.0
    pinkie_outer_x = palm_left_x + p.PALM_PINKIE_EDGE_PADDING
    pitch = p.W_FINGER + p.INTER_FINGER_GAP
    idx = FINGERS.index(finger)  # pinkie = 0, index = 3
    return pinkie_outer_x + p.W_FINGER / 2.0 + idx * pitch


def mcp_position(finger: str) -> tuple[float, float, float]:
    """(x, y, z) of the MCP hinge centre. y = 0 (palm mid-plane)."""
    return (mcp_centerline_x(finger), 0.0, p.PALM_LENGTH_Z)


def thumb_cmc_position() -> tuple[float, float, float]:
    """(x, y, z) of the thumb CMC hinge centre (answer item 7)."""
    return (p.THUMB_CMC_X, 0.0, p.THUMB_CMC_Z)


# --- Cross-check printout -------------------------------------------------

def _fmt(v: float) -> str:
    return f"{v:8.3f}"


def main() -> None:
    print("=== Hand parameter / anatomy cross-check ===\n")

    print("§3 Joint hardware:")
    print(f"  D_pin   = {p.D_PIN:6.3f} mm")
    print(f"  L_pin   = {p.L_PIN:6.3f} mm   (must equal W_joint)")
    print(f"  W_male  = {p.W_MALE:6.3f} mm")
    print(f"  W_loop  = {p.W_LOOP:6.3f} mm")
    print(f"  W_joint = {p.W_JOINT:6.3f} mm   (= W_male + 2·W_loop)")
    assert abs(p.L_PIN - p.W_JOINT) < 1e-9, "Pin length must be flush with joint width."
    assert abs(p.W_JOINT - 15.0) < 1e-9

    print("\n§3 Finger envelope:")
    print(f"  W_finger        = {p.W_FINGER:7.4f} mm")
    print(f"  joint envelope  = {p.W_FINGER - 2.0:7.4f} mm   (1 mm inset each side)")
    print(f"  D_phalanx_prox  = {p.D_PHALANX_PROX:7.4f} mm")
    print(f"  D_phalanx_dist  = {p.D_PHALANX_DIST:7.4f} mm")
    print(f"  H_phalanx       = {p.H_PHALANX:7.4f} mm")
    print(f"  R_corner        = {p.R_CORNER:7.4f} mm")

    print("\n§4.1 Finger total lengths (vs spec table):")
    print(f"  {'finger':8s} {'ratio':>6s} {'computed':>10s} {'spec':>8s}")
    spec_totals = {"index": 57.85, "middle": 62.88, "ring": 60.36, "pinkie": 47.79}
    for f in ("index", "middle", "ring", "pinkie"):
        L = finger_total_length(f)
        print(f"  {f:8s} {p.FINGER_RATIOS[f]:6.2f} {L:10.4f} {spec_totals[f]:8.2f}")

    print("\n§4.2 Phalanx subdivisions (hinge-to-hinge, mm):")
    print(f"  {'finger':8s} {'prox':>8s} {'mid':>8s} {'dist':>8s} {'sum':>8s}")
    spec_subs = {
        "index":  (28.93, 17.88, 11.05),
        "middle": (31.44, 19.43, 12.01),
        "ring":   (30.18, 18.65, 11.53),
        "pinkie": (23.90, 14.77,  9.13),
    }
    for f in ("index", "middle", "ring", "pinkie"):
        prox = phalanx_length(f, "proximal")
        mid = phalanx_length(f, "middle")
        dst = phalanx_length(f, "distal")
        s = prox + mid + dst
        ref = spec_subs[f]
        print(f"  {f:8s} {prox:8.3f} {mid:8.3f} {dst:8.3f} {s:8.3f}   "
              f"spec=({ref[0]:.2f}, {ref[1]:.2f}, {ref[2]:.2f})")

    print("\n§4.3 Thumb phalanx lengths (mm):")
    for pos, L in p.THUMB_PHALANX_LENGTHS.items():
        print(f"  thumb_{pos:8s} = {L:6.2f}")

    print("\n§4.4 Palm:")
    print(f"  PALM_LENGTH_Z         = {p.PALM_LENGTH_Z:6.2f} mm")
    print(f"  PALM_WIDTH_TOTAL      = {p.PALM_WIDTH_TOTAL:6.2f} mm")
    print(f"  PALM_MCP_ZONE_WIDTH   = {p.PALM_MCP_ZONE_WIDTH:6.3f} mm   "
          f"(= 4·W_finger + 3·gap; spec quotes 74.066)")
    print(f"  PALM_DEPTH_MID        = {p.PALM_DEPTH_MID:6.2f} mm")
    print(f"  PALM_DEPTH_MCP        = {p.PALM_DEPTH_MCP:6.2f} mm")
    print(f"  PALM_DEPTH_WRIST      = {p.PALM_DEPTH_WRIST:6.2f} mm")

    print("\nMCP centerline positions (x, mm) — pinkie at −x, index at +x:")
    palm_left = -p.PALM_WIDTH_TOTAL / 2.0
    palm_right = +p.PALM_WIDTH_TOTAL / 2.0
    print(f"  palm spans x ∈ [{palm_left:.3f}, {palm_right:.3f}]")
    print(f"  pinkie outer edge at x = {palm_left + p.PALM_PINKIE_EDGE_PADDING:.3f} "
          f"(padding = {p.PALM_PINKIE_EDGE_PADDING} mm)")
    for f in FINGERS:
        x = mcp_centerline_x(f)
        outer_left = x - p.W_FINGER / 2.0
        outer_right = x + p.W_FINGER / 2.0
        print(f"  {f:8s} centerline x = {x:8.4f}   "
              f"envelope x ∈ [{outer_left:8.4f}, {outer_right:8.4f}]")
    index_outer = mcp_centerline_x("index") + p.W_FINGER / 2.0
    thenar_width = palm_right - index_outer
    print(f"  index outer edge at x = {index_outer:.4f}   "
          f"(spec calc: 31.566)")
    print(f"  thenar zone width     = {thenar_width:.4f} mm   "
          f"(spec calc: ≈15.9)")

    print("\nThumb CMC anchor:")
    cx, cy, cz = thumb_cmc_position()
    print(f"  (x, y, z) = ({cx}, {cy}, {cz}) mm")
    print(f"  abduction angle in xz plane = {p.THUMB_ABDUCTION_DEG}° from +z toward +x")

    print("\n§6 Range of motion (deg):")
    for j, (lo, hi) in p.ROM_DEG.items():
        print(f"  {j:10s} [{lo:5.1f}, {hi:5.1f}]")

    print("\nFingertip cap (answer item 5):")
    a, b, c = p.FINGERTIP_SEMI_AXES
    print(f"  half-ellipsoid semi-axes (a_x, b_y, c_z) = ({a}, {b}, {c}) mm")

    print("\nDone.")


if __name__ == "__main__":
    main()
