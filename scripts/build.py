"""Generate the profile README and its isometric SVG scenes from facts.json (stdlib only).

    python3 scripts/build.py

Every scene is drawn with true isometric geometry (30 degree axes, three tones per
box) and written twice: a daytime "-light" and a night "-dark" variant that the
README swaps with <picture>. Fields in facts.json starting with "TODO" are treated
as unknown and left out; e.g. setting the LinkedIn URL adds a third contact button.
"""
import json
import math
import random
import re
import textwrap
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
F = json.loads((ROOT / "facts.json").read_text(encoding="utf-8"))

ROUND = "ui-rounded,'SF Pro Rounded','Arial Rounded MT Bold','Varela Round',Nunito,system-ui,-apple-system,'Segoe UI',sans-serif"
SANS = "system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
W_, SH, NAVY = "#ffffff", "#3d2c7c", "#2a2350"
LILAC, PEACH, MINT, SKY, BUTTER, CORAL, PINK = "#b8a4ff", "#ffc4a0", "#96e6c4", "#9ad3ff", "#ffe083", "#ff8a7a", "#ffb0cb"
GOLD, PLUM, LEAF = "#ffcc4d", "#8f7be6", "#4fcf9c"
COL = dict(lilac=LILAC, peach=PEACH, mint=MINT, sky=SKY, butter=BUTTER, coral=CORAL, pink=PINK)
TH = {
    "light": dict(ink="#2a2350", mut="#575080",
                  acc=dict(lilac="#5a3fd0", coral="#c93650", mint="#0b7a5c", sky="#1565b3", butter="#8a5a00", peach="#b04a18", pink="#b82d72"),
                  tints=[("#eee8ff", "#e2f1ff"), ("#fff0e4", "#fff7d6"), ("#e4f8ee", "#e4f0ff"), ("#ffe9ec", "#f1eaff")]),
    "dark": dict(ink="#f6f3ff", mut="#bdb6e2",
                 acc=dict(lilac="#cabdff", coral="#ffa399", mint="#8eeaca", sky="#a6d8ff", butter="#ffdf85", peach="#ffc7a6", pink="#ffb6d0"),
                 tints=[("#211c48", "#152642"), ("#2d1d3a", "#2c2535"), ("#132d33", "#192144"), ("#331b33", "#211b45")]),
}
C30 = math.cos(math.radians(30))
CSS = (
    f".r{{font-family:{ROUND}}}.s{{font-family:{SANS}}}"
    ".fa{animation:fl 7s ease-in-out infinite}.fb{animation:fl 4s ease-in-out infinite}.fc{animation:bob 3s ease-in-out infinite}"
    ".tw{animation:tw 2.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
    ".bl{animation:bl 4s infinite;transform-box:fill-box;transform-origin:center}"
    ".pr{animation:pr 3.2s ease-in-out infinite}.ds{stroke-dasharray:6 7;animation:ds 1.6s linear infinite}"
    "@keyframes fl{50%{transform:translateY(-6px)}}@keyframes bob{50%{transform:translateY(-4px)}}"
    "@keyframes tw{50%{opacity:.25;transform:scale(.6)}}@keyframes bl{0%,92%,100%{transform:scaleY(1)}96%{transform:scaleY(.1)}}"
    "@keyframes pr{0%,70%,100%{transform:translateY(0)}82%{transform:translateY(4px)}}@keyframes ds{to{stroke-dashoffset:-26}}"
    "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
)
_defs = {}


def known(v):
    return bool(v) and not str(v).startswith("TODO")


def e(t):
    return escape(str(t), {'"': "&quot;"})


