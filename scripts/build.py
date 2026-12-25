"""Generate the profile README and its SVG cards from facts.json (stdlib only).

    python3 scripts/build.py

Every card is written twice (assets/<card>-light.svg, assets/<card>-dark.svg);
README.md swaps them with <picture>. Fields in facts.json starting with "TODO"
are treated as unknown and left out, so re-run after filling them in
(e.g. the LinkedIn URL makes the LinkedIn contact card appear).
"""
import json
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
F = json.loads((ROOT / "facts.json").read_text(encoding="utf-8"))

SERIF = "'Iowan Old Style','Palatino Linotype',Palatino,'Book Antiqua',Georgia,serif"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,'SF Mono',SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

# "Night observatory" (dark) and "gallery paper" (light).
THEMES = {
    "dark": dict(bg="#0d0b14", panel="#15121f", line="#2c2640", ink="#f2edff", mute="#a39bbd",
                 coral="#ff8a65", iris="#a594ff", mint="#5eead4", gold="#ffd27a", glow=".55"),
    "light": dict(bg="#fbf8f2", panel="#ffffff", line="#e5ddcf", ink="#1c1530", mute="#655c7a",
                  coral="#d4502a", iris="#5a44d4", mint="#0c8a7e", gold="#a86a00", glow=".22"),
}
ACCENTS = ["coral", "iris", "mint", "gold"]


def known(v):
    return bool(v) and not str(v).startswith("TODO")


def e(t):
    return escape(str(t), {'"': "&quot;"})


def wrap(text, chars):
    return textwrap.wrap(text, chars)


