"""Black box around the project, approved by Caleb 2026-12-22 (file names keep "proposed_"): python3 -I cad/riser_cut.py   (run cad/build.py first)
Front = three press-fit panels (3 mm acrylic taped to printed pin plates and pads), sides = one piece each. No screws in any outside face.
The acrylic is solid black (Caleb, 2026-12-23, replaces clear acrylic painted from behind). The middle front has a hole for the whole screen glass, which sits level with the front. The screen stays on the frame.
Writes cut/proposed_*.dxf (mm, no kerf), the proposed_*.stl files in print/ and cad/skin_proposed.sculta. Frame and mock-up files are not touched."""
import math, pathlib, re, subprocess
D = pathlib.Path(__file__).resolve().parent
BOT, TOP = -105, 57          # sides: 1 mm above the shelf, level with the top plate
BOTF = -104                  # fronts: 161 high, 2 mm above the shelf, because the shop saws to +/-1.6 mm
YF, YB = -30, -26            # skin front face, pin plate front face (1 mm tape between)
XL, XR = -13, 1861           # outside faces of the side pieces
SEAMS = (445.5, 1373.5)      # on blocks 2 and 4. All fronts and both sides fit one 24 x 48 in sheet
SX, SZ = float(re.search(r"^SCREEN = ([\d.]+)", (D / "build.py").read_text(), re.M)[1]), -23.5   # middle of the song screen, halfway up the front
GAP = (SX - 121.5, SX + 121.5)                      # no plates or pads here, the screen fills it
GW, GH, GC, GR = 119.5, 73.5, 1, 2   # half size of the 239 x 147 glass, gap round it, corner radius of the hole
WIN = (SX - GW - GC, SX + GW + GC, SZ - GH - GC, SZ + GH + GC)   # hole in the middle front
rect = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]
PIN = [(x, z) for x in (10, 434.5, 456.5, 1362.5, 1384.5, 1838) for z in (-25, -80)]
# Printed instead of MDF backing: six pin plates behind the panel ends, and eight pads that rest on the edges of the base tiles
PLATE = [(-9, 31), (404.5, 444.5), (446.5, 486.5), (1332.5, 1372.5), (1374.5, 1414.5), (1817, 1857)]
PADS = [(x - 12.5, x + 12.5) for x in (160, 280, 600, 720, 1130, 1250, 1560, 1690)]
P = {"skin_left": (rect(XL, SEAMS[0] - .5, BOTF, TOP), []), "skin_mid": (rect(SEAMS[0] + .5, SEAMS[1] - .5, BOTF, TOP), []), "skin_right": (rect(SEAMS[1] + .5, XR, BOTF, TOP), []),
     "skin_side": ([(-26.5, BOT), (120, BOT), (120, TOP), (86, TOP), (86, 381), (0, 381), (0, TOP), (-26.5, TOP)], [])}
