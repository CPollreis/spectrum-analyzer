"""Build the offline 3D viewer: python3 -I cad/viewer.py  (run cad/build.py first)"""
import base64, collections, json, math, pathlib, re, struct, subprocess, tempfile
D = pathlib.Path(__file__).resolve().parent
src = (D / "frame.sculta").read_text()
val = lambda k: float(re.search(rf"^{k} = ([\d.]+)", src, re.M)[1])
pitch, row_t = val("row_pitch"), val("row_t")
base = "\n".join(l for l in src.splitlines() if not re.match(r"(acrylic|studs|spacers|lock_nuts|lock_rings|low_nuts|top_washers|top_nuts|nut_caps) =", l))
ac = re.search(r"^acrylic = .*", src, re.M)[0]; ac = ac[:ac.index(" | array(rows")]
base += f"\n{ac}\nstud = cyl(4, 360, z0=stud_z) | move(54, 78, 0)\nspacer = pipe(7, 4.4, row_pitch - row_t) | move(54, 78, gz(1))\nring = f_sleeve() | move(54, 78, zt + row_t)\nlock_nut = pipe(6.5, 4.4, shim_t) | move(54, 78, zt + row_t + shim_t / 2) | add(f_nut() | move(54, 78, zt + row_t + shim_t - 0.001))\nlow_nut = pipe(8, 4.2, washer_t) | move(54, 78, zu - washer_t / 2) | add(pipe(7.5, 4.2, 6.5) | move(54, 78, zu - washer_t - 3.25))\ntop_washer = pipe(8, 4.2, washer_t) | move(54, 78, ztop + washer_t / 2)\n"
base += "".join(re.search(rf"^{n}s = .*?(?= \| array)", src, re.M)[0].replace(n + "s", n, 1) + "\n" for n in ("top_nut", "nut_cap"))
# The 40 printed clips behind the back wall: 4 on each joined upright seam (none at x = 909.5, where the halves part), 2 on each level seam. Places are a suggestion
JOIN = [(x, z, 0) for x in (213.5, 445.5, 677.5, 1141.5, 1373.5, 1605.5) for z in (105, 185, 265, 350)] + [(x + d, 227.5, 1) for x in (102, 329.5, 561.5, 793.5, 1025.5, 1257.5, 1489.5, 1731) for d in (-60, 60)]
base += "".join(f"wall_joiner_{i+1} = box({'20, 7, 10' if h else '10, 7, 20'}, at=({x}, 97.5, {z})) | cut(box({'30, 5.5, 6.1' if h else '6.1, 5.5, 30'}, at=({x}, 96.74, {z})))\n" for i, (x, z, h) in enumerate(JOIN))
base += (D / "riser_proposed.sculta").read_text() + "\n" + (D / "skin_proposed.sculta").read_text()  # riser, supply box, shelf and wall, proposed covers and skin
def tris(f):
    """Split a flat face into triangles by clipping ears. A simple fan fills in the notches of concave faces."""
    if len(f) == 3: return [tuple(f)]
    n = [sum((p[i] - q[i]) * (p[j] + q[j]) for p, q in zip(f, f[1:] + f[:1])) for i, j in ((1, 2), (2, 0), (0, 1))]
    k = max(range(3), key=lambda i: abs(n[i])); i, j = [(1, 2), (2, 0), (0, 1)][k]; s = 1 if n[k] > 0 else -1
    turn = lambda a, b, c: s * ((b[i] - a[i]) * (c[j] - a[j]) - (b[j] - a[j]) * (c[i] - a[i]))
    f, out = list(f), []
    while len(f) > 3:
        for m in range(len(f)):
            a, b, c = f[m - 1], f[m], f[(m + 1) % len(f)]
            if turn(a, b, c) > 1e-9 and not any(min(turn(a, b, p), turn(b, c, p), turn(c, a, p)) >= -1e-9 for p in f if p not in (a, b, c)): break
        else:
            m = next((m for m in range(len(f)) if abs(turn(f[m - 1], f[m], f[(m + 1) % len(f)])) <= 1e-6), None)   # point on a straight edge
            if m is None: raise SystemExit(f"cannot triangulate a face with {len(f)} corners")
            a, b, c = f[m - 1], f[m], f[(m + 1) % len(f)]
        out.append((a, b, c)); f.pop(m)
    return out + [tuple(f)]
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
            M[cur] += tris(f)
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
tile = lambda n, name, how, d, c: dict(name=name + "s", tag="printed", how=how, c=c, dark=1, d=d, sx=.12, pieces=[pc(f"{n}_{i}", f"{name} {i}", str(i), file=f"print/{n}_{i}.stl") for i in range(1, 9)])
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
     dict(name="Row spacers", tag="printed", how="3D printed", c=[.93, .6, .2, 1], ref=1, d=[0, 170, 330], pieces=[pc("spacer", "Row spacer", qty=558, file="print/spacer.stl", at=[[58*i, 0, round(pitch*j, 3)] for i in range(31) for j in range(18)]), pc("ring", "Lock sleeve round the nut on row 1", qty=31, file="print/lock_sleeve.stl", at=[[58*i, 0, 0] for i in range(31)])]),
     tile("top", "Top plate", "Printed, translucent PETG, top face painted black", [0, 0, 110], BK), tile("bottom", "Bottom plate", "Printed, 1 and 2 white PETG, 3 to 8 PLA", [0, 0, -140], [.8, .8, .78, 1]),
     dict(name="Column plugs", tag="electronics", how="TE Micro MATE-N-LOK, 3-pin, behind each LED channel", c=[.9, .9, .86, 1], d=[0, 180, 0], sx=.12, pieces=[pc("joint_1", "Column plug pair, joined", qty=32, at=[[58*i, 0, 0] for i in range(32)])]),
     dict(name="Column wires, board to plug", tag="electronics", how="Three 22 AWG wires, estimated route", c=[.55, .4, .7, 1], d=[0, 0, 60], sx=.12, pieces=[pc(f"col_wire_{k+1}", f"Column {k+1} wires, bay board {k//4+1} to plug", str(k+1)) for k in range(32)]),
     dict(name="Column wires, plug to strip", tag="electronics", how="Three 22 AWG wires, estimated route", c=[.8, .45, .6, 1], d=[0, 150, 0], sx=.12, pieces=[pc("strip_wire_1", "Strip wires, plug to LED strip", qty=32, at=[[58*i, 0, 0] for i in range(32)])]),
    dict(name="Black back wall", tag="printed", how="Printed in PLA, front face matte black", c=[.02, .02, .02, 1], dark=1, ref=1, d=[0, 300, 0], pieces=[pc(f"backwall_{r}{i}", f"Back wall, bay {i}, {w}", f"{i}{r}", file=f"print/backwall_{r}{i}.stl") for r, w in (("l", "lower"), ("u", "upper")) for i in range(1, 9)]),
     dict(name="Back wall joiners", tag="printed", how="Printed in PLA, pushed over the tile edges. Places are a suggestion", c=GR, dark=1, ref=1, d=[0, 360, 0], pieces=[pc(f"wall_joiner_{i+1}", "Back wall joiner (all 40 identical)", str(i+1), file="print/wall_joiner.stl") for i in range(40)]),
     dict(name="Back wall clips", **PR, ref=1, d=[0, 230, 0], pieces=[pc(f"wall_clip_{i+1}", "Back wall clip (all 16 identical)", str(i+1), file="print/wall_clip.stl") for i in range(16)]),
     *[dict(name=n, **PR, ref=1, d=d, pieces=[pc(f"{k}_{i+1}", f"{l} (all 8 identical)", str(i+1), file=f"print/{k}.stl") for i in range(8)]) for k, n, l, d in (("wall_stop", "Back wall stops", "Stop in front of the wall", [0, 200, 0]), ("wall_latch", "Back wall latches", "Turn latch behind the wall, drawn locked", [0, 380, 0]))],
     dict(name="Back panel covers", **PR, d=[0, 260, 0], sx=.12, pieces=[pc(f"cover_{b}", f"Back cover, bay {b}", str(b), file=f"print/cover_{'left' if b == 1 else 'right' if b == 8 else 'mid'}.stl") for b in range(1, 9)]),
     dict(name="Acrylic rows", tag="yours", how="Clear acrylic", c=[.45, .75, .95, .28], ref=1, d=[0, 0, 330], pieces=[pc("acrylic", "Acrylic row", qty=20, at=[[0, 0, round(pitch*j, 3)] for j in range(20)])]),
     dict(name="M8 studs", tag="bought", how="Steel M8 rod, 360 mm long", c=[.62, .65, .7, 1], ref=1, d=[0, 0, 720], pieces=[pc("stud", "M8 stud", qty=31, at=[[58*i, 0, 0] for i in range(31)]), pc("lock_nut", "Plain nut and printed washer on row 1", qty=31, at=[[58*i, 0, 0] for i in range(31)]), pc("low_nut", "Nut and washer under the top plate", qty=31, at=[[58*i, 0, 0] for i in range(31)]), pc("nut_cap", "Printed cap on the top nut", qty=31, file="print/nut_cap.stl", at=[[58*i, 0, 0] for i in range(31)]), pc("top_nut", "Plain nut on top", qty=31, at=[[58*i, 0, 0] for i in range(31)]), pc("top_washer", "Washer under the top nut", qty=31, at=[[58*i, 0, 0] for i in range(31)])])]
