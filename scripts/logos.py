"""Write the small animated logo tiles used in the README.

Usage: python3 scripts/logos.py <folder with simple-icons amazon.svg, claude.svg, openai.svg>
Each tile rests most of the time, and stays still when reduced motion is on.
"""
import re
import sys
from pathlib import Path

SRC, OUT = Path(sys.argv[1]), Path(__file__).resolve().parent.parent / "assets"


def glyph(name):
    return re.search(r' d="([^"]+)"', (SRC / f"{name}.svg").read_text()).group(1)


def tile(name, label, ground, edge, body, css):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48" role="img" aria-label="{label}">'
        f"<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        f'<rect x="1" y="1" width="46" height="46" rx="11" fill="{ground}" stroke="{edge}"/>{body}</svg>')


# Claude: the spark turns and swells once, then rests.
tile("claude", "Claude", "#d97757", "#d97757",
     f'<g transform="translate(24 24)"><g class="m"><path transform="scale(1.32) translate(-12 -12)" fill="#fff6ee" d="{glyph("claude")}"/></g></g>',
     ".m{animation:s 6s ease-in-out infinite}@keyframes s{0%,40%{transform:none}70%{transform:rotate(180deg) scale(1.12)}100%{transform:rotate(360deg)}}")
# OpenAI: the knot makes a slow sixth of a turn, then rests.
tile("openai", "OpenAI", "#f3f0e8", "#d5cfdf",
     f'<g transform="translate(24 24)"><g class="m"><path transform="scale(1.3) translate(-12 -12)" fill="#131a35" d="{glyph("openai")}"/></g></g>',
     ".m{animation:k 6s ease-in-out infinite}@keyframes k{0%,40%{transform:none}100%{transform:rotate(120deg)}}")
# Amazon: the smile draws itself from left to right, then stays.
a = glyph("amazon")
i, j = a.index("zm6.565-6.218") + 1, a.index("zm9.162 7.027") + 1
lx, ly = 0.045 + 6.565, 18.02 - 6.218
letter = f"M{lx:.3f} {ly:.3f}" + a[i:j][len("m6.565-6.218"):]
tile("amazon", "Amazon", "#232f5e", "#232f5e",
     '<clipPath id="w"><rect class="w" x="-1" y="15" width="26" height="10"/></clipPath>'
     f'<g transform="translate(8.4 7.6) scale(1.3)" fill="#fff"><path d="{letter}"/><g clip-path="url(#w)"><path d="{a}"/></g></g>',
     ".w{transform-origin:-1px 0;animation:w 6s ease-in-out infinite}@keyframes w{0%{transform:scaleX(0)}22%,100%{transform:none}}")
