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
# Outer boxes also overlap for a part inside or through another, so measure the shared volume of those
real = []
for h in hits:
    m, n = h.split(", ")
    r = subprocess.run(["sculta", "eval"], input=code + f"\nboth = {m} | intersect({n})\n", text=True, capture_output=True); t = r.stdout + r.stderr
    v = re.search(r"- both: .*?vol=([\d.]+)", t)
    if v and float(v[1]) > 0.5: real.append((h, float(v[1])))
    elif not v and "empty result" not in t: real.append((h, "unclear: " + t[-120:]))
print(f"PROPOSED PARTS  {len(new)} parts, {len(pairs)} nearby pairs, {len(touch)} touching, {len(hits)} measured, {len(real)} overlaps {real}")
if "--render" in sys.argv:
    top = ["acrylic", "studs", "spacers", "lock_nuts", "lock_rings"]
    J = [("riser_iso.png", ["wall_back"], "iso"), ("riser_box.png", ["wall_back", "skin_left", "skin_right", *[f"backing_{i}" for i in range(1, 5)], "panel_pins", *top], "iso"), ("riser_back.png", ["wall_back"], "back")]
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda j: run("".join(f'del("{n}")\n' for n in j[1]), "--scene", "--view", j[2], "--size", 1600, "--render", D / "render" / j[0]), J))
sys.exit(bool(real))
