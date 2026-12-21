"""Build everything: python3 -I cad/build.py  (needs sculta on PATH)
Writes cut/*.dxf (true circles, mm), print/*.stl, render/*.png and checks DXF areas against the 3D model."""
import math, pathlib, re, subprocess, sys
D = pathlib.Path(__file__).resolve().parent
RIBS = [39.5 + 58 * k for k in (3, 7, 11, 15, 19, 23, 27)]
TOP = [-1, RIBS[1], RIBS[3], RIBS[5], 1849]
BOT = [-1, RIBS[0], RIBS[2], RIBS[4], RIBS[6], 1849]
XE = 1025.5  # electronics bay center
T = 6        # sheet thickness
ZC = T + 22.5 # middle of the base cavity
K = 0.1      # seam relief per edge
screws = [(x + d, y) for x in RIBS for d in (-12, 12) for y in (10, 55, 96)] + [(x, y) for x in (6, 1842) for y in (10, 55, 85)]
def piece(name, xs, i, v0, v1, circ, rect):
    a = xs[i] + (K if i else 0.4); b = xs[i + 1] - (K if i < len(xs) - 2 else 0.4)
    return dict(name=name, a=a, b=b, v0=v0, v1=v1,
        c=[c for c in circ if a < c[0] < b], r=[r for r in rect if a < r[0] < b])
P = []
for i in range(4):
    P.append(piece(f"top_{i+1}", TOP, i, -20, 110, [(x, y, 2.2) for x, y in screws] + [(54 + 58 * k, 78, 4.5) for k in range(31)],
        [(25 + 58 * k, 79.5, 16, 10) for k in range(32)]))
for i in range(5):
    P.append(piece(f"bottom_{i+1}", BOT, i, -20, 110, [(x, y, 2.2) for x, y in screws] + [(XE + sx, y, 1.7) for sx in (-74, 74) for y in (3, 81)], []))
bs = [(x + d, z, 1.7) for x in RIBS for d in (-6, 6) for z in (T + 5, T + 40)] + [(x, z, 1.7) for x in (6, 1842) for z in (T + 5, T + 40)]
io = [(XE + sx, z, 1.7) for sx in (-44, 44) for z in (ZC - 10, ZC + 10)]
mids = [(RIBS[j] + RIBS[j + 1]) / 2 for j in range(6)]
vents = [(m + 12 * (q - 2), ZC, 4, 24) for m in mids if abs(m - XE) > 1 for q in range(5)]
for i in range(4):
    P.append(piece(f"front_{i+1}", TOP, i, T + .2, T + 44.8, [], []))
    P.append(piece(f"back_{i+1}", TOP, i, T + .2, T + 44.8, bs + io, vents + [(XE, ZC, 80, 26)]))

def dxf(name, items):
    o = ["0","SECTION","2","HEADER","9","$ACADVER","1","AC1009","9","$INSUNITS","70","4","0","ENDSEC","0","SECTION","2","ENTITIES"]
    f = lambda v: f"{v:.4f}"
    def rect(x0, y0, x1, y1):
        q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for a, b in zip(q, q[1:] + q[:1]):
            o.extend(["0","LINE","8","CUT","10",f(a[0]),"20",f(a[1]),"11",f(b[0]),"21",f(b[1])])
    for p, ox, oy in items:
        A, B = p["a"] - ox, p["v0"] - oy
        rect(ox, oy, p["b"] - A, p["v1"] - B)
        for x, y, w, h in p["r"]: rect(x - w/2 - A, y - h/2 - B, x + w/2 - A, y + h/2 - B)
        for x, y, r in p["c"]: o.extend(["0","CIRCLE","8","CUT","10",f(x - A),"20",f(y - B),"40",f(r)])
    (D / "cut" / (name + ".dxf")).write_text("\n".join(o + ["0","ENDSEC","0","EOF"]) + "\n")

BLACK = ' | mat("black_cut", color=(0.06, 0.06, 0.07), roughness=0.2)'
PRINT = ' | mat("black_print", color=(0.13, 0.13, 0.15), roughness=0.75)'
def solid(p):
    L, n = p["b"] - p["a"], p["name"]; cx = (p["a"] + p["b"]) / 2
    flat = n[0] in "tb" and not n.startswith("back")
    if flat:
        z0, t = ("zu", "top_t") if n[0] == "t" else ("0", "bot_t")
        s = f"{n} = box({L}, 130, {t}, at=({cx}, 45, 0), z0={z0})"; zc = "zu + 3" if n[0] == "t" else "3"
        for r in sorted({c[2] for c in p["c"]}):
            s += f" | cut(cyl({r}, 30), at=[" + ", ".join(f"({x}, {y}, {zc})" for x, y, q in p["c"] if q == r) + "])"
        for wh in sorted({q[2:] for q in p["r"]}):
            s += f" | cut(box({wh[0]}, {wh[1]}, 30), at=[" + ", ".join(f"({x}, {y}, {zc})" for x, y, *q in p["r"] if tuple(q) == wh) + "])"
    else:
        yc = -17 if n[0] == "f" else 107
        s = f"{n} = box({L}, {T}, 44.6, at=({cx}, {yc}, {ZC}))"
        for r in sorted({c[2] for c in p["c"]}):
            s += f" | cut(cyl({r}, 30, axis=y), at=[" + ", ".join(f"({x}, {yc}, {z})" for x, z, q in p["c"] if q == r) + "])"
        for wh in sorted({q[2:] for q in p["r"]}):
            s += f" | cut(box({wh[0]}, 30, {wh[1]}), at=[" + ", ".join(f"({x}, {yc}, {z})" for x, z, *q in p["r"] if tuple(q) == wh) + "])"
    return s + BLACK
