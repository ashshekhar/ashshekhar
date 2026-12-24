# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools", "brotli"]
# ///
"""Draw the profile header: a quiet room at night, one person working at a desk.

Usage: uv run scripts/draw.py path/to/InstrumentSans-variable.ttf
Writes assets/header.svg and assets/header-phone.svg.
"""

import base64
import io
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ASSETS = Path(__file__).resolve().parent.parent / "assets"
LINES = ("Shashwat Shekhar", "Software engineer")
LABEL = "Shashwat Shekhar, software engineer. A person working on a laptop at a desk by a window at night."

SKY = [
    "#131a35",
    "#1c2650",
    "#312f69",
    "#573671",
    "#8d446f",
    "#c95f6b",
    "#ee8a6c",
    "#f8b494",
]
INK, DARK, PEACH, CORAL, MOON = "#f3f0e8", "#131a35", "#ffc9a8", "#d9505f", "#fff0e2"
WALL, FLOOR, TRIM = "#272c57", "#382b54", "#4a548f"
HOODIE, FOLD, SKIN, DENIM = "#efeaf4", "#cbc2df", "#e89c86", "#5b68a8"
MAUVE, PLUM, VIOLET, SILVER = "#b4708f", "#8d446f", "#7d5daa", "#cdc4dc"


# ---------- primitives ----------
def rect(x, y, w, h, fill, rx=0, extra=""):
    r = f' rx="{rx}"' if rx else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{r}{extra}/>'


def circle(x, y, r, fill):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def path(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}"{extra}/>'


def line(d, colour, width):
    return (
        f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
    )


def at(x, y, body, s=1, flip=False):
    """Stand a piece (drawn upward from y=0) at x, y."""
    return (
        f'<g transform="translate({x} {y}) scale({-s if flip else s} {s})">{body}</g>'
    )


def move(cls, body):
    """Motion wraps placement, so CSS transforms never replace the placing one."""
    return f'<g class="{cls}">{body}</g>'


# ---------- pieces (floor or desk top at y=0, about 2.4 units to the centimetre) ----------
def chair():
    out = rect(-4, -100, 12, 82, SILVER)
    out += line("M-42,-10 L2,-24 L48,-10", SILVER, 8)
    out += circle(-42, -7, 7, DARK) + circle(48, -7, 7, DARK) + circle(3, -7, 7, DARK)
    out += path(
        "M-52,-108 C-60,-146 -62,-190 -54,-222 Q-50,-236 -40,-232 Q-33,-228 -35,-214 "
        "C-40,-182 -38,-146 -30,-112Z",
        VIOLET,
    )
    out += rect(-50, -110, 108, 15, VIOLET, 7)
    return out


def person():
    """Seated side view facing right: headphones on, hands resting on a laptop at desk height."""
    # far leg, then near leg: thigh level with the seat, shin down to a flat shoe
    leg = (
        "M2,-140 L98,-139 Q116,-138 116,-121 Q116,-112 114,-104 L112,-20 L90,-20 L84,-96 "
        "Q82,-106 70,-106 L2,-106Z"
    )
    out = at(16, -4, path(leg, "#47528c"))
    out += path("M111,-20 L133,-22 Q136,-13 152,-11 Q160,-8 158,0 L112,0Z", "#a8404f")
    out += path(leg, DENIM)
    out += path("M86,-19 L111,-20 Q114,-12 130,-10 Q139,-7 137,0 L87,0Z", CORAL)
    # hoodie: curved back, hem at the hip, hood folded at the nape, leaning slightly in
    out += path(
        "M-22,-118 C-20,-146 -36,-168 -34,-198 C-32,-230 -14,-252 6,-259 C22,-263 38,-258 44,-246 "
        "C53,-230 52,-210 44,-188 C36,-166 36,-142 40,-116Z",
        HOODIE,
    )
    out += path("M-24,-120 Q10,-126 42,-118 L43,-106 Q10,-100 -26,-108Z", FOLD)
    out += path(
        "M20,-256 C4,-268 -22,-262 -28,-240 C-30,-230 -24,-224 -18,-226 C-10,-240 4,-246 22,-245Z",
        FOLD,
    )
    # neck and head
    out += line("M21,-254 L27,-268", SKIN, 22)
    head = circle(31, -292, 26, SKIN)
    head += path("M55,-297 Q65,-286 55,-283Z", SKIN) + path(
        "M36,-276 Q52,-264 54,-279Z", SKIN
    )
    head += path(
        "M57,-300 C55,-320 34,-327 18,-319 C3,-311 0,-290 8,-276 Q14,-266 22,-267 "
        "C17,-278 24,-280 30,-285 C34,-292 32,-304 44,-304 Q52,-303 57,-300Z",
        DARK,
    )
    # headphones: band over the crown, one cup over the ear
    head += line("M23,-298 C18,-316 22,-325 33,-324", CORAL, 7)
    head += rect(14, -303, 19, 28, CORAL, 9) + rect(19, -297, 9, 16, "#a8404f", 4)
    out += at(0, 5, head)
    out += path("M10,-258 Q24,-244 42,-254 L46,-245 Q27,-230 8,-248Z", FOLD)
    # near arm: upper arm, elbow by the desk edge, forearm along to the keys
    out += line("M12,-232 L30,-176", FOLD, 25) + line("M30,-176 L90,-193", FOLD, 19)
    out += line("M89,-193 L94,-194", HOODIE, 20)
    out += path(
        "M96,-201 C106,-205 114,-199 121,-196 Q130,-192 129,-186 L123,-186 Q120,-191 113,-191 "
        "L110,-186 Q101,-186 96,-189Z",
        SKIN,
    )
    return out


