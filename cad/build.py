"""Build everything: python3 -I cad/build.py  (needs sculta on PATH)
Writes cut/*.dxf (true circles, mm), print/*.stl, render/*.png and checks DXF areas against the 3D model."""
import math, os, pathlib, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
D = pathlib.Path(__file__).resolve().parent
RIBS = [39.5 + 58 * k for k in (3, 7, 11, 15, 19, 23, 27)]
TOP = [-1, RIBS[1], RIBS[3], RIBS[5], 1849]
BOT = [-1, RIBS[0], RIBS[2], RIBS[4], RIBS[6], 1849]
XE = 1025.5  # electronics bay center
T = 6        # sheet thickness
ZC = T + 22.5 # middle of the base cavity
XI, YI = 975.0, 91  # floor slot for USB and audio, behind the main board (YI matches gi_y in common.sculta)
XG, YG = 858.0, 33  # floor slot for the 5 V wires, in bay 4 right of the bay board (YG matches gr_y in common.sculta)
# Left edge of each bay board (90 wide). The bay 5 board shares bay 6 because the main board fills bay 5.
BAYX = [58.5, 284.5, 516.5, 702.0, 1166.5, 1258.5, 1444.5, 1699.5]
holes = [(x + dx, y) for x in BAYX for dx in (5, 85) for y in (4.5, 53.5)]
K = 0.1      # seam relief per edge
screws = [(x + d, y) for x in RIBS for d in (-12, 12) for y in (10, 55, 96)] + [(x, y) for x in (6, 1842) for y in (10, 55, 85)]
FEET = [39.5 + 58 * k for k in range(1, 30, 4)]   # wall stops and latches, middle of each bay
NW, NH = 11, 12   # notch in the bottom edge of the back wall at each latch
# Song screen, Waveshare 10.1-DSI-TOUCH-A in the middle of the unit (Caleb, 2026-12-23). riser_cut.py reads SCREEN and draws the screen and its holder.
# front_2 and front_3 stop beside it, which also opens the way to the microSD card. bottom_3 gets a 6 mm notch for the back of the screen
# and a pocket 12 deep for the ribbon plug and its fold. Plug depth is a guess, so measure a real screen with both cables in before cutting.
SCREEN = 924
GAP = (SCREEN - 121.5, SCREEN + 121.5)      # 2 mm wider than the glass on each side
POCKET = (SCREEN - 100.5, SCREEN + 6)
def piece(name, xs, i, v0, v1, circ, rect):
    a = xs[i] + (K if i else 0.4); b = xs[i + 1] - (K if i < len(xs) - 2 else 0.4)
    return dict(name=name, a=a, b=b, v0=v0, v1=v1,
        c=[c for c in circ if a < c[0] < b], r=[r for r in rect if a < r[0] < b])
P = []
for i in range(4):
    P.append(piece(f"top_{i+1}", TOP, i, -20, 110, [(x, y, 2.2) for x, y in screws] + [(54 + 58 * k, 78, 4.5) for k in range(31)] + [(x + d, y, 1.7) for x in FEET for d, y in ((1, 85), (0, 103.8))],
        [(25 + 58 * k, 79.5, 16, 10) for k in range(32)]))
for i in range(5):
    P.append(piece(f"bottom_{i+1}", BOT, i, -20, 110, [(x, y, 2.2) for x, y in screws] + [(XE + sx, y, 1.7) for sx in (-74, 74) for y in (-7, 71)] + [(x, y, 1.7) for x, y in holes] + [(XG, YG + s, 1.7) for s in (-27, 27)] + [(XI + s, YI, 1.7) for s in (-27, 27)], [(XG, YG, 16, 41), (XI, YI, 41, 14.5)]))
bs = [(x + d, z, 1.7) for x in RIBS for d in (-6, 6) for z in (T + 5, T + 40)] + [(x, z, 1.7) for x in (6, 1842) for z in (T + 5, T + 40)]
mids = [(RIBS[j] + RIBS[j + 1]) / 2 for j in range(6)]
vents = [(m + 12 * (q - 2), ZC, 4, 24) for m in mids if abs(m - XE) > 1 for q in range(5)]
for i in range(4):
    P.append(piece(f"front_{i+1}", TOP, i, T + .2, T + 44.8, [], []))
    P.append(piece(f"back_{i+1}", TOP, i, T + .2, T + 44.8, bs, vents))

part_ = {p["name"]: p for p in P}
part_["front_2"]["b"], part_["front_3"]["a"] = GAP
part_["bottom_3"]["e"] = [(GAP[0], 0), (GAP[0], 6), (POCKET[0], 6), (POCKET[0], 12), (POCKET[1], 12), (POCKET[1], 6), (GAP[1], 6), (GAP[1], 0)]   # x, depth from the front edge
CUTOFF = {"bottom_3": 6 * (GAP[1] - GAP[0]) + 6 * (POCKET[1] - POCKET[0])}
# Black back wall, two plain rectangles. The seam is hidden behind the LED channel of column 16. 5 mm holes give the M3 clip screws room to line up.
WCLIP = [(54 + 58 * k, 57 + 9 + 3.8 + 16.6 * g) for k in (1, 5, 9, 13, 16, 20, 25, 29) for g in (1, 16)]   # used for the holes, z must match gz(), checked below
WALLS = [dict(name=f"backwall_{i+1}", a=a, b=b, v0=57, v1=380, c=[(x, z, 2.5) for x, z in WCLIP if a < x < b], r=[], n=[x for x in FEET if a < x < b]) for i, (a, b) in enumerate([(-9, 894.75), (895.25, 1857)])]