C = (D / "common.sculta").read_text()
def run(code, *a):
    r = subprocess.run(["sculta", "eval", "--strict", *map(str, a)], input=C + code, text=True, capture_output=True)
    if r.returncode or "WT=ok" not in r.stdout or re.search(r"NM=[1-9]|WT=(?!ok)", r.stdout): sys.exit(r.stdout[-3000:] + r.stderr[-3000:])
    return r.stdout
printed = {"upright_left_lower": "f_lower(0, 1)", "upright_left_upper": "f_upper(0, 1)", "upright_right_lower": "f_lower(W, -1)", "upright_right_upper": "f_upper(W, -1)",
           "rib": "f_rib(0)", "tray": "f_tray(0)", "io_plate": "f_io(0)", "spacer": "pipe(7, 4.4, row_pitch - row_t)"}
size = lambda s: re.search(r"size=\[([^\]]+)\]", s)[1]
print("PRINTED (max 256 each way)")
for n, e in printed.items():
    s = size(run(f"\n{n} = {e}\n", "--out", D / "print" / f"{n}.stl")); print(f"  {n:22}{s}")
    assert max(map(float, s.split(","))) <= 256
for p in P: dxf(p["name"], [(p, 0, 0)])
# Nest on 2 x 2 ft (609.6 mm) sheets: 8 mm margin, 4 mm between pieces
N = {p["name"]: p for p in P}
for j, names_ in enumerate(["top_1 top_2 top_3 top_4 front_1", "bottom_1 bottom_2 bottom_3 bottom_4 front_2", "bottom_5 front_3 front_4 back_1 back_2 back_3 back_4"]):
    y, items = 8, []
    for n in names_.split():
        items.append((N[n], 8, y)); y += N[n]["v1"] - N[n]["v0"] + 4
    print(f"sheet_{j+1}: {len(items)} pieces, uses {max(i[0]['b'] - i[0]['a'] for i in items) + 16:.0f} x {y + 4:.0f} mm"); assert y + 4 <= 609.6
    dxf(f"sheet_{j+1}", items)
frame = "\n" + "\n".join(solid(p) for p in P)
frame += "\n" + "\n".join(f"{n} = {e}{PRINT}" for n, e in printed.items() if n.startswith("upright"))
frame += "\n" + "\n".join(f"rib_{i+1} = f_rib({x}){PRINT}" for i, x in enumerate(RIBS))
frame += f"\ntray = f_tray({XE}){PRINT}\nio_plate = f_io({XE}){PRINT}\n"
ref = """
acrylic = box(W, 75, row_t, at=(W / 2, 37.5, 0), z0=zt) | add(cyl(8, row_t, z0=zt), at=[(54 + 58 * i, 78, 0) for i in range(31)]) | cut(box(8, 80, 30), at=[(54 + 58 * i, 26, zt + 4) for i in range(31)]) | cut(_std, at=[(54 + 58 * i, 78, zt + 4) for i in range(31)]) | array(rows, step=(0, 0, row_pitch)) | mat("acrylic", color=(0.55, 0.85, 1.0, 0.45), roughness=0.1)
studs = cyl(4, 360, z0=zu - 13) | move(54, 78, 0) | array(31, step=(58, 0, 0)) | mat("steel", color=(0.7, 0.72, 0.75), metallic=0.9, roughness=0.3)
"""
names = [p["name"] for p in P] + [n for n in printed if n.startswith("upright")] + [f"rib_{i+1}" for i in range(7)] + ["tray", "io_plate"]
mv = [n for n in names if n[:3] in ("upr", "rib", "tra", "io_")]
q = "".join(f"clearance({n}, studs)\nclearance({n}, acrylic)\n" for n in mv)
out = run(frame + ref + q, "--scene", "--out", D / "render" / "frame.glb", "--view", "iso", "--size", 1600, "--render", D / "render" / "frame_iso.png")
(D / "frame.sculta").write_text(C + frame + ref)
print("CUT (area check, DXF vs 3D)")
for p in P:
    m = re.search(rf"- {p['name']}: .*?vol=([\d.]+)", out); t = T
    f32 = 16 * math.sin(math.pi / 16)
    a = (p["b"]-p["a"])*(p["v1"]-p["v0"]) - sum(w*h for _,_,w,h in p["r"]) - sum(f32*r*r for *_,r in p["c"])
    v = float(m[1]) / t; print(f"  {p['name']:10}{p['b']-p['a']:7.1f} x {p['v1']-p['v0']:5.1f}  diff {v-a:+.2f} mm2"); assert abs(v - a) < 1, p["name"]
print("CLEARANCE"); print("\n".join("  " + l[:110] for l in out.splitlines() if "clearance" in l and ("CLEAR" not in l or re.search(r"min_dist=0\.", l))) or "  all clear")
print(out.splitlines()[0]); print(re.search(r"- upright_right_upper.*", out)[0][:200])
nofront = "".join(f'del("{n}")\n' for n in ["acrylic", "studs"] + [f"top_{i}" for i in (1,2,3,4)] + [f"front_{i}" for i in (1,2,3,4)])
run(frame + ref + nofront, "--scene", "--view", "iso", "--size", 1600, "--render", D / "render" / "base_open.png")
run(frame + ref, "--scene", "--view", "back", "--size", 1600, "--render", D / "render" / "frame_back.png")
run(f"\nrib = f_rib(0){PRINT}\n", "--view", "iso", "--size", 800, "--render", D / "render" / "rib.png")
