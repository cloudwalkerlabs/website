"""Generate Cloudwalker Labs brand assets (SVG) into <out_dir>.

Usage: python generate.py <font.ttf> <out_dir>
"""
import os
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

FONT, OUT = sys.argv[1], sys.argv[2]

CLOUD = "#6094D8"
NIGHT = "#12203A"
SLATE = "#5A6A86"
WHITE = "#FFFFFF"

# Hiker, with a cloud for a backpack.
VIEWBOX = "0 0 100 100"


def mark_body(cloud, hiker):
    return (
        f'<path fill="{cloud}" d="M18 54 A14 14 0 1 1 19 26.036 A18 18 0 0 1 49 20 L30 54 Z"/>'
        f'<g class="hiker" fill="{hiker}">'
        '<path d="M53 26 H69 L40 76 L16 94 L6 82 L29 64 Z '
        'M70 33 L81 45 H96 V57 H75 L63 45 Z M58 55 L74 67 L82 94 H66 L61 75 L51 67 Z"/>'
        '<circle cx="67" cy="12" r="10"/></g>'
    )


def svg(viewbox, body, title, extra=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}" role="img" aria-label="{title}">'
        f"<title>{title}</title>{extra}{body}</svg>\n"
    )


def write(name, text):
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    print("wrote", path)


def text_path(font, text, size, x0, baseline, tracking=-0.02):
    """Outline `text` as one SVG path. Returns (d, advance_end_x, ink_bounds)."""
    upm = font["head"].unitsPerEm
    scale = size / upm
    cmap = font.getBestCmap()
    gs = font.getGlyphSet()
    hmtx = font["hmtx"]
    pen = SVGPathPen(gs)
    bpen = BoundsPen(gs)
    x = x0
    for ch in text:
        gname = cmap[ord(ch)]
        t = (scale, 0, 0, -scale, x, baseline)
        gs[gname].draw(TransformPen(pen, t))
        gs[gname].draw(TransformPen(bpen, t))
        x += hmtx[gname][0] * scale + tracking * size
    return pen.getCommands(), x, bpen.bounds


def instance(weight):
    f = TTFont(FONT)
    return instancer.instantiateVariableFont(f, {"wght": weight})


# --- Marks ------------------------------------------------------------------
# Keep the cloud blue while the figure follows the browser's colour scheme.
dark_style = f"<style>@media (prefers-color-scheme: dark){{.hiker{{fill:{WHITE}}}}}</style>"
adaptive = svg(VIEWBOX, mark_body(CLOUD, NIGHT), "Cloudwalker Labs", dark_style)
write("logo-mark.svg", adaptive)
write("favicon/favicon.svg", adaptive)
for name, color in [("logo-mark-night.svg", NIGHT), ("logo-mark-white.svg", WHITE)]:
    write(name, svg(VIEWBOX, mark_body(color, color), "Cloudwalker Labs"))

# App icons use a fixed white background so the navy figure stays visible.
write(
    "favicon/app-icon.svg",
    svg("0 0 120 120", '<rect width="120" height="120" fill="#FFFFFF"/>'
        '<g transform="translate(10 12)">' + mark_body(CLOUD, NIGHT) + "</g>",
        "Cloudwalker Labs"),
)

# --- Lockups ----------------------------------------------------------------
bold, medium = instance(700), instance(500)
SIZE = 40
GAP = 10
MARK = 60

d1, x_end, b1 = text_path(bold, "cloudwalker", SIZE, MARK + GAP, 0)
d2, x_end2, b2 = text_path(medium, " labs", SIZE, x_end, 0)
ink_top = min(b1[1], b2[1])
ink_bottom = max(b1[3], b2[3])
# Centre the word's ink box on the mark's vertical middle.
shift = MARK / 2 - (ink_top + ink_bottom) / 2
width = round(max(b1[2], b2[2]) + 2, 1)


def lockup(word_color, labs_color):
    body = (
        f'<svg x="0" y="0" width="{MARK}" height="{MARK}" viewBox="{VIEWBOX}">{mark_body(CLOUD, word_color)}</svg>'
        f'<g transform="translate(0 {shift:.2f})">'
        f'<path fill="{word_color}" d="{d1}"/><path fill="{labs_color}" d="{d2}"/></g>'
    )
    return svg(f"0 0 {width} {MARK}", body, "Cloudwalker Labs")


write("logo-lockup.svg", lockup(NIGHT, SLATE))
write("logo-lockup-white.svg", lockup(WHITE, "#C9D3E3"))

# Wordmark alone, cropped to its ink with a little padding.
pad = 4
wm_h = ink_bottom - ink_top + 2 * pad
wm_body = (f'<g transform="translate({-(b1[0]) + pad:.2f} {-ink_top + pad:.2f})">'
           f'<path fill="{NIGHT}" d="{d1}"/><path fill="{SLATE}" d="{d2}"/></g>')
wm_w = b2[2] - b1[0] + 2 * pad
write("logo-wordmark.svg", svg(f"0 0 {wm_w:.1f} {wm_h:.1f}", wm_body, "Cloudwalker Labs"))