def css(t):
    return (
        f".sf{{font-family:{SERIF}}}.ss{{font-family:{SANS}}}.mo{{font-family:{MONO}}}"
        "@keyframes spin{to{transform:rotate(360deg)}}"
        "@keyframes breathe{0%,100%{opacity:1}50%{opacity:.35}}"
        "@keyframes drift{0%,100%{transform:translate(0,0)}50%{transform:translate(40px,-18px)}}"
        "@keyframes draw{0%{stroke-dashoffset:var(--l)}55%,100%{stroke-dashoffset:0}}"
        "@keyframes ping{0%{transform:scale(1);opacity:.8}100%{transform:scale(3.2);opacity:0}}"
        "@keyframes nudge{0%,100%{transform:translate(0,0)}50%{transform:translate(4px,-4px)}}"
        ".spin{transform-box:fill-box;transform-origin:center;animation:spin 40s linear infinite}"
        ".breathe{animation:breathe 3.2s ease-in-out infinite}"
        ".ping{transform-box:fill-box;transform-origin:center;animation:ping 2.6s cubic-bezier(.2,.6,.3,1) infinite}"
        ".nudge{animation:nudge 2.4s ease-in-out infinite}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    )


def svg(t, w, h, body, label, extra_css="", defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{e(label)}"><title>{e(label)}</title><defs>{defs}</defs>'
        f"<style>{css(t)}{extra_css}</style>{body}</svg>"
    )


def frame(t, w, h, r=22):
    return (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{r}" fill="{t["panel"]}" '
            f'stroke="{t["line"]}" stroke-width="1.5"/>')


def text(x, y, s, cls, size, fill, extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}" {extra}>{e(s)}</text>'


def width(s, size, cls="ss", ls=0):
    return len(s) * (size * {"sf": .52, "ss": .56, "mo": .62}[cls] + ls)


# ─────────────────────────────── cards ───────────────────────────────

def hero(t):
    w, h = 1200, 420
    ed = F["education"]
    first, last = F["name"].split(" ", 1)
    label = (f'{F["name"]}: AI & ML undergraduate at {ed["school"]}, class of {ed["graduation"]}. '
             f'{TAGLINE}')
    defs = (f'<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{t["coral"]}"/>'
            f'<stop offset=".55" stop-color="{t["iris"]}"/><stop offset="1" stop-color="{t["mint"]}"/></linearGradient>'
            '<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>'
            f'<clipPath id="clip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="26"/></clipPath>'
            '<path id="orbit" d="M960 210 m-150 0 a150 150 0 1 1 300 0 a150 150 0 1 1 -300 0"/>')
    extra = (".a1{animation:drift 14s ease-in-out infinite}.a2{animation:drift 18s ease-in-out -6s infinite reverse}"
             ".r1{transform-origin:960px 210px;animation:spin 30s linear infinite}"
             ".r2{transform-origin:960px 210px;animation:spin 18s linear infinite reverse}"
             ".r3{transform-origin:960px 210px;animation:spin 11s linear infinite}"
             ".ul{stroke-dasharray:330;--l:330;animation:draw 5s cubic-bezier(.6,0,.2,1) infinite alternate}"
             ".cur{animation:breathe 1.1s steps(1) infinite}")
    stars = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{t["ink"]}" opacity=".5" class="breathe" '
                    f'style="animation-delay:-{d}s"/>'
                    for x, y, r, d in [(620, 60, 1.6, 0), (700, 350, 1.2, 1.3), (1130, 60, 1.4, .7),
                                       (780, 120, 1, 2.1), (1150, 360, 1.6, 1.6), (560, 380, 1, .4)])
    tag = wrap(TAGLINE, 58)
    body = (
        f'<g clip-path="url(#clip)">{frame(t, w, h, 26)}'
        f'<g filter="url(#blur)" opacity="{t["glow"]}"><circle class="a1" cx="880" cy="120" r="150" fill="{t["iris"]}"/>'
        f'<circle class="a2" cx="1080" cy="330" r="130" fill="{t["coral"]}"/>'
        f'<circle class="a1" cx="120" cy="420" r="120" fill="{t["mint"]}"/></g>{stars}</g>'
        + text(64, 78, f'AI & ML  ·  {F["location"].upper()}', "mo", 13, t["mute"], 'letter-spacing="3"')
        + text(60, 168, first, "sf", 78, t["ink"])
        + text(60, 252, last, "sf", 92, "url(#g)", 'font-style="italic"')
        + f'<path class="ul" d="M66 274 C150 262 260 286 390 270" fill="none" stroke="url(#g)" stroke-width="3" stroke-linecap="round"/>'
        + "".join(text(64, 318 + 24 * i, ln, "ss", 18, t["ink"], 'opacity=".86"') for i, ln in enumerate(tag))
        + text(64, 384, f'B.Tech AIML  ·  {ed["school"].split(",")[0]}  ·  Class of \'{str(ed["graduation"])[2:]}',
               "mo", 13, t["mute"])
        # monogram observatory
        + f'<circle cx="960" cy="210" r="150" fill="none" stroke="{t["line"]}" stroke-width="1.2"/>'
        + f'<g class="r1"><circle cx="960" cy="210" r="150" fill="none" stroke="{t["iris"]}" stroke-width="1.5" stroke-dasharray="2 10"/>'
          f'<circle cx="1110" cy="210" r="6" fill="{t["iris"]}"/></g>'
        + f'<g class="r2"><circle cx="960" cy="210" r="112" fill="none" stroke="{t["line"]}" stroke-width="1.2"/>'
          f'<circle cx="960" cy="98" r="5" fill="{t["coral"]}"/><circle cx="960" cy="322" r="3" fill="{t["coral"]}"/></g>'
        + f'<g class="r3"><circle cx="960" cy="210" r="80" fill="none" stroke="url(#g)" stroke-width="2" stroke-dasharray="120 380" stroke-linecap="round"/>'
          f'<circle cx="1040" cy="210" r="4" fill="{t["mint"]}"/></g>'
        + f'<circle cx="960" cy="210" r="62" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="1.5"/>'
        + text(960, 226, "NR", "sf", 46, t["ink"], 'text-anchor="middle" font-style="italic" letter-spacing="1"')
        + f'<text class="mo" font-size="11" fill="{t["mute"]}" letter-spacing="4"><textPath href="#orbit" startOffset="2%">'
          f'{e(F["site"].replace("https://", "").upper())}  ·  GITHUB/{e(F["github"].upper())}</textPath></text>'
    )
    return w, h, svg(t, w, h, body, label, extra, defs), label