def dxf(name, items):
    o = ["0","SECTION","2","HEADER","9","$ACADVER","1","AC1009","9","$INSUNITS","70","4","0","ENDSEC","0","SECTION","2","ENTITIES"]
    f = lambda v: f"{v:.4f}"
    def rect(x0, y0, x1, y1):
        q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for a, b in zip(q, q[1:] + q[:1]):
            o.extend(["0","LINE","8","CUT","10",f(a[0]),"20",f(a[1]),"11",f(b[0]),"21",f(b[1])])
    for p, ox, oy in items:
        A, B = p["a"] - ox, p["v0"] - oy
        q = [(ox, oy)] + [(x + d - A, h + oy) for x in p.get("n", []) for d, h in ((-NW/2, 0), (-NW/2, NH), (NW/2, NH), (NW/2, 0))] + [(x - A, h + oy) for x, h in p.get("e", [])] + [(p["b"] - A, oy), (p["b"] - A, p["v1"] - B), (ox, p["v1"] - B)]
        for a, b in zip(q, q[1:] + q[:1]): o.extend(["0","LINE","8","CUT","10",f(a[0]),"20",f(a[1]),"11",f(b[0]),"21",f(b[1])])
        for x, y, w, h in p["r"]: rect(x - w/2 - A, y - h/2 - B, x + w/2 - A, y + h/2 - B)
        for x, y, r in p["c"]: o.extend(["0","CIRCLE","8","CUT","10",f(x - A),"20",f(y - B),"40",f(r)])
    (D / "cut" / (name + ".dxf")).write_text("\n".join(o + ["0","ENDSEC","0","EOF"]) + "\n")

# Test pieces. coupon: check stud, M4 and M3 holes and the LED slot for laser kerf.
# mock_combs: ten 3-column stand-ins for the acrylic rows. They sit on top_1 over columns 3 to 5, on the studs at x = 170 and 228.
dxf("coupon", [(dict(name="coupon", a=0, b=100, v0=0, v1=30, c=[(14, 15, 4.5), (32, 15, 2.2), (44, 15, 1.7)], r=[(72, 15, 16, 10)]), 0, 0)])
def combs(name, nx, ny):
    o = ["0","SECTION","2","HEADER","9","$ACADVER","1","AC1009","9","$INSUNITS","70","4","0","ENDSEC","0","SECTION","2","ENTITIES"]
    f = lambda v: f"{v:.4f}"
    h, ang = math.sqrt(8**2 - 3**2), math.degrees(math.asin(3 / 8))
    for i in range(nx):
        for j in range(ny):
            X, Y = 8 + 170 * i, 8 + 90 * j
            def line(*p): o.extend(["0","LINE","8","CUT","10",f(X+p[0]),"20",f(Y+p[1]),"11",f(X+p[2]),"21",f(Y+p[3])])
            def arc(x, y, r, a, b): o.extend(["0","ARC","8","CUT","10",f(X+x),"20",f(Y+y),"40",f(r),"50",f(a),"51",f(b)])
            for x in (0, 58, 116): line(x, 0, x + 50, 0)
            line(0, 0, 0, 75); line(166, 0, 166, 75); line(0, 75, 54 - h, 75); line(54 + h, 75, 112 - h, 75); line(112 + h, 75, 166, 75)
            for x in (54, 112):
                line(x - 4, 0, x - 4, 66); line(x + 4, 0, x + 4, 66); arc(x, 66, 4, 0, 180); arc(x, 78, 8, 360 - ang, 180 + ang)
                o.extend(["0","CIRCLE","8","CUT","10",f(X+x),"20",f(Y+78),"40",f(4.5)])
    (D / "cut" / (name + ".dxf")).write_text("\n".join(o + ["0","ENDSEC","0","EOF"]) + "\n")
combs("mock_combs", 2, 5)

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
        for (x0, d), (x1, _) in zip(p.get("e", [])[1::2], p.get("e", [])[2::2]):   # steps in the front edge
            s += f" | cut(box({x1 - x0}, {2 * d}, 30, at=({(x0 + x1) / 2}, -20, {zc})))"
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
# Printed covers over the back panels, one per bay, held by the same 32 screws. The flutes keep clear of the screw heads, the slots sit over the vents.
def cover(b):
    xa, xb = (RIBS[b-2] + .2 if b > 1 else -9), (RIBS[b-1] - .2 if b < 8 else 1857); xm = FEET[b-1]
    sx = [RIBS[b-2] + 6 if b > 1 else 6, RIBS[b-1] - 6 if b < 8 else 1842]
    fl = [xm + 6 + 12 * k for k in range(-13, 13)]; fl = [x for x in fl if xa + 1 <= x <= xb - 1 and all(abs(x - s) > 3.9 for s in sx)]
    s = f"box({xb - xa}, 3, 44.6, at=({(xa + xb) / 2}, 111.5, {ZC})) | add(box(2, 1.8, 44.6), at=[" + ", ".join(f"({x}, 113.7, {ZC})" for x in fl) + "])"
    if 1 < b < 8: s += " | cut(box(5, 30, 26), at=[" + ", ".join(f"({xm + 12 * q}, 112, {ZC})" for q in range(-2, 3)) + "])"
    return s + " | cut(cyl(1.7, 30, axis=y), at=[" + ", ".join(f"({x}, 112, {z})" for x in sx for z in (T + 5, T + 40)) + "])"
