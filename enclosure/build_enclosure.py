"""
Parametric FreeCAD 1.1 Outer Shell Enclosure Generator
Project: Solar Induction Street Lamp (1S Li-ion MPPT + ATtiny1616 + AS312)
Coordinate System:
  - X: 0..100 mm = PCB width  (outer shell: -4.0 .. 104.0 mm -> 108 mm)
  - Y: 0..60  mm = PCB height (outer shell: -4.0 ..  64.0 mm ->  68 mm)
  - Z: 0.0 -> 39.5 mm sequentially:
      0.0 ..  2.5 : Front Bezel Wall (exposes LEDs, PIR, IR, Mode Switch only)
      2.5 .. 12.0 : PCB Bay (1.6mm PCB at Z=10.4..12.0 + 7.9mm component clearance)
     12.0 .. 14.0 : Internal Partition Wall (2.0mm + wire slot)
     14.0 .. 35.0 : 1S 18650 Battery Pack Bay (21.0mm + cradle ribs)
     35.0 .. 39.5 : Rear Wall (2.0mm) + Recessed Solar Panel Pocket (100.5x60.5x2.5mm)
  - Integrated Sidewall Handle + J-Hook + Keyhole Wall-Mount on Top Edge (Y < -4.0)
"""
import os
import FreeCAD
import Part
import Mesh

OUT_DIR = r"C:\Users\Asus\.gemini\antigravity\scratch\solar-street-lamp\enclosure"
os.makedirs(OUT_DIR, exist_ok=True)

V = FreeCAD.Vector

# ========================
# PARAMETRIC DIMENSIONS
# ========================
PCB_W = 100.0
PCB_H = 60.0
PCB_T = 1.6
PCB_HOLES = [(5.0, 5.0), (95.0, 5.0), (5.0, 55.0), (95.0, 55.0)]

WALL_XY = 2.5          # Outer wall thickness
CLEAR_XY = 1.5         # Perimeter clearance around PCB
OFFSET_XY = WALL_XY + CLEAR_XY  # 4.0 mm each side

OUT_X0 = -OFFSET_XY
OUT_Y0 = -OFFSET_XY
OUT_W = PCB_W + 2 * OFFSET_XY   # 108.0 mm
OUT_H = PCB_H + 2 * OFFSET_XY   # 68.0 mm
CORNER_R = 5.0

Z_BEZEL = 2.5
Z_PCB_BAY = 9.5        # 2.5 .. 12.0
Z_SPLIT = Z_BEZEL + Z_PCB_BAY   # 12.0 mm clamshell split plane
Z_PART = 2.0           # 12.0 .. 14.0 internal partition
Z_BATT_BAY = 21.0      # 14.0 .. 35.0
Z_REAR_BACK = 2.0      # 35.0 .. 37.0
Z_SOLAR_PKT = 2.5      # 37.0 .. 39.5
Z_TOTAL = Z_SPLIT + Z_PART + Z_BATT_BAY + Z_REAR_BACK + Z_SOLAR_PKT  # 39.5 mm

# Helper: rounded rectangle extruded along +Z
def rounded_box(x0, y0, w, h, z0, dz, r):
    r = min(r, w / 2.0 - 0.1, h / 2.0 - 0.1)
    if r <= 0.05:
        return Part.makeBox(w, h, dz, V(x0, y0, z0))
    p1 = V(x0 + r, y0, z0)
    p2 = V(x0 + w - r, y0, z0)
    p3 = V(x0 + w, y0 + r, z0)
    p4 = V(x0 + w, y0 + h - r, z0)
    p5 = V(x0 + w - r, y0 + h, z0)
    p6 = V(x0 + r, y0 + h, z0)
    p7 = V(x0, y0 + h - r, z0)
    p8 = V(x0, y0 + r, z0)

    c1 = V(x0 + w - r, y0 + r, z0)
    c2 = V(x0 + w - r, y0 + h - r, z0)
    c3 = V(x0 + r, y0 + h - r, z0)
    c4 = V(x0 + r, y0 + r, z0)

    import math
    s45 = math.sqrt(0.5)
    m1 = V(c1.x + r * s45, c1.y - r * s45, z0)
    m2 = V(c2.x + r * s45, c2.y + r * s45, z0)
    m3 = V(c3.x - r * s45, c3.y + r * s45, z0)
    m4 = V(c4.x - r * s45, c4.y - r * s45, z0)

    edges = [
        Part.makeLine(p1, p2),
        Part.Arc(p2, m1, p3).toShape(),
        Part.makeLine(p3, p4),
        Part.Arc(p4, m2, p5).toShape(),
        Part.makeLine(p5, p6),
        Part.Arc(p6, m3, p7).toShape(),
        Part.makeLine(p7, p8),
        Part.Arc(p8, m4, p1).toShape(),
    ]
    wire = Part.Wire(edges)
    face = Part.Face(wire)
    return face.extrude(V(0, 0, dz))

