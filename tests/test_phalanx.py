"""Phalanx geometry validation: bbox, hole positions, volume sanity."""
from __future__ import annotations

import math

import build123d as bd

from hand import params as p
from hand.anatomy import phalanx_length
from hand.parts.phalanx import build_phalanx


TOL_MM = 0.1  # spec §9: bbox match within ± 0.1 mm


def _expected_bbox(length: float, has_male_distal: bool) -> tuple[float, float, float]:
    """Return (x_extent, y_extent, z_extent) in part-local frame."""
    x = p.W_JOINT
    y = p.H_PHALANX
    if has_male_distal:
        z = length + p.H_PHALANX  # yoke from -H/2; tab to L + H/2
    else:
        z = length + p.H_PHALANX / 2.0  # yoke from -H/2 only
    return (x, y, z)


def test_middle_middle_bounding_box():
    L = phalanx_length("middle", "middle")
    ph = build_phalanx(L, has_male_distal=True).part
    size = ph.bounding_box().size
    ex, ey, ez = _expected_bbox(L, True)
    assert abs(size.X - ex) < TOL_MM, f"X extent {size.X:.3f} != expected {ex:.3f}"
    assert abs(size.Y - ey) < TOL_MM, f"Y extent {size.Y:.3f} != expected {ey:.3f}"
    assert abs(size.Z - ez) < TOL_MM, f"Z extent {size.Z:.3f} != expected {ez:.3f}"


def test_middle_middle_z_centered_on_hinges():
    """Bbox in z must span exactly [-H/2, L + H/2]."""
    L = phalanx_length("middle", "middle")
    ph = build_phalanx(L, has_male_distal=True).part
    bb = ph.bounding_box()
    assert abs(bb.min.Z - (-p.H_PHALANX / 2.0)) < TOL_MM, (
        f"min Z {bb.min.Z:.3f} != -H/2 {-p.H_PHALANX / 2.0}"
    )
    assert abs(bb.max.Z - (L + p.H_PHALANX / 2.0)) < TOL_MM, (
        f"max Z {bb.max.Z:.3f} != L + H/2 {L + p.H_PHALANX / 2.0:.3f}"
    )


def test_middle_middle_yoke_x_extent():
    """Proximal yoke must span W_joint along x (loops at outer edges)."""
    L = phalanx_length("middle", "middle")
    ph = build_phalanx(L, has_male_distal=True).part
    bb = ph.bounding_box()
    assert abs(bb.min.X - (-p.W_JOINT / 2.0)) < TOL_MM
    assert abs(bb.max.X - (+p.W_JOINT / 2.0)) < TOL_MM


def test_middle_middle_holes_remove_expected_volume():
    """Both through-holes must remove ~ π·(D_pin/2)²·(W_joint + W_male) of
    material. Compare to a manually-built no-hole baseline."""
    from hand.parts.phalanx import _build_body, _build_proximal_yoke, _build_male_tab

    L = phalanx_length("middle", "middle")
    with_holes = build_phalanx(L, has_male_distal=True).part

    # Pre-build sub-parts OUTSIDE BuildPart (RectangleRounded inside the body
    # loft would otherwise try to auto-add to the active BuildPart and fail —
    # RectangleRounded only applies to BuildSketch contexts).
    body = _build_body(L, True)
    yoke = _build_proximal_yoke()
    tab = _build_male_tab(L)
    with bd.BuildPart() as no_holes_builder:
        bd.add(body)
        bd.add(yoke)
        bd.add(tab)
    no_holes = no_holes_builder.part

    delta = no_holes.volume - with_holes.volume
    # The proximal hole only removes material from the two W_loop-thick
    # loop slabs (the W_male gap between loops is air), not the full W_joint.
    # The distal hole removes material from the full W_male thickness of the
    # tab cylinder.
    expected = math.pi * (p.D_PIN / 2.0) ** 2 * (2 * p.W_LOOP + p.W_MALE)
    assert abs(delta - expected) / expected < 0.02, (
        f"Hole volume removed = {delta:.2f} mm³, expected ≈ {expected:.2f}"
    )


def test_middle_middle_volume_in_sane_range():
    """Coarse sanity: not silently empty, not absurdly large.

    Decomposition (with full-cylinder tab and 0.5 mm body overlaps):
      body ≈ avg(14×14, 12×14) × (L − 13)  ≈ 182 × 6.43  ≈ 1170 mm³
      yoke ≈ 2 × π × 7² × 4                 ≈ 1232 mm³
      tab  ≈ π × 7² × 7                     ≈ 1078 mm³
      overlap with body                     ≈ −300 mm³ (rough)
      holes (D=3, W_joint + W_male = 22)    ≈ −155 mm³
    Estimated net ≈ 3000–4500 mm³. Wide bounds for safety.
    """
    L = phalanx_length("middle", "middle")
    ph = build_phalanx(L, has_male_distal=True).part
    v = ph.volume
    assert 3000 < v < 5000, f"Volume {v:.1f} mm³ outside sane range [3000, 5000]"


def test_pinkie_middle_does_not_explode():
    """Pinkie middle phalanx is the shortest non-fingertip body (L = 14.77,
    body length = 0.77 mm — sliver). Build must not raise; bbox must
    be sensible."""
    L = phalanx_length("pinkie", "middle")
    ph = build_phalanx(L, has_male_distal=True).part
    size = ph.bounding_box().size
    expected_z = L + p.H_PHALANX
    assert abs(size.Z - expected_z) < TOL_MM, (
        f"Pinkie middle Z extent {size.Z:.3f} != expected {expected_z:.3f}"
    )