for i, (a, b) in enumerate(PLATE): P[f"pin_plate_{i+1}"] = (rect(a, b, -104, 56), [(x, z, 4.1) for x, z in PIN if a < x < b])
for i, (a, b) in enumerate(PADS): P[f"panel_pad_{i+1}"] = (rect(a, b, 1, 56), [])
HOLE = {"skin_mid": [(cx + GR * math.cos(math.radians(a)), cz + GR * math.sin(math.radians(a))) for cx, cz, a0 in ((WIN[1] - GR, WIN[3] - GR, 0), (WIN[0] + GR, WIN[3] - GR, 90), (WIN[0] + GR, WIN[2] + GR, 180), (WIN[1] - GR, WIN[2] + GR, 270)) for a in range(a0, a0 + 91, 15)]}
BACKN = [n for n in P if n[:4] in ("pin_", "pane")]
def dxf(name, items, lim=609.6):
    o = ["0","SECTION","2","HEADER","9","$ACADVER","1","AC1009","9","$INSUNITS","70","4","0","ENDSEC","0","SECTION","2","ENTITIES"]; f = lambda v: f"{v:.4f}"; y0 = 8; X = x0 = 0; W = lambda n: max(p[0] for p in P[n][0]) - min(p[0] for p in P[n][0])
    for n, rot, *side in items:   # a third value puts the piece to the right of the one before
        q, H = P[n]; x0 = x0 + W(last) + 4 if side else 0; y0 -= (max(p[1] for p in q) - min(p[1] for p in q) + 4) if side else 0; last = n; q = [(v, u) if rot else (u, v) for u, v in q]; H = [(v, u, r) if rot else (u, v, r) for u, v, r in H]
        mx, my = min(p[0] for p in q), min(p[1] for p in q); t = lambda u, v: (u - mx + 8 + x0, v - my + y0); X = max(X, max(p[0] for p in q) - mx + 16 + x0)
        for p, r in zip(q, q[1:] + q[:1]): p, r = t(*p), t(*r); o += ["0","LINE","8","CUT","10",f(p[0]),"20",f(p[1]),"11",f(r[0]),"21",f(r[1])]
        h = [(v, u) if rot else (u, v) for u, v in HOLE.get(n, [])]
        for p, r in zip(h, h[1:] + h[:1]): p, r = t(*p), t(*r); o += ["0","LINE","8","CUT","10",f(p[0]),"20",f(p[1]),"11",f(r[0]),"21",f(r[1])]
        for u, v, r in H: x, y = t(u, v); o += ["0","CIRCLE","8","CUT","10",f(x),"20",f(y),"40",f(r)]
        y0 += max(p[1] for p in q) - my + 4
    (D / "cut" / (name + ".dxf")).write_text("\n".join(o + ["0","ENDSEC","0","EOF"]) + "\n"); print(f"{name}: {len(items)} pieces, needs {X:.0f} x {y0+4:.0f} mm"); assert not lim or max(X, y0 + 4) <= lim
dxf("proposed_skin_sides", [("skin_side", 1), ("skin_side", 1)])   # laser
dxf("proposed_skin_fronts", [("skin_mid", 0), ("skin_left", 0), ("skin_right", 0, 1)], None)   # straight saw cuts, plus the screen hole in skin_mid
m = lambda n, c, r: f' | mat("{n}", color={c}, roughness={r})\n'
AC, MD = ("(0.01, 0.01, 0.01)", .05), ("(0.07, 0.07, 0.08)", .6)
# extrude2d works in x, y and extrudes along z, so stand the shapes up by rotating about x
def front(n, y0, y1, c):
    q, H = P[n]; s = f"{n} = extrude2d([{', '.join(f'({u}, {v})' for u, v in q)}], 0, {y1 - y0}) | rot(90, 0, 0) | move(0, {y1}, 0)"
    if H: s += f" | cut(cyl(4.1, 20, axis=y), at=[{', '.join(f'({x}, {(y0+y1)/2}, {z})' for x, z, r in H)}])"
    if n in HOLE: s += f" | cut(extrude2d([{', '.join(f'({u:.3f}, {v:.3f})' for u, v in HOLE[n])}], 0, 20) | rot(90, 0, 0) | move(0, {y1 + 8}, 0))"
    return s + m(n, *c)
o = "# Approved by Caleb 2026-12-22, written by riser_cut.py. Tape (1 mm) is not drawn.\n" + front("skin_left", YF, YF + 3, AC) + front("skin_mid", YF, YF + 3, AC) + front("skin_right", YF, YF + 3, AC)
for n in BACKN: o += front(n, YB, YB + 6, MD)
q = P["skin_side"][0]
for s, x in (("left", XL), ("right", XR - 3)):
    o += f"skin_side_{s} = extrude2d([{', '.join(f'({u}, {v})' for u, v in q)}], 0, 3) | rot(90, 0, 0) | rot(0, 0, 90) | move({x}, 0, 0)" + m(f"skin_side_{s}", *AC)