# ==========================================================
# 1. FRONT SHELL (Bezel + Skirt + PCB Standoffs + 4 Cutouts)
# ==========================================================
front_outer = rounded_box(OUT_X0, OUT_Y0, OUT_W, OUT_H, 0.0, Z_SPLIT, CORNER_R)
# Hollow out interior from Z_BEZEL to Z_SPLIT
in_x0 = OUT_X0 + WALL_XY
in_y0 = OUT_Y0 + WALL_XY
in_w = OUT_W - 2 * WALL_XY
in_h = OUT_H - 2 * WALL_XY
front_cavity = rounded_box(in_x0, in_y0, in_w, in_h, Z_BEZEL, Z_PCB_BAY + 1.0, max(1.0, CORNER_R - WALL_XY))
front_shell = front_outer.cut(front_cavity)

# Weather lip step (outer groove on front shell at Z=10.5..12.0 to mate with rear body tongue)
lip_groove = rounded_box(
    OUT_X0 + 1.2, OUT_Y0 + 1.2,
    OUT_W - 2.4, OUT_H - 2.4,
    Z_SPLIT - 1.5, 2.0, max(1.0, CORNER_R - 1.2)
)
front_shell = front_shell.cut(lip_groove)

# Add 4x internal M3 PCB Standoffs (Z = 2.5 .. 10.4, OD=6.0mm, ID=2.8mm for M3 self-tapping/insert)
pcb_z_front = Z_SPLIT - PCB_T  # 10.4 mm
for (hx, hy) in PCB_HOLES:
    boss = Part.makeCylinder(3.0, pcb_z_front - Z_BEZEL, V(hx, hy, Z_BEZEL))
    hole = Part.makeCylinder(1.4, pcb_z_front - Z_BEZEL + 0.5, V(hx, hy, Z_BEZEL + 0.5))
    front_shell = front_shell.fuse(boss).cut(hole)

# --- EXACT FRONT BEZEL CUTOUTS (aligned 1:1 to solar_street_lamp.kicad_pcb) ---
# (A) 12x 2835 LED Array Window: X=10..90 (80mm), Y=6..30 (24mm) + internal lens rebate (83x27mm)
led_win = rounded_box(10.0, 6.0, 80.0, 24.0, -1.0, Z_BEZEL + 2.0, 2.0)
led_rebate = rounded_box(8.5, 4.5, 83.0, 27.0, 1.2, Z_BEZEL, 2.5)
front_shell = front_shell.cut(led_win).cut(led_rebate)

# (B) AS312 PIR Sensor Aperture: centered at (14.54, 44.5)
#     Through hole Ø12.0mm + outer stepped Fresnel lens seat Ø23.0mm x 1.2mm
pir_thru = Part.makeCylinder(6.0, Z_BEZEL + 2.0, V(14.54, 44.5, -1.0))
pir_seat = Part.makeCylinder(11.5, 1.2 + 0.5, V(14.54, 44.5, -0.5))
front_shell = front_shell.cut(pir_thru).cut(pir_seat)

# (C) TSOP38438 IR Receiver Window: centered at (14.04, 54.0), 8.0 x 7.0 mm
ir_win = rounded_box(14.04 - 4.0, 54.0 - 3.5, 8.0, 7.0, -1.0, Z_BEZEL + 2.0, 1.5)
front_shell = front_shell.cut(ir_win)

# (D) Mode Tactile Switch Opening: centered at (13.75, 33.75), Ø6.5 mm
sw_hole = Part.makeCylinder(3.25, Z_BEZEL + 2.0, V(13.75, 33.75, -1.0))
front_shell = front_shell.cut(sw_hole)

# Clean up redundant coplanar edges
front_shell = front_shell.removeSplitter()

# ==========================================================
# 2. REAR BODY (Battery Bay + Solar Pocket + Sidewall Handle & Hook)
# ==========================================================
rear_outer = rounded_box(OUT_X0, OUT_Y0, OUT_W, OUT_H, Z_SPLIT, Z_TOTAL - Z_SPLIT, CORNER_R)

# Mating tongue extending forward into front_shell lip groove (Z = 10.6 .. 12.0, 0.2mm radial clearance)
tongue_outer = rounded_box(OUT_X0 + 1.35, OUT_Y0 + 1.35, OUT_W - 2.7, OUT_H - 2.7, Z_SPLIT - 1.4, 1.5, max(1.0, CORNER_R - 1.35))
tongue_inner = rounded_box(in_x0, in_y0, in_w, in_h, Z_SPLIT - 2.0, 3.0, max(1.0, CORNER_R - WALL_XY))
tongue = tongue_outer.cut(tongue_inner)
rear_body = rear_outer.fuse(tongue)

