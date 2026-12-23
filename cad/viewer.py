"""Build the offline 3D viewer: python3 -I cad/viewer.py  (run cad/build.py first)"""
import base64, collections, json, math, pathlib, re, struct, subprocess, tempfile
D = pathlib.Path(__file__).resolve().parent
src = (D / "frame.sculta").read_text()
val = lambda k: float(re.search(rf"^{k} = ([\d.]+)", src, re.M)[1])
pitch, row_t = val("row_pitch"), val("row_t")
base = "\n".join(l for l in src.splitlines() if not re.match(r"(acrylic|studs|spacers|lock_nuts|lock_rings|low_nuts) =", l))
ac = re.search(r"^acrylic = .*", src, re.M)[0]; ac = ac[:ac.index(" | array(rows")]
base += f"\n{ac}\nstud = cyl(4, 360, z0=stud_z) | move(54, 78, 0)\nspacer = pipe(7, 4.4, row_pitch - row_t) | move(54, 78, gz(1))\nring = pipe(7, 4.4, ring_t) | move(54, 78, zt + row_pitch - ring_t / 2)\nlock_nut = pipe(8, 4.2, washer_t) | move(54, 78, zt + row_t + washer_t / 2) | add(pipe(7.5, 4.2, thin_nut_t) | move(54, 78, zt + row_t + washer_t + thin_nut_t / 2))\nlow_nut = pipe(8, 4.2, washer_t) | move(54, 78, zu - washer_t / 2) | add(pipe(7.5, 4.2, 6.5) | move(54, 78, zu - washer_t - 3.25))\n"
base += (D / "riser_proposed.sculta").read_text() + "\n" + (D / "skin_proposed.sculta").read_text()  # riser, supply box, shelf and wall, proposed covers and skin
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
TR = [("a", 4, "floor grommet to bay 4"), ("a", 3, "bay 4 to 3"), ("a", 2, "bay 3 to 2"), ("a", 1, "bay 2 to 1"), ("b", 7, "floor grommet through bay 6 to bay 7"), ("b", 8, "bay 7 to 8")]
G = [dict(name="Uprights", **PR, d=[0, 0, 0], sx=.12, pieces=[pc("upright_" + a, b + " upright", b, d=d, file=f"print/upright_{a}.stl") for a, b, d in up]),
     dict(name="Ribs", **PR, d=[0, 0, 0], sx=.12, pieces=[pc(f"rib_{i+1}", f"Rib {i+1} (all 7 identical)", str(i+1), qty=7, file="print/rib.stl") for i in range(7)]),
     dict(name="Electronics tray", **PR, d=[0, 0, -50], sx=.12, pieces=[pc("tray", "Electronics tray", file="print/tray.stl")]),
     dict(name="Cable grommets", **PR, d=[0, 0, -100], sx=.12, pieces=[pc("grommet", "Power grommet, bay 4 floor", "power", file="print/grommet.stl"), pc("grommet_io", "USB and audio grommet, bay 5 floor", "I/O", file="print/grommet_io.stl")]),
     dict(name="Trunk channel", **PR, d=[0, -60, 60], sx=.12, pieces=[pc("trunk_channel", "Trunk channel", file="print/trunk_channel.stl")]),
     dict(name="Board standoffs", **PR, d=[0, 0, -60], sx=.12, pieces=[pc("standoff_1", "Board standoff", qty=36, file="print/standoff.stl", at=[[round(p - q, 3) for p, q in zip(low(i + 1), low(1))] for i in range(36)])]),
     dict(name="Bay boards", tag="electronics", how="Simplified stand-in for hardware/bay_board", c=[.13, .5, .27, 1], d=[0, 0, 0], sx=.12, pieces=[pc(f"bay_{i+1}", f"Bay board {i+1}", str(i+1)) for i in range(8)]),
     dict(name="Main board", tag="electronics", how="Simplified stand-in, part positions assumed", c=[.13, .5, .27, 1], d=[0, 0, 0], sx=.12, pieces=[pc("main_board", "Main board")]),
     dict(name="Plugs and connectors", tag="electronics", how="Space reserved for plugs", c=[.72, .72, .75, 1], d=[0, 0, 0], sx=.12, pieces=[pc(n, n.replace("_", " ")) for n in [f"plug_{i+1}" for i in range(8)] + ["main_plugs"]]),
     *[dict(name=f"5 V power wires, {n}", tag="electronics", how=h, c=c, dark=dk, d=[0, 0, 40], sx=.12, pieces=
         [pc(f"trunk_{t}{p}_{b}", f"Trunk {t.upper()} {n}, 10 AWG, {w}", f"{t.upper()}{b}") for t, b, w in TR] + [pc(f"pigtail_{b}_{p}", f"Pigtail {n}, board {b}, 14 AWG", f"pig {b}") for b in range(1, 9)] + [pc(f"trunk_f{p}", f"Main board feed {n}, 18 AWG", "feed")])
       for p, n, h, c, dk in ((1, "+5 V", "Red: trunks A and B, pigtails, main board feed", [.8, .12, .12, 1], 0), (2, "GND", "Black: trunks A and B, pigtails, main board feed", [.1, .1, .11, 1], 1))],
     dict(name="Trunk splices", tag="electronics", how="WAGO 221-613 pairs, soldered in bay 6", c=[.95, .5, .1, 1], d=[0, 0, 40], sx=.12, pieces=[pc(f"{k}_{b}_{p}", f"{l}, board {b}, {n}", f"{b}{q}") for b in range(1, 9) for k, l in [("splice", "Soldered joint") if b in (5, 6) else ("wago", "WAGO 221-613")] for p, n, q in ((1, "+5 V", "+"), (2, "GND", "-"))]),
     dict(name="LED data cables", tag="electronics", how="Cat5e patch cables, main board to bay boards", c=[.12, .4, .85, 1], d=[0, 0, 40], sx=.12, pieces=[pc(f"data_{b}", f"Data cable, main board J{b} to bay board {b}", str(b)) for b in range(1, 9)]),
     dict(name="USB and audio wires", tag="electronics", how="Inside the base", c=[.55, .57, .6, 1], d=[0, 0, 40], sx=.12, pieces=[pc("io_usb", "USB", "USB"), pc("io_audio_l", "Audio left", "L"), pc("io_audio_r", "Audio right", "R")]),
     dict(name="LED channels", tag="printed", how="3D printed, black PETG", c=[.09, .09, .11, 1], dark=1, d=[0, 120, 0], sx=.12, pieces=[pc(f"led_{h}_{k}", f"LED channel, {h} half{t}", qty=q, file=f"print/led_{h}{e}.stl", at=[[58*i, 0, 0] for i in range(q)]) for h in ("lower", "upper") for k, q, t, e in ((2, 30, "", ""), (1, 1, ", left end", "_left"), (32, 1, ", right end", "_right"))]),
     dict(name="LED strips", tag="yours", how="WS2812B, 20 LEDs each", c=[.9, .9, .85, 1], d=[0, 60, 0], sx=.12, pieces=[pc("strip_1", "LED strip", qty=32, at=[[58*i, 0, 0] for i in range(32)])]),
     dict(name="Row spacers", tag="printed", how="3D printed", c=[.93, .6, .2, 1], ref=1, d=[0, 170, 330], pieces=[pc("spacer", "Row spacer", qty=558, file="print/spacer.stl", at=[[58*i, 0, round(pitch*j, 3)] for i in range(31) for j in range(18)]), pc("ring", "Lock ring, first gap only", qty=31, file="print/lock_ring.stl", at=[[58*i, 0, 0] for i in range(31)])]),
     cut("top", "Top plate", 4, [0, 0, 110]), cut("bottom", "Bottom plate", 5, [0, 0, -140]), cut("front", "Front strip", 4, [0, -200, 0]), cut("back", "Back panel", 4, [0, 200, 0]),
     dict(name="Acrylic rows", tag="yours", how="Clear acrylic", c=[.45, .75, .95, .28], ref=1, d=[0, 0, 330], pieces=[pc("acrylic", "Acrylic row", qty=20, at=[[0, 0, round(pitch*j, 3)] for j in range(20)])]),
     dict(name="M8 studs", tag="bought", how="Steel M8 rod, 360 mm long", c=[.62, .65, .7, 1], ref=1, d=[0, 0, 720], pieces=[pc("stud", "M8 stud", qty=31, at=[[58*i, 0, 0] for i in range(31)]), pc("lock_nut", "Thin nut and washer on row 1", qty=31, at=[[58*i, 0, 0] for i in range(31)]), pc("low_nut", "Nut and washer under the top plate", qty=31, at=[[58*i, 0, 0] for i in range(31)])])]