pin = "cyl(4, 27.8, axis=y, at=({x}, -12.1, {z})) | add(cyl(10, 0.8, axis=y, at=({x}, -26.4, {z}))) | cut(box(1.2, 24, 12, at=({x}, -6, {z})))"
o += "panel_pins = " + pin.format(x=PIN[0][0], z=PIN[0][1]) + "".join(f" | add({pin.format(x=x, z=z)})" for x, z in PIN[1:]) + m("panel_pins", "(0.9, 0.6, 0.2)", .6)
# Foam tape, 1 mm. The strips on the pin plates miss the pin heads. Boxes are x0, x1, y0, y1, z0, z1.
TP = {"tape_front": [(a + 2, b - 2, YF + 3, YB, z0, z1) for a, b in PLATE for z0, z1 in ((-103, -91), (-69, -36), (-14, 54))] + [(a + 1, b - 1, YF + 3, YB, 3, 54) for a, b in PADS],
      "tape_side_block": [(x, x + 1, y, y + 25, -95, -10) for x in (-10, 1857) for y in (0, 75)],
      "tape_side_upright": [(x, x + 1, 30.5, 55.5, z - 12.5, z + 12.5) for x in (-10, 1857) for z in (28, 150, 360)]}
bx = lambda q: f"box({q[1]-q[0]}, {q[3]-q[2]}, {q[5]-q[4]}, at=({(q[0]+q[1])/2}, {(q[2]+q[3])/2}, {(q[4]+q[5])/2}))"
for n, B in TP.items(): o += f"{n} = {bx(B[0])}" + "".join(f" | add({bx(q)})" for q in B[1:]) + m(n, "(0.85, 0.85, 0.3)", .8)
# SONG SCREEN, Waveshare 10.1-DSI-TOUCH-A, circuit board at the left end. Sizes from the maker's STEP model, plugs assumed. All of it stays on the frame.
box6 = lambda *q: bx([float(v) for v in q]); join = lambda L: L[0] + "".join(f" | add({q})" for q in L[1:])
hole = lambda L: "".join(f" | cut({q})" for q in L)
cy = lambda r, x, z, y0, y1: f"cyl({r}, {y1 - y0}, axis=y, at=({x}, {(y0 + y1) / 2}, {z}))"
Y0 = YF                      # glass front, level with the acrylic front
YS = Y0 + 10.8               # back ends of its standoffs
SO = [(SX + x, SZ + s * z) for x, z in ((-41.8, 24.5), (16.2, 24.5), (-111.8, 66.5), (106.3, 66.5)) for s in (-1, 1)]
o += "screen_picture = " + box6(SX - 108.3, SX + 108.3, Y0 - .06, Y0 - .01, SZ - 67.7, SZ + 67.7) + m("screen_picture", "(0.05, 0.2, 0.5)", .3)
o += "screen_panel = " + join([box6(SX - 119.5, SX + 119.5, Y0, Y0 + 1.2, SZ - 73.5, SZ + 73.5), box6(SX - 114.9, SX + 114.9, Y0 + 1.1, Y0 + 6.6, SZ - 72, SZ + 72), box6(SX - 109.4, SX - 66, Y0 + 6.5, Y0 + 9.3, SZ - 36.6, SZ + 36.6)]
    + [box6(SX - 91, SX + 91, Y0 + 6.5, Y0 + 8.3, SZ + s * 58.8 - 1.8, SZ + s * 58.8 + 1.8) for s in (-1, 1)] + [cy(2.5, x, z, Y0 + 6.5, YS) for x, z in SO]) + m("screen_panel", "(0.35, 0.35, 0.37)", .5)
