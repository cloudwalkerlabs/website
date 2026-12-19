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

SKY = "#2B6CD9"
SKY_LIGHT = "#5B9BF0"
NIGHT = "#12203A"
SLATE = "#5A6A86"
WHITE = "#FFFFFF"

# The mark: "the cloud walks", soft stride. Drawn on a 120 grid, cropped to 20..100.
VIEWBOX = "20 20 80 80"


def mark_body(color):
    return (
        f'<g transform="translate(0 4)">'
        f'<g fill="{color}">'
        '<circle cx="38" cy="46" r="14"/><circle cx="60" cy="40" r="20"/>'
        '<circle cx="82" cy="46" r="14"/><rect x="38" y="46" width="44" height="14"/>'
        "</g>"
        f'<g fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M62 57 Q72 70 71 87 L79 87"/><path d="M58 57 Q55 74 44 84 L49 89"/>'
        "</g></g>"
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
for name, color in [("logo-mark.svg", SKY), ("logo-mark-night.svg", NIGHT), ("logo-mark-white.svg", WHITE)]:
    write(name, svg(VIEWBOX, mark_body(color), "Cloudwalker Labs"))

# Favicon: sky blue, lighter blue when the browser chrome is dark.
fav_body = (
    '<g transform="translate(0 4)">'
    f'<g style="fill:var(--c)"><circle cx="38" cy="46" r="14"/><circle cx="60" cy="40" r="20"/>'
    '<circle cx="82" cy="46" r="14"/><rect x="38" y="46" width="44" height="14"/></g>'
    '<g fill="none" style="stroke:var(--c)" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M62 57 Q72 70 71 87 L79 87"/><path d="M58 57 Q55 74 44 84 L49 89"/></g></g>'
)
fav_style = "<style>svg{--c:%s}@media (prefers-color-scheme: dark){svg{--c:%s}}</style>" % (SKY, SKY_LIGHT)
write("favicon/favicon.svg", svg(VIEWBOX, fav_body, "Cloudwalker Labs", fav_style))

# App icon source: mark centred on a white square with padding (for apple-touch / PWA).
write(
    "favicon/app-icon.svg",
    svg("0 0 120 120", '<rect width="120" height="120" fill="#FFFFFF"/>'
        '<g transform="translate(14.4 14.1) scale(1.2) translate(-22 -22)">' + mark_body(SKY) + "</g>",
        "Cloudwalker Labs"),
)

# --- Lockups ----------------------------------------------------------------
bold, medium = instance(700), instance(500)
SIZE = 40
GAP = 14
MARK = 80  # the mark spans x 0..80 and y 0..80 in lockup space

d1, x_end, b1 = text_path(bold, "cloudwalker", SIZE, MARK + GAP, 0)
d2, x_end2, b2 = text_path(medium, " labs", SIZE, x_end, 0)
ink_top = min(b1[1], b2[1])
ink_bottom = max(b1[3], b2[3])
# Centre the word's ink box on the mark's vertical middle.
shift = MARK / 2 - (ink_top + ink_bottom) / 2
width = round(max(b1[2], b2[2]) + 2, 1)


def lockup(mark_color, word_color, labs_color):
    body = (
        f'<svg x="0" y="0" width="{MARK}" height="{MARK}" viewBox="{VIEWBOX}">{mark_body(mark_color)}</svg>'
        f'<g transform="translate(0 {shift:.2f})">'
        f'<path fill="{word_color}" d="{d1}"/><path fill="{labs_color}" d="{d2}"/></g>'
    )
    return svg(f"0 0 {width} {MARK}", body, "Cloudwalker Labs")


write("logo-lockup.svg", lockup(SKY, NIGHT, SLATE))
write("logo-lockup-white.svg", lockup(WHITE, WHITE, "#C9D3E3"))

# Wordmark alone, cropped to its ink with a little padding.
pad = 4
wm_h = ink_bottom - ink_top + 2 * pad
wm_body = (f'<g transform="translate({-(b1[0]) + pad:.2f} {-ink_top + pad:.2f})">'
           f'<path fill="{NIGHT}" d="{d1}"/><path fill="{SLATE}" d="{d2}"/></g>')
wm_w = b2[2] - b1[0] + 2 * pad
write("logo-wordmark.svg", svg(f"0 0 {wm_w:.1f} {wm_h:.1f}", wm_body, "Cloudwalker Labs"))
