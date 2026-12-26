from pathlib import Path

import build123d as bd

HERE = Path(__file__).resolve().parent

UP = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)

CAV = (22.0, 17.0, 20.0)
POD = (40.0, 34.0)
FLOOR = 3.0
BODY_H = FLOOR + CAV[2]
LID_T = 4.0
SCREW = [(sx * 16.5, sy * 13.5) for sx in (-1, 1) for sy in (-1, 1)]
GROOVE_W, GROOVE_D, GROOVE_OFF = 2.0, 1.5, 1.2
TUBE_ID = 4.0
BARB_X, WELL_X = 8.0, -7.0
WIRE_HOLE, WELL_D, WELL_H = 6.5, 14.0, 4.0

def coloured(part, colour):
    part.color = colour
    return part

def pod_body_shape():
    body = bd.Box(*POD, BODY_H, align=UP)
    body -= bd.Pos(0, 0, FLOOR) * bd.Box(*CAV, align=UP)
    gx, gy = CAV[0] / 2 + GROOVE_OFF, CAV[1] / 2 + GROOVE_OFF
    ring = bd.Box(2 * (gx + GROOVE_W), 2 * (gy + GROOVE_W), GROOVE_D, align=UP) - bd.Box(2 * gx, 2 * gy, GROOVE_D, align=UP)
    body -= bd.Pos(0, 0, BODY_H - GROOVE_D) * ring
    for x, y in SCREW:
        body -= bd.Pos(x, y, BODY_H - 12) * bd.Cylinder(1.25, 12, align=UP)
    return body

def barb():
    r = TUBE_ID / 2
    parts = [bd.Cylinder(4.0, 2.0, align=UP)]
    parts.append(bd.Pos(0, 0, 2) * bd.Cylinder(r - 0.1, 3.0, align=UP))
    z = 5.0
    for _ in range(2):
        parts.append(bd.Pos(0, 0, z) * bd.Cone(r + 0.5, r - 0.2, 3.5, align=UP))
        z += 3.5
    b = parts[0]
    for p in parts[1:]:
        b += p
    return b - bd.Cylinder(1.0, z, align=UP)

def pod_lid_shape():
    lid = bd.Box(*POD, LID_T, align=UP)
    for x, y in SCREW:
        lid -= bd.Pos(x, y, 0) * bd.Cylinder(1.7, LID_T, align=UP)
        lid -= bd.Pos(x, y, LID_T - 1.5) * bd.Cylinder(3.25, 1.5, align=UP)
    lid += bd.Pos(BARB_X, 0, LID_T) * barb()
    lid -= bd.Pos(BARB_X, 0, 0) * bd.Cylinder(1.0, LID_T, align=UP)
    well = bd.Cylinder(WELL_D / 2, WELL_H, align=UP) - bd.Cylinder(WELL_D / 2 - 1.6, WELL_H, align=UP)
    lid += bd.Pos(WELL_X, 0, LID_T) * well
    lid -= bd.Pos(WELL_X, 0, 0) * bd.Cylinder(WIRE_HOLE / 2, LID_T, align=UP)
    return lid

def sensor_pod_body():
    return coloured(pod_body_shape(), "#3b6ea5")

def sensor_pod_lid():
    return coloured(pod_lid_shape(), "#6fa0d8")

IN = (100.0, 56.0, 32.0)
WALL, BASE = 2.4, 2.4
OUT = (IN[0] + 2 * WALL, IN[1] + 2 * WALL)
BOSS = [(sx * 46.0, sy * 24.0) for sx in (-1, 1) for sy in (-1, 1)]
NANO = (43.2, 18.6, 1.6)
NANO_X0, NANO_Z = -47.0, 18.0
POD_X = 22.0
FIT = 0.4