printed = {"cover_left": cover(1) + " | rot(90, 0, 0) | align_z0(0)", "cover_mid": cover(4) + " | rot(90, 0, 0) | align_z0(0)", "cover_right": cover(8) + " | rot(90, 0, 0) | align_z0(0)",
           "wall_stop": "f_wstop(0) | align_z0(0)", "wall_latch": "f_latch(0) | align_z0(0)",
           "upright_left_lower": "f_lower(0, 1)", "upright_left_upper": "f_upper(0, 1)", "upright_right_lower": "f_lower(W, -1)", "upright_right_upper": "f_upper(W, -1)",
           "rib": "f_rib(0)", "tray": "f_tray(0)", "grommet": "f_grommet(0)", "grommet_io": "f_grommet_io(0)", "trunk_channel": "f_channel(0)", "standoff": "f_standoff(0, 0, 0)", "wall_clip": "f_wclip(0, 0) | align_z0(0)", "spacer": "pipe(7, 4.4, row_pitch - row_t)", "lock_ring": "pipe(7, 4.4, ring_t)"}
# LED channels, exported lying on their backs, ready to print
CH = {"": (22, 22), "_left": (27, 22), "_right": (22, 27)}
for e, (l, r) in CH.items():
    printed["led_lower" + e] = f"f_clo(0, {l}, {r}) | rot(-90, 0, 0) | align_z0(0)"
    printed["led_upper" + e] = f"f_chi(0, {l}, {r}) | rot(-90, 0, 0) | align_z0(0)"
size = lambda s: re.search(r"size=\[([^\]]+)\]", s)[1]
print("PRINTED (max 256 each way)")
for n, e in printed.items():
    s = size(run(f"\n{n} = {e}\n", "--out", D / "print" / f"{n}.stl")); print(f"  {n:22}{s}")
    assert max(map(float, s.split(","))) <= 256
for p in P + WALLS: dxf(p["name"], [(p, 0, 0)])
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
frame += f"\ntray = f_tray({XE}){PRINT}\ngrommet = f_grommet({XG}){PRINT}\ngrommet_io = f_grommet_io({XI}){PRINT}\ntrunk_channel = f_channel({XE}){PRINT}\n"
so_at = [(x, y, "bot_t") for x, y in holes] + [(XE + sx, 32 + sy, "bot_t + 3") for sx in (-36, 36) for sy in (-36, 36)]
frame += "".join(f"standoff_{i+1} = f_standoff({x}, {y}, {z}){PRINT}\n" for i, (x, y, z) in enumerate(so_at))
# Built once each and copied, sculta limits the number of macro calls
frame += "".join(f"_lo{e} = f_clo(0, {l}, {r})\n_hi{e} = f_chi(0, {l}, {r})\n" for e, (l, r) in CH.items()) + "_strip = f_strip(0)\n"
for k in range(32):
    x, e = 25 + 58 * k, "_left" if k == 0 else "_right" if k == 31 else ""
    frame += f"led_lower_{k+1} = _lo{e} | move({x}, 0, 0){PRINT}\nled_upper_{k+1} = _hi{e} | move({x}, 0, 0){PRINT}\n"
    frame += f'strip_{k+1} = _strip | move({x}, 0, 0) | mat("strip", color=(0.9, 0.9, 0.85), roughness=0.5)\n'
PCB = ' | mat("pcb", color=(0.1, 0.4, 0.2), roughness=0.5)'; PLUG = ' | mat("plug", color=(0.75, 0.75, 0.78), roughness=0.5)'
frame += "".join(f"bay_{i+1} = f_bay({x}){PCB}\nplug_{i+1} = f_plug({x}){PLUG}\n" for i, x in enumerate(BAYX))
frame += f"main_board = f_main({XE}){PCB}\nmain_plugs = f_mplugs({XE}){PLUG}\n"
for p in WALLS:
    frame += f"{p['name']} = box({p['b'] - p['a']}, bw_t, bw_top - zt, at=({(p['a'] + p['b']) / 2}, bw_y + bw_t / 2, 0), z0=zt) | cut(cyl(2.5, 30, axis=y), at=[" + ", ".join(f"({x}, bw_y + 3, {z:.2f})" for x, z, _ in p["c"]) + f"]) | cut(box({NW}, 30, {2 * NH}), at=[" + ", ".join(f"({x}, bw_y + 3, zt)" for x in p["n"]) + ']) | mat("matte_black", color=(0.02, 0.02, 0.02), roughness=0.95)\n'
