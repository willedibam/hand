"""
Distal-most phalanx (fingertip) — body from ``build_phalanx(has_male_distal=False)``
plus a half-ellipsoid cap at the distal end.

Cap geometry (answer item 5, ``params.FINGERTIP_SEMI_AXES``):
  half-ellipsoid with semi-axes (a_x, b_y, c_z) =
    (D_phalanx_dist/2, H_phalanx/2, D_phalanx_dist/2) = (6, 7, 6) mm
  centered at (0, 0, L), +z half only.

Length convention: ``length`` is the hinge-to-end-of-body distance —
i.e. the spec §4.2 distal-phalanx length. The cap adds ``c_z`` mm
beyond that. Total fingertip z-extent = L + c_z + H/2 (with the
proximal yoke loops extending H/2 below z = 0).

Fingertips have only a ``proximal_frame``; no distal hinge.
"""
from __future__ import annotations

from dataclasses import dataclass

import build123d as bd
from build123d import Location

from .. import params as p
from .phalanx import build_phalanx


@dataclass
class Fingertip:
    """Distal-most phalanx with no distal hinge."""

    part: bd.Part
    length: float  # hinge-to-end-of-body distance (spec §4.2)

    def proximal_frame(self) -> Location:
        """Origin at proximal hinge centre; frame +z points outward (into the parent part)."""
        return Location((0, 0, 0), (0, 180, 0))


def _build_cap(length: float) -> bd.Part:
    """Half-ellipsoid cap centered at z = length, +z half only."""
    a, b, c = p.FINGERTIP_SEMI_AXES  # (6, 7, 6)
    sphere = bd.Sphere(radius=1.0)
    ellipsoid = bd.scale(sphere, by=(a, b, c))
    ellipsoid = Location((0, 0, length)) * ellipsoid

    # Clip to +z half via Boolean intersect with a box.
    keep_box = Location((0, 0, length + c / 2.0)) * bd.Box(
        2 * a + 1.0,    # oversize x and y so intersection is determined by ellipsoid
        2 * b + 1.0,
        c,              # exact z half-thickness
    )
    return ellipsoid & keep_box


def build_fingertip(length: float) -> Fingertip:
    """Construct a fingertip phalanx of the given hinge-to-body-end length."""
    body_part = build_phalanx(length, has_male_distal=False).part
    cap = _build_cap(length)

    with bd.BuildPart() as builder:
        bd.add(body_part)
        bd.add(cap)

    return Fingertip(part=builder.part, length=length)


# Canonical instance: middle-finger distal (the longest fingertip in the spec).
def build_middle_distal_fingertip() -> bd.Part:
    from ..anatomy import phalanx_length
    return build_fingertip(phalanx_length("middle", "distal")).part
