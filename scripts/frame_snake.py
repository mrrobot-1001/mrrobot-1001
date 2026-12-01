"""Frame snk's output: snk routes the snake through a lane outside the grid, so draw the box around that lane too.
Usage: python3 scripts/frame_snake.py dist/snake-dark.svg dist/snake-light.svg"""
import re, sys

PAD = 6  # gap between snake lane and frame
assert sys.argv[1:], "pass the snake SVG paths"

for path in sys.argv[1:]:
    s = open(path).read()
    pts = [(float(x), float(y)) for x, y in re.findall(r"translate\((-?[\d.]+)px,\s*(-?[\d.]+)px\)", s)]
    assert pts, f"{path}: no snake positions found, snk output format changed"
    # grid cells sit at slot+2 in a 16px slot; snake segments are translated to the slot origin
    cells = [(float(x) - 2, float(y) - 2) for x, y in re.findall(r'<rect class="c[^"]*" x="(-?[\d.]+)" y="(-?[\d.]+)"', s)]
    assert cells, f"{path}: no grid cells found"
    gx0, gy0 = min(c[0] for c in cells), min(c[1] for c in cells)
    gx1, gy1 = max(c[0] for c in cells) + 16, max(c[1] for c in cells) + 16
    sx0, sy0 = min(p[0] for p in pts), min(p[1] for p in pts)
    sx1, sy1 = max(p[0] for p in pts) + 16, max(p[1] for p in pts) + 16
    # same margin on every side, wide enough for the snake's outside lane, so the grid stays centred
    m = max(gx0 - sx0, gy0 - sy0, sx1 - gx1, sy1 - gy1, 0) + PAD
    x0, y0, x1, y1 = gx0 - m, gy0 - m, gx1 + m, gy1 + m
    bar = re.search(r'<rect class="u[^"]*"[^>]*y="(-?[\d.]+)"', s)
    bottom = max(float(bar.group(1)) + 12, y1) + 4 if bar else y1 + 4
    vb = (x0 - 4, y0 - 4, x1 - x0 + 8, bottom - y0 + 4)
    s, n = re.subn(r'viewBox="[^"]*" width="[^"]*" height="[^"]*"',
                   'viewBox="{:g} {:g} {:g} {:g}" width="{:g}" height="{:g}"'.format(*vb, vb[2], vb[3]), s, count=1)
    assert n == 1, f"{path}: svg header not found"
    frame = f'<rect x="{x0:g}" y="{y0:g}" width="{x1 - x0:g}" height="{y1 - y0:g}" rx="10" fill="none" stroke="#8b949e" stroke-opacity=".35"/>'
    s = s.replace("</style>", "</style>" + frame, 1)
    open(path, "w").write(s)
    print(path, "viewBox", vb)