WD, DK = [.12, .12, .14, 1], [.55, .57, .6, 1]
def prop(name, c, d, pieces, tag="proposed", how="PROPOSED, not approved yet", **k): return dict(name=name, tag=tag, how=how, c=c, d=d, pieces=[pc(n, l, s) for n, l, s in pieces], **k)
OK = dict(tag="approved", how="Layout approved, do not cut before the dry fit")
FW = [("a1", "trunk A 5 V", "A+"), ("a2", "trunk A GND", "A-"), ("b1", "trunk B 5 V", "B+"), ("b2", "trunk B GND", "B-"), ("f1", "main board 5 V", "feed+"), ("f2", "main board GND", "feed-")]
HOLD = dict(tag="approved", how="In the CAD since 2026-12-23. Do not cut or print before a real screen is measured with both cables in")
G[:0] = [prop("Song screen", [.2, .3, .5, 1], [0, -330, 0], [("screen_picture", "Picture area, 216.6 x 135.4 mm", "picture"), ("screen_panel", "Waveshare 10.1-DSI-TOUCH-A", "screen"), ("screen_plugs", "Plugs, size assumed", "plugs")], **HOLD),
     prop("Screen holder", [.95, .5, .1, 1], [0, -250, 0], [("screen_bracket", "Bracket, screwed to riser block 3", "bracket"), ("screen_plate", "Plate, screwed to the back of the screen", "plate"), ("screen_magnets", "Two 10 x 3 mm magnets", "magnets"), ("helper_plate", "Helper plate, screwed to riser block 3", "helper plate")], **HOLD),
     prop("Screen helper and cables", [.15, .55, .45, 1], [0, -200, 0], [("screen_helper", "ESP32-P4-ETH, plain block", "helper"), ("screen_ribbon", "Screen ribbon", "ribbon"), ("screen_data", "Data cable from the main board", "data"), ("screen_5v", "Screen 5 V, box to plug", "5 V"), ("screen_gnd", "Screen GND, box to plug", "GND"), ("screen_5v_b", "Screen 5 V, plug to screen", "5 V b"), ("screen_gnd_b", "Screen GND, plug to screen", "GND b"), ("screen_power_plug", "TE power plug", "power plug")], **HOLD),
     prop("Black box, front panels", [.03, .03, .035, 1], [0, -520, 0], [("skin_left", "Left front panel, pulls out", "left"), ("skin_mid", "Middle front panel, pulls out, hole for the screen", "middle"), ("skin_right", "Right front panel, pulls out", "right")], dark=1, cover=1, tag="approved", how="Approved 2026-12-22. Test one printed pin first"),
     prop("Pin plates and pads", [.8, .8, .78, 1], [0, -400, 0], [(f"pin_plate_{i}", f"Pin plate {i}, taped to a panel end", f"plate {i}") for i in range(1, 7)] + [(f"panel_pad_{i}", f"Pad {i}, rests on the base", f"pad {i}") for i in range(1, 9)], cover=1, tag="printed", how="Printed, replaces the MDF backing. Test one pin first"),
     prop("Press-fit pins", [.95, .5, .1, 1], [0, -400, 0], [("panel_pins", "Printed press-fit pins, 12", "pins")], cover=1, tag="approved", how="Approved 2026-12-22. Test one printed pin first"),
     prop("Foam tape", [.9, .85, .3, 1], [0, -460, 0], [("tape_front", "Front panels to pin plates and pads, 1 mm foam", "front"), ("tape_side_block", "Sides to the end riser blocks, 1 mm foam", "sides, block"), ("tape_side_upright", "Sides to the uprights, removable 1 mm", "sides, upright")], cover=1, tag="bought", how="Foam tape, 1 mm thick"),
     prop("Black box, sides", [.03, .03, .035, 1], [0, 0, 0], [("skin_side_left", "Left side, one piece", "left"), ("skin_side_right", "Right side, one piece", "right")], dark=1, cover=1, tag="approved", how="Approved 2026-12-22. Test one printed pin first"),
     prop("Riser blocks", [.72, .55, .36, 1], [0, 0, -260], [(f"riser_block_{i}", f"Riser block {i}, 2x6 cut to 100 mm", str(i)) for i in range(1, 6)], tag="approved", how="Approved 2026-12-22. Paint the wood black"),
     prop("Riser pads", [.25, .25, .27, 1], [0, 0, -260], [(f"riser_pad_{i}", f"Rubber pads for block {i}", str(i)) for i in range(1, 6)], dark=1, tag="approved", how="Approved 2026-12-22. Paint the wood black"),
     prop("Supply box", [.68, .71, .75, .45], [0, -260, -260], [("supply_box", "Hammond 1444-1273, vents not drawn", "box"), ("box_lid", "Lid, plate 1434-127", "lid"), ("box_feet", "6 mm rubber feet", "feet")], **OK),
     prop("Supply and mains", [.85, .6, .15, 1], [0, -260, -260], [("supply", "MEAN WELL LRS-200-5, plain block", "supply"), ("inlet", "Mains inlet with switch, plain block", "inlet"), ("inlet_leads", "Space for the inlet connectors", "inlet leads"), ("box_divider", "Insulating divider", "divider"), ("box_grommet", "Grommet for the 5 V wires", "grommet"), ("mains_l", "Mains, line", "L"), ("mains_n", "Mains, neutral", "N"), ("mains_e", "Mains, earth", "earth"), ("fuse_a", "Trunk A fuse, holder size estimated", "fuse A"), ("fuse_b", "Trunk B fuse, holder size estimated", "fuse B"), ("fuse_f", "Main board fuse, holder size estimated", "fuse feed"), ("mains_plug", "Right-angle plug, assumed size", "plug"), ("mains_cord", "Mains cord, assumed route", "cord")], **OK),
     prop("5 V wires in the box", [.8, .15, .15, 1], [0, -260, -260], [(f"in_{w}", f"Inside the supply box, {l}", s) for w, l, s in FW], **OK),
     prop("5 V tails and plugs", [.8, .15, .15, 1], [0, 0, -180], [(f"tail_{w}", f"Tail, {l}", s) for w, l, s in FW] + [("te_tail_a", "Trunk A plug (TE 2-pin), frame half", "A"), ("te_tail_b", "Trunk B plug (TE 2-pin), frame half", "B"), ("feed_tail", "Main board feed plug, frame half", "feed")]),
     prop("5 V supply cables", [.8, .15, .15, 1], [0, 0, -260], [(f"dc_{w}", f"Supply cable, {l}", s) for w, l, s in FW] + [("te_plug_a", "Trunk A plug (TE 2-pin), supply half", "A"), ("te_plug_b", "Trunk B plug (TE 2-pin), supply half", "B"), ("feed_plug", "Main board feed plug (TE mini 2-pin), supply half", "feed")]),
     prop("USB extension", DK, [0, 0, -220], [("usb_tail", "Short USB tail from the main board", "tail"), ("usb_joint", "USB joint, unplug here to lift the frame", "joint"), ("usb_ext", "USB extension, about 1.1 m of run", "extension"), ("usb_socket", "USB socket at the left end", "socket")]),
     prop("Audio tails", DK, [0, 0, -220], [("audio_tail_l", "Audio tail, left", "L"), ("audio_tail_r", "Audio tail, right", "R"), ("rca_l", "Inline RCA socket, left", "jack L"), ("rca_r", "Inline RCA socket, right", "jack R")]),
     prop("Shelf", [.93, .93, .91, 1], [0, 0, -420], [("shelf", "LACK shelf, 1900 x 260 mm", "shelf")], cover=1, tag="yours", how="Your shelf"),
     prop("Wall", [.8, .8, .76, .3], [0, 620, 0], [("wall_back", "Wall", "wall")], cover=1, tag="yours", how="Your wall")]
