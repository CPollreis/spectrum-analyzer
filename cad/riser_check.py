"""Overlap check and renders for the PROPOSED riser: python3 -I cad/riser_check.py  (run cad/build.py first)"""
import pathlib, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
D = pathlib.Path(__file__).resolve().parent
ris = (D / "riser_proposed.sculta").read_text() + "\n" + (D / "skin_proposed.sculta").read_text()
code = (D / "frame.sculta").read_text() + "\n" + ris
new = re.findall(r"^(\w+) = (?:f_|box|tube|cyl|extrude2d)", ris, re.M)
def run(extra, *a):
    r = subprocess.run(["sculta", "eval", *map(str, a)], input=code + "\n" + extra, text=True, capture_output=True)
    if r.returncode: sys.exit(r.stdout[-2000:] + r.stderr[-2000:])
    return r.stdout
out = run("", "--scene")
B = {m[1]: [[float(v) for v in m[i].split(",")] for i in (2, 3)] for m in re.finditer(r"- (\w+): .*?bbox=\[([^\]]+)\]\.\.\[([^\]]+)\]", out)}
missing = [n for n in new if n not in B]; assert not missing, missing
bad = re.findall(r"- (\w+): .*?(?:WT=(?!ok)|NM=[1-9])", out); assert not bad, bad
pairs = [(m, n) for i, m in enumerate(B) for n in list(B)[i+1:] if (m in new or n in new) and all(B[m][0][k] - 1 < B[n][1][k] and B[n][0][k] - 1 < B[m][1][k] for k in range(3))]
hits, touch = [], []
for l in run("".join(f"clearance({m}, {n})\n" for m, n in pairs)).splitlines():
    g = re.search(r"clearance\((.*?)\): (.*)", l)
    if not g or "CLEAR" in g[2].split()[0]: continue
    a = re.search(r"aabb_gap=\[([^\]]+)\]", l); deep = a and max(map(float, a[1].split(","))) < -0.01
    (hits if "INTERSECTING" in l or deep else touch).append(g[1])
# One evaluation with only the named parts, all shared dimensions kept. The full model takes 4 s each time.
part = lambda l: (m := re.match(r"(\w+) = ", l)) and m[1] in B and m[1]
def shared(m, n, move=""):
    c = "\n".join(l for l in code.splitlines() if not part(l) or part(l) in (m, n)) + f"\nboth = {m}{move} | intersect({n})\n"
    r = subprocess.run(["sculta", "eval"], input=c, text=True, capture_output=True); t = r.stdout + r.stderr
    v = re.search(r"- both: .*?vol=([\d.]+)", t)
    return float(v[1]) if v else 0.0 if "empty result" in t else "unclear: " + t[-160:]
pool = ThreadPoolExecutor(4)
# Outer boxes also overlap for a part inside or through another, so measure the shared volume of those
real = [(h, v) for h, v in zip(hits, pool.map(lambda h: shared(*h.split(", ")), hits)) if isinstance(v, str) or v > 0.5]
print(f"PROPOSED PARTS  {len(new)} parts, {len(pairs)} nearby pairs, {len(touch)} touching, {len(hits)} measured, {len(real)} overlaps {real}")
# Every tape pad must touch a part on both faces. Shift the pads 0.1 into each side: shared volume / 0.1 = bonded area.
TAPE = {"tape_front": (1, ["skin_left", "skin_mid", "skin_right"], [f"backing_{i}" for i in range(1, 5)]), "tape_strips": (1, [f"front_{i}" for i in range(1, 5)], [f"rib_{i}" for i in range(1, 8)] + ["upright_left_lower", "upright_right_lower"]),
        "tape_side_block": (0, ["skin_side_left", "riser_block_5"], ["riser_block_1", "skin_side_right"]), "tape_side_upright": (0, ["skin_side_left", "upright_right_lower", "upright_right_upper"], ["upright_left_lower", "upright_left_upper", "skin_side_right"])}
weak, jobs = [], []
for t, (ax, *sides) in TAPE.items():
    for k, group in zip((-1, 1), sides):
        d = [0, 0, 0]; d[ax] = 0.1 * k
        jobs.append((t, k, [pool.submit(shared, t, g, f" | move({d[0]}, {d[1]}, {d[2]})") for g in group]))
for t, k, js in jobs:
    full = float(re.search(rf"- {t}: .*?vol=([\d.]+)", out)[1]); got = [j.result() for j in js]   # 1 mm thick, so volume = area
    assert not any(isinstance(g, str) for g in got), got
    got = sum(got) * 10; print(f"  {t} side {k:+d}: {got:.0f} of {full:.0f} mm2 bonded"); weak += [t] if got < .95 * full else []
real += weak
if "--render" in sys.argv:
    scr = [n for n in new if n.startswith("screen_")] + ["helper_plate"]
    top = ["acrylic", "studs", "spacers", "lock_nuts", "lock_rings", "top_washers", "dome_nuts"]
    J = [("riser_iso.png", ["wall_back"], "iso"), ("riser_box.png", ["wall_back", "skin_left", "skin_mid", "skin_right", *scr, *[f"backing_{i}" for i in range(1, 5)], "panel_pins", *top], "iso"), ("riser_back.png", ["wall_back"], "back")]
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda j: run("".join(f'del("{n}")\n' for n in j[1]), "--scene", "--view", j[2], "--size", 1600, "--render", D / "render" / j[0]), J))
sys.exit(bool(real))