def laptop():
    """Side view on the desk; coordinates match person(), lid leaning away from the hands."""
    out = path("M147,-187 L167,-242 L173,-240 L155,-185Z", SILVER)
    out += rect(92, -187, 64, 7, SILVER, 2) + rect(92, -182, 64, 2, VIOLET)
    return out


def desk(w):
    """Desk top 180 up; the right leg is set back to leave room for knees."""
    out = rect(18, -170, 13, 170, PLUM) + rect(w - 122, -170, 13, 170, PLUM)
    out += rect(31, -170, 96, 152, "#7a3563")
    for y in (-160, -111, -62):
        out += rect(39, y, 80, 41, PLUM, 4) + rect(66, y + 12, 26, 5, SILVER, 2)
    out += rect(26, -170, w - 140, 9, "#7a3563")
    return out + rect(0, -181, w, 12, MAUVE, 3)


def lamp():
    """Jointed lamp on the desk, shade aimed right. Its light switches on once."""
    light = path("M34,-76 L70,-110 L124,0 L12,0Z", PEACH, ' fill-opacity=".17"')
    light += rect(12, -3, 112, 3, PEACH) + circle(52, -93, 9, MOON)
    out = move("lamp", light)
    out += rect(-24, -8, 46, 8, SILVER, 3)
    out += line("M-2,-8 L-24,-62 L22,-110", SILVER, 6)
    out += circle(-24, -62, 6, CORAL)
    out += path("M12,-116 Q22,-132 40,-126 L70,-110 L34,-76 L20,-100Z", CORAL)
    return out


def mug():
    return (
        line("M13,-23 q13,2 11,10 q-2,7 -12,6", PEACH, 5)
        + path("M-15,-30 H15 L13,-4 Q12,0 8,0 H-8 Q-12,0 -13,-4Z", PEACH)
        + rect(-15, -30, 30, 5, MOON, 2)
    )


def books():
    out = ""
    for x, y, w, colour in (
        (0, -16, 92, VIOLET),
        (8, -31, 80, CORAL),
        (3, -45, 72, SILVER),
    ):
        out += rect(x, y, w, 15 if y < -16 else 16, colour, 3) + rect(
            x + w - 13, y + 4, 13, 7, MOON
        )
    return out


def leaf(x, y, angle, size, colour):
    return (
        f'<path d="M0,0 C{-size * 0.42:.0f},{-size * 0.3:.0f} {-size * 0.3:.0f},{-size * 0.85:.0f} 0,{-size} '
        f'C{size * 0.3:.0f},{-size * 0.85:.0f} {size * 0.42:.0f},{-size * 0.3:.0f} 0,0Z" fill="{colour}" '
        f'transform="translate({x} {y}) rotate({angle})"/>'
    )