# Filament and what the all-printed frame changed (2026-12-23), for the two extra color views
MAT = [("White PETG", r"rib_|bottom_[12]$|tray$|trunk_channel$|grommet|standoff_|wall_latch_|panel_pins$|screen_bracket$|screen_plate$|helper_plate$"), ("Translucent PETG", r"top_\d$"),
       ("Black PETG", r"led_|spacer$|ring$|wall_clip_|wall_stop_"), ("PLA", r"bottom_[3-8]$|upright_|cover_\d$|backwall_|wall_joiner_|pin_plate_|panel_pad_|nut_cap$")]
NEW = [("new", r"(top|bottom)_\d$|backwall_|wall_joiner_|pin_plate_|panel_pad_|ring$|nut_cap$|top_nut$|lock_nut$"), ("changed", r"rib_|upright_\w+_lower$|wall_clip_|wall_stop_|cover_[18]$")]
for g in G:
    for q in g["pieces"]:
        for k, T in (("m", MAT), ("n", NEW)):
            hit = [n for n, r in T if re.match(r, q["id"])]; assert len(hit) < 2, (q["id"], hit)
            if hit: q[k] = hit[0]
    if g["tag"] == "printed": assert all("m" in q for q in g["pieces"]), g["name"]
out = D / "viewer.html"
out.write_text((D / "viewer_template.html").read_text().replace("/*DATA*/", json.dumps(G, separators=(",", ":"))))
print(out, round(out.stat().st_size / 1e6, 2), "MB;", sum(len(g["pieces"]) for g in G), "pieces")
