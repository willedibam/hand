"""
Parameterised non-thumb phalanx.

Coordinate frame (part-local):
  +z : from proximal hinge axis toward distal end
  +x : along proximal hinge axis (= local hinge axis convention from spec §2)
  +y : dorsal; −y palmar

The proximal hinge axis sits at z = 0. The distal hinge axis sits at z = L,
where L is the ``length`` argument and is the hinge-to-hinge spec length
(answer item 2). The body's z-extent is [+H/2 − ε, L − H/2 + ε]; the yoke
loops extend z ∈ [−H/2, +H/2]; the tab cylinder extends z ∈ [L − H/2, L + H/2].
Total part z-extent therefore = L + H_phalanx.

Implementation notes
--------------------
* ``_BODY_OVERLAP_Z`` (0.5 mm) — small interpenetration between body and
  yoke/tab. Without it, OCCT's Boolean union on knife-edge contact produces
  inverted normals (negative volume / lost geometry). The overlap costs
  0.5 mm of body intrusion into the swing volume of the adjacent part's
  male tab; harmless at the 0–90° ROM enforced by SolidWorks limit-angle
  mates per spec §6.
* ``BuildPart`` context is required (rather than algebra ``+``) because
  algebra ``+`` between disjoint Solids returns a ``Compound`` and chained
  ``+`` between ``Compound`` and ``Solid`` degrades to ``ShapeList``.
* Inside a ``BuildPart``, primitive constructors (``Cylinder``, ``Box``)
  auto-add at their construction location. To use ``Location``-shifted
  geometry, build outside and pass to ``bd.add``.
"""
from __future__ import annotations

from dataclasses import dataclass

import build123d as bd
from build123d import Location, Plane

from .. import params as p


# Small interpenetration to avoid OCCT knife-edge Boolean failures.
_BODY_OVERLAP_Z = 0.5


@dataclass
class Phalanx:
    """A non-thumb phalanx with named local frames for assembly stacking."""

    part: bd.Part
    length: float
    has_male_distal: bool

    def proximal_frame(self) -> Location:
        """Origin at proximal hinge centre; frame +z points outward (into the parent part)."""
        # Part-local +z points toward distal end, so "outward at proximal end"
        # = part-local −z. Rotate 180° about Y to flip +z while keeping +x
        # along the hinge axis.
        return Location((0, 0, 0), (0, 180, 0))

    def distal_frame(self) -> Location:
        """Origin at distal hinge centre; frame +z points outward (into the child part)."""
        if not self.has_male_distal:
            raise ValueError("distal_frame undefined for has_male_distal=False phalanx")
        return Location((0, 0, self.length))


def _build_body(length: float, has_male_distal: bool) -> bd.Part:
    body_start_z = p.H_PHALANX / 2.0 - _BODY_OVERLAP_Z
    if has_male_distal:
        body_end_z = length - p.H_PHALANX / 2.0 + _BODY_OVERLAP_Z
    else:
        # Fingertip case: body extends slightly past z = L so the
        # half-ellipsoid cap (centered at z = L) has volumetric overlap
        # for a clean Boolean union. Same OCCT knife-edge avoidance as
        # the body↔yoke / body↔tab overlap on non-fingertip phalanges.
        body_end_z = length + _BODY_OVERLAP_Z

    if body_end_z - body_start_z < 0.05:
        raise ValueError(
            f"Phalanx length {length:.3f} mm is too short for a non-degenerate "
            f"body: body span = [{body_start_z}, {body_end_z}]. "
            f"Minimum length ≈ H_phalanx − 2·overlap = "
            f"{p.H_PHALANX - 2 * _BODY_OVERLAP_Z + 0.05} mm (with male distal)."
        )

    prox_profile = Plane.XY.offset(body_start_z) * bd.RectangleRounded(
        p.D_PHALANX_PROX, p.H_PHALANX, p.R_CORNER
    )
    dist_profile = Plane.XY.offset(body_end_z) * bd.RectangleRounded(
        p.D_PHALANX_DIST, p.H_PHALANX, p.R_CORNER
    )
    return bd.loft([prox_profile, dist_profile])


def _build_proximal_yoke() -> bd.Part:
    """Two cylindrical female loops at z = 0, axes along ±x, separated by W_male."""
    loop_radius = p.H_PHALANX / 2.0
    loop_x_offset = (p.W_JOINT - p.W_LOOP) / 2.0  # 5.5 mm: each loop's centre on x

    loop = bd.Cylinder(radius=loop_radius, height=p.W_LOOP, rotation=(0, 90, 0))
    return (
        Location((+loop_x_offset, 0, 0)) * loop
        + Location((-loop_x_offset, 0, 0)) * loop
    )


def _build_male_tab(length: float) -> bd.Part:
    """Full cylinder at z = L, axis along x. The lower half (z < L) overlaps
    the body region (acts as the rectangular stem of the spec's clevis tab),
    and the upper half (z > L) is the rotation-clearance bulge."""
    return Location((0, 0, length)) * bd.Cylinder(
        radius=p.H_PHALANX / 2.0,
        height=p.W_MALE,
        rotation=(0, 90, 0),
    )


def build_phalanx(length: float, has_male_distal: bool = True) -> Phalanx:
    """Construct a phalanx of the given hinge-to-hinge length.

    ``has_male_distal=True``  → proximal/middle phalanges (8 instances).
    ``has_male_distal=False`` → bare fingertip body (capped by ``fingertip.py``).
    """
    # Pre-build every sub-part OUTSIDE the BuildPart context. Primitives
    # (Cylinder, Box, RectangleRounded) auto-add to the active builder when
    # constructed; if we built sub-parts inside, the original-location
    # primitives would silently leak in alongside the Location-shifted
    # result, polluting the geometry.
    overhang = 1.001
    body = _build_body(length, has_male_distal)
    yoke = _build_proximal_yoke()
    tab = _build_male_tab(length) if has_male_distal else None
    prox_hole = bd.Cylinder(
        radius=p.D_PIN / 2.0,
        height=p.W_JOINT * overhang,
        rotation=(0, 90, 0),
    )
    dist_hole = (
        Location((0, 0, length)) * bd.Cylinder(
            radius=p.D_PIN / 2.0,
            height=p.W_MALE * overhang,
            rotation=(0, 90, 0),
        )
        if has_male_distal else None
    )

    with bd.BuildPart() as builder:
        bd.add(body)
        bd.add(yoke)
        if tab is not None:
            bd.add(tab)
        bd.add(prox_hole, mode=bd.Mode.SUBTRACT)
        if dist_hole is not None:
            bd.add(dist_hole, mode=bd.Mode.SUBTRACT)

    return Phalanx(part=builder.part, length=length, has_male_distal=has_male_distal)


# Canonical test instance: middle-finger middle phalanx (per handoff §6.3).
def build_middle_middle_phalanx() -> bd.Part:
    from ..anatomy import phalanx_length
    return build_phalanx(phalanx_length("middle", "middle"), has_male_distal=True).part