frame += "".join(f"wall_clip_{i+1} = f_wclip({x}, gz({(1, 16)[i % 2]})){PRINT}\n" for i, (x, z) in enumerate(WCLIP))
frame += "".join(f"wall_stop_{i+1} = f_wstop({x}){PRINT}\nwall_latch_{i+1} = f_latch({x}){PRINT}\n" for i, x in enumerate(FEET))
frame += "".join(f"cover_{b} = {cover(b)}{PRINT}\n" for b in range(1, 9))
# Column plugs, TE Micro MATE-N-LOK 1445022-3 receptacle (pigtail side, below) and 1445049-3 plug (strip side, above), joined, standing on the top plate side
# behind each LED channel (Caleb, 2026-12-23). 10.0 wide, 8.7 over the latch, 24.6 joined, from TE catalog 82181. Drawn as a plain block, measure real ones.
# To go back to the older TE Mini-Universal pair 172166-1 / 172234-1 (built with 0 overlaps on 2026-12-23): box(19.6, 7.1, 38.1) at y = 86.4 here,
# and in the column wires below JT = 109.1, pin pitch 4.2 instead of 3, y = 86.4 instead of 86.55, strip wire loop at z = 114 instead of 102.
for k in range(32):
    frame += f'joint_{k+1} = box(10, 8.7, 24.6, at=({25 + 58 * k}, 86.55, 0), z0=zt + 14) | mat("joint", color=(0.9, 0.9, 0.86), roughness=0.6)\n'
# WIRING. Every wire is a list of corner points, rounded by path(). Radii are wire center lines.
WIRE, LEN, TIGHT, JOINED = [], {}, {}, set()
def path(pts, R):
    """Round each corner to radius R, or less where the straight parts are too short. Returns points, length and smallest radius."""
    sub = lambda a, b: [q - r for q, r in zip(a, b)]; dot = lambda a, b: sum(q * r for q, r in zip(a, b))
    out, tight = [pts[0]], R
    for i in range(1, len(pts) - 1):
        u, v = sub(pts[i-1], pts[i]), sub(pts[i+1], pts[i]); lu, lv = math.hypot(*u), math.hypot(*v)
        u, v = [q / lu for q in u], [q / lv for q in v]
        turn = math.pi - math.acos(max(-1, min(1, dot(u, v))))
        if turn < 0.02: continue
        room = min(lu - 1 if i == 1 else lu * .49, lv - 1 if i == len(pts) - 2 else lv * .49)   # keep 1 mm straight at both ends
        t = min(R * math.tan(turn / 2), room); r = t / math.tan(turn / 2); tight = min(tight, r)
        m = [q + w for q, w in zip(u, v)]; lm = math.hypot(*m); d = r / math.cos(turn / 2)
        c = [q + w / lm * d for q, w in zip(pts[i], m)]
        n = max(2, math.ceil(turn / (math.pi / 8)))
        e, f = sub([q + w * t for q, w in zip(pts[i], u)], c), sub([q + w * t for q, w in zip(pts[i], v)], c)
        for k in range(n + 1):
            g1, g2 = math.sin(turn * (1 - k / n)) / math.sin(turn), math.sin(turn * k / n) / math.sin(turn)
            if turn > 3.1: g1, g2 = 1 - k / n, k / n
            out.append(tuple(c[j] + e[j] * g1 + f[j] * g2 for j in range(3)))
    out.append(pts[-1])
    for i in range(len(out) - 2, -1, -1):   # join points that nearly coincide, sculta cannot miter very short pieces
        if math.dist(out[i], out[i+1]) < 0.8: out[i:i+2] = [out[i] if i == 0 else out[i+1] if i + 2 == len(out) else tuple((q + w) / 2 for q, w in zip(out[i], out[i+1]))]
    return out, sum(math.dist(p, q) for p, q in zip(out, out[1:])), tight
def wire(name, r, pts, R, color, tag):
    global frame
    q, LEN[name], TIGHT[name] = path([tuple(map(float, p)) for p in pts], R); WIRE.append(name)
    frame += f'{name} = tube([{", ".join(f"({x:.2f}, {y:.2f}, {z:.2f})" for x, y, z in q)}], r={r}) | mat("{tag}", color={color}, roughness=0.6)\n'
RED, BLK, BLUE, GREY = (0.75, 0.1, 0.1), (0.02, 0.02, 0.02), (0.1, 0.35, 0.75), (0.3, 0.3, 0.33)
POL = {1: (RED, "wire_5v"), 2: (BLK, "wire_gnd")}   # 1 = 5 V, 2 = GND, everywhere
# Power, all from the floor grommet in bay 4 (wires start 10 below the floor, the plugs further down are in riser_proposed.sculta).
# 10 AWG, 5.4 mm over the insulation. Trunk A is cut at a WAGO 221-613 pair in bays 4, 3, 2, 1. Trunk B runs uncut through bay 6 (soldered taps) and is cut in bays 7 and 8.
ZT = 36.55; TY = {1: 59.0, 2: 50.0}   # trunk height, and where each pole crosses the ribs
WG = (22.9, 21.1, 10.1)               # WAGO 221-613, width, depth, height (data sheet)
WY = 28                               # front of the WAGO body, ports face the back
WZ = {1: T, 2: T + WG[2] + 0.1}       # 5 V connector on the floor, GND on top of it
RISE = {1: 70.5, 2: 62.5}             # how far back each pole loops before it climbs to the trunk
wc = lambda b: BAYX[b-1] + 103.5
def port(b, p, k): return (wc(b) + 7.3 * k, WY + WG[1], WZ[p] + WG[2] / 2)
def climb(b, p, k, s):                # from port k up to the trunk line, leaving toward s (-1 left, 1 right)
    x, y, z = port(b, p, k)
    return [(x, y, z), (x, RISE[p], z), (x, RISE[p], ZT), (x + s * (16 if p == 1 else 9), TY[p], ZT)]
