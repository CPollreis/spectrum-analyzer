"""Draws every picture in the docs: python3 -I cad/guide.py [name ...]   (run cad/build.py first)
CAD pictures come from frame.sculta, riser_proposed.sculta and skin_proposed.sculta. Board and circuit pictures come from the KiCad files.
Needs sculta, rsvg-convert, magick and KiCad. Writes docs/images/*.png. With names, only pictures whose name starts with one of them are drawn."""
import base64, json, math, pathlib, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
D = pathlib.Path(__file__).resolve().parent; ROOT = D.parent; OUT = ROOT / "docs" / "images"; OUT.mkdir(exist_ok=True)
TMP = pathlib.Path(tempfile.mkdtemp())
KICAD = shutil.which("kicad-cli") or "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
SRC = [l for f in ("frame", "riser_proposed", "skin_proposed") for l in (D / f"{f}.sculta").read_text().splitlines()]
GREY, NEW, ACR = (.80, .80, .81), (1.0, .70, .08), (.62, .86, 1.0, .5)
RED, INK = "#d6201f", "#111"

def scene(parts, extra=""):
    """parts = [(name regex, style or None, move or None)], first match wins, no match = left out. None keeps the CAD color."""
    out = []
    for l in SRC:
        m = re.match(r"([A-Za-z]\w*) = ", l)
        if not (m and " | mat(" in l): out.append(l); continue
        hit = next((p for p in parts if re.fullmatch(p[0], m[1])), None)
        if not hit: continue
        body, mat = l.rsplit(" | mat(", 1); st, mv = hit[1], hit[2] if len(hit) > 2 else None
        if mv: body += f" | move({mv[0]}, {mv[1]}, {mv[2]})"
        mat = f' | mat("g{hit[0][:3]}{abs(hash(str(st))) % 999}", color={st}, roughness=0.9)' if st else " | mat(" + mat
        out.append(body + mat)
    return "\n".join(out) + "\n" + extra

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")
def label(x, y, text, size=26, anchor="middle"):
    lines = text.split("\n"); w = max(len(t) for t in lines) * size * .56 + size * .9; h = len(lines) * size * 1.2 + size * .5
    x0 = x - w / 2 if anchor == "middle" else x
    return f'<rect x="{x0:.0f}" y="{y - h / 2:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{size * .3:.0f}" fill="#fff" stroke="{INK}" stroke-width="2"/>' + "".join(
        f'<text x="{x0 + w / 2:.0f}" y="{y - h / 2 + size * 1.13 + i * size * 1.2:.0f}" font-size="{size}" font-weight="600" text-anchor="middle" fill="{INK}">{esc(t)}</text>' for i, t in enumerate(lines))
def lead(x, y, a, b): return f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{a:.0f}" y2="{b:.0f}" stroke="{INK}" stroke-width="2.5"/><circle cx="{a:.0f}" cy="{b:.0f}" r="6" fill="{INK}"/>'
def arrow(a, b, c, d, w=9, col=RED):
    t = math.atan2(d - b, c - a); h = w * 3; e, f = c - h * .8 * math.cos(t), d - h * .8 * math.sin(t)
    p = [(c, d)] + [(c - h * math.cos(t + s), d - h * math.sin(t + s)) for s in (.5, -.5)]
    return f'<line x1="{a:.0f}" y1="{b:.0f}" x2="{e:.0f}" y2="{f:.0f}" stroke="{col}" stroke-width="{w}"/><polygon points="{" ".join(f"{q:.0f},{r:.0f}" for q, r in p)}" fill="{col}"/>'
def compose(name, png, w, h, over, view=None):
    """Put the drawing on top of a picture. view = part of the picture to show, in its own pixels."""
    b = base64.b64encode(pathlib.Path(png).read_bytes()).decode(); x, y, vw, vh = view or (0, 0, w, h)
    s = f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Helvetica, Arial"><rect width="{w}" height="{h}" fill="#fff"/>'
    iw, ih = size(png); k = w / vw
    s += f'<image xlink:href="data:image/png;base64,{b}" x="{-x * k}" y="{-y * k}" width="{iw * k}" height="{ih * k}"/>{over}</svg>'
    f = TMP / f"{name}.svg"; f.write_text(s)
    sh("rsvg-convert", "--unlimited", f, "-o", TMP / f"{name}_c.png"); sh("magick", TMP / f"{name}_c.png", "-dither", "None", "-colors", "200", "-strip", f"PNG8:{OUT / name}.png")
def sh(*a, **k):
    r = subprocess.run([*map(str, a)], capture_output=True, text=True, **k)
    if r.returncode: sys.exit(f"{a[0]}: " + r.stdout[-1500:] + r.stderr[-1500:])
    return r.stdout
def size(p): return tuple(map(int, sh("magick", "identify", "-format", "%w %h", p).split()))

