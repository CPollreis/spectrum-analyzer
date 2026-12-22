"""Build the offline 3D viewer: python3 -I cad/viewer.py  (run cad/build.py first)"""
import base64, collections, json, math, pathlib, re, struct, subprocess, tempfile
D = pathlib.Path(__file__).resolve().parent
src = (D / "frame.sculta").read_text()
val = lambda k: float(re.search(rf"^{k} = ([\d.]+)", src, re.M)[1])
pitch, row_t = val("row_pitch"), val("row_t")
base = "\n".join(l for l in src.splitlines() if not re.match(r"(acrylic|studs) =", l))
ac = re.search(r"^acrylic = .*", src, re.M)[0]; ac = ac[:ac.index(" | array(rows")]
base += f"\n{ac}\nstud = cyl(4, 360, z0=zu - 13) | move(54, 78, 0)\nspacer = pipe(7, 4.4, row_pitch - row_t) | move(54, 78, zt + row_t + (row_pitch - row_t) / 2)\n"
with tempfile.TemporaryDirectory() as t:
    o = pathlib.Path(t) / "s.obj"
    r = subprocess.run(["sculta", "eval", "--strict", "--scene", "--out", str(o)], input=base, text=True, capture_output=True)
    if r.returncode: raise SystemExit(r.stdout + r.stderr)
    V, M, cur = [], collections.defaultdict(list), None
    for l in o.read_text().splitlines():
        a = l.split()
        if not a: continue
        if a[0] == "v": V.append(tuple(round(float(x), 3) for x in a[1:4]))
        elif a[0] in "og": cur = a[1]
        elif a[0] == "f":
            f = [V[int(x.split("/")[0]) - 1] for x in a[1:]]
            M[cur] += [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)]
def enc(pts): return base64.b64encode(struct.pack(f"<{len(pts)*3}f", *[c for p in pts for c in p])).decode()
def mesh(T):
    E = collections.defaultdict(list)
    for a, b, c in T:
        u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]); L = math.hypot(*n)
        if L < 1e-9: continue
        for p, q in ((a, b), (b, c), (c, a)): E[tuple(sorted((p, q)))].append([x / L for x in n])
    e = [p for k, N in E.items() if len(N) == 2 and sum(x*y for x, y in zip(*N)) < .9 for p in k]
    return dict(tri=enc([p for t in T for p in t]), edge=enc(e))
def pc(i, label, short="", **k): return dict(id=i, label=label, short=short, **k, **mesh(M[i]))
low = lambda i: [min(p[k] for t in M[f"standoff_{i}"] for p in t) for k in range(3)]
BK, GR = [.2, .22, .25, 1], [.3, .34, .4, 1]
cut = lambda n, name, k, d: dict(name=name, tag="cut", how="6 mm MDF, painted black", c=BK, dark=1, d=d, sx=.12, pieces=[pc(f"{n}_{i+1}", f"{name} {i+1}", str(i+1), file=f"cut/{n}_{i+1}.dxf") for i in range(k)])
PR = dict(tag="printed", how="3D printed", c=GR, dark=1)
up = [("left_lower", "Left lower", [-160, 0, 0]), ("left_upper", "Left upper", [-160, 0, 110]), ("right_lower", "Right lower", [160, 0, 0]), ("right_upper", "Right upper", [160, 0, 110])]
G = [dict(name="Uprights", **PR, d=[0, 0, 0], sx=.12, pieces=[pc("upright_" + a, b + " upright", b, d=d, file=f"print/upright_{a}.stl") for a, b, d in up]),
     dict(name="Ribs", **PR, d=[0, 0, 0], sx=.12, pieces=[pc(f"rib_{i+1}", f"Rib {i+1} (all 7 identical)", str(i+1), qty=7, file="print/rib.stl") for i in range(7)]),
     dict(name="Electronics tray", **PR, d=[0, 0, -50], sx=.12, pieces=[pc("tray", "Electronics tray", file="print/tray.stl")]),
     dict(name="Connector plate", **PR, d=[0, 300, 0], sx=.12, pieces=[pc("io_plate", "Connector plate", file="print/io_plate.stl")]),
     dict(name="Power plate", **PR, d=[0, 300, 0], sx=.12, pieces=[pc("power_plate", "Power plate", file="print/power_plate.stl")]),
     dict(name="Trunk channel", **PR, d=[0, -60, 60], sx=.12, pieces=[pc("trunk_channel", "Trunk channel", file="print/trunk_channel.stl")]),
     dict(name="Board standoffs", **PR, d=[0, 0, -60], sx=.12, pieces=[pc("standoff_1", "Board standoff", qty=36, file="print/standoff.stl", at=[[round(p - q, 3) for p, q in zip(low(i + 1), low(1))] for i in range(36)])]),
     dict(name="Bay boards", tag="electronics", how="Simplified stand-in for hardware/bay_board", c=[.13, .5, .27, 1], d=[0, 0, 0], sx=.12, pieces=[pc(f"bay_{i+1}", f"Bay board {i+1}", str(i+1)) for i in range(8)]),
     dict(name="Main board", tag="electronics", how="Simplified stand-in, part positions assumed", c=[.13, .5, .27, 1], d=[0, 0, 0], sx=.12, pieces=[pc("main_board", "Main board")]),
     dict(name="Plugs and connectors", tag="electronics", how="Space reserved for plugs", c=[.72, .72, .75, 1], d=[0, 0, 0], sx=.12, pieces=[pc(n, n.replace("_", " ")) for n in [f"plug_{i+1}" for i in range(8)] + ["main_plugs", "jacks", "sb_a", "sb_b"]]),
     dict(name="LED power trunks", tag="electronics", how="10 AWG pairs, 5 V", c=[.8, .15, .15, 1], d=[0, 0, 40], sx=.12, pieces=[pc(n, n.replace("_", " ")) for n in ["trunk_a1", "trunk_a2", "trunk_b1", "trunk_b2"]]),
     dict(name="Row spacers", tag="printed", how="3D printed", c=[.93, .6, .2, 1], ref=1, d=[0, 170, 330], pieces=[pc("spacer", "Row spacer", qty=589, file="print/spacer.stl", at=[[58*i, 0, round(pitch*j, 3)] for i in range(31) for j in range(19)])]),
     cut("top", "Top plate", 4, [0, 0, 110]), cut("bottom", "Bottom plate", 5, [0, 0, -140]), cut("front", "Front strip", 4, [0, -200, 0]), cut("back", "Back panel", 4, [0, 200, 0]),
     dict(name="Acrylic rows", tag="yours", how="Clear acrylic", c=[.45, .75, .95, .28], ref=1, d=[0, 0, 330], pieces=[pc("acrylic", "Acrylic row", qty=20, at=[[0, 0, round(pitch*j, 3)] for j in range(20)])]),
     dict(name="M8 studs", tag="bought", how="Steel M8 rod, 360 mm long", c=[.62, .65, .7, 1], ref=1, d=[0, 0, 720], pieces=[pc("stud", "M8 stud", qty=31, at=[[58*i, 0, 0] for i in range(31)])])]
out = D / "viewer.html"
out.write_text((D / "viewer_template.html").read_text().replace("/*DATA*/", json.dumps(G, separators=(",", ":"))))
print(out, round(out.stat().st_size / 1e6, 2), "MB;", sum(len(g["pieces"]) for g in G), "pieces")