def stats(t):
    w, h = 1200, 150
    projects = len(F["projects"])
    orgs = len(F["experience"])
    cells = [(str(len(F["hackathons"]["list"])), "Hackathon wins", "coral"),
             (F["education"]["cgpa"], "CGPA · B.Tech AIML", "iris"),
             (str(orgs), "Orgs · internships & OSS", "mint"),
             (str(projects), "Featured projects", "gold")]
    cw = w / 4
    body = frame(t, w, h)
    for i, (num, lab, c) in enumerate(cells):
        x = cw * i + 44
        if i:
            body += f'<line x1="{cw * i}" y1="28" x2="{cw * i}" y2="{h - 28}" stroke="{t["line"]}"/>'
        body += text(x, 86, num, "sf", 58, t[c])
        body += text(x, 116, lab.upper(), "mo", 11.5, t["mute"], 'letter-spacing="1.8"')
        body += (f'<circle cx="{cw * (i + 1) - 40}" cy="44" r="4" fill="{t[c]}"/>'
                 f'<circle class="ping" cx="{cw * (i + 1) - 40}" cy="44" r="4" fill="none" stroke="{t[c]}" '
                 f'style="animation-delay:-{i * .65}s"/>')
    label = " · ".join(f"{n} {l}" for n, l, _ in cells)
    return w, h, svg(t, w, h, body, label), label


def header(num, title, note):
    def make(t):
        w, h = 1200, 92
        body = (text(4, 60, num, "mo", 13, t["coral"], 'letter-spacing="2"')
                + text(52, 62, title, "sf", 36, t["ink"], 'font-style="italic"')
                + f'<line x1="{60 + width(title, 36, "sf")}" y1="50" x2="{w - 4}" y2="50" stroke="{t["line"]}"/>'
                + f'<circle class="breathe" cx="{w - 8}" cy="50" r="4" fill="{t["iris"]}"/>'
                + (text(52, 84, note, "ss", 14, t["mute"]) if note else ""))
        label = f"{title}{': ' + note if note else ''}"
        return w, h, svg(t, w, h, body, label), label
    return make


def project(p, idx, w):
    name = p["name"]
    sub = ""
    if "(" in name:
        name, sub = name.rstrip(")").split(" (")
    slug = p["repo"].rsplit("/", 1)[-1]
    team = p.get("team")
    badge = "TEAM PROJECT · WITH NIKSHITH NOOKA" if team else "PERSONAL PROJECT"

    def make(t):
        h = 300
        c = t[ACCENTS[idx % 4]]
        chars = 52 if w >= 600 else 36
        lines = wrap(p["one_liner"], chars)[:4]
        bw = width(badge, 11, "mo", .8) + 30
        cx = w - 58
        body = (frame(t, w, h)
                + f'<rect x="28" y="28" width="{bw:.0f}" height="26" rx="13" '
                  + (f'fill="{c}"/>' if team else f'fill="none" stroke="{c}" stroke-width="1.3"/>')
                + text(42, 45.5, badge, "mo", 11, t["panel"] if team else c, 'font-weight="700" letter-spacing=".8"')
                + text(28, 116, name, "sf", 36 if w >= 600 else 31, t["ink"])
                + (text(30, 142, f"repo · {sub}", "mo", 12, t["mute"]) if sub else "")
                + "".join(text(28, (170 if sub else 154) + 23 * i, ln, "ss", 16, t["ink"], 'opacity=".82"')
                          for i, ln in enumerate(lines))
                + f'<line x1="28" y1="{h - 58}" x2="{w - 28}" y2="{h - 58}" stroke="{t["line"]}"/>'
                + text(28, h - 28, ("github.com/" if w >= 600 else "") + f'{F["github"]}/{slug}', "mo", 12.5, t["mute"])
                + (text(w - 52, h - 28, "live ●", "mo", 12.5, t["mint"], 'text-anchor="end"') if p.get("live") else "")
                + f'<g class="nudge"><path d="M{w - 40} {h - 40} l10 -10 m-8 0 h8 v8" fill="none" stroke="{c}" '
                  f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>'
                # orbit glyph, unique rotation offset per card
                + f'<circle cx="{cx}" cy="58" r="22" fill="none" stroke="{t["line"]}"/>'
                + f'<g class="spin" style="animation-duration:{9 + idx * 2}s"><circle cx="{cx}" cy="58" r="22" fill="none" '
                  f'stroke="{c}" stroke-width="2" stroke-dasharray="26 112" stroke-linecap="round"/></g>'
                + f'<circle cx="{cx}" cy="58" r="5" fill="{c}" class="breathe"/>')
        live = f' Live at {p["live"].replace("https://", "")}.' if p.get("live") else ""
        label = (f'{p["name"]}' + (" (team project with Nikshith Nooka)" if team else " (personal project)")
                 + f': {p["one_liner"]}{live}')
        return w, h, svg(t, w, h, body, label), label
    return make


