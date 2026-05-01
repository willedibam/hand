"""
Hinge pin. Trivial geometry: cylinder of diameter ``D_PIN`` and length
``L_PIN``, centered at the origin, axis aligned with +x.

Coordinate convention: every flexion hinge axis is the local x-axis
(spec §2), so the pin's centerline is +x. The pin spans
x ∈ [−L_PIN/2, +L_PIN/2] and is symmetric about the local origin.
"""
from __future__ import annotations

import build123d as bd

from .. import params as p


def build_pin() -> bd.Part:
    """Return the hinge pin as a build123d ``Part``."""
    # Cylinder defaults to axis along +Z; rotate 90° about Y to align with +X.
    return bd.Cylinder(
        radius=p.D_PIN / 2.0,
        height=p.L_PIN,
        rotation=(0, 90, 0),
    )
