"""Fingertip geometry validation: bbox, single proximal hole, volume sanity."""
from __future__ import annotations

import math

import build123d as bd

from hand import params as p
from hand.anatomy import phalanx_length
from hand.parts.fingertip import build_fingertip


TOL_MM = 0.1


def test_middle_distal_bounding_box():
    """Bbox: x = W_joint (yoke), y = H_phalanx, z = L + H/2 + c (yoke down + cap up)."""
    L = phalanx_length("middle", "distal")  # 12.01 mm
    a, b, c = p.FINGERTIP_SEMI_AXES
    ft = build_fingertip(L).part
    size = ft.bounding_box().size
    bb = ft.bounding_box()

    assert abs(size.X - p.W_JOINT) < TOL_MM, f"X extent {size.X:.3f} != W_joint {p.W_JOINT}"
    assert abs(size.Y - p.H_PHALANX) < TOL_MM, f"Y extent {size.Y:.3f} != H {p.H_PHALANX}"
    expected_z = L + p.H_PHALANX / 2.0 + c
    assert abs(size.Z - expected_z) < TOL_MM, (
        f"Z extent {size.Z:.3f} != L + H/2 + c {expected_z:.3f}"
    )
    # Yoke should pull min Z to -H/2
    assert abs(bb.min.Z - (-p.H_PHALANX / 2.0)) < TOL_MM
    # Cap should push max Z to L + c
    assert abs(bb.max.Z - (L + c)) < TOL_MM


def test_middle_distal_single_solid():
    """Yoke + body + cap must fuse into a single Solid (no disjoint pieces)."""
    L = phalanx_length("middle", "distal")
    ft = build_fingertip(L).part
    assert len(ft.solids()) == 1, f"Expected 1 solid, got {len(ft.solids())}"


def test_middle_distal_no_distal_hole():
    """Fingertip has only the proximal through-hole. The distal hinge axis
    point (z = L) must lie INSIDE the solid (i.e. not punched out).

    Test by checking bbox of the cap region: the +z extreme must be at L + c
    (cap intact, not gouged out by a hole)."""
    L = phalanx_length("middle", "distal")
    a, b, c = p.FINGERTIP_SEMI_AXES
    ft = build_fingertip(L).part
    bb = ft.bounding_box()
    # Cap top at L + c, no hole there.
    assert abs(bb.max.Z - (L + c)) < TOL_MM


def test_middle_distal_volume_in_sane_range():
    """Body + yoke + cap minus prox hole.

    Decomposition:
      body ≈ 14×14 × (L − H/2 + 2·overlap)  ≈ 196 × 6.51   ≈ 1276 mm³
      yoke ≈ 2 × π × 7² × 4                              ≈ 1232 mm³
      cap (½ ellipsoid) = (1/2) × (4/3)π·a·b·c = (2/3)π·6·7·6 ≈ 528 mm³
      − overlaps with body                              ≈ −250 mm³
      − prox hole through 2×W_loop                      ≈ −56 mm³
      net ≈ 2700 mm³
    """
    L = phalanx_length("middle", "distal")
    ft = build_fingertip(L).part
    v = ft.volume
    assert 2000 < v < 3500, f"Volume {v:.1f} mm³ outside sane range [2000, 3500]"


def test_pinkie_distal_does_not_explode():
    """Pinkie distal is the shortest fingertip body (L = 9.13 mm)."""
    L = phalanx_length("pinkie", "distal")
    a, b, c = p.FINGERTIP_SEMI_AXES
    ft = build_fingertip(L).part
    size = ft.bounding_box().size
    expected_z = L + p.H_PHALANX / 2.0 + c
    assert abs(size.Z - expected_z) < TOL_MM, (
        f"Pinkie distal Z extent {size.Z:.3f} != expected {expected_z:.3f}"
    )
    assert len(ft.solids()) == 1