# Hollow out 1S 18650 Battery Bay (Z = 14.0 .. 35.0)
batt_z0 = Z_SPLIT + Z_PART        # 14.0 mm
batt_z1 = batt_z0 + Z_BATT_BAY    # 35.0 mm
batt_cavity = rounded_box(in_x0, in_y0, in_w, in_h, batt_z0, Z_BATT_BAY, max(1.0, CORNER_R - WALL_XY))
rear_body = rear_body.cut(batt_cavity)

# Recessed Solar Panel Pocket on Rear/Top Outer Face (Z = 37.0 .. 39.5, 100.5 x 60.5 mm)
solar_w = 100.5
solar_h = 60.5
solar_x0 = (PCB_W - solar_w) / 2.0
solar_y0 = (PCB_H - solar_h) / 2.0
solar_z0 = Z_TOTAL - Z_SOLAR_PKT  # 37.0 mm
solar_pocket = rounded_box(solar_x0, solar_y0, solar_w, solar_h, solar_z0, Z_SOLAR_PKT + 1.0, 2.0)
rear_body = rear_body.cut(solar_pocket)

# Wire pass-through slots:
# 1) Between PCB bay and Battery bay (through internal partition Z=12..14, near J2/J1)
wire_slot_pcb = rounded_box(42.0, 46.0, 16.0, 6.0, Z_SPLIT - 0.5, Z_PART + 1.0, 2.0)
# 2) Between Solar Panel pocket and Battery bay (through rear backing Z=35..37, centered)
wire_slot_solar = rounded_box(43.0, 27.0, 14.0, 6.0, batt_z1 - 0.5, Z_REAR_BACK + 1.0, 2.0)
rear_body = rear_body.cut(wire_slot_pcb).cut(wire_slot_solar)

# Molded 1S 18650 Battery Cradle Ribs inside Battery Bay (holds Ø18.5 x 65.5mm cell centered at X=50, Y=30, Z=24.5)
batt_cx = 50.0
batt_cy = 30.0
batt_cz = batt_z0 + Z_BATT_BAY / 2.0  # 24.5 mm
batt_r = 9.4  # 18.8 mm dia clearance for 18.5 mm cell
batt_len = 66.0

# Two cradle saddles at X = 26 and X = 74, plus end stops at X = 15..17 and X = 83..85
for sx in (26.0, 74.0):
    saddle = Part.makeBox(4.0, 24.0, 14.0, V(sx - 2.0, batt_cy - 12.0, batt_z0))
    cell_cut = Part.makeCylinder(batt_r, 8.0, V(sx - 4.0, batt_cy, batt_cz), V(1, 0, 0))
    saddle = saddle.cut(cell_cut)
    rear_body = rear_body.fuse(saddle)

for ex in (14.5, 83.5):
    end_stop = Part.makeBox(2.0, 14.0, 16.0, V(ex, batt_cy - 7.0, batt_z0))
    rear_body = rear_body.fuse(end_stop)

# 4x Rear assembly screw holes (M3 through-holes + counterbores at PCB corner bosses)
for (hx, hy) in PCB_HOLES:
    # Support column inside battery bay corners so M3 screws pull clamshell tight
    col = Part.makeCylinder(3.2, Z_TOTAL - Z_SPLIT - Z_SOLAR_PKT, V(hx, hy, Z_SPLIT))
    rear_body = rear_body.fuse(col)
    thru = Part.makeCylinder(1.65, Z_TOTAL - Z_SPLIT + 1.0, V(hx, hy, Z_SPLIT - 0.5))
    cbore = Part.makeCylinder(3.0, 3.0, V(hx, hy, solar_z0 - 2.0))
    rear_body = rear_body.cut(thru).cut(cbore)

# ==========================================================
# 3. INTEGRATED SIDEWALL HANDLE + HANGING HOOK (Top Edge Y < -4.0)
# ==========================================================
# Ergonomic bridge handle extending along -Y from top sidewall (Y = -4.0 to Y = -40.0)
# Centered at X = 50.0, Z = 19.0 .. 29.0 (10 mm thick structural arm)
h_z0 = 19.0
h_dz = 10.0
handle_outer = rounded_box(22.0, -40.0, 56.0, 38.0, h_z0, h_dz, 6.0)
handle_grip_hole = rounded_box(32.0, -30.0, 36.0, 18.0, h_z0 - 1.0, h_dz + 2.0, 4.0)
handle = handle_outer.cut(handle_grip_hole)