def plant():
    """Floor plant with mauve leaves."""
    out = line("M0,-58 L-4,-132 M0,-70 L18,-118 M-2,-84 L-22,-112", "#a35a86", 5)
    for x, y, angle, size, colour in (
        (-4, -128, -8, 66, MAUVE),
        (-4, -122, -48, 58, PLUM),
        (-3, -112, 38, 62, "#a35a86"),
        (18, -116, 62, 50, MAUVE),
        (-22, -110, -76, 48, "#a35a86"),
        (-2, -84, -104, 40, PLUM),
        (6, -80, 98, 42, PLUM),
    ):
        out += leaf(x, y, angle, size, colour)
    out += path("M-32,-62 H32 L24,-4 Q23,0 19,0 H-19 Q-23,0 -24,-4Z", "#c95f6b")
    return out + rect(-36, -68, 72, 12, "#ee8a6c", 3)


def racket():
    """Badminton racket standing on its butt: 170 long, leaned by the caller."""
    strings = "".join(f"M{x},-168 V-106 " for x in (-14, -5, 5, 14))
    strings += "".join(f"M-24,{y} H24 " for y in (-155, -143, -131, -119))
    out = '<clipPath id="bed"><ellipse cx="0" cy="-137" rx="24" ry="32"/></clipPath>'
    out += f'<g clip-path="url(#bed)">{line(strings, "#9d95bd", 1.6)}</g>'
    out += f'<ellipse cx="0" cy="-137" rx="26" ry="34" fill="none" stroke="{HOODIE}" stroke-width="6"/>'
    out += line("M-11,-106 L0,-92 L11,-106", HOODIE, 4) + line("M0,-92 V-48", SILVER, 5)
    out += rect(-7, -50, 14, 50, CORAL, 4)
    out += line("M-5,-38 L5,-44 M-5,-24 L5,-30 M-5,-10 L5,-16", "#a8404f", 3)
    return out


def shuttle():
    """Shuttlecock lying on its side, cork to the right."""
    out = path("M2,-19 L-34,-30 Q-40,-15 -34,0 L2,-5Z", HOODIE)
    out += line("M0,-15 L-34,-23 M0,-12 H-36 M0,-9 L-34,-7", "#9d95bd", 1.6)
    out += line("M-14,-22 Q-18,-12 -14,-4", "#9d95bd", 2)
    out += path("M1,-20 H5 A8,8 0 0 1 5,-4 H1Z", PEACH) + rect(-1, -20, 4, 16, CORAL)
    return out


# ---------- room ----------
def window(x, y, w, h):
    """Slanted night-to-dawn bands, moon, stars and two plain hills behind a frame."""
    step = w / 7.4
    sky = rect(x, y, w, h, SKY[0])
    for i, colour in enumerate(SKY[1:], 1):
        left = x + step * i
        sky += path(
            f"M{left:.0f},{y} H{x + w + h} V{y + h} H{left - h * 0.5:.0f}Z", colour
        )
    for fx, fy, r in (
        (0.07, 0.13, 2.4),
        (0.27, 0.1, 1.8),
        (0.33, 0.33, 2),
        (0.04, 0.46, 1.6),
        (0.48, 0.17, 1.8),
    ):
        sky += circle(round(x + w * fx), round(y + h * fy), r, INK)
    mx, my = x + w * 0.16, y + h * 0.27
    crescent = f"M{mx + 8:.0f},{my - 28:.0f} a30,30 0 1 0 22,42 a25,25 0 0 1 -22,-42Z"
    sky += move("moon", path(crescent, MOON))

    def ridge(points, colour):
        d = f"M{x},{y + h} L{x},{y + h * points[0]:.0f}"
        for cx, cy, ex, ey in zip(
            points[1::4], points[2::4], points[3::4], points[4::4]
        ):
            d += (
                f" Q{x + w * cx:.0f},{y + h * cy:.0f} {x + w * ex:.0f},{y + h * ey:.0f}"
            )
        return path(d + f" L{x + w},{y + h}Z", colour)

    sky += ridge(
        [0.74, 0.16, 0.52, 0.36, 0.74, 0.52, 0.9, 0.72, 0.66, 0.86, 0.5, 1, 0.62],
        "#7a3563",
    )
    sky += ridge(
        [0.86, 0.14, 0.76, 0.32, 0.9, 0.52, 1.04, 0.76, 0.86, 0.9, 0.76, 1, 0.84],
        "#4f2748",
    )
    out = f'<clipPath id="pane">{rect(x, y, w, h, "#000", 6)}</clipPath><g clip-path="url(#pane)">{sky}</g>'
    out += (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="none" '
        f'stroke="{TRIM}" stroke-width="10"/>'
    )
    out += rect(round(x + w * 0.42), y, 8, h, TRIM)
    return out + rect(x - 16, y + h, w + 32, 13, "#6470ab", 3)


