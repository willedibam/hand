"""Pin geometry validation: bbox, centering, axis alignment, volume."""
from __future__ import annotations

import math

from hand import params as p
from hand.parts.pin import build_pin


TOL_MM = 0.1  # spec §9: bounding-box dimensions match spec ± 0.1 mm


def test_pin_bounding_box_matches_spec():
    pin = build_pin()
    size = pin.bounding_box().size
    assert abs(size.X - p.L_PIN) < TOL_MM, f"X extent {size.X} != L_PIN {p.L_PIN}"
    assert abs(size.Y - p.D_PIN) < TOL_MM, f"Y extent {size.Y} != D_PIN {p.D_PIN}"
    assert abs(size.Z - p.D_PIN) < TOL_MM, f"Z extent {size.Z} != D_PIN {p.D_PIN}"


def test_pin_centered_at_origin():
    pin = build_pin()
    bb = pin.bounding_box()
    centre = (bb.min + bb.max) * 0.5
    assert abs(centre.X) < TOL_MM, f"pin centre X off-origin: {centre.X}"
    assert abs(centre.Y) < TOL_MM, f"pin centre Y off-origin: {centre.Y}"
    assert abs(centre.Z) < TOL_MM, f"pin centre Z off-origin: {centre.Z}"


def test_pin_volume_matches_cylinder_formula():
    pin = build_pin()
    expected = math.pi * (p.D_PIN / 2.0) ** 2 * p.L_PIN
    assert abs(pin.volume - expected) / expected < 1e-3, (
        f"volume {pin.volume:.4f} != π·r²·h = {expected:.4f}"
    )