def wins(t):
    hk = F["hackathons"]["list"]
    w, h = 1200, 420
    extra = ".tw{transform-origin:170px 112px;animation:spin 16s linear infinite}"
    body = (frame(t, w, h)
            + f'<g class="tw"><path d="M170 62 L175 107 L220 112 L175 117 L170 162 L165 117 L120 112 L165 107Z" '
              f'fill="{t["gold"]}" opacity=".9"/></g>'
            + text(170, 290, str(len(hk)), "sf", 150, t["ink"], 'text-anchor="middle"')
            + text(170, 330, "wins", "sf", 30, t["coral"], 'text-anchor="middle" font-style="italic"')
            + text(170, 362, "NATIONAL + INTERNATIONAL", "mo", 11, t["mute"], 'text-anchor="middle" letter-spacing="1.6"')
            + f'<line x1="340" y1="36" x2="340" y2="{h - 36}" stroke="{t["line"]}"/>')
    for i, hw in enumerate(hk):
        col, row = divmod(i, 4)
        x, y = 380 + col * 400, 64 + row * 84
        place = hw["result"]
        c = t["gold"] if place.startswith("1") else t["coral"] if place.startswith("3") else t["iris"]
        body += (f'<rect x="{x}" y="{y}" width="92" height="26" rx="13" fill="none" stroke="{c}" stroke-width="1.3"/>'
                 + text(x + 46, y + 17.5, place.upper(), "mo", 10.5, c, 'text-anchor="middle" font-weight="700" letter-spacing="1"')
                 + text(x + 108, y + 20, hw["event"], "sf", 22, t["ink"])
                 + text(x + 108, y + 44, hw["detail"], "ss", 13.5, t["mute"])
                 + f'<circle class="breathe" style="animation-delay:-{i * .4}s" cx="{x - 14}" cy="{y + 13}" r="3" fill="{c}"/>')
    body += text(w - 36, h - 24, "Team wins, built with Nikshith Nooka", "ss", 12.5, t["mute"], 'text-anchor="end" font-style="italic"')
    label = (f'{len(hk)} hackathon wins, national and international (team wins with Nikshith Nooka): '
             + "; ".join(f'{x["result"]} at {x["event"]} ({x["detail"]})' for x in hk))
    return w, h, svg(t, w, h, body, label, extra), label


def experience(t):
    ex = F["experience"]
    w, h = 1200, 230
    n = len(ex)
    step = (w - 260) / (n - 1)
    extra = (".comet{animation:fly 7s cubic-bezier(.45,0,.55,1) infinite alternate}"
             f"@keyframes fly{{to{{transform:translateX({w - 260}px)}}}}")
    defs = (f'<linearGradient id="tr" x1="0" x2="1"><stop offset="0" stop-color="{t["coral"]}"/>'
            f'<stop offset="1" stop-color="{t["mint"]}"/></linearGradient>')
    body = (frame(t, w, h)
            + f'<line x1="130" y1="84" x2="{w - 130}" y2="84" stroke="{t["line"]}" stroke-width="2"/>'
            + f'<line x1="130" y1="84" x2="{w - 130}" y2="84" stroke="url(#tr)" stroke-width="2" stroke-dasharray="2 8" opacity=".9"/>'
            + f'<g class="comet"><circle cx="130" cy="84" r="9" fill="{t["iris"]}" opacity=".25"/>'
              f'<circle cx="130" cy="84" r="4" fill="{t["iris"]}"/></g>')
    parts = []
    for i, x in enumerate(ex):
        org, kind = (x["org"].rstrip(")").split(" (") + [""])[:2]
        role = x["role"] if known(x["role"]) else (kind.capitalize() if kind else "")
        dates = x["dates"] if known(x["dates"]) else ""
        cx = 130 + step * i
        c = t[ACCENTS[i % 4]]
        body += (f'<circle cx="{cx}" cy="84" r="11" fill="{t["panel"]}" stroke="{c}" stroke-width="2"/>'
                 f'<circle cx="{cx}" cy="84" r="4" fill="{c}"/>'
                 + text(cx, 46, f"0{i + 1}", "mo", 11, t["mute"], 'text-anchor="middle" letter-spacing="2"')
                 + text(cx, 136, org, "sf", 26, t["ink"], 'text-anchor="middle"'))
        for j, ln in enumerate(wrap(role, 22)[:2]):
            body += text(cx, 164 + 20 * j, ln, "ss", 14, t["ink"], 'text-anchor="middle" opacity=".8"')
        if dates:
            body += text(cx, 204, dates, "mo", 12, t["mute"], 'text-anchor="middle"')
        parts.append(org + (f" ({role}{', ' + dates if dates else ''})" if role else ""))
    label = "Experience: " + "; ".join(parts)
    return w, h, svg(t, w, h, body, label, extra, defs), label