def room(w, h, floor):
    return (
        rect(0, 0, w, h, WALL)
        + rect(0, floor, w, h - floor, FLOOR)
        + rect(0, floor - 5, w, 5, TRIM)
    )


def text(x, rows):
    out = ""
    for (content, y, size), weight in zip(rows, (600, 500)):
        track = f' letter-spacing="{-0.02 * size:.2f}"' if weight == 600 else ""
        out += (
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{INK}"{track}>{content}</text>'
        )
    return out


# ---------- scenes ----------
def desktop():
    floor, top = 488, 307
    s = room(1200, 520, floor) + window(668, 34, 496, 236)
    s += at(1118, floor, plant(), 1.02)
    s += at(342, floor, desk(590))
    s += at(380, top, books()) + at(682, top, lamp(), 0.9) + at(788, top, mug())
    seat = chair() + person() + laptop()
    s += at(990, floor, seat, flip=True)
    s += f'<g transform="translate(305 {floor}) rotate(13)">{racket()}</g>'
    s += at(278, floor, shuttle(), 0.7)
    return s + text(56, [(LINES[0], 204, 66), (LINES[1], 256, 31)])


def phone():
    floor, k = 716, 1.2
    top = round(floor - 181 * k)
    s = room(720, 760, floor) + window(40, 214, 640, 236)
    s += at(660, floor, plant(), 0.9)
    s += at(96, floor, desk(round((548 - 62 * k - 96) / k)), k)
    s += at(106, top, books(), 1.08) + at(238, top, lamp(), k) + at(298, top, mug(), k)
    s += at(548, floor, chair() + person() + laptop(), k, flip=True)
    s += f'<g transform="translate(48 {floor}) rotate(13) scale({k})">{racket()}</g>'
    s += at(105, floor, shuttle(), 0.8)
    return s + text(40, [(LINES[0], 100, 70), (LINES[1], 160, 38)])


def font_face(source):
    font = instancer.instantiateVariableFont(
        TTFont(source), {"wdth": 100, "wght": (500, 600)}
    )
    options = subset.Options(
        flavor="woff2", layout_features=["kern"], name_IDs=[], hinting=False
    )
    cutter = subset.Subsetter(options)
    cutter.populate(text="".join(LINES))
    cutter.subset(font)
    buffer = io.BytesIO()
    font.flavor = "woff2"
    font.save(buffer)
    data = base64.b64encode(buffer.getvalue()).decode()
    return (
        f"@font-face{{font-family:H;font-weight:500 600;"
        f"src:url(data:font/woff2;base64,{data}) format('woff2')}}"
    )


def svg(w, h, body, face):
    css = (
        face + "text{font-family:H,sans-serif}"
        ".lamp{animation:on 1.2s step-end backwards}@keyframes on{from{opacity:0}}"
        ".moon{animation:rise 4s cubic-bezier(.25,.6,.3,1) backwards}"
        "@keyframes rise{from{transform:translateY(38px)}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{LABEL}"><style>{css}</style>'
        f'<mask id="card">{rect(0, 0, w, h, "#fff", 20)}</mask>'
        f'<g mask="url(#card)">{body}</g></svg>\n'
    )


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    face = font_face(sys.argv[1])
    for name, w, h, body in (
        ("header.svg", 1200, 520, desktop()),
        ("header-phone.svg", 720, 760, phone()),
    ):
        out = ASSETS / name
        out.write_text(svg(w, h, body, face))
        print(name, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