px, zr, zp = SX - 72.5, SZ + 19.5, SZ - 24.5   # plug centers: x, ribbon height, power height
o += "screen_plugs = " + join([box6(px - 6, px + 6, Y0 + 9.4, YS + 2.2, z - h, z + h) for z, h in ((zr, 8), (zp, 5))]) + m("screen_plugs", "(0.85, 0.85, 0.8)", .5)
# Holder in two parts. The bracket is screwed to block 3. The plate is screwed to four lower standoffs of the screen, stands in the bracket's trough
# and is held upright by two magnets on the heads of the bracket's top screws. To take the screen off: tip its top forward, then lift.
BX = 909.5
br = join([box6(BX - 18.5, BX + 18.5, -8, -5, -102, -14), box6(BX - 15, BX + 15, YS + 4.2, -7.9, -33, -17), box6(BX - 24.5, BX + 24.5, YS - 2.9, -5, -102, -98.2), box6(BX - 24.5, BX + 24.5, YS - 2.9, YS - .4, -98.3, -93), box6(BX - 24.5, BX + 24.5, YS + 4.3, -5, -98.3, -94)])
csk = lambda x, z, y: f"cyl(2.2, 30, axis=y, at=({x}, {y}, {z})) | add(cone(4.3, 2.1, 2.4) | rot(-90, 0, 0) | move({x}, {y + 1.18}, {z}))"
br += hole([csk(BX - 7.5, -25, YS + 4.2), csk(BX + 7.5, -25, YS + 4.2), csk(BX, -70, -8)])
pl = join([box6(SX - 47, SX + 22, YS, YS + 4, SZ - 74, -14), box6(SX - 118, SX + 112.5, YS, YS + 4, SZ - 74, SZ - 61)])
slot = lambda x, z, y0, y1: box6(x - 1.6, x + 1.6, y0, y1, z - 2.6, z + 2.6)   # 1 mm up and down. Sideways the plate slides in the trough
pl += hole([slot(x, z, YS - 1, YS + 5) for x, z in SO if z < SZ] + [cy(5.1, BX + s * 7.5, -25, YS + 1, YS + 5) for s in (-1, 1)])
# Helper plate, on the left face of block 3. Slots 3.2 wide take the ESP32-P4-ETH or another small board with M2.5 or M3 screws and nuts.
hp = join([box6(SX - 127.5, BX - 19.1, 11.4, 14.4, -86, -46), box6(BX - 22.2, BX - 19.1, 11.4, 45, -86, -46)])
hp += hole([box6(SX - 122 + 25 * i, SX - 101 + 25 * i, 10, 16, z - 1.6, z + 1.6) for i in range(3) for z in (-81, -73, -65, -57, -50)] + [f"cyl(2.2, 10, axis=x, at=({BX - 20}, 33, {z}))" for z in (-76, -56)])
o += "screen_bracket = " + br + m("screen_bracket", "(0.13, 0.13, 0.15)", .75) + "screen_plate = " + pl + m("screen_plate", "(0.25, 0.25, 0.28)", .75) + "helper_plate = " + hp + m("helper_plate", "(0.13, 0.13, 0.15)", .75)
o += "screen_magnets = " + join([cy(5, BX + s * 7.5, -25, YS + 1.02, YS + 4) for s in (-1, 1)]) + m("screen_magnets", "(0.8, 0.8, 0.82)", .3)
o += "screen_helper = " + box6(SX - 126.5, SX - 48.5, -13.5, 11.3, -75, -54) + m("screen_helper", "(0.1, 0.4, 0.2)", .6)
# Cables. Ribbon: one soft 45 degree fold before the middle standoff, then down to the helper. Drawn as flat blocks.
rx = px + 18.5
o += "screen_ribbon = " + join([box6(px + 6.1, rx + 6, Y0 + 9.5, YS + 2.4, zr - 6, zr + 6), box6(rx - 6, rx + 6, YS - .2, YS + 1, -53.9, zr)]) + m("screen_ribbon", "(0.9, 0.9, 0.95)", .5)
CAB, W5 = {}, {}
CAB["screen_data"] = (1.5, [(1008.5, 69, 23.3), (1008.5, 69, 27), (1008.5, 79, 27), (1008.5, 80, 18.5), (990, 79.5, 18.5), (979, 82, 22), (971.5, 89, 22), (971.5, 91, 14), (971.5, 91, -12), (958, 40, -11), (938, -5, -9.5), (928, -7, -9.5), (890, -7, -9.5), (884, 2, -20), (877, 4, -52)])
for n, d in (("screen_5v", 0), ("screen_gnd", 1)):   # 18 AWG pair from the supply box, twisted in real life
    k = 15.6 * d
    CAB[n] = (1.2, [(421.2, 132.2 + k, -56), (427, 132.2 + k, -54), (448, 132.2 + k, -27), (470, 130 + 3.2 * d, -24), (500, 118 + 3.2 * d, -22), (700, -6.4 + 3.2 * d, -22), (728, -6.4 + 3.2 * d, -102.3), (742, -6.4 + 3.2 * d, -102.3)])
    CAB[n + "_b"] = (1.2, [(780.2, -6.4 + 3.2 * d, -102.3), (793, -6.4 + 3.2 * d, -102.3), (806, -6.4 + 3.2 * d, -90), (876, -6.4 + 3.2 * d, -88), (882, -3 + 2.8 * d, -80), (882, -3 + 2.8 * d, -53), (874, -7.6 + 2.6 * d, -49.5 + 2.6 * d), (px + 6.1, YS + 2.6 + 1.2 * d, zp - 1.3 + 2.6 * d)])
