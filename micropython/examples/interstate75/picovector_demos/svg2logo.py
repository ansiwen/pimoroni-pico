"""Turns an SVG file into the logo of the logo.py demo. Runs on your computer, not on the panel.

    pip install svgelements
    python svg2logo.py logo.svg > logo_data.py

Only filled shapes in plain colours are supported: convert text and strokes to paths first.
"""
import sys

from svgelements import SVG, Close, Color, Line, Move, Path, Shape, Text

WIDTH, HEIGHT = 128, 64
TOLERANCE = 0.03  # pixels, small enough for the demo to zoom in
MAX_POINTS = 1024  # that PicoVector can draw in one go


def warn(message):
    print("Warning:", message, file=sys.stderr)


def flatten(segment, t0, t1, p0, p1, depth=0):
    # Points of a curve after p0, close enough to it
    points = [segment.point(t0 + (t1 - t0) * i / 4) for i in (1, 2, 3)]
    off = max(abs(p - (p0 + (p1 - p0) * ((i + 1) / 4))) for i, p in enumerate(points))
    if off <= tolerance or depth == 8:
        return [p1]
    middle = (t0 + t1) / 2
    return (flatten(segment, t0, middle, p0, points[1], depth + 1)
            + flatten(segment, middle, t1, points[1], p1, depth + 1))


layers = []  # (red, green, blue), is even-odd, paths
for element in SVG.parse(sys.argv[1], reify=True).elements():
    if isinstance(element, Text):
        warn("text is left out, convert it to paths")
    if not isinstance(element, Shape) or element.values.get("visibility") == "hidden":
        continue
    if element.stroke is not None and element.stroke.value is not None and element.stroke_width:
        warn("a stroke is left out, convert it to a path")
    fill = element.fill
    if "url(" in str(element.values.get("fill")):
        warn("a gradient or pattern is drawn in grey")
        fill = Color("grey")
    if fill is None or fill.value is None or fill.alpha == 0:
        continue
    if fill.alpha < 255:
        warn("a transparent colour is drawn opaque")
    layers.append(((fill.red, fill.green, fill.blue), element.values.get("fill-rule") == "evenodd", Path(element)))

if not layers:
    sys.exit("No filled shapes found")

# Fit the logo to the panel, with its centre at 0, 0
boxes = [path.bbox() for _, _, path in layers]
left, top = min(b[0] for b in boxes), min(b[1] for b in boxes)
right, bottom = max(b[2] for b in boxes), max(b[3] for b in boxes)
scale = min(WIDTH / (right - left), HEIGHT / (bottom - top))
tolerance = TOLERANCE / scale

print(f'"""Made from {sys.argv[1]} by svg2logo.py"""')
print("from array import array\n")
print("# (red, green, blue), is even-odd, paths of x, y pairs")
print("LAYERS = (")
for rgb, even_odd, path in layers:
    contours = []
    for segment in path:
        if isinstance(segment, Move):
            contours.append([segment.end])
        elif isinstance(segment, (Line, Close)):
            if segment.end is not None:
                contours[-1].append(segment.end)
        else:
            contours[-1] += flatten(segment, 0, 1, segment.start, segment.end)
    if sum(len(c) for c in contours) > MAX_POINTS:
        warn(f"a shape has more than {MAX_POINTS} points and won't be drawn, split or simplify it")
    print(f"    ({rgb}, {even_odd}, (")
    for contour in contours:
        points = [f"{(p.x - (left + right) / 2) * scale:.2f}, {(p.y - (top + bottom) / 2) * scale:.2f}" for p in contour]
        if points[0] == points[-1]:
            points.pop()
        if len(points) > 2:
            print(f'        array("f", ({", ".join(points)})),')
    print("    )),")
print(")")