def skills(t):
    groups = [("Models & ML", F["skills"]["ai_ml"], "coral"), ("Product & Web", F["skills"]["web"], "iris"),
              ("Data & Cloud", F["skills"]["data_cloud"], "mint")]
    w = 1200
    x0, maxx, rowh = 250, w - 40, 44
    body, y = "", 40
    for gi, (name, items, c) in enumerate(groups):
        x, gy = x0, y
        body += (text(40, y + 23, name, "sf", 24, t["ink"], 'font-style="italic"')
                 + f'<circle class="breathe" style="animation-delay:-{gi}s" cx="{40 + width(name, 24, "sf") + 14:.0f}" cy="{y + 15}" r="3.5" fill="{t[c]}"/>')
        for s in items:
            cw = width(s, 14.5) + 30
            if x + cw > maxx:
                x, y = x0, y + rowh
            body += (f'<rect x="{x}" y="{y}" width="{cw:.0f}" height="32" rx="16" fill="none" stroke="{t["line"]}" stroke-width="1.3"/>'
                     + text(x + cw / 2, y + 21, s, "ss", 14.5, t["ink"], 'text-anchor="middle"'))
            x += cw + 10
        y += rowh + 26
        if gi < 2:
            body += f'<line x1="40" y1="{y - 14}" x2="{w - 40}" y2="{y - 14}" stroke="{t["line"]}" stroke-dasharray="2 6"/>'
    h = y + 4
    extra = ".sw{animation:sweep 9s ease-in-out infinite}@keyframes sweep{0%{transform:translateX(-300px)}60%,100%{transform:translateX(1300px)}}"
    defs = (f'<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="{t["iris"]}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{t["iris"]}" stop-opacity=".12"/><stop offset="1" stop-color="{t["iris"]}" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="c"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="22"/></clipPath>')
    body = (frame(t, w, h) + f'<g clip-path="url(#c)"><rect class="sw" x="0" y="0" width="240" height="{h}" fill="url(#sh)"/></g>' + body)
    label = "Skills. " + " ".join(f"{n}: {', '.join(i)}." for n, i, _ in groups)
    return w, h, svg(t, w, h, body, label, extra, defs), label


