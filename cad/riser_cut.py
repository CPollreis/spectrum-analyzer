"""Black acrylic box around the project, approved by Caleb 2026-12-22 (file names keep "proposed_"): python3 -I cad/riser_cut.py
Front = two press-fit panels (3 mm acrylic taped to 6 mm MDF backing), sides = one piece each. No screws in any outside face.
Writes cut/proposed_*.dxf (mm, no kerf), print/proposed_panel_pin.stl and cad/skin_proposed.sculta. Frame and mock-up files are not touched."""
import pathlib, subprocess
D = pathlib.Path(__file__).resolve().parent
BOT, TOP = -105, 57          # sides: 1 mm above the shelf, level with the top plate
BOTF = -104                  # fronts: 161 high, 2 mm above the shelf, because the shop saws to +/-1.6 mm
YF, YB = -30, -26            # skin front face, backing front face (1 mm tape between skin and backing)
XL, XR = -13, 1861           # outside faces of the side pieces
SEAM = 909.5                 # the only seam in the front, on block 3. Both fronts and both sides fit one 24 x 48 in sheet
rect = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]
def back(a, b, grips, notch=None):   # backing board seen from the front, x and z. Finger grips are cut into the top edge.
    q = [(a, -104)]
    if notch: q += [(notch[0], -104), (notch[0], -20), (notch[1], -20), (notch[1], -104)]
    q += [(b, -104), (b, 56)]
    for g in sorted(grips, reverse=True): q += [(g + 25, 56), (g + 25, 38), (g - 25, 38), (g - 25, 56)]
    return q + [(a, 56)]
PIN = [(10, -25), (10, -80), (437, -52), (456.5, -80), (898.5, -25), (898.5, -80), (920.5, -25), (920.5, -80), (1362.5, -80), (1382, -52), (1838, -25), (1838, -80)]
J = [-9, 445.5, SEAM, 1373.5, 1857]
P = {"skin_left": (rect(XL, SEAM - .5, BOTF, TOP), []), "skin_right": (rect(SEAM + .5, XR, BOTF, TOP), []),
     "skin_side": ([(-26.5, BOT), (120, BOT), (120, TOP), (86, TOP), (86, 381), (0, 381), (0, TOP), (-26.5, TOP)], [])}
for i, (g, n) in enumerate([((110,), (36, 420)), ((800,), None), ((1020,), None), ((1740,), None)]):   # the notch lets air reach the supply box vents
    a, b = J[i] + (.5 if i == 2 else 0), J[i + 1] - (.5 if i == 1 else 0)
    P[f"backing_{i+1}"] = (back(a, b, g, n), [(x, z, 4.1) for x, z in PIN if a < x < b])
def dxf(name, items, lim=609.6):
    o = ["0","SECTION","2","HEADER","9","$ACADVER","1","AC1009","9","$INSUNITS","70","4","0","ENDSEC","0","SECTION","2","ENTITIES"]; f = lambda v: f"{v:.4f}"; y0 = 8; X = 0
    for n, rot in items:
        q, H = P[n]; q = [(v, u) if rot else (u, v) for u, v in q]; H = [(v, u, r) if rot else (u, v, r) for u, v, r in H]
        mx, my = min(p[0] for p in q), min(p[1] for p in q); t = lambda u, v: (u - mx + 8, v - my + y0); X = max(X, max(p[0] for p in q) - mx + 16)
        for p, r in zip(q, q[1:] + q[:1]): p, r = t(*p), t(*r); o += ["0","LINE","8","CUT","10",f(p[0]),"20",f(p[1]),"11",f(r[0]),"21",f(r[1])]
        for u, v, r in H: x, y = t(u, v); o += ["0","CIRCLE","8","CUT","10",f(x),"20",f(y),"40",f(r)]
        y0 += max(p[1] for p in q) - my + 4
    (D / "cut" / (name + ".dxf")).write_text("\n".join(o + ["0","ENDSEC","0","EOF"]) + "\n"); print(f"{name}: {len(items)} pieces, needs {X:.0f} x {y0+4:.0f} mm"); assert not lim or max(X, y0 + 4) <= lim