# Reinforcing gusset ribs tying left & right handle arms into the rear body sidewall
for gx in (22.0, 72.0):
    gusset = Part.makeBox(6.0, 10.0, 18.0, V(gx, -12.0, h_z0 - 4.0))
    handle = handle.fuse(gusset)

# Sidewall Hook + Keyhole Mount at Handle Apex (X = 40..60, Y = -40 .. -56)
# (1) Flat mounting tab extending from Y = -38 to Y = -56, Z = 19..25 (6mm thick)
hook_tab = rounded_box(39.0, -56.0, 22.0, 20.0, h_z0, 6.0, 4.0)

# (2) Rearward J-Hook arm for hanging on a sidewall rail/bracket:
#     Bridges backward along +Z (Z = 25..39.5) at Y = -56..-50 (6mm thick),
#     then turns downward (+Y, Y = -56..-44) at Z = 33.5..39.5 (6mm lip) -> leaves 8.5mm open throat!
hook_bridge = rounded_box(42.0, -56.0, 16.0, 6.0, h_z0 + 5.0, Z_TOTAL - (h_z0 + 5.0), 2.0)
hook_lip = rounded_box(42.0, -56.0, 16.0, 14.0, Z_TOTAL - 5.5, 5.5, 2.0)

# (3) Keyhole wall-screw slot in the flat mounting tab (so it also mounts on a single sidewall screw!)
kh_head = Part.makeCylinder(5.0, 10.0, V(50.0, -45.0, h_z0 - 2.0))
kh_shank_cyl = Part.makeCylinder(2.75, 10.0, V(50.0, -51.5, h_z0 - 2.0))
kh_slot = Part.makeBox(5.5, 6.5, 10.0, V(50.0 - 2.75, -51.5, h_z0 - 2.0))
keyhole = kh_head.fuse(kh_shank_cyl).fuse(kh_slot)

hook_assy = hook_tab.fuse(hook_bridge).fuse(hook_lip).cut(keyhole)
rear_body = rear_body.fuse(handle).fuse(hook_assy).removeSplitter()

# ==========================================================
# 4. REFERENCE INTERNAL MODULE BODIES (For Visual Verification)
# ==========================================================
pcb_dummy = Part.makeBox(PCB_W, PCB_H, PCB_T, V(0.0, 0.0, pcb_z_front))
batt_dummy = Part.makeCylinder(9.25, 65.0, V(batt_cx - 32.5, batt_cy, batt_cz), V(1, 0, 0))
solar_dummy = Part.makeBox(100.0, 60.0, 2.3, V(0.0, 0.0, solar_z0 + 0.1))

# ==========================================================
# 5. VALIDATE & SAVE FCStd, STEP, AND STL FILES
# ==========================================================
print("=== GEOMETRY VERIFICATION ===")
for name, shp in [("Front_Shell", front_shell), ("Rear_Body_With_Handle", rear_body)]:
    bb = shp.BoundBox
    print(f"{name}: valid={shp.isValid()}, solids={len(shp.Solids)}, vol={shp.Volume:.1f} mm^3, "
          f"bbox=({bb.XMin:.1f}..{bb.XMax:.1f}, {bb.YMin:.1f}..{bb.YMax:.1f}, {bb.ZMin:.1f}..{bb.ZMax:.1f})")

doc = FreeCAD.newDocument("SolarStreetLampEnclosure")

obj_front = doc.addObject("Part::Feature", "Front_Shell")
obj_front.Shape = front_shell

obj_rear = doc.addObject("Part::Feature", "Rear_Body_With_Handle")
obj_rear.Shape = rear_body

obj_pcb = doc.addObject("Part::Feature", "Ref_PCB_100x60")
obj_pcb.Shape = pcb_dummy

obj_batt = doc.addObject("Part::Feature", "Ref_Battery_18650")
obj_batt.Shape = batt_dummy

obj_solar = doc.addObject("Part::Feature", "Ref_Solar_Panel_100x60")
obj_solar.Shape = solar_dummy

doc.recompute()

fcstd_path = os.path.join(OUT_DIR, "solar_street_lamp_enclosure.FCStd")
step_path = os.path.join(OUT_DIR, "solar_street_lamp_enclosure.step")
front_stl = os.path.join(OUT_DIR, "front_shell.stl")
rear_stl = os.path.join(OUT_DIR, "rear_body_with_handle.stl")

doc.saveAs(fcstd_path)
Part.export([obj_front, obj_rear, obj_pcb, obj_batt, obj_solar], step_path)
Mesh.export([obj_front], front_stl)
Mesh.export([obj_rear], rear_stl)

print("Saved:")
print("  FCStd:", fcstd_path)
print("  STEP :", step_path)
print("  STL 1:", front_stl)
print("  STL 2:", rear_stl)