TERM = lambda b, p: (BAYX[b-1] + (78 if p == 1 else 72.9), 57.6, 19)   # J_TRUNK1, wires enter from the back
for p in (1, 2):
    col = POL[p]; q = {1: 14.7, 2: 9}[p]; qb = {1: -9, 2: -14.7}[p]
    rise = [(XG, YG + q, -10), (XG, YG + q, 19), (XG - 17, YG + q, ZT)]
    wire(f"trunk_a{p}_4", 2.7, rise + climb(4, p, 1, 1)[::-1], 11, *col)
    for b in (3, 2, 1): wire(f"trunk_a{p}_{b}", 2.7, climb(b + 1, p, 0, -1) + climb(b, p, 1, 1)[::-1], 11, *col)
    yb = {1: 13.8, 2: 8.2}[p]
    wire(f"trunk_b{p}_7", 2.7, [(XG, YG + qb, -10), (XG, YG + qb, 19), (XG + 17, YG + qb - 4, ZT), (XG + 40, yb, ZT), (1164 + p, yb, ZT), (1224 + 2 * p, TY[p], ZT)] + climb(7, p, 0, -1)[::-1], 11, *col)
    wire(f"trunk_b{p}_8", 2.7, climb(7, p, 1, 1) + climb(8, p, 0, -1)[::-1], 11, *col)
    for b in (1, 2, 3, 4, 7, 8):
        frame += f'wago_{b}_{p} = box({WG[0]}, {WG[1]}, {WG[2]}, at=({wc(b)}, {WY + WG[1] / 2}, 0), z0={WZ[p]}) | mat("wago", color=(0.95, 0.5, 0.1), roughness=0.5)\n'
        x, y, z = port(b, p, -1); tx, ty, tz = TERM(b, p); yl = {1: 68, 2: 74}[p]
        wire(f"pigtail_{b}_{p}", 1.7, [(x, y, z), (x, yl, z), (tx, yl, tz), (tx, ty, tz)], 7, *col)
    for b in (5, 6):                  # soldered taps on the uncut trunk B, one joint per pole and board
        tx, ty, tz = TERM(b, p); xj = tx + (7 if p == 1 else -4)
        frame += f'splice_{b}_{p} = tube([({xj - 12}, {TY[p]}, {ZT}), ({xj + 12}, {TY[p]}, {ZT})], r=3.7) | mat("splice", color=(0.35, 0.1, 0.4), roughness=0.6)\n'
        up_ = [(xj, TY[p], ZT + 3.6), (xj, TY[p], 45), (tx, 66.5, 45), (tx, 66.5, tz)] if p == 2 else [(xj, TY[p] + 3.6, ZT), (xj, 70.5, ZT), (tx, 70.5, tz)]
        wire(f"pigtail_{b}_{p}", 1.7, up_ + [(tx, ty, tz)], 7, *col)
        JOINED |= {frozenset((f"splice_{b}_{p}", f"trunk_b{p}_7")), frozenset((f"splice_{b}_{p}", f"pigtail_{b}_{p}"))}
# 18 AWG main board feed to J9, left of the Teensy, wires enter from the back
for p, q, y, x in ((1, -1.3, 50, XE - 24), (2, 1.3, 54, XE - 29.1)):
    wire(f"trunk_f{p}", 1.2, [(XG, YG + q, -10), (XG, YG + q, 19), (XG + 17, YG + q, ZT), (930, y, ZT), (x, y, ZT), (x, 83, ZT), (x, 83, 21.5), (x, 73.3, 21.5)], 8, *POL[p])
