"""
All global geometric parameters. Single source of numerical truth for the package.
Values mirror 00-design-spec.md §3, §4, §6 and the confirmed answers recorded in
LIMITATIONS.md. Units: millimetres, degrees.
"""

# --- Joint hardware (spec §3) ---------------------------------------------

D_PIN = 3.0
L_PIN = 15.0
W_MALE = 7.0
W_LOOP = 4.0
W_JOINT = W_MALE + 2.0 * W_LOOP  # 15.0

# --- Finger envelope and phalanx body (spec §3) ---------------------------

W_FINGER = 17.0165
D_PHALANX_PROX = 14.0
D_PHALANX_DIST = 12.0
H_PHALANX = 14.0
R_CORNER = 3.0

# --- Inter-finger gap and palm-edge padding (spec §4.4 + answer item 6) ---

INTER_FINGER_GAP = 2.0
PALM_PINKIE_EDGE_PADDING = 5.0  # x-distance from −x palm edge to pinkie outer edge

# --- Anatomy reference lengths (spec §4) ----------------------------------

L_MIDDLE = 62.88  # middle-finger length (Littler)

FINGER_RATIOS = {
    "index":  0.92,
    "middle": 1.00,
    "ring":   0.96,
    "pinkie": 0.76,
}

# Golden-ratio approximation for proximal / middle / distal subdivision.
PHALANX_FRACTIONS = {
    "proximal": 0.500,
    "middle":   0.309,
    "distal":   0.191,
}

# Thumb phalanx lengths (spec §4.3 — not derived from middle-finger ratios).
THUMB_PHALANX_LENGTHS = {
    "proximal": 25.0,
    "distal":   16.0,
}

# --- Palm (spec §4.4) -----------------------------------------------------

PALM_LENGTH_Z = 94.32
PALM_WIDTH_TOTAL = 95.0           # incl. thenar / thumb side
PALM_DEPTH_MID = 18.52            # y-thickness at mid-palm
PALM_DEPTH_MCP = 12.0             # y-thickness at MCP edge
PALM_DEPTH_WRIST = 14.0           # y-thickness at wrist edge

# Derived: 4-finger MCP-zone width = 4·W_FINGER + 3·INTER_FINGER_GAP
PALM_MCP_ZONE_WIDTH = 4 * W_FINGER + 3 * INTER_FINGER_GAP  # 74.066

# --- Thumb CMC anchor on palm (answer item 7, with boss-clearance correction) ---

# (x, z) coordinates of the thumb CMC hinge centre in the palm/world frame.
# Origin = wrist centerline, proximal palm edge.
# Original answer was x = 35; moved to x = 30 so that the 11 mm socket boss
# leaves 6.5 mm of thenar flesh on the +x side instead of 1.5 mm. See
# LIMITATIONS.md.
THUMB_CMC_X = 30.0
THUMB_CMC_Z = 25.0

# Thumb radial abduction angle in the xz plane in neutral pose (item 7:
# "thumb in neutral pose extends in the +z+x diagonal within the xz plane").
# Measured from world +z toward world +x.
THUMB_ABDUCTION_DEG = 45.0

# --- Range of motion (spec §6) --------------------------------------------

ROM_DEG = {
    "mcp":       (0.0, 90.0),
    "pip":       (0.0, 90.0),
    "dip":       (0.0, 90.0),
    "thumb_cmc": (0.0, 60.0),
    "thumb_ip":  (0.0, 80.0),
}

# --- Fingertip cap (answer item 5) ----------------------------------------

# Half-ellipsoid semi-axes (a_x, b_y, c_z) capping the distal phalanx.
FINGERTIP_SEMI_AXES = (D_PHALANX_DIST / 2.0, H_PHALANX / 2.0, D_PHALANX_DIST / 2.0)