def box_shape():
    box = bd.Pos(0, 0, -BASE) * bd.Box(*OUT, IN[2] + BASE, align=UP)
    box -= bd.Box(*IN, align=UP)
    for x, y in BOSS:
        box += bd.Pos(x, y, 0) * bd.Cylinder(4.0, IN[2], align=UP)
        box -= bd.Pos(x, y, IN[2] - 10) * bd.Cylinder(1.25, 10, align=UP)
    for x in (NANO_X0, NANO_X0 + NANO[0] - 1.8):
        box += bd.Pos(x + 0.9, 0, 0) * bd.Box(1.8, NANO[1] + 4.0, NANO_Z, align=UP)
        for sy in (-1, 1):
            box += bd.Pos(x + 0.9, sy * (NANO[1] / 2 + FIT + 1.0), NANO_Z) * bd.Box(1.8, 2.0, 4.0, align=UP)
    box -= bd.Pos(-OUT[0] / 2, 0, NANO_Z - 2) * bd.Box(2 * WALL + 2, 12.0, IN[2], align=UP)
    box -= bd.Pos(-25.0, OUT[1] / 2, IN[2] - 5) * bd.Box(10.0, 2 * WALL + 2, 5.0, align=UP)
    px, py = POD[0] / 2 + FIT, POD[1] / 2 + FIT
    rim = bd.Box(2 * (px + 1.6), 2 * (py + 1.6), 6.0, align=UP) - bd.Box(2 * px, 2 * py, 6.0, align=UP)
    box += bd.Pos(POD_X, 0, 0) * rim
    tab = bd.Pos(-OUT[0] / 2 - 9.0, 0, -BASE) * bd.Box(18.0, 22.0, 3.0, align=UP)
    for sy in (-1, 1):
        tab -= bd.Pos(-OUT[0] / 2 - 9.0, sy * 7.0, -BASE) * bd.Box(2.5, 4.5, 3.0, align=UP)
    return box + tab

def box_lid_shape():
    lid = bd.Box(*OUT, WALL, align=UP)
    for x, y in BOSS:
        lid -= bd.Pos(x, y, 0) * bd.Cylinder(1.7, WALL, align=UP)
    lid -= bd.Pos(POD_X + BARB_X, 0, 0) * bd.Cylinder(6.0, WALL, align=UP)
    return lid

def enclosure_box():
    return coloured(box_shape(), "#444a52")

def enclosure_lid():
    return coloured(box_lid_shape(), "#8a929c")

def nano_dummy():
    n = bd.Pos(NANO_X0 + NANO[0] / 2, 0, NANO_Z) * bd.Box(*NANO, align=UP)
    n += bd.Pos(NANO_X0 + 3.5, 0, NANO_Z + NANO[2]) * bd.Box(9.0, 7.7, 3.9, align=UP)
    n.label, n.color = "arduino_nano (reference)", "#1f6fb2"
    return n

def bmp_dummy():
    b = bd.Pos(POD_X, 0, FLOOR) * bd.Box(15.0, 11.5, 1.6, align=UP)
    b.label, b.color = "bmp280 (reference)", "#7a3fa0"
    return b

def rig_electronics():
    box = enclosure_box(); box.label = "enclosure_box"
    pb = bd.Pos(POD_X, 0, 0) * sensor_pod_body(); pb.label = "pod_body"
    pl = bd.Pos(POD_X, 0, BODY_H) * sensor_pod_lid(); pl.label = "pod_lid"
    lid = bd.Pos(0, 0, IN[2] + 12) * enclosure_lid(); lid.label = "enclosure_lid (lifted 12 mm)"
    return bd.Compound([box, pb, pl, lid, nano_dummy(), bmp_dummy()])

if __name__ == "__main__":
    for part in (sensor_pod_body, sensor_pod_lid, enclosure_box, enclosure_lid, rig_electronics):
        shape = part()
        bd.export_step(shape, str(HERE / f"{part.__name__}.step"))
        print(f"{part.__name__:16s} {shape.volume / 1000:6.1f} cm3")
