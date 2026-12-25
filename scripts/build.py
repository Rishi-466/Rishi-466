"""Generate the profile README and its SVG cards from facts.json (stdlib only).

    python3 scripts/build.py

Single theme (cream paper, ink outlines, hard offset shadows) that reads on both
GitHub light and dark. Fields in facts.json starting with "TODO" are treated as
unknown and left out; e.g. setting the LinkedIn URL adds a third contact card.
"""
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
F = json.loads((ROOT / "facts.json").read_text(encoding="utf-8"))

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
INK, PAPER, EDGE, MUTED, CARD2 = "#16121f", "#fbf3e4", "#332c40", "#5e5668", "#efe3cc"
PINK, BLUE, MINT, YELLOW = "#ff3d8b", "#2747ff", "#5cf0bf", "#ffd23f"

BASE_CSS = (
    ".s{font-family:" + SANS + "}.m{font-family:" + MONO + "}"
    "@keyframes sp{to{transform:rotate(360deg)}}@keyframes pl{50%{opacity:.25}}"
    "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
)


def known(v):
    return bool(v) and not str(v).startswith("TODO")


def e(t):
    return escape(str(t), {'"': "&quot;"})


def svg(name, w, h, body, label, css="", defs=""):
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}">'
           f"<title>{e(label)}</title><defs>{defs}</defs><style>{BASE_CSS}{css}</style>{body}</svg>")
    (OUT / name).write_text(doc, encoding="utf-8")
    return label


def tile(x, y, w, h, fill, shadow, r=28):
    stroke = EDGE if fill == INK else INK
    return (f'<rect x="{x + 6}" y="{y + 6}" width="{w}" height="{h}" rx="{r}" fill="{shadow}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>')


def arrow(x, y, c, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})" fill="none" stroke="{c}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M0 12 L12 0 M3 0 H12 V9"/></g>')