# Data: eight straight Cat5e patch cables, main board jacks J1 to J8 to bay boards 1 to 8. Drawn 5.5 mm thick.
# In the bays they lie over the boards in two layers of two, between the column terminals and the fuse. Each one turns back beside its board's capacitor and loops into the jack from behind.
LF, LR, L1, L2 = 17.3, 23.1, 20.7, 26.4   # front and rear lane, lower and upper layer
MY = {1: 62.3, 2: 42.1, 3: 21.9, 4: 1.7, 5: 61.0, 6: 40.8, 7: 20.6, 8: 0.4}
LANE = {1: (LR, L1), 2: (LF, L1), 3: (LR, L2), 4: (LF, L2), 5: (LR, L2), 6: (LF, L2), 7: (LR, L1), 8: (LF, L1)}
for b, (ly, lz) in LANE.items():
    s = -1 if b < 5 else 1; x0 = XE + s * 88.3; xd, xj = BAYX[b-1] + 43, BAYX[b-1] + 18.6
    pts = [(x0, MY[b], 22.7), (x0 + s * 3, MY[b], 22.7)]   # leaves the plug level
    if s < 0:                         # pass in front of the 5 V wires at the floor grommet, then move back over the boards
        gy = 5 if ly == LF else 10.7
        pts += [(x0 - 19, 5.2, 24.5)] if b == 4 else [(x0 - 11, MY[b], lz)]   # cable 4 must clear the front of the rib opening
        pts += [(878, gy, lz), (841 + 2 * (ly == LR), gy, lz), (814 + 2 * (ly == LR), ly, lz)]
    else: pts += [(x0 + 9, MY[b], lz), (x0 + 47, ly, lz)]
    hop = {4: 32.2, 2: L2}.get(b)     # these two climb over the cable beside them
    if hop: pts += [(xd + 48, ly, lz), (xd + 28, ly, hop), (xd, ly, hop), (xd, 32, hop), (xd, 46, 21)]
    else: pts += [(xd, ly, lz)]
    pts += [(xd, 101.2, 19.7), (xj, 101.2, 19.7), (xj, 92.7, 19.7)]
    wire(f"data_{b}", 2.75, pts, 20, BLUE, "cat5e")
# USB and audio, from the main board down through the I/O grommet. Audio goes to J10, right of the Teensy, passing under the USB plug.
wire("io_usb", 2, [(962,91,-10),(962,91,19),(974,97,28),(1021.5,97,28),(1021.5,90.8,28)], 5, GREY, "io_wire")
wire("io_audio_l", 2.25, [(981,91,-10),(981,91,20),(990,93,20),(1047,93,20),(1047,93,35),(1047,69.4,35),(1047,69.4,29.7)], 5, GREY, "io_wire")
wire("io_audio_r", 2.25, [(987,91,-10),(987,91,14.5),(996,88,20),(1051.7,88,20),(1051.7,88,35),(1051.7,69.4,35),(1051.7,69.4,29.7)], 5, GREY, "io_wire")
# Column wires, estimated routes. 22 AWG, 1.5 mm over the insulation (the plug contacts take 0.89 to 1.52), plug pins 1 = 5V, 2 = DATA, 3 = GND, same as the bay board terminal.
# From the bay board terminals a bundle of three climbs in front of the board, crosses to the back just under the top plate, above the trunks,
# and comes down on the left of its slot (a rib is on the right of every 4th one). Board 5 sits in bay 6, so its four bundles go through the opening of rib 5.
# In the slot: strip wires in front of the tail, then strip loop and pigtail side by side behind it. The pigtail enters the plug pair from below, the strip wires from above.
def tubes(name, parts, color):        # parts = [(radius, points, bend radius)], joined into one part. Returns the lengths.
    global frame
    q = [(r, *path([tuple(map(float, p)) for p in pts], R)) for r, pts, R in parts]
    s = [f"tube([{', '.join(f'({x:.2f}, {y:.2f}, {z:.2f})' for x, y, z in w)}], r={r})" for r, w, *_ in q]
    frame += f"{name} = {s[0]}" + "".join(f" | add({t})" for t in s[1:]) + f' | mat("column_wire", color={color}, roughness=0.6)\n'
    TIGHT[name] = min(t for *_, t in q)
    return [l for _, _, l, _ in q]
ZW, JB, JT = 48.9, 71, 95.6          # bundle height under the top plate, bottom and top end of the plug pair
TRI = [(-.75, -.43), (0, .87), (.75, -.43)]   # three wires in one bundle
for k in range(32):
    b, c, x0 = k // 4 + 1, k % 4, 25 + 58 * k; lane = x0 - 9.2
    tx = [BAYX[b-1] + 12.6 + 16.3 * c + 5.08 * i for i in range(3)]; mx = tx[1]   # J_COL1 to J_COL4, wires enter from the front
    run_ = [(mx, -7, 26), (mx, -7, ZW)]
    if b == 5: y = 31 + 5 * c; run_ += [(1172 + c, y, ZW), (1165, y, 36), (1119.5, y, 36), (1112, y, ZW), (lane, y, ZW)] if c < 3 else [(1172 + c, y, ZW), (1165, y, 36), (lane, y, 36)]
    run_ += [(lane, 60, ZW), (lane, 69, 43), (lane, 75, 43)]
    ends = [(.75, [(tx[i], 3.3, 17), (tx[i], -7 + v, 17), (mx + u, -7 + v, 24), (mx + u, -7 + v, 27)], 4) for i, (u, v) in enumerate(TRI)]
    ends += [(.75, [(lane + u, 74, 43 + v), (lane + u, 77, 43 + v), (x0 - 6.6 + 1.7 * i, 82.6, 43 + v), (x0 - 6.6 + 1.7 * i, 82.6, 58), (x0 + 3 * (i - 1), 86.55, 66), (x0 + 3 * (i - 1), 86.55, JB)], 3) for i, (u, v) in enumerate(TRI)]
    l = tubes(f"col_wire_{k+1}", [(1.7, run_, 8)] + ends, (0.55, 0.4, 0.7)); LEN[f"col_wire_{k+1}"] = l[0] + max(l[1:4]) + max(l[4:])
    l = tubes(f"strip_wire_{k+1}", [(.75, [(x0 + 2.5 * (i - 1), 75.6, 56.5), (x0 + 2.5 * (i - 1), 75.6, 35.8), (x0 + .5 + 1.7 * i, 80.6, 35.8), (x0 + .5 + 1.7 * i, 80.6, 102), (x0 + 3 * (i - 1), 86.55, 102), (x0 + 3 * (i - 1), 86.55, JT)], 2.5) for i in range(3)], (0.8, 0.45, 0.6)); LEN[f"strip_wire_{k+1}"] = max(l)
