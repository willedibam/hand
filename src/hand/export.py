"""
STEP exporter. Each part has a builder function registered in ``PARTS``;
running this module writes one ``out/<name>.step`` per registered part.

New parts are added to ``PARTS`` as the build progresses (pin → phalanx →
fingertip → thumb_phalanx → palm → assembly).
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable

import build123d as bd

from .parts.pin import build_pin
from .parts.phalanx import build_middle_middle_phalanx
from .parts.fingertip import build_middle_distal_fingertip


# Resolve the project root (parent of ``src/``) and locate ``out/`` next to it.
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = _PROJECT_ROOT / "out"


PARTS: dict[str, Callable[[], bd.Part]] = {
    "pin": build_pin,
    "phalanx_middle_middle": build_middle_middle_phalanx,
    "fingertip_middle_distal": build_middle_distal_fingertip,
}


def export_part(name: str, out_dir: Path = OUT_DIR) -> Path:
    """Build the named part and write it to ``out_dir/<name>.step``."""
    out_dir.mkdir(parents=True, exist_ok=True)
    builder = PARTS[name]
    part = builder()
    path = out_dir / f"{name}.step"
    bd.export_step(part, str(path))
    return path


def main() -> None:
    paths = [export_part(name) for name in PARTS]
    for p in paths:
        print(f"wrote {p.relative_to(_PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