def contact(kind, value, href, w):
    def make(t):
        h = 130
        c = {"Portfolio": t["coral"], "Email": t["iris"], "LinkedIn": t["mint"]}[kind]
        icon = {
            "Portfolio": f'<circle cx="62" cy="65" r="22" fill="none" stroke="{c}" stroke-width="2"/>'
                         f'<ellipse cx="62" cy="65" rx="9" ry="22" fill="none" stroke="{c}" stroke-width="1.5"/>'
                         f'<line x1="40" y1="65" x2="84" y2="65" stroke="{c}" stroke-width="1.5"/>',
            "Email": f'<rect x="40" y="50" width="44" height="30" rx="5" fill="none" stroke="{c}" stroke-width="2"/>'
                     f'<path d="M41 52 L62 68 L83 52" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>',
            "LinkedIn": f'<rect x="40" y="43" width="44" height="44" rx="10" fill="none" stroke="{c}" stroke-width="2"/>'
                        + text(62, 74, "in", "ss", 20, c, 'text-anchor="middle" font-weight="700"'),
        }[kind]
        size = 26 if width(value, 26, "sf") < w - 170 else 20
        body = (frame(t, w, h) + icon
                + f'<circle class="ping" cx="62" cy="65" r="22" fill="none" stroke="{c}" style="animation-duration:3.4s"/>'
                + text(112, 54, kind.upper(), "mo", 11.5, t["mute"], 'letter-spacing="2.4"')
                + text(110, 88, value, "sf", size, t["ink"])
                + f'<g class="nudge"><path d="M{w - 44} 50 l14 -14 m-11 0 h11 v11" fill="none" stroke="{c}" '
                  f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>')
        label = f"{kind}: {value}"
        return w, h, svg(t, w, h, body, label), label
    return make


TAGLINE = ("I build AI that shows its work, for health, civic services and a cleaner planet, "
           "and I keep learning by shipping.")

# ─────────────────────────────── README ───────────────────────────────


def slug(p):
    return "p-" + p["repo"].rsplit("/", 1)[-1].lower().strip("-").replace("--", "-")


def build():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()

    def card(name, maker, href=None, pct=100):
        label = None
        for theme, t in THEMES.items():
            _, _, doc, label = maker(t)
            (OUT / f"{name}-{theme}.svg").write_text(doc, encoding="utf-8")
        pic = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
               f'<img src="assets/{name}-light.svg" width="{pct}%" alt="{e(label)}"></picture>')
        return f'<a href="{e(href)}">{pic}</a>' if href else pic

    team = [p for p in F["projects"] if p.get("team")]
    own = [p for p in F["projects"] if not p.get("team")]
    gh = f'https://github.com/{F["github"]}'
    contacts = [("Portfolio", F["site"].replace("https://", ""), F["site"]),
                ("Email", F["email"], f'mailto:{F["email"]}')]
    if known(F.get("linkedin")):
        contacts.insert(1, ("LinkedIn", F["linkedin"].split("linkedin.com/")[-1].strip("/"), F["linkedin"]))
    cw = 1200 // len(contacts)
    pct = round(100 / len(contacts), 2)
    live = " · ".join(f'<a href="{p["live"]}">{e(p["name"])}</a>' for p in F["projects"] if p.get("live"))

    rows = [
        card("hero", hero, F["site"]),
        card("stats", stats),
        card("h-work", header("01", "Selected work", "Team builds with Nikshith Nooka, then my own projects")),
        "".join(card(slug(p), project(p, i, 600), p["repo"], 50) for i, p in enumerate(team[:2])),
        "".join(card(slug(p), project(p, i + 2, 600), p["repo"], 50) for i, p in enumerate(team[2:4])),
        "".join(card(slug(p), project(p, i + 4, 400), p["repo"], 33.33) for i, p in enumerate(own[:3])),
        f"<sub><b>Try live:</b> {live} · <a href=\"{gh}?tab=repositories\">all repositories</a></sub>",
        card("h-wins", header("02", "Hackathons", "")),
        card("wins", wins),
        card("h-exp", header("03", "Experience", "")),
        card("experience", experience),
        card("h-skills", header("04", "Toolkit", "")),
        card("skills", skills),
        card("h-contact", header("05", "Say hello", "")),
        "".join(card(f"c-{k.lower()}", contact(k, v, href, cw), href, pct) for k, v, href in contacts),
    ]
    readme = ('<!-- Generated by scripts/build.py from facts.json. Edit those, not this file. -->\n'
              '<div align="center">\n\n' + "\n\n".join(rows) + "\n\n</div>\n")
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    # self-check: every SVG parses, stays small, and team cards credit the co-builder
    import xml.etree.ElementTree as ET
    for f in OUT.glob("*.svg"):
        ET.parse(f)
        assert f.stat().st_size < 60_000, f
    for i in range(len(team)):
        assert "WITH NIKSHITH NOOKA" in (OUT / f"{slug(team[i])}-light.svg").read_text(), i
    assert "TODO" not in readme and not any("TODO" in f.read_text() for f in OUT.glob("*.svg"))
    print(f"ok: {len(list(OUT.glob('*.svg')))} svgs, README.md")


if __name__ == "__main__":
    build()
