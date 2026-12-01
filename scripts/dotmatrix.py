"""Render the profile's round-dot LED matrix SVGs into assets/. Run: python3 scripts/dotmatrix.py"""
import math, os

G = """A .###. #...# #...# ##### #...# #...# #...#
B ####. #...# #...# ####. #...# #...# ####.
C .###. #...# #.... #.... #.... #...# .###.
D ####. #...# #...# #...# #...# #...# ####.
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .###. #...# #.... #.### #...# #...# .####
H #...# #...# #...# ##### #...# #...# #...#
I .###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.
J ..### ...#. ...#. ...#. ...#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# #...# ##..# #.#.# #..## #...# #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
Q .###. #...# #...# #...# #.#.# #..#. .##.#
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# #.#.# .#.#.
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z ##### ....# ...#. ..#.. .#... #.... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
1 ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ####. ....# ....# .###. ....# ....# ####.
4 ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 ..##. .#... #.... ####. #...# #...# .###.
7 ##### ....# ...#. ..#.. .#... .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ...#. .##..
> .#... ..#.. ...#. ....# ...#. ..#.. .#...
$ ..#.. .#### #.#.. .###. ..#.# ####. ..#..
. ..... ..... ..... ..... ..... .##.. .##..
, ..... ..... ..... ..... .##.. ..#.. .#...
/ ..... ....# ...#. ..#.. .#... #.... .....
- ..... ..... ..... ##### ..... ..... .....
' ..#.. ..#.. .#... ..... ..... ..... .....
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
: ..... .##.. .##.. ..... .##.. .##.. ....."""
FONT = {l[0]: l[2:].split() for l in G.splitlines()}
FONT[" "] = ["....."] * 7
GREEN, DIM = "#00ff9c", "#0f2a20"


def dots(path_pts):
    # zero-length segments + round caps = one compact path of circles
    return "".join(f"M{x:g} {y:g}h0" for x, y in path_pts)


def lit(text, p):
    pts, cols = [], len(text) * 6 - 1
    for i, ch in enumerate(text.upper()):
        for r, row in enumerate(FONT[ch]):  # KeyError = glyph missing, add it above
            pts += [((i * 6 + c + 1) * p, (r + 1) * p) for c, b in enumerate(row) if b == "#"]
    return pts, cols


def sign(name, lines, p, color=GREEN, cycle=4.0, loop=True, center=True):
    """LED sign. Each line wipes in left to right; several lines take turns."""
    parsed = [lit(t, p) for t in lines]
    cols = max(c for _, c in parsed)
    W, H = (cols + 2) * p, 9 * p
    n, body = len(lines), []
    for k, (pts, c) in enumerate(parsed):
        off = ((cols - c) // 2) * p if center else 0
        w = (c + 2) * p
        if loop:  # slot k of n: wipe in over first 35%, hold, hide
            a, b = k / n, (k + 1) / n
            kt = sorted({0, a, a + 0.35 / n, b - 0.001, b, 1})
            val = lambda t: 0 if t < a or t >= b else (w if t >= a + 0.35 / n else 0)
            anim = f'<animate attributeName="width" dur="{cycle * n}s" repeatCount="indefinite" keyTimes="{";".join(f"{t:.4f}" for t in kt)}" values="{";".join(str(val(t)) for t in kt)}"/>'
        else:
            anim = f'<animate attributeName="width" from="0" to="{w}" dur="{len(lines[k]) * 0.06 + 0.4:.2f}s" fill="freeze"/>'
        body.append(
            f'<clipPath id="c{k}"><rect x="0" y="0" width="0" height="{H}">{anim}</rect></clipPath>'
            f'<path clip-path="url(#c{k})" transform="translate({off} 0)" d="{dots(pts)}" stroke="{color}" stroke-width="{p * 0.8:g}" stroke-linecap="round" filter="url(#g)"/>'
        )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><pattern id="m" width="{p}" height="{p}" patternUnits="userSpaceOnUse"><circle cx="0" cy="0" r="{p * 0.38:g}" fill="{DIM}"/><circle cx="{p}" cy="0" r="{p * 0.38:g}" fill="{DIM}"/><circle cx="0" cy="{p}" r="{p * 0.38:g}" fill="{DIM}"/><circle cx="{p}" cy="{p}" r="{p * 0.38:g}" fill="{DIM}"/></pattern>
<filter id="g" x="-5%" y="-30%" width="110%" height="160%"><feGaussianBlur stdDeviation="{p * 0.35:g}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<style>path{{animation:f 3s ease-in-out infinite}}@keyframes f{{50%{{opacity:.75}}}}</style></defs>
<rect x="{p / 2:g}" y="{p / 2:g}" width="{W - p:g}" height="{H - p:g}" fill="url(#m)"/>
{"".join(body)}
</svg>'''
    open(f"assets/{name}.svg", "w").write(svg)


def ripple(name, W, H, p, period=4.0):
    """Round-dot field with rings radiating from the centre."""
    cx, cy = W / 2, H / 2
    bands, n = {}, 24
    for y in range(p // 2, H, p):
        for x in range(p // 2, W, p):
            d = math.hypot((x - cx) / 1.0, (y - cy) * 2.2)
            bands.setdefault(int(d / (p * 1.6)) % n, []).append((x, y))
    css = "".join(f".b{k}{{animation-delay:-{period * (1 - k / n):.3f}s}}" for k in bands)
    paths = "".join(f'<path class="d b{k}" d="{dots(v)}"/>' for k, v in sorted(bands.items()))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>.d{{stroke:{GREEN};stroke-width:{p * 0.62:g};stroke-linecap:round;opacity:.07;animation:r {period}s linear infinite}}@keyframes r{{0%{{opacity:.07}}12%{{opacity:.95}}30%{{opacity:.25}}100%{{opacity:.07}}}}{css}</style>
<rect width="{W}" height="{H}" fill="#050807"/>
{paths}
</svg>'''
    open(f"assets/{name}.svg", "w").write(svg)


if __name__ == "__main__":
    ripple("banner-top", 1200, 200, 10)
    ripple("banner-bottom", 1200, 90, 10)
    sign("name", ["HARSH RANA"], 14, loop=False)
    sign("tagline", ["> INITIALIZING NEURAL LINK...", "> FULL STACK DEVELOPER", "> TRAINING MODELS. SCALING SYSTEMS.",
                     "> AI/ML + FULL STACK + SYSTEM DESIGN", "> SELF-HOSTING ON BARE METAL", "> ACCESS GRANTED. WELCOME, FRIEND."], 4)
    sign("footer", ["// WIDGETS REGENERATE EVERY 12H VIA GITHUB ACTIONS", "// CONNECTION CLOSED. SEE YOU IN THE COMMIT LOG."], 3, color="#8b949e")
    for f, t in {"h-whoami": "$ whoami", "h-stack": "$ ls ./stack", "h-deploy": "$ ./deploy --featured", "h-top": "$ top --user mrrobot-1001",
                 "h-3d": "$ render --3d contributions", "h-snake": "$ snake --eat commits"}.items():
        sign(f, [t], 5, loop=False, center=False)