# Acrylic slots end at y = 70 as in reference/acrylic_row.dxf, drawn square here (the real ends are round) to stay under the sculta face limit
ref = """
acrylic = box(W, 75, row_t, at=(W / 2, 37.5, 0), z0=zt) | add(cyl(8, row_t, z0=zt), at=[(54 + 58 * i, 78, 0) for i in range(31)]) | cut(box(8, 84, 30), at=[(54 + 58 * i, 28, zt + 4) for i in range(31)]) | cut(_std, at=[(54 + 58 * i, 78, zt + 4) for i in range(31)]) | array(rows, step=(0, 0, row_pitch)) | mat("acrylic", color=(0.55, 0.85, 1.0, 0.45), roughness=0.1)
studs = cyl(4, 360, z0=stud_z) | move(54, 78, 0) | array(31, step=(58, 0, 0)) | mat("steel", color=(0.7, 0.72, 0.75), metallic=0.9, roughness=0.3)
spacers = pipe(7, 4.4, row_pitch - row_t) | move(54, 78, gz(1)) | array(31, step=(58, 0, 0)) | array(rows - 2, step=(0, 0, row_pitch)) | mat("spacer", color=(0.2, 0.2, 0.22), roughness=0.7)
lock_nuts = pipe(8, 4.2, washer_t) | move(54, 78, zt + row_t + washer_t / 2) | add(pipe(7.5, 4.2, thin_nut_t) | move(54, 78, zt + row_t + washer_t + thin_nut_t / 2)) | array(31, step=(58, 0, 0)) | mat("steel", color=(0.7, 0.72, 0.75), metallic=0.9, roughness=0.3)
lock_rings = pipe(7, 4.4, ring_t) | move(54, 78, zt + row_pitch - ring_t / 2) | array(31, step=(58, 0, 0)) | mat("spacer", color=(0.2, 0.2, 0.22), roughness=0.7)
low_nuts = pipe(8, 4.2, washer_t) | move(54, 78, zu - washer_t / 2) | add(pipe(7.5, 4.2, 6.5) | move(54, 78, zu - washer_t - 3.25)) | array(31, step=(58, 0, 0)) | mat("steel", color=(0.7, 0.72, 0.75), metallic=0.9, roughness=0.3)
top_washers = pipe(8, 4.2, washer_t) | move(54, 78, ztop + washer_t / 2) | array(31, step=(58, 0, 0)) | mat("steel", color=(0.7, 0.72, 0.75), metallic=0.9, roughness=0.3)
# M8 dome nut, 13 across flats, 15 tall, 11.4 of thread, drawn round
dome_nuts = cyl(7.5, 8, z0=ztop + washer_t) | add(sphere(6.25) | move(0, 0, ztop + washer_t + 8.75)) | cut(cyl(4.2, 12.4, z0=ztop + washer_t - 1)) | move(54, 78, 0) | array(31, step=(58, 0, 0)) | mat("steel", color=(0.7, 0.72, 0.75), metallic=0.9, roughness=0.3)
"""
names = [p["name"] for p in P] + [n for n in printed if n.startswith("upright")] + [f"rib_{i+1}" for i in range(7)] + ["tray", "grommet", "grommet_io"]
mv = [n for n in names if n[:3] in ("upr", "rib", "tra", "gro")]
q = "".join(f"clearance({n}, studs)\nclearance({n}, acrylic)\n" for n in mv)
out = run(frame + ref + q, "--scene", "--out", D / "render" / "frame.glb", "--view", "iso", "--size", 1600, "--render", D / "render" / "frame_iso.png")
(D / "frame.sculta").write_text(C + frame + ref)
print("CUT (area check, DXF vs 3D)")
for p in P + WALLS:
    m = re.search(rf"- {p['name']}: .*?vol=([\d.]+)", out); t = T
    f32 = 16 * math.sin(math.pi / 16)
    a = (p["b"]-p["a"])*(p["v1"]-p["v0"]) - sum(w*h for _,_,w,h in p["r"]) - sum(f32*r*r for *_,r in p["c"]) - NW * NH * len(p.get("n", [])) - CUTOFF.get(p["name"], 0)
    v = float(m[1]) / t; print(f"  {p['name']:10}{p['b']-p['a']:7.1f} x {p['v1']-p['v0']:5.1f}  diff {v-a:+.2f} mm2"); assert abs(v - a) < 1, p["name"]
for i, (x, z) in enumerate(WCLIP):   # holes must meet the clips, also after row_t changes
    m = re.search(rf"- wall_clip_{i+1}: .*?bbox=\[([^\]]+)\]\.\.\[([^\]]+)\]", out); lo, hi = (float(m[k].split(",")[2]) for k in (1, 2))
    assert abs((lo + hi) / 2 - z) < 1, "wall holes no longer meet the clips, update WCLIP"