WD, DK = [.12, .12, .14, 1], [.55, .57, .6, 1]
def prop(name, c, d, pieces, tag="proposed", how="PROPOSED, not approved yet", **k): return dict(name=name, tag=tag, how=how, c=c, d=d, pieces=[pc(n, l, s) for n, l, s in pieces], **k)
OK = dict(tag="approved", how="Layout approved, do not cut before the dry fit")
FW = [("a1", "trunk A 5 V", "A+"), ("a2", "trunk A GND", "A-"), ("b1", "trunk B 5 V", "B+"), ("b2", "trunk B GND", "B-"), ("f1", "main board 5 V", "feed+"), ("f2", "main board GND", "feed-")]
G[:0] = [prop("Black box, front panels", [.03, .03, .035, 1], [0, -520, 0], [("skin_left", "Left front panel, pulls out", "left"), ("skin_right", "Right front panel, pulls out", "right")], dark=1, cover=1, tag="approved", how="Approved 2026-12-22. Test one printed pin before cutting the backing"),
     prop("Backing boards", [.76, .62, .44, 1], [0, -400, 0], [(f"backing_{i}", f"Backing board {i}, taped to the panel", str(i)) for i in range(1, 5)], cover=1, tag="approved", how="Approved 2026-12-22. Test one printed pin before cutting the backing"),
     prop("Press-fit pins", [.95, .5, .1, 1], [0, -400, 0], [("panel_pins", "Printed press-fit pins, 10", "pins")], cover=1, tag="approved", how="Approved 2026-12-22. Test one printed pin before cutting the backing"),
     prop("Black box, sides", [.03, .03, .035, 1], [0, 0, 0], [("skin_side_left", "Left side, one piece", "left"), ("skin_side_right", "Right side, one piece", "right")], dark=1, cover=1, tag="approved", how="Approved 2026-12-22. Test one printed pin before cutting the backing"),
     prop("Riser blocks", [.72, .55, .36, 1], [0, 0, -260], [(f"riser_block_{i}", f"Riser block {i}, 2x6 cut to 100 mm", str(i)) for i in range(1, 6)], tag="approved", how="Approved 2026-12-22. Paint the wood black"),
     prop("Riser pads", [.25, .25, .27, 1], [0, 0, -260], [(f"riser_pad_{i}", f"Rubber pads for block {i}", str(i)) for i in range(1, 6)], dark=1, tag="approved", how="Approved 2026-12-22. Paint the wood black"),
     prop("Supply box", [.68, .71, .75, .45], [0, -260, -260], [("supply_box", "Hammond 1444-1273, vents not drawn", "box"), ("box_lid", "Lid, plate 1434-127", "lid"), ("box_feet", "6 mm rubber feet", "feet")], **OK),
     prop("Supply and mains", [.85, .6, .15, 1], [0, -260, -260], [("supply", "MEAN WELL LRS-200-5, plain block", "supply"), ("inlet", "Mains inlet with switch, plain block", "inlet"), ("inlet_leads", "Space for the inlet connectors", "inlet leads"), ("box_divider", "Insulating divider", "divider"), ("box_grommet", "Grommet for the 5 V wires", "grommet"), ("mains_l", "Mains, line", "L"), ("mains_n", "Mains, neutral", "N"), ("mains_e", "Mains, earth", "earth"), ("fuse_a", "Trunk A fuse, holder size estimated", "fuse A"), ("fuse_b", "Trunk B fuse, holder size estimated", "fuse B"), ("fuse_f", "Main board fuse, holder size estimated", "fuse feed"), ("mains_plug", "Right-angle plug, assumed size", "plug"), ("mains_cord", "Mains cord, assumed route", "cord")], **OK),
     prop("5 V wires in the box", [.8, .15, .15, 1], [0, -260, -260], [(f"in_{w}", f"Inside the supply box, {l}", s) for w, l, s in FW], **OK),
     prop("5 V tails and plugs", [.8, .15, .15, 1], [0, 0, -180], [(f"tail_{w}", f"Tail, {l}", s) for w, l, s in FW] + [("sb_tail_a", "SB50 A, frame half", "A"), ("sb_tail_b", "SB50 B, frame half (blue)", "B"), ("feed_tail", "Main board feed plug, frame half", "feed")]),
     prop("5 V supply cables", [.8, .15, .15, 1], [0, 0, -260], [(f"dc_{w}", f"Supply cable, {l}", s) for w, l, s in FW] + [("sb_plug_a", "SB50 A, supply half", "A"), ("sb_plug_b", "SB50 B, supply half (blue)", "B"), ("feed_plug", "Main board feed plug, supply half, assumed size", "feed")]),
     prop("USB extension", DK, [0, 0, -220], [("usb_tail", "Short USB tail from the main board", "tail"), ("usb_joint", "USB joint, unplug here to lift the frame", "joint"), ("usb_ext", "USB extension, about 1.1 m of run", "extension"), ("usb_socket", "USB socket at the left end", "socket")]),
     prop("Audio tails", DK, [0, 0, -220], [("audio_tail_l", "Audio tail, left", "L"), ("audio_tail_r", "Audio tail, right", "R"), ("rca_l", "Inline RCA socket, left", "jack L"), ("rca_r", "Inline RCA socket, right", "jack R")]),
     prop("Program button", [.8, .1, .1, 1], [0, 260, 0], [("program_button", "Program button, pocket not drawn", "button")]),
     prop("Shelf", [.93, .93, .91, 1], [0, 0, -420], [("shelf", "LACK shelf, 1900 x 260 mm", "shelf")], cover=1, tag="yours", how="Your shelf"),
     prop("Wall", [.8, .8, .76, .3], [0, 620, 0], [("wall_back", "Wall", "wall")], cover=1, tag="yours", how="Your wall")]
out = D / "viewer.html"
out.write_text((D / "viewer_template.html").read_text().replace("/*DATA*/", json.dumps(G, separators=(",", ":"))))
print(out, round(out.stat().st_size / 1e6, 2), "MB;", sum(len(g["pieces"]) for g in G), "pieces")