dxf("proposed_skin_sides", [("skin_side", 1), ("skin_side", 1)])   # laser
dxf("proposed_skin_fronts", [("skin_left", 0), ("skin_right", 0)], None)   # straight saw cuts by the shop
dxf("proposed_backing_1", [("backing_1", 0), ("backing_2", 0), ("backing_3", 0)]); dxf("proposed_backing_2", [("backing_4", 0)])
m = lambda n, c, r: f' | mat("{n}", color={c}, roughness={r})\n'
AC, MD = ("(0.01, 0.01, 0.01)", .05), ("(0.07, 0.07, 0.08)", .6)
# extrude2d works in x, y and extrudes along z, so stand the shapes up by rotating about x
def front(n, y0, y1, c):
    q, H = P[n]; s = f"{n} = extrude2d([{', '.join(f'({u}, {v})' for u, v in q)}], 0, {y1 - y0}) | rot(90, 0, 0) | move(0, {y1}, 0)"
    if H: s += f" | cut(cyl(4.1, 20, axis=y), at=[{', '.join(f'({x}, {(y0+y1)/2}, {z})' for x, z, r in H)}])"
    return s + m(n, *c)
o = "# Approved by Caleb 2026-12-22, written by riser_cut.py. Tape (1 mm) is not drawn.\n" + front("skin_left", YF, YF + 3, AC) + front("skin_right", YF, YF + 3, AC)
for i in range(1, 5): o += front(f"backing_{i}", YB, YB + 6, MD)
q = P["skin_side"][0]
for s, x in (("left", XL), ("right", XR - 3)):
    o += f"skin_side_{s} = extrude2d([{', '.join(f'({u}, {v})' for u, v in q)}], 0, 3) | rot(90, 0, 0) | rot(0, 0, 90) | move({x}, 0, 0)" + m(f"skin_side_{s}", *AC)
pin = "cyl(4, 27.8, axis=y, at=({x}, -12.1, {z})) | add(cyl(10, 0.8, axis=y, at=({x}, -26.4, {z}))) | cut(box(1.2, 24, 12, at=({x}, -6, {z})))"
o += "panel_pins = " + pin.format(x=PIN[0][0], z=PIN[0][1]) + "".join(f" | add({pin.format(x=x, z=z)})" for x, z in PIN[1:]) + m("panel_pins", "(0.9, 0.6, 0.2)", .6)
# Foam tape, 1 mm. Strips on the backing miss the pin heads and finger grips. Boxes are x0, x1, y0, y1, z0, z1.
TP = {"tape_front": [(a + 1, b - 1, YF + 3, YB, 8, 33) for a, b in ((-9, 445.5), (445.5, 909), (910, 1373.5), (1373.5, 1857))]
          + [(a + 1, b - 1, YF + 3, YB, -103, -91) for a, b in ((-9, 36), (420, 445.5), (445.5, 909), (910, 1373.5), (1373.5, 1857))],
      "tape_side_block": [(x, x + 1, y, y + 25, -95, -10) for x in (-10, 1857) for y in (0, 75)],
      "tape_side_upright": [(x, x + 1, 30.5, 55.5, z - 12.5, z + 12.5) for x in (-10, 1857) for z in (28, 150, 360)],
      "tape_strips": [(x - 19, x + 19, -14, -13, z, z + 8) for x in [39.5 + 58 * k for k in (3, 7, 11, 15, 19, 23, 27)] for z in (7, 42)] + [(a, a + 11, -14, -13, z, z + 8) for a in (0, 1837) for z in (7, 42)]}
bx = lambda q: f"box({q[1]-q[0]}, {q[3]-q[2]}, {q[5]-q[4]}, at=({(q[0]+q[1])/2}, {(q[2]+q[3])/2}, {(q[4]+q[5])/2}))"
for n, B in TP.items(): o += f"{n} = {bx(B[0])}" + "".join(f" | add({bx(q)})" for q in B[1:]) + m(n, "(0.85, 0.85, 0.3)", .8)
(D / "skin_proposed.sculta").write_text(o.replace("Tape (1 mm) is not drawn.", "Tape is 1 mm foam."))
r = subprocess.run(["sculta", "eval", "--strict", "--out", str(D / "print/proposed_panel_pin.stl")], input='units("mm")\npin = ' + pin.format(x=0, z=0) + " | rot(-90, 0, 0) | align_z0(0)\n", text=True, capture_output=True); assert not r.returncode, r.stdout + r.stderr