def cad(name, parts, target, d, oh, wh=(1500, 850), labels=(), arrows=(), extra="", fs=26, plain=False):
    """d = direction from the target to the eye, oh = picture height in mm. Labels: (text, 3D point or None, (x, y) as a fraction of the picture)."""
    w, h = wh; n = math.sqrt(sum(q * q for q in d)); d = [q / n for q in d]; up = (0, 0, 1) if abs(d[2]) < .99 else (0, 1, 0)
    cross = lambda a, b: (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]); dot = lambda a, b: sum(p * q for p, q in zip(a, b))
    f = [-q for q in d]; r = cross(f, up); n = math.sqrt(dot(r, r)); r = [q / n for q in r]; u = cross(r, f)
    P = lambda p: (w / 2 + dot([a - b for a, b in zip(p, target)], r) * h / oh, h / 2 - dot([a - b for a, b in zip(p, target)], u) * h / oh)
    (TMP / f"{name}.json").write_text(json.dumps(dict(eye=[t + q * 3000 for t, q in zip(target, d)], target=list(target), up=list(up), width=w, height=h, ortho_height=oh)))
    (TMP / f"{name}.sculta").write_text(scene(parts, extra))
    sh("sculta", "render", "--scene", "--camera", TMP / f"{name}.json", "--out", TMP / f"{name}.png", TMP / f"{name}.sculta")
    sh("magick", TMP / f"{name}.png", "-level", "0,92%", "-gamma", "1.35", TMP / f"{name}_w.png")
    o = "".join(arrow(*P(a), *P(b)) for a, b in arrows)
    for t, p, (x, y) in labels:
        if p: o += lead(x * w, y * h, *P(p))
    o += "".join(label(x * w, y * h, t, fs) for t, p, (x, y) in labels)
    compose(name, TMP / f"{name}_w.png", w, h, o)

def board(name, png, view, labels=(), arrows=(), w=1500, fs=26, edge=None):
    """Board picture. view and label targets are in the pixels of the png, label places are fractions of the finished picture."""
    x, y, vw, vh = view; k = w / vw; h = round(vh * k); P = lambda p: ((p[0] - x) * k, (p[1] - y) * k)
    o = "".join(arrow(*P(a), *P(b)) for a, b in arrows)
    if edge: (a, b), (c, d) = P(edge[:2]), P(edge[2:]); o = f'<path fill="#fff" fill-rule="evenodd" d="M0 0H{w}V{h}H0Z M{a:.0f} {b:.0f}H{c:.0f}V{d:.0f}H{a:.0f}Z"/>' + o   # hide the render background
    for t, p, (lx, ly) in labels:
        if p: o += lead(lx * w, ly * h, *P(p))
    compose(name, png, w, h, o + "".join(label(lx * w, ly * h, t, fs) for t, p, (lx, ly) in labels), view)
def render3d(name, b, rot):
    p = TMP / f"{name}.png"; sh(KICAD, "pcb", "render", "--rotate", rot, "--perspective", "--quality", "high", "--background", "transparent", "-w", 1600, "-h", 1100, "-o", p, ROOT / f"hardware/{b}/{b}.kicad_pcb")
    sh("magick", p, "-trim", "+repage", "-bordercolor", "none", "-border", 20, "-resize", "1200x", p); compose(name, p, *size(p), "")
SHEETS = {}
def sheets():
    if SHEETS: return
    for b in ("bay_board", "main_board"):
        sh(KICAD, "sch", "export", "svg", "--no-background-color", "--exclude-drawing-sheet", "-o", TMP / b, ROOT / f"hardware/{b}/{b}.kicad_sch")
        for f in (TMP / b).glob("*.svg"): sh("rsvg-convert", "-w", 5000, f, "-o", f.with_suffix(".png")); SHEETS[f.stem] = f.with_suffix(".png")
def circuit(name, sheet, view, labels=(), w=1500, fs=26, pad=(0, 0)):
    """Cut from a schematic page, measured on a page 2296 wide. pad = blank room above and below for labels."""
    k = 5000 / 2296; v = [q * k for q in view]; cut = TMP / f"{name}_s.png"
    sh("magick", SHEETS[sheet], "-crop", f"{v[2]:.0f}x{v[3]:.0f}+{v[0]:.0f}+{v[1]:.0f}", "+repage", "-background", "white", "-flatten", cut)
    q = w / view[2]; full = (0, -pad[0] * k, v[2], v[3] + (pad[0] + pad[1]) * k)
    board(name, cut, full, [(t, ((p[0] - view[0]) * k, (p[1] - view[1]) * k) if p else None, l) for t, p, l in labels], w=w, fs=fs)

PICS = {}
def pic(name, fn, *a, **k): PICS[name] = lambda: fn(name, *a, **k)
exec((D / "guide_pics.py").read_text())

want = sys.argv[1:]; todo = [n for n in PICS if not want or any(n.startswith(q) for q in want)]
if any(n.startswith('circuit') for n in todo): sheets()
with ThreadPoolExecutor(4) as ex:
    for n, _ in zip(todo, ex.map(lambda n: PICS[n](), todo)): print("  " + n)
shutil.rmtree(TMP); print(f"{len(todo)} pictures in docs/images")