ln = lambda q: sum(sum((a - b) ** 2 for a, b in zip(u, v)) ** .5 for u, v in zip(q, q[1:]))
for n, (r, q) in CAB.items(): o += f"{n} = tube([{', '.join(map(str, q))}], r={r})" + m(n, {"screen_data": "(0.1, 0.55, 0.5)", "screen_5v": "(0.75, 0.1, 0.1)", "screen_5v_b": "(0.75, 0.1, 0.1)"}.get(n, "(0.04, 0.04, 0.04)"), .6)
o += "screen_power_plug = " + box6(742.1, 780.1, -12.7, 2.7, -105.8, -98.8) + m("screen_power_plug", "(0.9, 0.9, 0.86)", .6)
print("screen cables, no slack: " + ", ".join(f"{n[7:]} {ln(q):.0f} mm" for n, (_, q) in CAB.items()))
print(f"screen hole {WIN[1] - WIN[0]:.0f} x {WIN[3] - WIN[2]:.0f} mm, corner radius {GR}, seen from the front, from the lower left corner of the middle panel: {WIN[0] - SEAMS[0] - .5:.1f} to {WIN[1] - SEAMS[0] - .5:.1f} across, {WIN[2] - BOTF:.1f} to {WIN[3] - BOTF:.1f} up")
(D / "skin_proposed.sculta").write_text(o.replace("Tape (1 mm) is not drawn.", "Tape is 1 mm foam."))
r = subprocess.run(["sculta", "eval", "--strict", "--out", str(D / "print/proposed_panel_pin.stl")], input='units("mm")\npin = ' + pin.format(x=0, z=0) + " | rot(-90, 0, 0) | align_z0(0)\n", text=True, capture_output=True); assert not r.returncode, r.stdout + r.stderr
for n, e, turn in (("screen_bracket", br, "rot(-90, 0, 0)"), ("screen_plate", pl, "rot(90, 0, 0)"), ("helper_plate", hp, "rot(90, 0, 0)")):   # printed flat
    r = subprocess.run(["sculta", "eval", "--strict", "--out", str(D / f"print/proposed_{n}.stl")], input=f'units("mm")\npart = {e} | {turn} | align_z0(0)\n', text=True, capture_output=True); assert not r.returncode, r.stdout + r.stderr
    print(n, re.search(r"size=\[[^\]]+\]", r.stdout)[0])

for n, (a, b), h in (("pin_plate_left", PLATE[0], 1), ("pin_plate_a", PLATE[1], 1), ("pin_plate_b", PLATE[2], 1), ("pin_plate_right", PLATE[5], 1), ("panel_pad", PADS[0], 0)):
    q = f"box({b - a}, {160 if h else 55}, 6)" + ("".join(f" | cut(cyl(4.1, 20, at=({x - (a + b) / 2}, {z + 24}, 0)))" for x, z in PIN if a < x < b) if h else "")
    r = subprocess.run(["sculta", "eval", "--strict", "--out", str(D / f"print/{n}.stl")], input=f'units("mm")\npart = {q} | align_z0(0)\n', text=True, capture_output=True); assert not r.returncode, r.stdout + r.stderr
r = subprocess.run(["sculta", "eval", "--strict", "--out", str(D / "print/wall_joiner.stl")], input='units("mm")\npart = box(20, 10, 7) | cut(box(30, 6.1, 5.5, at=(0, 0, 1.6))) | align_z0(0)\n', text=True, capture_output=True); assert not r.returncode, r.stdout + r.stderr