def mix(a, b, t):
    pa, pb = (int(a[i:i + 2], 16) for i in (1, 3, 5)), (int(b[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


def tones(c):
    return c, mix(c, SH, .17), mix(c, SH, .34)


def el(tag, _="", **a):
    def fmt(v):
        return f"{v:.1f}".rstrip("0").rstrip(".") if isinstance(v, float) else v
    s = "".join(f' {"class" if k == "cls" else k.replace("_", "-")}="{fmt(v)}"' for k, v in a.items() if v is not None)
    return f"<{tag}{s}>{_}</{tag}>" if _ else f"<{tag}{s}/>"


def g(inner, **a):
    return el("g", inner, **a)


def tx(x, y, s, size, fill, cls="s", w=None, anchor=None, ls=None, **kw):
    return el("text", e(s), x=x, y=y, cls=cls, font_size=size, font_weight=w, fill=fill, text_anchor=anchor, letter_spacing=ls, **kw)


def lg(a, b, vertical=False):
    k = f"l{a[1:]}{b[1:]}{'v' if vertical else 'h'}"
    _defs[k] = (f'<linearGradient id="{k}" x1="0" y1="0" x2="{0 if vertical else 1}" y2="{1 if vertical else 0}">'
                f'<stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>')
    return f"url(#{k})"


def rg(a, b):
    k = f"r{a[1:]}{b[1:]}"
    _defs[k] = f'<radialGradient id="{k}" cx=".34" cy=".3" r=".8"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></radialGradient>'
    return f"url(#{k})"


def svg(name, w, h, body, label):
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}">'
           f'<title>{e(label)}</title><defs>{"".join(_defs.values())}</defs><style>{CSS}</style>{body}</svg>')
    _defs.clear()
    (OUT / name).write_text(doc, encoding="utf-8")
    return label


class Iso:
    """World (x, y, z) -> screen. +x runs down-right, +y down-left, +z up; k = px per unit."""

    def __init__(self, ox, oy, k):
        self.ox, self.oy, self.k = ox, oy, k

    def p(self, x, y, z=0):
        return self.ox + (x - y) * C30 * self.k, self.oy + (x + y) * .5 * self.k - z * self.k

    def poly(self, pts, fill, r=0, **kw):
        d = " ".join(f"{a:.1f},{b:.1f}" for a, b in (self.p(*q) for q in pts))
        return el("polygon", points=d, fill=fill, stroke=fill if r else None, stroke_width=r or None,
                  stroke_linejoin="round" if r else None, **kw)

    def box(self, x, y, z, dx, dy, dz, c, r=2, t=None, **kw):
        top, left, right = t or tones(c)
        X, Y, Z = x + dx, y + dy, z + dz
        return (self.poly([(x, Y, z), (X, Y, z), (X, Y, Z), (x, Y, Z)], left, r, **kw)
                + self.poly([(X, y, z), (X, Y, z), (X, Y, Z), (X, y, Z)], right, r, **kw)
                + self.poly([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], top, r, **kw))

    def cyl(self, x, y, z, r, h, c, **kw):
        top, left, right = tones(c)
        cx, cy = self.p(x, y, z)
        rx, ry, hh = r * self.k * 1.2247, r * self.k * .7071, h * self.k
        return (el("path", d=f"M{cx - rx:.1f},{cy - hh:.1f}V{cy:.1f}A{rx:.1f},{ry:.1f} 0 0 0 {cx + rx:.1f},{cy:.1f}V{cy - hh:.1f}Z",
                   fill=lg(mix(c, SH, .08), right), **kw)
                + el("ellipse", cx=cx, cy=cy - hh, rx=rx, ry=ry, fill=top, **kw))

    def _on(self, m, x, y, z, inner, **kw):
        a, b = self.p(x, y, z)
        return g(inner, transform=f"matrix({m} {a:.1f} {b:.1f})", **kw)

    def on_top(self, x, y, z, inner, **kw):      # u along +x, v along +y, in px (k px = 1 unit)
        return self._on(f"{C30:.4f} .5 {-C30:.4f} .5", x, y, z, inner, **kw)

    def on_left(self, x, y, z, inner, **kw):     # the y = const face: origin top-left, u along +x, v down
        return self._on(f"{C30:.4f} .5 0 1", x, y, z, inner, **kw)

    def on_right(self, x, y, z, inner, **kw):    # the x = const face: origin top-left (front corner), u along -y
        return self._on(f"{C30:.4f} -.5 0 1", x, y, z, inner, **kw)


# ───────────────────────────── small props ─────────────────────────────
def sparkle(cx, cy, r, fill, delay=0.0):
    d = f"M{cx},{cy - r}Q{cx},{cy} {cx + r},{cy}Q{cx},{cy} {cx},{cy + r}Q{cx},{cy} {cx - r},{cy}Q{cx},{cy} {cx},{cy - r}Z"
    return el("path", d=d, fill=fill, cls="tw", style=f"animation-delay:-{delay}s")


def heart(cx, cy, s, fill, **kw):
    d = (f"M{cx:.1f},{cy + 6 * s:.1f}C{cx - 12 * s:.1f},{cy - 3 * s:.1f} {cx - 6 * s:.1f},{cy - 11 * s:.1f} {cx:.1f},{cy - 4 * s:.1f}"
         f"C{cx + 6 * s:.1f},{cy - 11 * s:.1f} {cx + 12 * s:.1f},{cy - 3 * s:.1f} {cx:.1f},{cy + 6 * s:.1f}Z")
    return el("path", d=d, fill=fill, **kw)


def star(cx, cy, r, fill, squash=1.0, **kw):
    pts = " ".join(f"{cx + (r if i % 2 == 0 else r * .45) * math.sin(i * math.pi / 5):.1f},"
                   f"{cy - (r if i % 2 == 0 else r * .45) * math.cos(i * math.pi / 5) * squash:.1f}" for i in range(10))
    return el("polygon", points=pts, fill=fill, stroke=fill, stroke_width=1.5, stroke_linejoin="round", **kw)


def trophy(cx, by, s=1.0, c=GOLD):
    d, l = mix(c, "#a8481c", .38), mix(c, W_, .6)
    gr, ty = lg(l, d), by - 34 * s
    return (el("ellipse", cx=cx, cy=by, rx=10 * s, ry=3.6 * s, fill=d)
            + el("rect", x=cx - 10 * s, y=by - 5 * s, width=20 * s, height=5 * s, fill=gr)
            + el("ellipse", cx=cx, cy=by - 5 * s, rx=10 * s, ry=3.6 * s, fill=l)
            + el("rect", x=cx - 2.6 * s, y=by - 16 * s, width=5.2 * s, height=11 * s, fill=gr)
            + "".join(el("path", d=f"M{cx + k * 12 * s:.1f},{ty + 3 * s:.1f}C{cx + k * 23 * s:.1f},{ty + 2 * s:.1f} {cx + k * 22 * s:.1f},{ty + 14 * s:.1f} {cx + k * 9 * s:.1f},{ty + 15 * s:.1f}",
                         fill="none", stroke=d if k > 0 else c, stroke_width=3 * s, stroke_linecap="round") for k in (-1, 1))
            + el("path", d=f"M{cx - 13 * s:.1f},{ty:.1f}Q{cx - 13 * s:.1f},{ty + 17 * s:.1f} {cx:.1f},{ty + 20 * s:.1f}Q{cx + 13 * s:.1f},{ty + 17 * s:.1f} {cx + 13 * s:.1f},{ty:.1f}Z", fill=gr)
            + el("ellipse", cx=cx, cy=ty, rx=13 * s, ry=4.4 * s, fill=l)
            + el("ellipse", cx=cx, cy=ty + .6 * s, rx=10 * s, ry=3 * s, fill=d)
            + el("ellipse", cx=cx - 6.5 * s, cy=ty + 9 * s, rx=1.8 * s, ry=5 * s, fill=W_, opacity=.6, transform=f"rotate(8 {cx - 6.5 * s:.1f} {ty + 9 * s:.1f})"))


def robot(I, x, y, z, cls="fb", delay=0.0):
    K = I.k
    sx, sy = I.p(x + .5, y + .5, z)
    hx, hy = I.p(x + .5, y + .5, z + 1.72)
    gx, gy = I.p(x + .5, y + .5, z + .3)
    visor = (el("rect", x=.13 * K, y=.16 * K, width=.74 * K, height=.4 * K, rx=.13 * K, fill=NAVY)
             + el("ellipse", cx=.36 * K, cy=.36 * K, rx=.075 * K, ry=.09 * K, fill=MINT, cls="bl")
             + el("ellipse", cx=.64 * K, cy=.36 * K, rx=.075 * K, ry=.09 * K, fill=MINT, cls="bl"))
    body = (el("ellipse", cx=gx, cy=gy + .12 * K, rx=.3 * K, ry=.15 * K, fill=BUTTER, cls="tw")
            + I.box(x + .12, y + .12, z + .3, .76, .76, .62, "#f1edff")
            + I.box(x + .9, y + .3, z + .45, .16, .3, .4, SKY) + I.box(x + .3, y + .9, z + .45, .3, .16, .4, SKY)
            + I.on_left(x + .12, y + .88, z + .92, el("circle", cx=.38 * K, cy=.32 * K, r=.1 * K, fill=CORAL))
            + I.box(x, y, z + 1.0, 1, 1, .72, SKY) + I.on_left(x, y + 1, z + 1.72, visor)
            + el("line", x1=hx, y1=hy, x2=hx, y2=hy - .36 * K, stroke=PLUM, stroke_width=.07 * K, stroke_linecap="round")
            + el("circle", cx=hx, cy=hy - .42 * K, r=.12 * K, fill=CORAL, cls="tw"))
    return (el("ellipse", cx=sx, cy=sy, rx=.62 * K, ry=.3 * K, fill=SH, opacity=.2)
            + g(body, cls=cls, style=f"animation-delay:-{delay}s"))


def panel(w, h, th, tint, padl=0, padr=0, seed=1):
    a, b = TH[th]["tints"][tint]
    rnd, pw = random.Random(seed), w - padl - padr
    out = el("rect", x=padl, y=0, width=pw, height=h, rx=30, fill=lg(a, b))
    for i in range(max(5, int(pw * h) // 14000) if th == "dark" else 0):       # stars at night; the day sky stays clean
        x, y = padl + 16 + rnd.random() * (pw - 32), 14 + rnd.random() * (h - 28)
        out += el("circle", cx=round(x, 1), cy=round(y, 1), r=round(.6 + rnd.random() * .7, 1), fill=W_,
                  opacity=round(.15 + rnd.random() * .3, 2), cls="tw" if i % 3 == 0 else None,
                  style=f"animation-delay:-{i * .37:.1f}s" if i % 3 == 0 else None)
    return out


def platform(I, c, n=4):
    sx, sy = I.p(n / 2, n / 2, 0)
    return (el("ellipse", cx=sx, cy=sy + I.k * 1.12, rx=n * I.k * .6, ry=n * I.k * .17, fill=SH, opacity=.16),
            I.box(.4, .4, -.75, n - .55, n - .55, .35, mix(c, SH, .3), 3) + I.box(0, 0, -.4, n, n, .4, c, 3)
            + I.poly([(.3, .3, 0), (n - .3, .3, 0), (n - .3, n - .3, 0), (.3, n - .3, 0)], mix(c, W_, .3), 3))


# ───────────────────────────── project objects (on a 4 x 4 platform) ─────────────────────────────
def o_rag(I):
    K = I.k
    lines = "".join(el("rect", x=.2 * K, y=(.3 + i * .32) * K, width=(1.5, 1.2, 1.4, 1.5, .9, 1.3)[i] * K, height=.13 * K, rx=.06 * K,
                       fill=GOLD if i == 3 else "#cdc3f7") for i in range(6))
    mx, my = I.p(2.75, 2.7, 1.25)
    tx_, ty_ = I.p(3.5, .9, 1.7)
    hx, hy = I.p(2.0, 2.2, .14)
    r = .5 * K
    return (I.box(1.0, .5, 0, 1.9, 2.4, .07, "#e6e0ff", 1.5) + I.box(.6, .9, .07, 1.9, 2.4, .07, W_, 1.5)
            + I.on_top(.6, .9, .14, lines)
            + el("path", d=f"M{hx:.1f},{hy:.1f}Q{tx_ - 20:.1f},{ty_ + 26:.1f} {tx_:.1f},{ty_ + 10:.1f}", fill="none", stroke=CORAL, stroke_width=2, stroke_linecap="round", cls="ds")
            + g(el("rect", x=tx_ - 19, y=ty_ - 10, width=38, height=24, rx=8, fill=mix(CORAL, SH, .3))
                + el("rect", x=tx_ - 19, y=ty_ - 13, width=38, height=24, rx=8, fill=CORAL)
                + tx(tx_, ty_ + 4, "[1]", 13, W_, "r", 800, "middle"), cls="fc")
            + g(el("line", x1=mx + r * .7, y1=my + r * .7, x2=mx + r * 1.55, y2=my + r * 1.55, stroke=mix(PLUM, SH, .3), stroke_width=.22 * K, stroke_linecap="round")
                + el("circle", cx=mx, cy=my, r=r, fill=SKY, fill_opacity=.45, stroke=PLUM, stroke_width=.17 * K)
                + el("path", d=f"M{mx - r * .55:.1f},{my - r * .1:.1f}A{r * .56:.1f},{r * .56:.1f} 0 0 1 {mx - r * .1:.1f},{my - r * .55:.1f}", fill="none", stroke=W_, stroke_width=.08 * K, stroke_linecap="round"),
                cls="fb"))


def o_clinical(I):
    K = I.k
    sheet = (el("rect", x=.14 * K, y=.2 * K, width=1.32 * K, height=1.66 * K, rx=.06 * K, fill=W_)
             + el("rect", x=.5 * K, y=.06 * K, width=.6 * K, height=.26 * K, rx=.08 * K, fill=PLUM)
             + "".join(el("rect", x=.28 * K, y=(.52 + i * .36) * K, width=.2 * K, height=.2 * K, rx=.05 * K, fill=LEAF)
                       + el("rect", x=.6 * K, y=(.57 + i * .36) * K, width=(.7, .5, .62, .4)[i] * K, height=.1 * K, rx=.05 * K, fill="#cdc3f7") for i in range(4)))
    ecg = "0,.36 .25,.36 .36,.2 .5,.62 .64,.08 .76,.44 .86,.36 1.2,.36"
    pts = " ".join(f"{float(a) * K:.1f},{float(b) * K:.1f}" for a, b in (q.split(",") for q in ecg.split()))
    screen = (el("rect", x=.14 * K, y=.14 * K, width=1.32 * K, height=.74 * K, rx=.1 * K, fill=NAVY)
              + g(el("polyline", points=pts, fill="none", stroke=MINT, stroke_width=.07 * K, stroke_linejoin="round", stroke_linecap="round"),
                  transform=f"translate({.2 * K:.1f} {.15 * K:.1f})")
              + el("circle", cx=.3 * K, cy=1.08 * K, r=.09 * K, fill=CORAL) + el("circle", cx=.6 * K, cy=1.08 * K, r=.09 * K, fill=BUTTER))
    hx, hy = I.p(3.0, 2.7, 1.95)
    return (I.box(.35, .6, 0, 1.6, .14, 2.05, "#f3b78f") + I.on_left(.35, .74, 2.05, sheet)
            + I.box(2.0, 2.1, 0, 1.6, 1.2, 1.3, "#efeaff") + I.on_left(2.0, 3.3, 1.3, screen)
            + g(heart(hx, hy, K / 22, CORAL), cls="fc"))


def o_geo(I):
    K = I.k
    cx, cy = I.p(2.0, 2.0, 1.55)
    r = 1.12 * K
    land = (f"M{cx - r * .55:.1f},{cy - r * .5:.1f}q{r * .35:.1f},{-r * .3:.1f} {r * .6:.1f},{-r * .05:.1f}q{r * .1:.1f},{r * .3:.1f} {-r * .15:.1f},{r * .45:.1f}q{-r * .3:.1f},{r * .15:.1f} {-r * .45:.1f},{-r * .4:.1f}Z"
            f"M{cx + r * .1:.1f},{cy + r * .2:.1f}q{r * .35:.1f},{-r * .2:.1f} {r * .55:.1f},{r * .05:.1f}q{-r * .05:.1f},{r * .4:.1f} {-r * .4:.1f},{r * .45:.1f}q{-r * .25:.1f},{-r * .15:.1f} {-r * .15:.1f},{-r * .5:.1f}Z")
    px, py = cx + r * .28, cy - r * .62
    pin = (el("path", d=f"M{px:.1f},{py:.1f}C{px - 12:.1f},{py - 16:.1f} {px - 11:.1f},{py - 30:.1f} {px:.1f},{py - 30:.1f}C{px + 11:.1f},{py - 30:.1f} {px + 12:.1f},{py - 16:.1f} {px:.1f},{py:.1f}Z", fill=lg(CORAL, mix(CORAL, SH, .3)))
           + el("circle", cx=px, cy=py - 19, r=4, fill=W_))
    return (I.cyl(2.0, 2.0, 0, .62, .2, "#efeaff") + I.cyl(2.0, 2.0, .2, .16, .32, PLUM)
            + el("circle", cx=cx, cy=cy, r=r, fill=rg("#c9e9ff", "#5aa7ec"))
            + el("path", d=land, fill=LEAF, opacity=.9)
            + el("ellipse", cx=cx, cy=cy, rx=r, ry=r * .32, fill="none", stroke=W_, stroke_width=1.3, opacity=.55)
            + el("ellipse", cx=cx, cy=cy, rx=r * .45, ry=r, fill="none", stroke=W_, stroke_width=1.3, opacity=.55)
            + el("ellipse", cx=cx - r * .4, cy=cy - r * .45, rx=r * .2, ry=r * .12, fill=W_, opacity=.6, transform=f"rotate(-35 {cx - r * .4:.1f} {cy - r * .45:.1f})")
            + el("ellipse", cx=px, cy=py + 1, rx=5, ry=2, fill=SH, opacity=.3) + g(pin, cls="fc")
            + I.box(3.0, 3.0, 0, .5, .5, .5, BUTTER) + I.box(.5, 3.1, 0, .5, .5, .28, W_)
            + g(el("circle", cx=cx - r * 1.55, cy=cy - r * .75, r=.3 * K, fill=rg("#fff6cf", GOLD)), cls="tw"))


def o_recycle(I):
    K = I.k
    R = .64 * K     # three chasing arrows: each runs up a side, bends round the corner and points along the next side
    V = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in (-90, 30, 150)]

    def lerp(a, b, t):
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t

    sym, hw = "", .17 * K
    for i in range(3):
        a, b, c = V[i - 1], V[i], V[(i + 1) % 3]
        s, m, tip = lerp(a, b, .7), lerp(b, c, .34), lerp(b, c, .58)
        ux, uy = (c[0] - b[0]) / (R * 3 ** .5), (c[1] - b[1]) / (R * 3 ** .5)
        sym += (el("polyline", points=f"{s[0]:.1f},{s[1]:.1f} {b[0]:.1f},{b[1]:.1f} {m[0]:.1f},{m[1]:.1f}", fill="none", stroke=W_, stroke_width=.11 * K, stroke_linejoin="round")
                + el("polygon", points=f"{tip[0]:.1f},{tip[1]:.1f} {m[0] - uy * hw:.1f},{m[1] + ux * hw:.1f} {m[0] + uy * hw:.1f},{m[1] - ux * hw:.1f}", fill=W_))
    bx_, by_ = I.p(1.75, 2.05, 2.3)
    cx_, cy_ = I.p(3.3, .7, 1.9)
    bottle = (I.cyl(1.75, 2.05, 2.3, .27, .72, SKY) + I.cyl(1.75, 2.05, 3.02, .12, .16, "#d6ecff") + I.cyl(1.75, 2.05, 3.18, .15, .1, CORAL)
              + el("rect", x=bx_ - .33 * K, y=by_ - .5 * K, width=.66 * K, height=.26 * K, fill=W_, opacity=.75))
    coin = (el("circle", cx=cx_, cy=cy_ + 2.5, r=.36 * K, fill=mix(GOLD, "#a8481c", .35)) + el("circle", cx=cx_, cy=cy_, r=.36 * K, fill=GOLD)
            + star(cx_, cy_, .2 * K, W_))
    return (I.box(1.0, 1.3, 0, 1.5, 1.5, 1.7, MINT, 3) + g(sym, transform=f"matrix({C30:.4f} .5 0 1 {I.p(1.75, 2.8, .78)[0]:.1f} {I.p(1.75, 2.8, .78)[1]:.1f})")
            + I.box(.9, 1.2, 1.7, 1.7, 1.7, .2, mix(MINT, SH, .18), 3)
            + I.poly([(1.2, 1.5, 1.9), (2.4, 1.5, 1.9), (2.4, 2.7, 1.9), (1.2, 2.7, 1.9)], mix(MINT, SH, .55), 2)
            + g(bottle, cls="fb") + g(coin, cls="fc")
            + I.cyl(3.1, 3.0, 0, .2, .5, PEACH) + I.cyl(3.1, 3.0, .5, .09, .1, W_))


def o_pill(I):
    K = I.k
    cx, cy = I.p(1.9, 1.9, .55)
    w, h = 2.3 * K, .9 * K
    r = h / 2
    cap = (el("path", d=f"M{r:.1f},0H{w / 2:.1f}V{h:.1f}H{r:.1f}A{r:.1f},{r:.1f} 0 0 1 {r:.1f},0Z", fill=lg(CORAL, mix(CORAL, SH, .28), True))
           + el("path", d=f"M{w / 2:.1f},0H{w - r:.1f}A{r:.1f},{r:.1f} 0 0 1 {w - r:.1f},{h:.1f}H{w / 2:.1f}Z", fill=lg(W_, "#d5ccf5", True))
           + el("rect", x=r * .8, y=h * .16, width=w - r * 1.6, height=h * .16, rx=h * .08, fill=W_, opacity=.65))
    sx, sy = I.p(2.0, 2.0, 0)
    x, y = 2.55, .55
    cross = I.box(x + .4, y, 0, .4, .4, .32, MINT) + I.box(x, y + .4, 0, 1.2, .4, .32, MINT) + I.box(x + .4, y + .8, 0, .4, .4, .32, MINT)
    return (cross + I.cyl(.75, 3.1, 0, .3, .16, W_) + I.cyl(1.3, 3.45, 0, .22, .14, BUTTER)
            + el("ellipse", cx=sx, cy=sy, rx=1.25 * K, ry=.42 * K, fill=SH, opacity=.18)
            + g(g(cap, transform=f"translate({cx - w / 2:.1f} {cy - h / 2:.1f}) rotate(-30 {w / 2:.1f} {h / 2:.1f})"), cls="fb"))


def o_boxes(I):
    K = I.k
    tan = "#f4c595"
    tape = el("rect", x=.62 * K, y=0, width=.36 * K, height=1.6 * K, fill=mix(tan, W_, .55))
    label = el("rect", x=.2 * K, y=.3 * K, width=.7 * K, height=.42 * K, rx=.06 * K, fill=W_) + el("rect", x=.28 * K, y=.4 * K, width=.4 * K, height=.08 * K, fill="#cdc3f7") + el("rect", x=.28 * K, y=.55 * K, width=.28 * K, height=.08 * K, fill=CORAL)
    tagx, tagy = I.p(3.4, 1.5, 2.0)
    return (I.box(.6, .9, 0, 1.6, 1.6, 1.25, tan) + I.on_top(.6, .9, 1.25, tape) + I.on_left(.6, 2.5, 1.25, label)
            + I.box(.85, 1.2, 1.25, 1.05, 1.05, .8, LILAC) + I.on_top(.85, 1.2, 2.05, el("rect", x=.4 * K, y=0, width=.25 * K, height=1.05 * K, fill=mix(LILAC, W_, .5)))
            + I.box(2.5, 2.1, 0, 1.1, 1.1, .85, MINT) + I.on_top(2.5, 2.1, .85, el("rect", x=.42 * K, y=0, width=.26 * K, height=1.1 * K, fill=mix(MINT, W_, .55)))
            + g(el("circle", cx=tagx, cy=tagy + 2.5, r=.36 * K, fill=mix(CORAL, SH, .3)) + el("circle", cx=tagx, cy=tagy, r=.36 * K, fill=CORAL)
                + el("path", d=f"M{tagx - .16 * K:.1f},{tagy:.1f}H{tagx + .16 * K:.1f}M{tagx:.1f},{tagy - .16 * K:.1f}V{tagy + .16 * K:.1f}", stroke=W_, stroke_width=.1 * K, stroke_linecap="round"), cls="fc"))


def o_envelope(I):
    K = I.k
    w, h = 2.7 * K, 1.9 * K
    flap = (el("path", d=f"M0,{h:.1f}L{w * .4:.1f},{h * .45:.1f}M{w:.1f},{h:.1f}L{w * .6:.1f},{h * .45:.1f}", stroke="#d8cffa", stroke_width=2, fill="none")
            + el("path", d=f"M0,0L{w / 2:.1f},{h * .58:.1f}L{w:.1f},0Z", fill="#ece6ff", stroke="#d8cffa", stroke_width=2, stroke_linejoin="round"))
    cx, cy = I.p(2.0, 2.0, .5)
    return (I.box(.65, 1.05, 0, 2.7, 1.9, .22, W_) + I.on_top(.65, 1.05, .22, flap)
            + el("ellipse", cx=cx, cy=cy + .3 * K, rx=.4 * K, ry=.16 * K, fill=SH, opacity=.18)
            + g(heart(cx, cy - .25 * K, K / 17, mix(CORAL, SH, .25)) + heart(cx, cy - .35 * K, K / 17, lg(PINK, CORAL, True)), cls="fb")
            + heart(cx - 1.6 * K, cy - 1.3 * K, K / 34, PINK, cls="fc") + heart(cx + 1.7 * K, cy - 1.7 * K, K / 44, CORAL, cls="fc", style="animation-delay:-1.2s")
            + sparkle(cx + 1.0 * K, cy - 2.3 * K, .2 * K, GOLD, .5) + sparkle(cx - .9 * K, cy - 2.2 * K, .14 * K, GOLD, 1.4))


def o_news(I):
    K = I.k
    page = (el("rect", x=.18 * K, y=.2 * K, width=2.24 * K, height=.3 * K, rx=.05 * K, fill=NAVY)
            + "".join(el("rect", x=.18 * K, y=(.68 + i * .26) * K, width=(1.0, .8, .95, .6)[i] * K, height=.11 * K, rx=.05 * K, fill="#cdc3f7") for i in range(4))
            + el("rect", x=1.42 * K, y=.68 * K, width=1.0 * K, height=.9 * K, rx=.08 * K, fill=SKY))
    dx, dy = I.p(3.3, 1.1, 1.7)
    return (I.box(.7, .8, 0, 2.6, 2.0, .14, mix(W_, SH, .12)) + I.box(.6, .9, .14, 2.6, 2.0, .14, mix(W_, SH, .06)) + I.box(.5, 1.0, .28, 2.6, 2.0, .14, W_)
            + I.on_top(.5, 1.0, .42, page)
            + g(el("circle", cx=dx, cy=dy + 2.5, r=.3 * K, fill=mix(CORAL, SH, .3)) + el("circle", cx=dx, cy=dy, r=.3 * K, fill=CORAL), cls="fc")
            + sparkle(dx - 3.3 * K, dy - .2 * K, .16 * K, GOLD, .8))


def o_pin(I):
    K = I.k
    route = (el("rect", x=.25 * K, y=.25 * K, width=.8 * K, height=.55 * K, rx=.08 * K, fill=mix(MINT, W_, .5))
             + el("rect", x=1.7 * K, y=1.4 * K, width=.85 * K, height=.55 * K, rx=.08 * K, fill=mix(SKY, W_, .5))
             + el("path", d=f"M{.35 * K:.1f},{1.7 * K:.1f}C{.9 * K:.1f},{.7 * K:.1f} {1.5 * K:.1f},{1.9 * K:.1f} {2.2 * K:.1f},{.7 * K:.1f}", fill="none",
                  stroke=CORAL, stroke_width=.1 * K, stroke_linecap="round", stroke_dasharray=f"{.2 * K:.1f} {.2 * K:.1f}")
             + el("circle", cx=.35 * K, cy=1.7 * K, r=.13 * K, fill=NAVY))
    px, py = I.p(.6 + 2.2, .9 + .7, .3)   # the far end of the route
    r = .42 * K
    pin = (el("path", d=f"M{px:.1f},{py:.1f}L{px - r * .72:.1f},{py - r * 1.5:.1f}A{r:.1f},{r:.1f} 0 1 1 {px + r * .72:.1f},{py - r * 1.5:.1f}Z", fill=lg(CORAL, mix(CORAL, SH, .28), True))
           + el("circle", cx=px, cy=py - r * 2.2, r=r * .4, fill=W_))
    return (I.box(.6, .9, 0, 2.8, 2.2, .3, W_) + I.on_top(.6, .9, .3, route)
            + el("ellipse", cx=px, cy=py, rx=.3 * K, ry=.11 * K, fill=SH, opacity=.2) + g(pin, cls="fb"))


PROJ = {  # repo slug -> (object, colour key)
    "tech-news-intelligence": (o_news, "sky"), "evidence-travel-planner": (o_pin, "mint"),
    "govreason-rag": (o_rag, "lilac"), "govmed-ai": (o_clinical, "coral"), "geosick-ai": (o_geo, "sky"), "plastivize-ai": (o_recycle, "mint"),
    "medizen": (o_pill, "peach"), "product-manager-excelr": (o_boxes, "butter"), "engagement-invitation": (o_envelope, "pink"),
}


def slug(p):
    return re.sub(r"-+", "-", p["repo"].rsplit("/", 1)[-1].lower())


def scene(I, p, delay):
    obj, key = PROJ[slug(p)]
    shadow, slab = platform(I, COL[key])
    return shadow + g(slab + obj(I), cls="fa", style=f"animation-delay:-{delay}s")


def team_icon(x, y, a, b):
    I = Iso(x, y, 7)
    return I.box(0, -1, 0, 1, 1, 1, a, 1) + I.box(1, 0, 0, 1, 1, 1, b, 1)


def project_label(p):
    c = p["card"]
    s = f'{c.get("title", p["name"])} ({"team project with Nikshith Nooka" if p.get("team") else "personal project"}): {" ".join(c["blurb"])}'
    if c.get("award"):
        s += f' {c["award"].title()}.'
    s += f' Built with {", ".join(c["stack"])}.'
    if p.get("live"):
        s += f' Live at {p["live"].replace("https://", "")}.'
    return s


# ───────────────────────────── hero ─────────────────────────────
def hero(th):
    T, W, H = TH[th], 830, 440
    I = Iso(606, 112, 32)
    K = I.k
    b = panel(W, H, th, 0, seed=7)
    if th == "light":
        for cx, cy, s, d in ((440, 300, .8, 0), (740, 96, .75, 2), (452, 400, .55, 4)):
            b += g("".join(el("circle", cx=cx + dx * s, cy=cy + dy * s, r=r * s, fill=W_) for dx, dy, r in ((0, 0, 16), (20, -8, 20), (42, 0, 15)))
                   + el("rect", x=cx - 16 * s, y=cy - 1 * s, width=74 * s, height=17 * s, rx=8.5 * s, fill=W_), cls="fa", style=f"animation-delay:-{d}s", opacity=.9)
    else:
        b += el("circle", cx=770, cy=70, r=24, fill=rg("#fff6cf", BUTTER)) + el("circle", cx=762, cy=62, r=5, fill=mix(BUTTER, SH, .15), opacity=.6) + el("circle", cx=778, cy=78, r=3.5, fill=mix(BUTTER, SH, .15), opacity=.6)

    # island: tapering crystal underside, grass slab, rug
    isl = (I.box(3.3, 3.3, -2.45, 2.7, 2.7, .65, "#7b66d6", 3) + I.box(2.1, 2.1, -1.8, 4.3, 4.3, .7, PLUM, 3)
           + I.box(1.0, 1.0, -1.1, 5.75, 5.75, .65, LILAC, 3) + I.box(0, 0, -.45, 7, 7, .45, MINT, 3)
           + I.poly([(.25, .25, 0), (6.75, .25, 0), (6.75, 6.75, 0), (.25, 6.75, 0)], mix(MINT, W_, .28), 3)
           + I.poly([(1.3, 1.9, 0), (5.0, 1.9, 0), (5.0, 4.5, 0), (1.3, 4.5, 0)], "#d9cffb", 3)
           + I.poly([(1.6, 2.2, 0), (4.7, 2.2, 0), (4.7, 4.2, 0), (1.6, 4.2, 0)], "#ece6ff", 2))
    # plant (back corner)
    px, py = I.p(5.9, 3.0, .62)
    leaves = "".join(el("path", d=f"M{px:.1f},{py:.1f}Q{px + dx * .1 - 9:.1f},{py - ln * .7:.1f} {px + dx:.1f},{py - ln:.1f}Q{px + dx * .9 + 9:.1f},{py - ln * .35:.1f} {px:.1f},{py:.1f}Z", fill=c)
                     for dx, ln, c in ((-20, 30, "#39b884"), (18, 34, "#39b884"), (-7, 48, LEAF), (8, 44, "#6fdcae")))
    plant = I.cyl(5.9, 3.0, 0, .4, .62, "#ffa98a") + g(leaves, cls="fc")
    # server tower with blinking lights
    leds = "".join(el("rect", x=.16 * K, y=(.2 + i * .42) * K, width=.78 * K, height=.26 * K, rx=.06 * K, fill=mix(PLUM, SH, .45))
                   + el("circle", cx=.3 * K, cy=(.33 + i * .42) * K, r=.06 * K, fill=(MINT, BUTTER, CORAL, MINT)[i], cls="tw", style=f"animation-delay:-{i * .6}s")
                   + el("rect", x=.46 * K, y=(.3 + i * .42) * K, width=.38 * K, height=.06 * K, fill=LILAC) for i in range(4))
    isl += I.box(5.2, .6, 0, 1.1, 1.1, 2.0, PLUM) + I.on_left(5.2, 1.7, 2.0, leds)
    # books
    isl += I.box(.45, 3.2, 0, .95, 1.3, .2, CORAL) + I.box(.5, 3.3, .2, .9, 1.2, .18, SKY) + I.box(.55, 3.25, .38, .8, 1.15, .18, BUTTER)
    # desk + laptop + mug
    for lx, ly in ((1.75, 2.45), (4.3, 2.45), (1.75, 3.75), (4.3, 3.75)):
        isl += I.box(lx, ly, 0, .15, .15, 1.05, "#f0a782", 1)
    code = (el("rect", x=.07 * K, y=.07 * K, width=1.46 * K, height=.9 * K, rx=.08 * K, fill=NAVY)
            + "".join(el("rect", x=(.18 + ind * .14) * K, y=(.2 + i * .15) * K, width=w * K, height=.07 * K, rx=.03 * K, fill=c)
                      for i, (ind, w, c) in enumerate(((0, .5, CORAL), (1, .8, MINT), (1, .55, SKY), (2, .7, BUTTER), (0, .35, LILAC))))
            + el("rect", x=.58 * K, y=.8 * K, width=.07 * K, height=.1 * K, fill=W_, cls="tw"))
    isl += (I.box(1.6, 2.3, 1.05, 3.0, 1.7, .14, "#ffd6ba") + I.box(2.2, 2.85, 1.19, 1.6, 1.0, .07, "#e9e4ff", 1.5)
            + I.poly([(2.35, 2.95, 1.26), (3.65, 2.95, 1.26), (3.65, 3.5, 1.26), (2.35, 3.5, 1.26)], "#cfc6f5")
            + I.box(2.2, 2.72, 1.26, 1.6, .08, 1.04, "#d9d1fb", 1.5) + I.on_left(2.2, 2.8, 2.3, code)
            + I.cyl(4.2, 3.55, 1.19, .17, .3, CORAL) + plant)
    # trophy on a crate, robot
    tx_, ty_ = I.p(1.3, 5.6, .6)
    isl += I.box(.8, 5.1, 0, 1.0, 1.0, .6, BUTTER) + trophy(tx_, ty_, .78) + sparkle(tx_ + 18, ty_ - 34, 6, W_, .8)
    R = Iso(*I.p(5.95, 5.65, 0), 40)
    isl += robot(R, -.5, -.5, 0)
    rx_, ry_ = R.p(-.5, .5, 2.0)
    isl += g(el("path", d=f"M{rx_ - 22:.1f},{ry_ - 6:.1f}l16,12l-2,-16z", fill=W_) + el("rect", x=rx_ - 62, y=ry_ - 34, width=52, height=30, rx=13, fill=W_)
             + tx(rx_ - 36, ry_ - 13.5, "hi!", 15, NAVY, "r", 800, "middle"), cls="fb", style="animation-delay:-1s")
    b += g(isl, cls="fa")
    # drifting data cubes + sparkles
    for i, (x, y, z, s, c) in enumerate(((-1.6, 2.6, 2.2, .55, CORAL), (8.3, .9, 3.3, .5, BUTTER), (2.2, -1.4, 3.3, .42, SKY), (8.1, 6.4, .6, .5, PINK), (-.9, 6.6, .2, .4, LILAC), (6.3, -1.2, 4.0, .34, MINT))):
        b += g(I.box(x, y, z, s, s, s, c, 1.5), cls="fb" if i % 2 else "fa", style=f"animation-delay:-{i * 1.1:.1f}s")
    b += sparkle(432, 150, 7, GOLD, 0) + sparkle(798, 300, 6, GOLD, 1.2) + sparkle(566, 44, 5, T["acc"]["coral"], .6)

    # words
    ex = "".join(tx(40 + i * .8, 236 + i, F["name"].split()[-1], 90, mix("#ff6f7d", SH, .42 if i < 6 else .6), "r", 800) for i in range(7, 0, -1))
    b += (tx(42, 96, "Hello, I'm", 19, T["mut"], "r", 700)
          + tx(40, 142, F["name"].split()[0], 44, T["ink"], "r", 800, ls=-.5)
          + ex + tx(40, 236, F["name"].split()[-1], 92, lg("#ffab9b", "#ff6f7d", True), "r", 800)
          + tx(42, 292, "Careful, evidence-first AI", 18, T["ink"], "s", 700)
          + tx(42, 316, "for clinics, citizens and the climate.", 18, T["ink"], "s", 700))
    ed = F["education"]
    rows = [(LILAC, ed["degree"].replace("Artificial Intelligence & Machine Learning", "AI & ML") + " · " + ed["school"].split(",")[0]),
            (MINT, f'Class of {ed["graduation"]} · {F["location"]}')]
    for i, (c, s) in enumerate(rows):
        y = 352 + i * 26
        b += Iso(50, y - 9, 8).box(0, 0, 0, 1, 1, 1, c, 1) + tx(66, y, s, 14, T["mut"], "s", 600)
    return svg(f"hero-{th}.svg", W, H, b,
               f'{F["name"]}: careful, evidence-first AI for clinics, citizens and the climate. {ed["degree"]} at {ed["school"]}, class of {ed["graduation"]}. '
               f'Isometric illustration of a floating AI lab island with a laptop, a plant, a trophy and a small robot saying hi.')


# ───────────────────────────── stats: the numbers, counted out in blocks ─────────────────────────────
def stats(th):
    T, W, H = TH[th], 830, 300
    b = panel(W, H, th, 1, seed=3)
    ed, pj = F["education"], F["projects"]
    nteam = sum(1 for p in pj if p.get("team"))
    nwins, norg = len(F["hackathons"]["list"]), len(F["experience"])
    cg = float(ed["cgpa"])
    items = [(str(nwins), "hackathon wins", "national + international", "butter"), (ed["cgpa"], "CGPA", "B.Tech AI & ML", "lilac"),
             (str(len(pj)), "projects", f"{nteam} team · {len(pj) - nteam} personal", "mint"), (str(norg), "organisations", "internships & open source", "coral")]
    for i, (num, lab, sub, key) in enumerate(items):
        cx, gy = 36 + 189.5 * (i + .5), 192
        I = Iso(cx, gy, 30)
        b += el("ellipse", cx=cx, cy=gy + 6, rx=64, ry=22, fill=SH, opacity=.13)
        if i == 0:      # one coin per win
            t = "".join(I.cyl(0, 0, j * .36, 1.0, .3, GOLD if j % 2 else BUTTER) for j in range(nwins))
            sx, sy = I.p(0, 0, nwins * .36 - .06)
            t += star(sx, sy, 16, W_, .58, cls="tw")
        elif i == 1:    # ten slabs = 10.0, filled up to the CGPA
            full = int(cg)
            t = "".join(I.box(-.7, -.7, j * .4, 1.4, 1.4, .36, LILAC if j % 2 else "#cbbcff") for j in range(full))
            t += I.box(-.7, -.7, full * .4, 1.4, 1.4, (cg - full) * .4, CORAL)
            z = full * .4 + (cg - full) * .4 + .04
            ghost = W_ if th == "dark" else PLUM                # the part of the 10 that is not filled
            rim = " ".join(f"{a:.1f},{b:.1f}" for a, b in (I.p(x, y, 4.0) for x, y in ((-.7, -.7), (.7, -.7), (.7, .7), (-.7, .7))))
            mx, my = I.p(.7, -.7, 4.0)
            t += (g(I.box(-.7, -.7, z, 1.4, 1.4, 4.0 - z, ghost), opacity=.3)
                  + el("polygon", points=rim, fill="none", stroke=T["acc"]["lilac"], stroke_width=1.6, stroke_dasharray="4 3", stroke_linejoin="round")
                  + el("line", x1=mx + 4, y1=my, x2=mx + 16, y2=my, stroke=T["mut"], stroke_width=1.5, stroke_linecap="round")
                  + tx(mx + 20, my + 4, "10", 11.5, T["mut"], "s", 700))
            fx, fy = I.p(.7, -.7, cg * .4)
            t += (el("line", x1=fx + 4, y1=fy + 3, x2=fx + 16, y2=fy + 3, stroke=T["acc"]["coral"], stroke_width=1.5, stroke_linecap="round")
                  + tx(fx + 20, fy + 12, ed["cgpa"], 11.5, T["acc"]["coral"], "s", 700))
        elif i == 2:    # one cube per project: team builds below, personal on top
            cubes = [(x, y, 0, MINT) for x in (-1, 0) for y in (-1, 0)][:nteam] + ([(-.5, -1, 1, PEACH), (-.5, 0, 1, PEACH), (-.5, -.5, 2, PEACH)] if len(pj) - nteam <= 3
                                                                                   else [(x, y, 1, PEACH) for x in (-1, 0) for y in (-1, 0)] + [(-.5, -.5, 2, PEACH)])[:len(pj) - nteam]
            t = "".join(g(I.box(x + .04, y + .04, z, .92, .92, .92, c), cls="fc" if z == 2 else None) for x, y, z, c in cubes)
        else:           # one block per organisation
            t = "".join(I.box(-.65 + dx, -.65 + dy, j * .64, 1.3, 1.3, .6, c)
                        for j, (dx, dy, c) in enumerate(((0, 0, SKY), (.12, -.06, CORAL), (-.08, .1, BUTTER), (.1, .08, MINT), (-.04, -.08, LILAC))[:norg]))
        num_ = el("text", e(num) + (el("tspan", "/10", font_size=16, fill=T["mut"]) if i == 1 else ""),
                  x=cx, y=248, cls="r", font_size=32, font_weight=800, fill=T["ink"], text_anchor="middle")
        b += t + (num_ + tx(cx, 268, lab, 13.5, T["acc"][key], "s", 700, "middle")
                  + tx(cx, 285, sub, 11.5, T["mut"], "s", 500, "middle"))
    return svg(f"stats-{th}.svg", W, H, b, " · ".join(f"{n} {l} ({s})" for n, l, s, _ in items))


# ───────────────────────────── projects ─────────────────────────────
def project_row(p, i, th):
    T, W, H, c = TH[th], 830, 226, p["card"]
    key = PROJ[slug(p)][1]
    left = i % 2 == 0
    b = panel(W, H, th, (2, 3, 0, 1)[i % 4], seed=11 + i)
    b += scene(Iso(158 if left else W - 158, 60, 32), p, i * 1.3)
    x = 312 if left else 40
    xe = x + 478
    b += tx(x, 50, c["tag"], 11.5, T["acc"][key], "r", 700, ls=1.2)
    if c.get("award"):
        b += trophy(xe - 6, 53, .42) + tx(xe - 20, 50, c["award"].title().replace(" · ", ": ", 1), 11.5, T["acc"]["butter"], "s", 700, "end")
    b += tx(x, 86, c.get("title", p["name"]), 29, T["ink"], "r", 800, ls=-.4)
    b += "".join(tx(x, 114 + j * 21, s, 14.5, T["mut"], "s", 500) for j, s in enumerate(c["blurb"]))
    b += tx(x, 170, "  ·  ".join(c["stack"]), 12.5, T["ink"], "s", 700)
    b += el("rect", x=x, y=181, width=478, height=1.5, rx=.75, fill=T["mut"], opacity=.22)
    b += team_icon(x + 8, 198, COL[key], PEACH if key != "peach" else LILAC) + tx(x + 28, 204, "Team project · with Nikshith Nooka", 12, T["mut"], "s", 600)
    if p.get("live"):
        b += tx(xe, 204, p["live"].replace("https://", "") + " ↗", 12.5, T["acc"][key], "s", 700, "end")
    return svg(f"p-{slug(p)}-{th}.svg", W, H, b, project_label(p))


def project_card(p, i, n, th):
    T, c = TH[th], p["card"]
    W, H, gap = round(830 / n, 2), 314, 12
    padl, padr = gap * i / n, gap * (n - 1 - i) / n
    key = PROJ[slug(p)][1]
    b = panel(W, H, th, (1, 2, 3)[i % 3], padl, padr, seed=31 + i)
    cx, x = padl + (W - padl - padr) / 2, padl + 22
    b += scene(Iso(cx, 44, 25), p, i * 1.7)
    b += tx(x, 200, c["tag"], 11, T["acc"][key], "r", 700, ls=1) + tx(W - padr - 22, 200, "Personal project", 11, T["mut"], "s", 600, "end")
    b += tx(x, 226, c.get("title", p["name"]), 19.5, T["ink"], "r", 800, ls=-.3)
    b += "".join(tx(x, 247 + j * 16.5, s, 12, T["mut"], "s", 500) for j, s in enumerate(c["blurb"]))
    b += tx(x, 292, " · ".join(c["stack"]), 11.5, T["ink"], "s", 700)
    return svg(f"p-{slug(p)}-{th}.svg", W, H, b, project_label(p))


# ───────────────────────────── hackathons: a row of pedestals ─────────────────────────────
def wins(th):
    T, W, H = TH[th], 830, 366
    hk = F["hackathons"]["list"]
    b = panel(W, H, th, 1, seed=5)
    b += (tx(794, 50, f"{len(hk)} hackathon wins", 25, T["ink"], "r", 800, "end", -.3)
          + tx(794, 72, "national + international · team wins with Nikshith Nooka", 12.5, T["mut"], "s", 600, "end"))
    cols = (LILAC, MINT, SKY, PINK, PEACH, LILAC, MINT, SKY)
    pitch, gy = 97, 222
    x0 = W / 2 - pitch * (len(hk) - 1) / 2
    labels = []
    for i, h in enumerate(hk):
        res = h["result"]
        rank = res[0] if res[0].isdigit() else ""
        ht, c = {"1": (1.5, GOLD), "3": (1.0, "#f6ad7e")}.get(rank, (.62, cols[i]))
        cx = x0 + i * pitch
        I = Iso(cx, gy, 50)
        K = I.k
        b += el("ellipse", cx=cx, cy=gy + 5, rx=46, ry=16, fill=SH, opacity=.14)
        b += I.box(-.5, -.5, 0, 1, 1, ht, c, 3) + I.poly([(-.38, -.38, ht), (.38, -.38, ht), (.38, .38, ht), (-.38, .38, ht)], mix(c, W_, .35), 2)
        face = (tx(.5 * K, .56 * K if rank == "1" else .5 * K, rank, 30 if rank == "1" else 26, W_, "r", 800, "middle", opacity=.95) if rank
                else star(.5 * K, .31 * K, 8, W_, opacity=.9))
        b += I.on_left(-.5, .5, ht, face)
        ty = gy - ht * K
        b += g(trophy(cx, ty + 2, {"1": 1.25, "3": 1.05}.get(rank, .92), {"3": "#f0a070"}.get(rank, GOLD)), cls="fc", style=f"animation-delay:-{i * .4:.1f}s")
        if rank == "1":
            b += sparkle(cx + 24, ty - 50, 7, GOLD, .3) + sparkle(cx - 26, ty - 22, 5, GOLD, 1.5)
        assert len(h["event"]) <= 15, f'event name too long for one line: {h["event"]}'
        y = gy + 56
        b += tx(cx, y, h["event"], 12.5 if len(h["event"]) <= 13 else 11, T["ink"], "s", 800, "middle")   # one line each keeps the row level
        y += 16
        b += tx(cx, y, res, 11.5, T["acc"]["butter" if rank != "3" else "peach"], "r", 700, "middle", .3)
        y += 3
        for part in h["detail"].split(" · "):
            for s in textwrap.wrap(part, 15):
                y += 14.5
                b += tx(cx, y, s, 11, T["mut"], "s", 500, "middle")
        labels.append(f'{res} at {h["event"]} ({h["detail"]})')
    return svg(f"wins-{th}.svg", W, H, b, f"Hackathon record: {len(hk)} wins, national and international, team wins with Nikshith Nooka. " + "; ".join(labels))


# ───────────────────────────── experience: a winding path of stepping stones ─────────────────────────────
def experience(th):
    T, W, H = TH[th], 830, 362
    b = panel(W, H, th, 2, seed=9)
    rows = []
    for x in F["experience"]:
        org, _, note = x["org"].partition(" (")
        sub = " · ".join(v for v in (x["role"] if known(x["role"]) else note.rstrip(")"), x["dates"] if known(x["dates"]) else "") if v)
        rows.append((org, sub))
    b += tx(38, 52, "Experience", 25, T["ink"], "r", 800, ls=-.3)
    n, seg = len(rows), 5
    I = Iso(88, 258, 35)
    K = I.k
    verts, pos = [], (0, 0)
    for i in range(n):
        verts.append(pos)
        pos = (pos[0], pos[1] - seg) if i % 2 == 0 else (pos[0] + seg, pos[1])
    tiles = []
    for i in range(n - 1):
        (ax, ay), (bx, by) = verts[i], verts[i + 1]
        for s in (1.55, 2.5, 3.45):
            tiles.append((ax + (bx - ax) * s / seg, ay + (by - ay) * s / seg, None))
    tiles += [(vx, vy, i) for i, (vx, vy) in enumerate(verts)]
    lx, ly = verts[-1]
    tiles += [(lx, ly - 1.5, None), (lx, ly - 2.5, "robot")]
    flagc = (CORAL, GOLD, MINT, PINK, SKY)
    stone = ("#e3dcff", "#cfc4fb") if th == "light" else ("#5a4ea6", "#4a3f92")
    for j, (x, y, m) in enumerate(sorted(tiles, key=lambda t: (t[0] + t[1], t[0]))):
        if m is None:
            b += I.box(x - .27, y - .27, 0, .54, .54, .16, stone[j % 2], 3)
        elif m == "robot":
            b += I.box(x - .5, y - .5, 0, 1.0, 1.0, .18, mix(LILAC, W_, .2), 3) + robot(I, x - .5, y - .5, .18)
        else:
            c = flagc[m % 5]
            sx, sy = I.p(x, y, .32)
            b += el("ellipse", cx=I.p(x, y)[0], cy=I.p(x, y)[1] + 10, rx=1.0 * K, ry=.36 * K, fill=SH, opacity=.14)
            b += I.box(x - .75, y - .75, 0, 1.5, 1.5, .32, c, 3) + I.poly([(x - .5, y - .5, .32), (x + .5, y - .5, .32), (x + .5, y + .5, .32), (x - .5, y + .5, .32)], mix(c, W_, .4), 2)
            b += (el("ellipse", cx=sx, cy=sy, rx=7, ry=3.2, fill=SH, opacity=.25)
                  + el("rect", x=sx - 2, y=sy - 50, width=4, height=50, rx=2, fill=lg(W_, "#bfb4ee"))
                  + g(el("path", d=f"M{sx + 2:.1f},{sy - 49:.1f}q10,-6 19,0t17,0v20q-8,-6 -17,0t-19,0z", fill=lg(mix(c, W_, .15), mix(c, SH, .25))), cls="fc", style=f"animation-delay:-{m * .5}s")
                  + el("circle", cx=sx, cy=sy - 52, r=4, fill=GOLD))
            org, sub = rows[m]
            top = m % 2 == 1
            yy = sy - 92 if top else sy + 58
            b += tx(sx, yy, org, 16, T["ink"], "r", 800, "middle")
            if sub:
                b += tx(sx, yy + 18, sub, 12, T["acc"][("coral", "butter", "mint", "pink", "sky")[m % 5]], "s", 700, "middle")
    return svg(f"experience-{th}.svg", W, H, b, "Experience: " + "; ".join(o + (f" ({s})" if s else "") for o, s in rows))


# ───────────────────────────── skills: three towers of bricks ─────────────────────────────
def skills(th):
    T, W, H = TH[th], 830, 300
    sk = F["skills"]
    groups = [("AI & ML", sk["ai_ml"], 310, ("#b8a4ff", "#cdbfff", "#ffb0cb")), ("Web", sk["web"], 200, ("#9ad3ff", "#96e6c4", "#bfe4ff")),
              ("Data & cloud", sk["data_cloud"], 200, ("#ffc4a0", "#ffe083", "#ffd3b8"))]
    b = panel(W, H, th, 3, seed=13)
    x, ground, bh, dep, gap = 36, 260, 29, 7, 4
    for gi, (name, items, gw, cols) in enumerate(groups):
        rows = [[] for _ in range(4)]       # every tower has four courses, so the headings share one line
        for it in sorted(items, key=len, reverse=True):     # longest name into the emptiest course
            min(rows, key=lambda r: sum(w for _, w in r)).append((it, len(it) * 7.3 + 26))
        rows.sort(key=lambda r: (-len(r), -sum(w for _, w in r)))      # fullest course at the bottom
        b += el("ellipse", cx=x + gw / 2, cy=ground + 12, rx=gw * .52, ry=11, fill=SH, opacity=.13)
        y, k = ground - bh, 0
        for r in rows:
            tot = sum(w for _, w in r) + gap * (len(r) - 1)
            scale = min((gw - gap * (len(r) - 1)) / (tot - gap * (len(r) - 1)), 1.35)
            assert scale > .88, f"{name}: course too full for its tower"
            rw = sum(w * scale for _, w in r) + gap * (len(r) - 1)
            bx = x + (gw - rw) / 2
            for it, w in r:
                w *= scale
                c = cols[k % len(cols)]
                k += 1
                b += (el("rect", x=bx, y=y + dep, width=w, height=bh, rx=9, fill=mix(c, SH, .36))
                      + el("rect", x=bx, y=y, width=w, height=bh, rx=9, fill=lg(mix(c, W_, .22), c, True))
                      + el("rect", x=bx + 6, y=y + 3.5, width=w - 12, height=4, rx=2, fill=W_, opacity=.4)
                      + tx(bx + w / 2, y + 20, it, 12.5, NAVY, "s", 700, "middle"))
                bx += w + gap
            y -= bh + dep + 3
        ty = y + bh - 6
        b += Iso(x + 9, ty - 13, 9).box(0, 0, 0, 1, 1, 1, cols[0], 1) + tx(x + 26, ty, name, 16, T["ink"], "r", 800)
        x += gw + 24
    b += tx(794, 50, "Toolkit", 25, T["ink"], "r", 800, "end", -.3)
    return svg(f"skills-{th}.svg", W, H, b, "Toolkit. " + ". ".join(f"{n}: {', '.join(i)}" for n, i, _, _ in groups))


# ───────────────────────────── contact: chunky press-me buttons ─────────────────────────────
def contact(sl, label, value, i, n, c, th):
    W, H, gap = round(830 / n, 2), 112, 12
    padl, padr = gap * i / n, gap * (n - 1 - i) / n
    x, w = padl, W - padl - padr
    d = mix(c, SH, .4)
    ax = x + w - 58
    cube = (el("circle", cx=ax + 10, cy=46, r=21, fill=d, opacity=.35) + el("circle", cx=ax + 10, cy=43, r=21, fill=W_)
            + el("path", d=f"M{ax + 3},{50}L{ax + 17},{36}M{ax + 6},{36}H{ax + 17}V{47}", fill="none", stroke=d, stroke_width=3.6, stroke_linecap="round", stroke_linejoin="round"))
    top = (el("rect", x=x, y=4, width=w, height=78, rx=28, fill=lg(mix(c, W_, .2), c, True))
           + el("rect", x=x + 16, y=10, width=w - 32, height=7, rx=3.5, fill=W_, opacity=.35)
           + tx(x + 30, 38, label, 12.5, NAVY, "r", 700, ls=.8, opacity=.75)
           + tx(x + 30, 64, value, 19 if n < 3 else 14, NAVY, "r", 800) + cube)
    b = (el("ellipse", cx=x + w / 2, cy=100, rx=w * .46, ry=9, fill=SH, opacity=.16 if th == "light" else .4)
         + el("rect", x=x, y=18, width=w, height=78, rx=28, fill=d) + el("rect", x=x, y=12, width=w, height=78, rx=28, fill=mix(c, SH, .22))
         + g(top, cls="pr", style=f"animation-delay:-{i * 1.1}s"))
    return svg(f"c-{sl}-{th}.svg", W, H, b, f"{label}: {value}")


# ───────────────────────────── README ─────────────────────────────
def build():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    team = [p for p in F["projects"] if p.get("team")]
    own = [p for p in F["projects"] if not p.get("team")]
    gh = f'https://github.com/{F["github"]}'

    def pic(base, fn, pct=100, href=None):
        label = [fn(th) for th in ("light", "dark")][0]
        tag = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{base}-dark.svg">'
               f'<img src="assets/{base}-light.svg" width="{pct}%" alt="{e(label)}"></picture>')
        return f'<a href="{e(href)}">{tag}</a>' if href else tag

    contacts = [("portfolio", "Portfolio", F["site"].replace("https://", ""), F["site"], CORAL),
                ("email", "Email", F["email"], f'mailto:{F["email"]}', LILAC)]
    if known(F.get("linkedin")):
        contacts.insert(1, ("linkedin", "LinkedIn", F["linkedin"].split("linkedin.com/")[-1].strip("/"), F["linkedin"], SKY))
    nc, pct = len(contacts), round(100 / len(contacts), 2)
    live = " · ".join(f'<a href="{p["live"]}">{e(p["card"].get("title", p["name"]))}</a>' for p in F["projects"] if p.get("live"))
    rows = [pic("hero", hero, href=F["site"]), pic("stats", stats)]
    rows += [pic(f"p-{slug(p)}", lambda th, p=p, i=i: project_row(p, i, th), href=p["repo"]) for i, p in enumerate(team)]
    # personal cards, at most three to a row; a short row goes first
    for row in ([own[:len(own) % 3]] if len(own) % 3 else []) + [own[j:j + 3] for j in range(len(own) % 3, len(own), 3)]:
        rows.append("".join(pic(f"p-{slug(p)}", lambda th, p=p, i=i, n=len(row): project_card(p, i, n, th), round(100 / len(row), 2), p["repo"]) for i, p in enumerate(row)))
    rows += [
             f'<b>Try them live:</b> {live} · <a href="{gh}?tab=repositories">all repositories</a>',
             pic("wins", wins), pic("experience", experience), pic("skills", skills),
             "".join(pic(f"c-{s}", lambda th, a=(s, lab, v, i, nc, c): contact(*a, th), pct, href) for i, (s, lab, v, href, c) in enumerate(contacts))]
    readme = ('<!-- Generated by scripts/build.py from facts.json. Edit those, not this file. -->\n'
              '<div align="center">\n\n' + "\n\n".join(rows) + "\n\n</div>\n")
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    # self-checks
    files = sorted(OUT.glob("*.svg"))
    for f in files:
        s = f.read_text(encoding="utf-8")
        ET.fromstring(s)
        assert f.stat().st_size < 100_000, f
        assert f.name in readme, f"unused asset {f.name}"
        assert not re.search(r"foreignObject|<image|<script|href=|#000", s), f
        assert min(float(v) for v in re.findall(r'font-size="([\d.]+)"', s) or ["11"]) >= 11, f"tiny text in {f.name}"
        assert "prefers-reduced-motion" in s, f
    for th in ("light", "dark"):
        for p in team:
            assert "Team project · with Nikshith Nooka" in (OUT / f"p-{slug(p)}-{th}.svg").read_text(encoding="utf-8"), p["name"]
    for p in F["projects"]:
        assert len(p["card"]["blurb"]) == 2 and all(len(s) <= (60 if p.get("team") else 36) for s in p["card"]["blurb"]), f'blurb must be two lines that fit the card: {p["name"]}'
    blob = readme + "".join(f.read_text(encoding="utf-8") for f in files)
    assert "TODO" not in blob and "Gemini" not in blob
    assert ("linkedin" in readme.lower()) == known(F.get("linkedin"))
    assert 'alt=""' not in readme
    print(f"ok: {len(files)} svgs, README.md")


if __name__ == "__main__":
    build()