print("CLEARANCE"); print("\n".join("  " + l[:110] for l in out.splitlines() if "clearance" in l and ("CLEAR" not in l or re.search(r"min_dist=0\.", l))) or "  all clear")
print(out.splitlines()[0]); print(re.search(r"- upright_right_upper.*", out)[0][:200])
# Fit check: electronics, cables and new printed parts against every part near them. Faces may touch, volumes may not overlap.
B = {m[1]: [[float(v) for v in m[i].split(",")] for i in (2, 3)] for m in re.finditer(r"- (\w+): .*?bbox=\[([^\]]+)\]\.\.\[([^\]]+)\]", out)}
new = [n for n in B if re.match("low_nuts|top_washers|dome_nuts|col_wire_|strip_wire_|bay_|plug_|main_|io_|trunk_|data_|pigtail_|wago_|splice_|standoff_|tray|grommet|led_|strip_|backwall_|wall_|cover_|joint_", n)]
near = [(m, n) for i, m in enumerate(B) for n in list(B)[i+1:] if (m in new or n in new) and all(B[m][0][k] - 1.5 < B[n][1][k] and B[n][0][k] - 1.5 < B[m][1][k] for k in range(3))]
near = [q for q in near if frozenset(q) not in JOINED]
hits = []
pool = ThreadPoolExecutor(max(1, min(4, (os.cpu_count() or 2) // 2)))
batch = lambda i: run(frame + ref + "".join(f"clearance({m}, {n})\n" for m, n in near[i::4]))
seen = [l for o in pool.map(batch, range(4)) for l in o.splitlines() if "clearance(" in l]
assert len(seen) >= len(near), "some pairs were not checked"
for l in seen:
    g = re.search(r"clearance\((.*?)\): CONTACT.*aabb_gap=\[([^\]]+)\]", l)
    if "INTERSECTING" in l: hits.append(re.search(r"clearance\((.*?)\)", l)[1])
    elif g and max(map(float, g[2].split(","))) < -0.01: hits.append(g[1])
# Outer boxes overlap for parts that pass through an opening, so measure the shared volume.
def overlaps(h):
    m, n = h.split(", ")
    if not re.search("grommet|trunk_|data_|pigtail_|io_|splice_|backwall_|_wire_|dome_nuts", h): return True
    q = subprocess.run(["sculta", "eval"], input=C + frame + f"both = {m} | intersect({n})\n", text=True, capture_output=True); q = q.stdout + q.stderr
    v = re.search(r"- both: .*?vol=([\d.]+)", q)
    return float(v[1]) > 0.5 if v else "empty result" not in q
hits = [h for h, bad in zip(hits, pool.map(overlaps, hits)) if bad]
print(f"FIT  {len(near)} nearby pairs checked, {len(hits)} overlaps {hits}"); assert near and not hits
print("DATA CABLES, length including 58 mm for the plugs outside the jacks, max 1500")
for b in range(1, 9): print(f"  bay {b}: {LEN[f'data_{b}'] + 58:6.0f} mm, tightest bend {TIGHT[f'data_{b}']:.1f} mm")
print("PIGTAILS, max 150"); print("  " + ", ".join(f"{n[8:]}: {LEN[n]:.0f}" for n in WIRE if n.startswith("pigtail")))
print("TRUNK PIECES, tightest bend"); print("  " + ", ".join(f"{n[6:]}: {LEN[n]:.0f} mm, R{TIGHT[n]:.0f}" for n in WIRE if n.startswith("trunk")))
assert all(LEN[f"data_{b}"] + 58 < 1500 for b in range(1, 9)) and all(LEN[n] < 150 for n in WIRE if n.startswith("pigtail"))
print("COLUMN WIRES, estimated routes, no slack"); print("  board to plug: " + ", ".join(f"{k+1}: {LEN[f'col_wire_{k+1}']:.0f}" for k in range(32))); print(f"  strip to plug: {LEN['strip_wire_1']:.0f}")
nofront = "".join(f'del("{n}")\n' for n in ["backwall_1", "backwall_2"] + [f"wall_clip_{i+1}" for i in range(16)] + [f"wall_{k}_{i+1}" for k in ("stop", "latch") for i in range(8)] + ["acrylic", "studs", "spacers", "lock_nuts", "lock_rings", "low_nuts", "top_washers", "dome_nuts"] + [f"top_{i}" for i in (1,2,3,4)] + [f"front_{i}" for i in (1,2,3,4)])
jobs = [pool.submit(run, *a) for a in [
    (frame + ref + nofront, "--scene", "--view", "iso", "--size", 1600, "--render", D / "render" / "base_open.png"),
    (frame + ref + nofront, "--scene", "--view", "top", "--size", 2400, "--render", D / "render" / "wiring_top.png"),
    (frame + ref, "--scene", "--view", "back", "--size", 1600, "--render", D / "render" / "frame_back.png"),
    (f"\nrib = f_rib(0){PRINT}\n", "--view", "iso", "--size", 800, "--render", D / "render" / "rib.png")]]
for j in jobs: j.result()