def star(cx, cy, r, fill, points=8, inner=.55, sw=2.5):
    pts = []
    for i in range(points * 2):
        rr = r if i % 2 == 0 else r * inner
        a = math.pi * i / points
        pts.append(f"{cx + rr * math.sin(a):.1f},{cy - rr * math.cos(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round"/>'


def pill(x, y, label, fill, color=INK, size=10.5, h=24, anchor="start"):
    """Mono pill; returns (svg, width). anchor='end' puts the right edge at x."""
    w = round(len(label) * size * .66 + 26)
    x0 = x - w if anchor == "end" else x
    return (f'<rect x="{x0}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="{fill}" stroke="{INK}" stroke-width="1.5"/>'
            f'<text x="{x0 + w / 2}" y="{y + h / 2 + size * .36:.1f}" text-anchor="middle" class="m" font-size="{size}" font-weight="700" '
            f'letter-spacing=".6" fill="{color}">{e(label)}</text>'), w


def fit(text, size, maxw, k=.62):
    """textLength clamp for heavy sans when the estimated width would overflow."""
    return f' textLength="{maxw}" lengthAdjust="spacingAndGlyphs"' if len(text) * size * k > maxw else ""


# ───────────────────────────── hero ─────────────────────────────
TAGLINE = ["AI that", "shows its work,", "for health, cities", "& the planet."]


def hero():
    ed = F["education"]
    css = (".ring{transform-origin:110px 112px;animation:sp 18s linear infinite}"
           ".fl{transform-box:fill-box;transform-origin:center;animation:sp 12s linear infinite}"
           ".tk{animation:tk 2.4s ease-in-out infinite alternate}@keyframes tk{to{transform:translateY(-6px)}}"
           "")
    defs = '<path id="circ" d="M110 112 m-74 0 a74 74 0 1 1 148 0 a74 74 0 1 1 -148 0"/>'
    left = tile(8, 8, 380, 418, BLUE, YELLOW, 36)
    left += (f'<g class="ring"><text class="m" font-size="12" font-weight="700" letter-spacing="2" fill="{YELLOW}">'
             f'<textPath href="#circ" textLength="452">AI &amp; ML · MRU \'{str(ed["graduation"])[2:]} · HYDERABAD · RAG · VISION ·</textPath></text></g>')
    left += (f'<circle cx="110" cy="112" r="56" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
             f'<text x="110" y="129" text-anchor="middle" class="s" font-size="48" font-weight="900" letter-spacing="-2" fill="{INK}">NR</text>')
    for i, t in enumerate(["B.TECH AI &amp; ML", "MALLA REDDY UNIV.", f"CLASS OF {ed['graduation']}"]):
        left += f'<text x="214" y="{92 + i * 22}" class="m" font-size="11.5" font-weight="700" letter-spacing="1.2" fill="{PAPER}">{t}</text>'
    for i, t in enumerate(TAGLINE):
        left += f'<text x="40" y="{238 + i * 38}" class="s" font-size="30" font-weight="800" letter-spacing="-.8" fill="{YELLOW if i == 1 else PAPER}">{e(t)}</text>'
    left += f'<path d="M40 376 H356" stroke="{PAPER}" stroke-opacity=".35" stroke-width="2"/>'
    left += f'<text x="40" y="404" class="m" font-size="12" font-weight="700" letter-spacing="1.6" fill="{PAPER}">{e(F["site"].replace("https://", "").upper())}</text>'
    left += arrow(342, 392, YELLOW)

    right = tile(410, 8, 776, 418, PINK, MINT, 36)
    right += f'<text x="446" y="64" class="m" font-size="13" font-weight="700" letter-spacing="2.2" fill="{INK}">AI &amp; ML BUILDER · {e(F["location"].upper().replace("INDIA", "IN"))}</text>'
    first, last = F["name"].upper().split()
    right += f'<text x="442" y="168" class="s" font-size="104" font-weight="900" textLength="452" lengthAdjust="spacingAndGlyphs" fill="{INK}">{first}</text>'
    right += f'<text x="440" y="322" class="s" font-size="168" font-weight="900" textLength="706" lengthAdjust="spacingAndGlyphs" fill="{PAPER}" stroke="{INK}" stroke-width="3" paint-order="stroke">{last}</text>'
    right += f'<g class="fl">{star(1068, 112, 46, MINT, 8, .5)}</g>'
    right += f'<circle cx="1068" cy="112" r="9" fill="{INK}"/>'
    t = "★ OPEN TO INTERNSHIPS &amp; RESEARCH"
    right += (f'<g class="tk"><g transform="rotate(-2 640 384)">'
              f'<rect x="452" y="370" width="388" height="40" rx="10" fill="{INK}"/>'
              f'<rect x="446" y="364" width="388" height="40" rx="10" fill="{YELLOW}" stroke="{INK}" stroke-width="2.5"/>'
              f'<text x="640" y="389" text-anchor="middle" class="m" font-size="13.5" font-weight="700" letter-spacing="1.4" fill="{INK}">{t}</text></g></g>')
    right += f'<text x="1150" y="392" text-anchor="end" class="m" font-size="12" font-weight="700" letter-spacing="1.6" fill="{INK}">@{e(F["github"].upper())}</text>'
    label = (f'{F["name"]}, AI and ML builder in {F["location"]}: AI that shows its work, for health, cities and the planet. '
             f'B.Tech AI & ML at {ed["school"]}, class of {ed["graduation"]}. Open to internships and research.')
    return svg("hero.svg", 1200, 440, left + right, label, css, defs)


# ───────────────────────────── ticker band ─────────────────────────────
def band():
    n = len(F["hackathons"]["list"])
    ed = F["education"]
    phrase = (f"{n}× HACKATHON WINNER  ✦  CGPA {ed['cgpa']}  ✦  B.TECH AI & ML · CLASS OF {ed['graduation']}  ✦  "
              "RAG  ✦  CLINICAL AI  ✦  ON-DEVICE ML  ✦  COMPUTER VISION  ✦  ")
    L = round(len(phrase) * 17.2)
    css = f".mq{{animation:mq 32s linear infinite}}@keyframes mq{{to{{transform:translateX(-{L + 40}px)}}}}"
    defs = '<clipPath id="c"><rect x="8" y="8" width="1178" height="64" rx="32"/></clipPath>'
    t = "".join(f'<text x="{k * (L + 40) + 30}" y="52" class="s" font-size="30" font-weight="900" textLength="{L}" '
                f'lengthAdjust="spacing" fill="{INK}" xml:space="preserve">{e(phrase)}</text>' for k in range(3))
    body = (tile(8, 8, 1178, 64, YELLOW, PINK, 32) + f'<g clip-path="url(#c)"><g class="mq">{t}</g></g>'
            + f'<rect x="8" y="8" width="1178" height="64" rx="32" fill="none" stroke="{INK}" stroke-width="2.5"/>')
    return svg("band.svg", 1200, 86, body, phrase.replace("  ✦  ", ". ").replace("×", "x").strip(" ."), css, defs)


# ───────────────────────────── stats ─────────────────────────────
def stats():
    team = sum(1 for p in F["projects"] if p.get("team"))
    own = len(F["projects"]) - team
    n_orgs = len(F["experience"])
    tiles = [
        ("HACKATHON WINS", f'{len(F["hackathons"]["list"])}×', "national + international", PINK, YELLOW, INK, INK),
        ("CGPA", F["education"]["cgpa"], "B.Tech AI & ML · MRU", INK, PINK, YELLOW, PAPER),
        ("ORGANISATIONS", str(n_orgs), "internships & open source", MINT, BLUE, INK, INK),
        ("PROJECTS", str(len(F["projects"])), f"{team} team builds · {own} personal", BLUE, MINT, PAPER, PAPER),
    ]
    css = ".w{transform-box:fill-box;transform-origin:center;animation:w 3s ease-in-out infinite}@keyframes w{0%,100%{transform:rotate(-8deg)}50%{transform:rotate(8deg)}}"
    body = ""
    for i, (label, num, sub, fill, shadow, numc, textc) in enumerate(tiles):
        x = 8 + i * 300
        body += tile(x, 8, 278, 190, fill, shadow)
        body += f'<text x="{x + 26}" y="46" class="m" font-size="12" font-weight="700" letter-spacing="1.8" fill="{textc}">{label}</text>'
        body += f'<text x="{x + 22}" y="136" class="s" font-size="88" font-weight="900" letter-spacing="-4" fill="{numc}">{e(num)}</text>'
        body += f'<text x="{x + 26}" y="170" class="s" font-size="13.5" font-weight="600" fill="{textc}" opacity=".8">{e(sub)}</text>'
        sx, sy = x + 238, 44
        if i == 0:   # trophy
            body += (f'<g class="w"><path d="M{sx - 14} {sy - 16} h28 v8 a14 14 0 0 1 -28 0z" fill="{YELLOW}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
                     f'<path d="M{sx - 14} {sy - 12} h-6 a6 6 0 0 0 6 10 M{sx + 14} {sy - 12} h6 a6 6 0 0 1 -6 10" fill="none" stroke="{INK}" stroke-width="2.5"/>'
                     f'<path d="M{sx} {sy + 6} v8 M{sx - 9} {sy + 16} h18" stroke="{INK}" stroke-width="3" stroke-linecap="round"/></g>')
        elif i == 1:  # progress ring at cgpa/10
            frac = float(F["education"]["cgpa"]) / 10
            c = 2 * math.pi * 17
            body += (f'<circle cx="{sx}" cy="{sy}" r="17" fill="none" stroke="{EDGE}" stroke-width="6"/>'
                     f'<g class="w"><circle cx="{sx}" cy="{sy}" r="17" fill="none" stroke="{YELLOW}" stroke-width="6" stroke-linecap="round" '
                     f'stroke-dasharray="{c * frac:.1f} {c:.1f}" transform="rotate(-90 {sx} {sy})"/></g>')
        elif i == 2:  # stacked chips
            body += "".join(f'<rect class="w" style="animation-delay:{k * .3}s" x="{sx - 18}" y="{sy - 18 + k * 12}" width="36" height="12" rx="6" '
                            f'fill="{[PAPER, PINK, YELLOW][k]}" stroke="{INK}" stroke-width="2"/>' for k in range(3))
        else:
            body += f'<g class="w">{star(sx, sy, 20, YELLOW, 4, .4)}</g>'
    label = " · ".join(f"{t[1].replace('×', '')} {t[0].lower()} ({t[2]})" for t in tiles)
    return svg("stats.svg", 1200, 212, body, label, css)


# ───────────────────────────── project art ─────────────────────────────
# Each motif draws in a local 204 x 140 box; project() places and scales it.
def m_cite(c):
    out = f'<rect x="8" y="6" width="88" height="122" rx="8" fill="#fff" stroke="{INK}" stroke-width="2"/>'
    out += f'<rect class="hl" x="16" y="49" width="72" height="14" rx="3" fill="{YELLOW}"/>'
    for i, w in enumerate((62, 54, 66, 40, 60, 48)):
        out += f'<path d="M22 {28 + i * 14} h{w - 10}" stroke="{MUTED}" stroke-width="3" stroke-linecap="round"/>'
    out += (f'<path class="flow" d="M90 56 C 116 56 112 116 146 116 S 182 96 179 66" fill="none" stroke="{INK}" stroke-width="2"/>'
            f'<polygon points="136,70 128,96 156,70" fill="{c}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
            f'<rect x="116" y="18" width="84" height="56" rx="14" fill="{c}" stroke="{INK}" stroke-width="2"/>'
            f'<path d="M130 36 h50 M130 50 h30" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
            f'<rect x="166" y="42" width="22" height="16" rx="4" fill="{YELLOW}" stroke="{INK}" stroke-width="1.5"/>'
            f'<text x="177" y="54" text-anchor="middle" class="m" font-size="10.5" font-weight="700" fill="{INK}">1</text>')
    css = (".hl{transform-box:fill-box;transform-origin:left;animation:hl 4s ease-in-out infinite}"
           "@keyframes hl{0%,10%{transform:scaleX(0)}40%,85%{transform:scaleX(1)}100%{transform:scaleX(0)}}"
           ".flow{stroke-dasharray:5 6;animation:fl 1.2s linear infinite}@keyframes fl{to{stroke-dashoffset:-22}}")
    return out, css


def m_ecg(c):
    out = (f'<rect x="10" y="14" width="120" height="122" rx="10" fill="#fff" stroke="{INK}" stroke-width="2"/>'
           f'<rect x="46" y="4" width="48" height="18" rx="6" fill="{INK}"/>'
           f'<path class="ecg" d="M20 62 H44 L52 40 L62 86 L72 48 L80 62 H120" fill="none" stroke="{c}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>')
    for k, y in enumerate((100, 120)):
        out += (f'<rect x="22" y="{y - 7}" width="12" height="12" rx="3" fill="{MINT}" stroke="{INK}" stroke-width="1.5"/>'
                f'<path d="M25 {y - 1} l3 3 l5 -6" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>'
                f'<path d="M42 {y} h{70 - k * 22}" stroke="{MUTED}" stroke-width="3" stroke-linecap="round"/>')
    for k, y in enumerate((30, 72, 114)):
        out += (f'<path d="M130 {y} H158" stroke="{INK}" stroke-width="2" stroke-dasharray="3 4"/>'
                f'<circle cx="174" cy="{y}" r="15" fill="{[YELLOW, MINT, c][k]}" stroke="{INK}" stroke-width="2"/>'
                f'<circle class="ag" style="animation-delay:{k * .5}s" cx="174" cy="{y}" r="5" fill="{INK}"/>')
    css = (".ecg{stroke-dasharray:240;animation:ecg 3s linear infinite}@keyframes ecg{0%{stroke-dashoffset:240}55%,100%{stroke-dashoffset:0}}"
           ".ag{animation:pl 1.5s ease-in-out infinite}")
    return out, css


def m_radar(c):
    rays = "".join(f'<path d="M{24 + 15 * math.cos(a):.1f} {30 + 15 * math.sin(a):.1f} L{24 + 22 * math.cos(a):.1f} {30 + 22 * math.sin(a):.1f}"/>'
                   for a in (k * math.pi / 4 for k in range(8)))
    out = (f'<g class="sun"><g stroke="{INK}" stroke-width="3" stroke-linecap="round">{rays}</g>'
           f'<circle cx="24" cy="30" r="11" fill="{YELLOW}" stroke="{INK}" stroke-width="2"/></g>'
           f'<rect x="58" y="2" width="88" height="136" rx="16" fill="#fff" stroke="{INK}" stroke-width="2.2"/>'
           f'<rect x="88" y="9" width="28" height="5" rx="2.5" fill="{INK}"/>'
           f'<rect x="66" y="22" width="72" height="104" rx="8" fill="{c}" fill-opacity=".45" stroke="{INK}" stroke-width="1.2"/>'
           f'<circle cx="102" cy="74" r="30" fill="none" stroke="{INK}" stroke-opacity=".45" stroke-width="1.5"/>'
           f'<circle cx="102" cy="74" r="17" fill="none" stroke="{INK}" stroke-opacity=".45" stroke-width="1.5"/>'
           f'<g class="sw"><circle cx="102" cy="74" r="30" fill="none"/><path d="M102 74 L102 44 A30 30 0 0 1 128 59 Z" fill="{INK}" fill-opacity=".25"/></g>'
           f'<path d="M102 86 c-7 -9 -12 -14 -12 -20 a12 12 0 0 1 24 0 c0 6 -5 11 -12 20z" fill="{PINK}" stroke="{INK}" stroke-width="1.8"/>'
           f'<circle cx="102" cy="66" r="4" fill="#fff"/>'
           f'<rect x="166" y="34" width="14" height="70" rx="7" fill="#fff" stroke="{INK}" stroke-width="2"/>'
           f'<rect class="mer" x="170" y="56" width="6" height="52" rx="3" fill="{PINK}"/>'
           f'<circle cx="173" cy="112" r="11" fill="{PINK}" stroke="{INK}" stroke-width="2"/>')
    css = (".sun,.sw{transform-box:fill-box;transform-origin:center;animation:sp 10s linear infinite}.sw{animation-duration:3s}"
           ".mer{transform-box:fill-box;transform-origin:bottom;animation:mer 2.6s ease-in-out infinite alternate}"
           "@keyframes mer{from{transform:scaleY(.35)}}")
    return out, css


def m_bottle(c):
    out = (f'<rect x="71" y="18" width="18" height="12" rx="3" fill="{INK}"/>'
           f'<path d="M70 30 h20 v10 c10 6 13 14 13 22 v58 a8 8 0 0 1 -8 8 h-30 a8 8 0 0 1 -8 -8 v-58 c0 -8 3 -16 13 -22 z" '
           f'fill="{BLUE}" fill-opacity=".22" stroke="{INK}" stroke-width="2"/>'
           f'<rect x="57" y="72" width="46" height="24" rx="3" fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/>'
           f'<text x="80" y="88" text-anchor="middle" class="m" font-size="10" font-weight="700" fill="{INK}">PET</text>')
    x0, x1, y0, y1 = 36, 124, 8, 136
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        out += f'<path d="M{x} {y + 14 * sy} V{y} H{x + 14 * sx}" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>'
    out += f'<rect class="scan" x="{x0 + 6}" y="{y0 + 2}" width="{x1 - x0 - 12}" height="3" rx="1" fill="{PINK}"/>'
    out += (f'<rect x="132" y="10" width="68" height="22" rx="6" fill="{INK}"/>'
            f'<text x="166" y="25" text-anchor="middle" class="m" font-size="10.5" font-weight="700" fill="{c}">PET 97%</text>'
            f'<g class="coin"><circle cx="166" cy="96" r="22" fill="{c}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="166" cy="96" r="15" fill="none" stroke="{INK}" stroke-width="1.2" stroke-dasharray="3 3"/>'
            f'<text x="166" y="101" text-anchor="middle" class="m" font-size="12" font-weight="700" fill="{INK}">+10</text></g>')
    css = (".scan{animation:scan 2.6s ease-in-out infinite alternate}@keyframes scan{to{transform:translateY(120px)}}"
           ".coin{animation:coin 1.6s ease-in-out infinite alternate}@keyframes coin{to{transform:translateY(-10px)}}")
    return out, css


def m_capsule(c):
    out = (f'<g class="bob"><g transform="rotate(-35 70 76)">'
           f'<rect x="28" y="56" width="84" height="40" rx="20" fill="{c}"/>'
           f'<path d="M70 56 H48 a20 20 0 0 0 0 40 H70 Z" fill="#fff"/>'
           f'<rect x="28" y="56" width="84" height="40" rx="20" fill="none" stroke="{INK}" stroke-width="2.2"/>'
           f'<path d="M70 56 V96" stroke="{INK}" stroke-width="2"/>'
           f'<path d="M86 66 h14" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-opacity=".8"/></g></g>'
           f'<circle class="ping" cx="160" cy="44" r="26" fill="none" stroke="{MINT}" stroke-width="3"/>'
           f'<circle cx="160" cy="44" r="26" fill="{MINT}" stroke="{INK}" stroke-width="2.2"/>'
           f'<path d="M160 31 v26 M147 44 h26" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
           f'<path class="ecg" d="M114 116 h22 l6 -14 l8 26 l7 -12 h29" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>')
    css = (".bob{animation:bob 2s ease-in-out infinite alternate}@keyframes bob{to{transform:translateY(-8px)}}"
           ".ping{transform-box:fill-box;transform-origin:center;animation:ping 2.2s ease-out infinite}@keyframes ping{to{transform:scale(1.7);opacity:0}}"
           ".ecg{stroke-dasharray:110;animation:ecg 2.4s linear infinite}@keyframes ecg{0%{stroke-dashoffset:110}55%,100%{stroke-dashoffset:0}}")
    return out, css


def m_shop(c):
    out = ""
    for k, (o, f) in enumerate(((32, CARD2), (22, PAPER), (12, "#fff"))):
        out += f'<rect x="{o}" y="{o}" width="120" height="92" rx="10" fill="{f}" stroke="{INK}" stroke-width="2"/>'
    out += (f'<rect x="22" y="22" width="36" height="36" rx="6" fill="{c}" stroke="{INK}" stroke-width="1.5"/>'
            f'<path d="M28 52 l9 -12 l7 8 l5 -5 l6 9" fill="none" stroke="#fff" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M68 30 h52 M68 44 h36" stroke="{MUTED}" stroke-width="3.5" stroke-linecap="round"/>')
    p1, w1 = pill(22, 74, "EDIT", "#fff", size=9, h=20)
    p2, _ = pill(22 + w1 + 6, 74, "DEL", PINK, size=9, h=20)
    out += p1 + p2
    out += (f'<g class="pop"><circle cx="176" cy="110" r="20" fill="{YELLOW}" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M176 100 v20 M166 110 h20" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/></g>')
    css = ".pop{transform-box:fill-box;transform-origin:center;animation:pop 1.6s ease-in-out infinite}@keyframes pop{50%{transform:scale(1.15)}}"
    return out, css


def m_invite(c):
    heart = "M0 6 C-10 -6 -22 4 -12 14 L0 24 L12 14 C22 4 10 -6 0 6 Z"
    out = (f'<g class="rings"><circle cx="150" cy="30" r="17" fill="none" stroke="{INK}" stroke-width="8"/>'
           f'<circle cx="150" cy="30" r="17" fill="none" stroke="{YELLOW}" stroke-width="4"/>'
           f'<circle cx="172" cy="30" r="17" fill="none" stroke="{INK}" stroke-width="8"/>'
           f'<circle cx="172" cy="30" r="17" fill="none" stroke="{YELLOW}" stroke-width="4"/>'
           f'<path d="M150 13 a17 17 0 0 1 17 17" fill="none" stroke="{YELLOW}" stroke-width="4"/></g>'
           f'<g class="tw">{star(36, 28, 14, PINK, 4, .35, 2)}</g>'
           f'<rect x="20" y="58" width="130" height="80" rx="8" fill="#fff" stroke="{INK}" stroke-width="2.2"/>'
           f'<path d="M20 64 L85 104 L150 64" fill="{c}" fill-opacity=".5" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
           f'<g transform="translate(85 92)"><path class="beat" d="{heart}" fill="{PINK}" stroke="{INK}" stroke-width="2"/></g>')
    css = (".beat{transform-box:fill-box;transform-origin:center;animation:beat 1.2s ease-in-out infinite}@keyframes beat{30%{transform:scale(1.2)}}"
           ".rings{animation:bob 2.2s ease-in-out infinite alternate}@keyframes bob{to{transform:translateY(-6px)}}"
           ".tw{transform-box:fill-box;transform-origin:center;animation:sp 6s linear infinite}")
    return out, css


MOTIFS = {"GovReason-RAG": (m_cite, BLUE), "GovBench-Clinical (GovMed-AI)": (m_ecg, PINK),
          "GeoSick": (m_radar, MINT), "Plastivize": (m_bottle, YELLOW), "MediZen": (m_capsule, PINK),
          "Product Manager": (m_shop, BLUE), "Engagement Invitation": (m_invite, MINT)}


def slug(p):
    return "p-" + p["repo"].rsplit("/", 1)[-1].lower().strip("-").replace("--", "-")


def project(p, idx, w):
    """w = 600 (two per row) or 400 (three per row); both are 328 high so rows line up."""
    k = p["card"]
    title = k.get("title", p["name"])
    motif, c = MOTIFS[p["name"]]
    art, css = motif(c)
    big = w == 600
    tw = w - 22
    body = tile(8, 8, tw, 306, PAPER, c)
    body += (f'<rect x="30" y="30" width="38" height="26" rx="13" fill="{INK}"/>'
             f'<text x="49" y="48" text-anchor="middle" class="m" font-size="12" font-weight="700" fill="{PAPER}">{idx:02d}</text>'
             f'<text x="78" y="48" class="m" font-size="11.5" font-weight="700" letter-spacing="1.4" fill="{MUTED}">{e(k["tag"])}</text>')
    y = 68
    if p.get("team"):
        s, pw = pill(30, y, "TEAM PROJECT · WITH NIKSHITH NOOKA", PINK)
        body += s
        y += 32
    elif not big:
        s, pw = pill(30, y, "PERSONAL PROJECT", MINT)
        body += s
    if k.get("award"):
        body += pill(30, y, "★ " + k["award"], YELLOW)[0]
    body += (f'<g transform="translate(356 30)">{art}</g>' if big else f'<g transform="translate(206 58) scale(.8)">{art}</g>')
    size = 32 if big else 25
    body += f'<text x="30" y="214" class="s" font-size="{size}" font-weight="900" letter-spacing="-1"{fit(title, size, tw - (44 if big else 70))} fill="{INK}">{e(title)}</text>'
    for i, line in enumerate(k["blurb"]):
        body += f'<text x="30" y="{240 + i * 20}" class="s" font-size="{14.5 if big else 13.5}" font-weight="500" fill="{MUTED}">{e(line)}</text>'
    x = 30
    for ch in k["stack"]:
        cw = round(len(ch) * 7 + 20)
        assert x + cw < w - 70, (title, ch)
        body += (f'<rect x="{x}" y="274" width="{cw}" height="22" rx="11" fill="#fff" stroke="{INK}" stroke-width="1.5"/>'
                 f'<text x="{x + cw / 2}" y="289" text-anchor="middle" class="m" font-size="11.5" font-weight="600" fill="{INK}">{e(ch)}</text>')
        x += cw + 8
    body += f'<circle cx="{w - 48}" cy="282" r="17" fill="{INK}"/>' + arrow(w - 54, 276, PAPER)
    who = "team project with Nikshith Nooka" if p.get("team") else "personal project"
    extra = f' {k["award"].title()}.' if k.get("award") else ""
    live = f' Live at {p["live"].replace("https://", "")}.' if p.get("live") else ""
    label = f'{title} ({who}): {" ".join(k["blurb"])}{extra} Built with {", ".join(k["stack"])}.{live}'
    return svg(f"{slug(p)}.svg", w, 328, body, label, css)


# ───────────────────────────── hackathon record ─────────────────────────────
def wins():
    hk = F["hackathons"]["list"]
    css = (".big{transform-origin:150px 190px;animation:w 4s ease-in-out infinite}@keyframes w{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}"
           ".tk{transform-box:fill-box;transform-origin:center;animation:sp 8s linear infinite}")
    body = tile(8, 8, 1178, 300, BLUE, PINK, 36)
    body += f'<text x="46" y="62" class="m" font-size="12" font-weight="700" letter-spacing="1.8" fill="{PAPER}">HACKATHON RECORD</text>'
    body += f'<g class="big"><text x="36" y="236" class="s" font-size="190" font-weight="900" letter-spacing="-8" fill="{YELLOW}" stroke="{INK}" stroke-width="3" paint-order="stroke">{len(hk)}×</text></g>'
    body += f'<text x="46" y="270" class="s" font-size="15" font-weight="700" fill="{PAPER}">wins, national + international</text>'
    body += f'<text x="46" y="290" class="m" font-size="11" font-weight="700" letter-spacing="1" fill="{PAPER}" opacity=".8">TEAM WINS WITH NIKSHITH NOOKA</text>'
    for i, h in enumerate(hk):
        row, col = divmod(i, 4)
        x, y = 362 + col * 204, 30 + row * 136
        top = h["result"].lower() != "winner"
        body += (f'<rect x="{x + 4}" y="{y + 4}" width="186" height="120" rx="18" fill="{INK}"/>'
                 f'<rect x="{x}" y="{y}" width="186" height="120" rx="18" fill="{PINK if top else PAPER}" stroke="{INK}" stroke-width="2"/>')
        body += pill(x + 14, y + 14, h["result"].upper(), YELLOW if top else MINT, size=10, h=22)[0]
        body += f'<g class="tk" style="animation-delay:-{i}s">{star(x + 160, y + 25, 11, YELLOW if top else PINK, 5, .45, 2)}</g>'
        body += f'<text x="{x + 14}" y="{y + 78}" class="s" font-size="18" font-weight="900" letter-spacing="-.4"{fit(h["event"], 18, 158, .64)} fill="{INK}">{e(h["event"])}</text>'
        body += f'<text x="{x + 14}" y="{y + 100}" class="m" font-size="10.5" font-weight="600" fill="{INK}" opacity=".75">{e(h["detail"])}</text>'
    label = (f'Hackathon record: {len(hk)} wins, national and international, team wins with Nikshith Nooka. '
             + "; ".join(f'{h["result"]} at {h["event"]} ({h["detail"]})' for h in hk))
    return svg("wins.svg", 1200, 322, body, label, css)


# ───────────────────────────── experience ─────────────────────────────
def experience():
    rows = []
    for x in F["experience"]:
        org, note = x["org"], ""
        if "(" in org:
            org, note = org.rstrip(")").split(" (")
        role = x["role"] if known(x.get("role")) else ""
        dates = x["dates"] if known(x.get("dates")) else ""
        rows.append((org, role, " · ".join(t for t in (note.upper(), dates) if t)))
    n = len(rows)
    h = 112 + n * 56 + 16
    body = tile(8, 8, 1178, h, PAPER, MINT, 36)
    body += f'<text x="46" y="82" class="s" font-size="46" font-weight="900" letter-spacing="-2" fill="{INK}">Experience</text>'
    body += f'<text x="1150" y="78" text-anchor="end" class="m" font-size="12" font-weight="700" letter-spacing="1.8" fill="{MUTED}">{n} ORGANISATIONS · INTERNSHIPS &amp; OPEN SOURCE</text>'
    for i, (org, role, tagtxt) in enumerate(rows):
        y = 112 + i * 56
        body += f'<path d="M46 {y} H1150" stroke="{INK}" stroke-width="2"/>'
        body += (f'<circle cx="64" cy="{y + 29}" r="16" fill="{[PINK, YELLOW, MINT, BLUE, PINK][i % 5]}" stroke="{INK}" stroke-width="1.8"/>'
                 f'<text x="64" y="{y + 33}" text-anchor="middle" class="m" font-size="11" font-weight="700" fill="{PAPER if i % 5 == 3 else INK}">{i + 1:02d}</text>')
        body += f'<text x="100" y="{y + 36}" class="s" font-size="21" font-weight="800" letter-spacing="-.4" fill="{INK}">{e(org)}</text>'
        if role:
            body += f'<text x="520" y="{y + 35}" class="s" font-size="16.5" font-weight="500" fill="{INK}">{e(role)}</text>'
        if tagtxt:
            body += pill(1150, y + 16, tagtxt, "#fff", size=11, h=26, anchor="end")[0]
    label = "Experience: " + "; ".join(o + (f" ({r})" if r else "") for o, r, _ in rows)
    return svg("experience.svg", 1200, h + 22, body, label)


# ───────────────────────────── skills marquee ─────────────────────────────
def stack():
    sk = F["skills"]
    rows_ = [sk["ai_ml"], sk["web"] + sk["data_cloud"]]
    fills = ["#fff", PINK, "#fff", YELLOW, "#fff", PAPER]

    def row(items, y, k):
        x, parts = 0, ""
        for _ in range(2):
            for j, t in enumerate(items):
                w = round(len(t) * 8.6 + 36)
                parts += (f'<rect x="{x}" y="{y}" width="{w}" height="36" rx="18" fill="{fills[(j + k) % 6]}" stroke="{INK}" stroke-width="2"/>'
                          f'<text x="{x + w / 2}" y="{y + 23}" text-anchor="middle" class="m" font-size="14" font-weight="700" fill="{INK}">{e(t)}</text>')
                x += w + 10
        return parts, x // 2

    r1, t1 = row(rows_[0], 26, 0)
    r2, t2 = row(rows_[1], 74, 3)
    css = (f".r1{{animation:m1 42s linear infinite}}.r2{{animation:m2 48s linear infinite}}"
           f"@keyframes m1{{to{{transform:translateX(-{t1}px)}}}}@keyframes m2{{from{{transform:translateX(-{t2}px)}}to{{transform:translateX(0)}}}}")
    defs = '<clipPath id="c"><rect x="8" y="8" width="1178" height="120" rx="28"/></clipPath>'
    body = (tile(8, 8, 1178, 120, MINT, BLUE) + f'<g clip-path="url(#c)"><g class="r1">{r1}</g><g class="r2">{r2}</g></g>'
            + f'<rect x="8" y="8" width="1178" height="120" rx="28" fill="none" stroke="{INK}" stroke-width="2.5"/>')
    return svg("stack.svg", 1200, 142, body, "Toolkit: " + ", ".join(rows_[0] + rows_[1]), css, defs)


# ───────────────────────────── contact ─────────────────────────────
def contact(slug_, label, value, w, fill, shadow, textc):
    tw = w - 22
    body = (tile(8, 8, tw, 82, fill, shadow, 41)
            + f'<text x="40" y="42" class="m" font-size="11" font-weight="700" letter-spacing="1.8" fill="{textc}" opacity=".85">{label}</text>'
            + f'<text x="40" y="68" class="s" font-size="19" font-weight="800" fill="{textc}">{e(value)}</text>'
            + f'<circle cx="{tw - 26}" cy="49" r="22" fill="{INK}"/>' + arrow(tw - 34, 41, "#fff", 1.3))
    return svg(f"c-{slug_}.svg", w, 104, body, f"{label.title()}: {value}")


# ───────────────────────────── README ─────────────────────────────
def img(name, label, pct=100, href=None):
    tag = f'<img src="assets/{name}" width="{pct}%" alt="{e(label)}"/>'
    return f'<a href="{e(href)}">{tag}</a>' if href else tag


def build():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    team = [p for p in F["projects"] if p.get("team")]
    own = [p for p in F["projects"] if not p.get("team")]
    gh = f'https://github.com/{F["github"]}'

    contacts = [("portfolio", "PORTFOLIO", F["site"].replace("https://", ""), F["site"], PINK, YELLOW, INK),
                ("email", "EMAIL", F["email"], f'mailto:{F["email"]}', BLUE, PINK, PAPER)]
    if known(F.get("linkedin")):
        contacts.insert(1, ("linkedin", "LINKEDIN", F["linkedin"].split("linkedin.com/")[-1].strip("/"), F["linkedin"], YELLOW, BLUE, INK))
    cw = 1200 // len(contacts)
    pct = round(100 / len(contacts), 2)

    def pcard(p, i, w, pc):
        return img(f"{slug(p)}.svg", project(p, i, w), pc, p["repo"])

    live = " · ".join(f'<a href="{p["live"]}">{e(p["card"].get("title", p["name"]))}</a>' for p in F["projects"] if p.get("live"))
    rows = [
        img("hero.svg", hero(), href=F["site"]),
        img("band.svg", band()),
        img("stats.svg", stats()),
        "\n".join(["".join(pcard(p, i + j + 1, 600, 50) for j, p in enumerate(team[i:i + 2])) for i in range(0, len(team), 2)]
                  + ["".join(pcard(p, len(team) + j + 1, 400, 33.33) for j, p in enumerate(own))]),
        f'<b>Try them live:</b> {live} · <a href="{gh}?tab=repositories">all repositories</a>',
        img("wins.svg", wins()),
        img("experience.svg", experience()),
        img("stack.svg", stack()),
        "".join(img(f"c-{s}.svg", contact(s, lab, v, cw, f, sh, tc), pct, href) for s, lab, v, href, f, sh, tc in contacts),
    ]
    readme = ('<!-- Generated by scripts/build.py from facts.json. Edit those, not this file. -->\n'
              '<div align="center">\n\n' + "\n\n".join(rows) + "\n\n</div>\n")
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    # self-checks
    files = list(OUT.glob("*.svg"))
    for f in files:
        ET.parse(f)
        assert f.stat().st_size < 60_000, f
        assert f.name in readme, f"unused asset {f.name}"
    for p in team:
        assert "WITH NIKSHITH NOOKA" in (OUT / f"{slug(p)}.svg").read_text(encoding="utf-8"), p["name"]
    for p in F["projects"]:
        assert len(p["card"]["blurb"]) == 2 and all(len(s) <= (60 if p.get("team") else 44) for s in p["card"]["blurb"]), p["name"]
    blob = readme + "".join(f.read_text(encoding="utf-8") for f in files)
    assert "TODO" not in blob and "Gemini" not in blob and "Claude" not in blob
    assert ("linkedin" in readme.lower()) == known(F.get("linkedin"))
    assert readme.count('alt=""') == 0
    print(f"ok: {len(files)} svgs, README.md")


if __name__ == "__main__":
    build()
