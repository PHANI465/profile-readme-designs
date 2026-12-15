"""Shared drawing code, and the Chat design.

Everything is drawn from profile.json with the Python standard library. Lettering
is drawn as outlines, so it looks the same in every browser. Motion is CSS only and
is switched off under prefers-reduced-motion.

Design by Phaneendra Gavara (github.com/PHANI465), CC BY 4.0. See LICENSE.
"""
import datetime as dt
import json
import math
import re
import unicodedata
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "scripts" / "fonts"
GLYPHS = {f.stem: json.loads(f.read_text("utf-8")) for f in FONTS.glob("*.json")}
ICONS = json.loads((ROOT / "scripts" / "icons.json").read_text("utf-8"))

ICON_BY_NAME = {re.sub("[^a-z0-9+#]", "", v["title"].lower()): k for k, v in ICONS.items()}
ICON_BY_NAME.update({"mcp": "modelcontextprotocol", "java": "openjdk", "c#": "dotnet", "hf": "huggingface", "k8s": "kubernetes", "gcp": "googlecloud"})
C = json.loads((ROOT / "profile.json").read_text("utf-8"))

# The signature. It is documented in the README and is part of the licence terms.
SIGN = "Design by Phaneendra Gavara, https://github.com/PHANI465/profile-readme-designs"
MARK = "pgdesign-465-k7q2xn"

CHAT_FACES = {"body": "bricolage-grotesque-500", "bold": "bricolage-grotesque-700", "name": "bricolage-grotesque-800", "mono": "jetbrains-mono-500"}
FACES = dict(CHAT_FACES)

INK = "#1c1208"          # text on the warm gradients, in both themes
AMBER = ("#ff8f3f", "#ffcf48")

THEMES = {
    "dark": dict(
        bg="#0b0d17", panel="#131627", line="#272b42", text="#f5f2ea", soft="#a3a7bd",
        ask="#23273c", ask_text="#e6e7f0", accent="#ffb347", live="#b9e24d",
        token="#fbfaf6", floor="#171a2c", mesh="#0b0d17",
        ramp=["#1b1f35", "#6b3345", "#d9573a", "#ff8f3f", "#ffcf48", "#fff0a8"]),
    "light": dict(
        bg="#fffaf1", panel="#ffffff", line="#eadfcb", text="#1f1a14", soft="#6b6255",
        ask="#efe7d8", ask_text="#2a241c", accent="#b65408", live="#4f7d0a",
        token="#ffffff", floor="#f5ecdb", mesh="#fffaf1",
        ramp=["#f1e6d2", "#fbd7a4", "#ffb861", "#ff8f3f", "#e2601f", "#a83a12"]),
}


# ---------------------------------------------------------------- helpers

def clean(s, face):
    """Swap characters the typeface lacks for their closest plain form."""
    table = GLYPHS[FACES[face]]
    out = []
    for c in str(s):
        if c not in table:
            c = {"\u2013": "-", "\u2014": "-", "\u2212": "-", "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2022": "-", "\u2026": "..."}.get(c) \
                or "".join(k for k in unicodedata.normalize("NFKD", c) if k in table)
        out.append("".join(k for k in c if k in table))
    return "".join(out)


def width(s, face, size):
    table = GLYPHS[FACES[face]]
    return sum(table[c][0] for c in clean(s, face)) * size / 1000


def fit(s, face, size, room):
    """The largest size up to `size` at which s fits in `room`."""
    w = width(s, face, size)
    return size if w <= room else max(size * room / w, 9)


def text(x, y, s, face="body", size=16, fill="#000", anchor="start"):
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * width(s, face, size)
    s = clean(s, face)
    table, pen, uses = GLYPHS[FACES[face]], 0, []
    for c in s:
        advance, outline = table[c]
        if outline:
            uses.append(f'<use href="#{face}-{ord(c):x}" x="{pen}"/>')
        pen += advance
    return f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({size / 1000:g})">{"".join(uses)}</g>'


def wrap(s, face, size, limit):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and width(trial, face, size) > limit:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def rect(x, y, w, h, r=0, fill="none", extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="{fill}" {extra}/>'


def arrow(x, y, s, color):
    return (f'<path d="M{x:g} {y + s:g}L{x + s:g} {y:g}M{x + s * .25:g} {y:g}H{x + s:g}V{y + s * .75:g}" '
            f'fill="none" stroke="{color}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')


def monogram(cx, cy, r):
    letter = clean(C["name"], "name")[:1].upper() or "*"
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#amber)"/>' + text(cx, cy + r * .42, letter, "name", r * 1.2, INK, "middle"))


def document(w, h, body, title, desc, css="", defs=""):
    used = sorted(set(re.findall(r'href="#([a-z]+)-([0-9a-f]+)"', body)))
    glyphs = "".join(f'<path id="{f}-{c}" d="{GLYPHS[FACES[f]][chr(int(c, 16))][1]}"/>' for f, c in used)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-labelledby="t d"><title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>'
            f'<metadata>{SIGN} {MARK}</metadata><style>{css}'
            f'@media(prefers-reduced-motion:reduce){{*{{animation-play-state:paused!important}}'
            f'.in,.draw{{animation:none!important}}.typing,.climb{{display:none}}}}</style>'
            f'<defs><linearGradient id="amber" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{AMBER[0]}"/>'
            f'<stop offset="1" stop-color="{AMBER[1]}"/></linearGradient>{defs}{glyphs}</defs>{body}</svg>\n')


def shell(w, h, t):
    return rect(.75, .75, w - 1.5, h - 1.5, 22, t["bg"], f'stroke="{t["line"]}" stroke-width="1.5"')


# ------------------------------------------------------------------- hero

CHAT = [(c["question"], c["answer"], c["source"], c["note"]) for c in C["chat"]][:4]


def hero(theme, narrow):
    t = THEMES[theme]
    W = 420 if narrow else 846
    pad = 20 if narrow else 32
    chat_w = W - 2 * pad if narrow else 530
    right = pad + chat_w
    size, lead = (16, 22) if narrow else (17, 23.5)
    o = []
    if narrow:
        o += [monogram(pad + 25, 48, 25), text(pad + 62, 46, C["name"], "name", fit(C["name"], "name", 27, W - 2 * pad - 62), t["text"])]
        sx, sy = pad + 62, 69
    else:
        o += [monogram(pad + 28, 56, 28), text(pad + 72, 54, C["name"], "name", fit(C["name"], "name", 34, W - 2 * pad - 72), t["text"])]
        sx, sy = pad + 73, 79
    status = f"{C['status']}, {C['location']}"
    o += [f'<circle class="pulse" cx="{sx + 5}" cy="{sy - 5}" r="4.5" fill="{t["live"]}"/>',
          text(sx + 17, sy, status, "body", fit(status, "body", 15.5, (W - pad if narrow else W - 300) - sx - 17), t["live"])]
    if not narrow:
        o.append(text(W - pad, 79, "every answer cites its source", "mono", 12.5, t["soft"], "end"))
    y = 92 if narrow else 102
    o.append(f'<path d="M{pad} {y}H{W - pad}" stroke="{t["line"]}" stroke-width="1.5"/>')
    y += 20
    clock = 0.2
    for i, (q, a, src, note) in enumerate(CHAT):
        qw = width(q, "body", size) + 32
        o.append(f'<g class="in" style="animation-delay:{clock:.2f}s">'
                 + rect(pad, y, qw, 38, 15, t["ask"]) + rect(pad, y + 22, 16, 16, 4, t["ask"])
                 + text(pad + 16, y + 25, q, "body", size, t["ask_text"]) + "</g>")
        y += 48
        lines = wrap(a, "bold", size, (chat_w - 70) if narrow else 400)
        aw = max(width(s, "bold", size) for s in lines) + 36
        ah = lead * len(lines) + 24
        ax = right - aw
        # typing dots hold the spot, then the answer lands on top of them
        o.append(f'<g class="typing" style="animation-delay:{clock + .3:.2f}s">'
                 + rect(right - 66, y, 66, 36, 15, t["ask"])
                 + "".join(f'<circle class="dot" style="animation-delay:{j * .16:.2f}s" cx="{right - 47 + j * 14}" '
                           f'cy="{y + 18}" r="3.6" fill="{t["soft"]}"/>' for j in range(3)) + "</g>")
        land = clock + 1.0
        o.append(f'<g class="in" style="animation-delay:{land:.2f}s">'
                 + rect(ax, y, aw, ah, 17, "url(#amber)") + rect(right - 16, y + ah - 16, 16, 16, 4, "#ffcf48")
                 + "".join(text(ax + 18, y + 12 + lead * (k + .76), s, "bold", size, INK) for k, s in enumerate(lines))
                 + "</g>")
        if narrow:
            y += ah + 8
            sw = max(width(src, "mono", 12.5), 0) + 34
            o.append(f'<g class="in" style="animation-delay:{land + .5:.2f}s">'
                     + rect(right - sw, y, sw, 27, 8, t["panel"], f'stroke="{t["line"]}" stroke-width="1.2"')
                     + f'<circle cx="{right - sw + 13}" cy="{y + 13.5}" r="3.5" fill="{t["accent"]}"/>'
                     + text(right - sw + 23, y + 18, src, "mono", 12.5, t["text"]) + "</g>")
            y += 27 + 20
        else:
            cx, cw, ch = right + 44, W - pad - right - 44, 58
            mid = y + ah / 2
            L = cx - right
            o.append(f'<path class="draw" style="animation-delay:{land + .35:.2f}s" d="M{right + 5} {mid:g}H{cx - 5}" '
                     f'stroke="{t["accent"]}" stroke-width="2" stroke-dasharray="{L}" stroke-linecap="round"/>')
            o.append(f'<g class="in" style="animation-delay:{land + .7:.2f}s">'
                     + rect(cx, mid - ch / 2, cw, ch, 12, t["panel"], f'stroke="{t["line"]}" stroke-width="1.5"')
                     + f'<circle cx="{cx}" cy="{mid:g}" r="4.5" fill="{t["accent"]}"/>'
                     + text(cx + 17, mid - 4, src, "mono", fit(src, "mono", 13, cw - 28), t["text"])
                     + text(cx + 17, mid + 15, note, "body", fit(note, "body", 13.5, cw - 28), t["soft"]) + "</g>")
            y += ah + 22
        clock = land + .75
    H = round(y + (2 if narrow else 8))
    css = ("@keyframes in{from{opacity:0;transform:translateY(8px)}}.in{animation:in .45s cubic-bezier(.2,.8,.2,1) both}"
           "@keyframes typing{0%,100%{opacity:0}12%,88%{opacity:1}}.typing{opacity:0;animation:typing .8s linear}"
           "@keyframes dot{0%,60%,100%{transform:none}30%{transform:translateY(-4px)}}.dot{animation:dot .9s ease-in-out infinite}"
           "@keyframes draw{from{stroke-dashoffset:60}}.draw{animation:draw .4s ease-out both}"
           "@keyframes pulse{50%{opacity:.35}}.pulse{animation:pulse 2.4s ease-in-out infinite}")
    desc = " ".join(f"{q} {a} Source: {s}." for q, a, s, _ in CHAT)
    return document(W, H, shell(W, H, t) + "".join(o), f"{C['name']}, {C['role']}", desc, css)


# ------------------------------------------------------------------ stack

SIZES = [(114, 51, 46, 1), (188, 97, 70, -1), (256, 143, 96, 1)]
RINGS = [(g["group"], *SIZES[i], g["tools"][:(5, 8, 9)[i]]) for i, g in enumerate(C["skills"][:3])]
RING_TEXT = [", ".join(g["tools"]) for g in C["skills"][:3]]
RING_COLORS = ["#ff9d7a", "#ffc24b", "#b9e24d"]
RING_COLORS_LIGHT = ["#c8421c", "#a86500", "#4f7d0a"]


def token(tool, t):
    ring = f'<circle r="21" fill="{t["token"]}" stroke="{t["line"]}" stroke-width="1.5"/>'
    icon = ICON_BY_NAME.get(re.sub("[^a-z0-9+#]", "", tool.lower()))
    if not icon:
        short = tool if len(tool) <= 6 else tool[:4]
        return ring + text(0, 4, short, "bold", fit(short, "bold", 13, 34), "#1f1a14", "middle")
    ic = ICONS[icon]
    color = "#1c3c3c" if icon.startswith("lang") else "#" + ic["hex"]
    return ring + f'<path transform="translate(-11.5 -11.5) scale(.958)" d="{ic["d"]}" fill="{color}"/>'


def stack(theme, narrow):
    t = THEMES[theme]
    W, pad = (420, 20) if narrow else (846, 32)
    k = .7 if narrow else 1
    cx, cy = (210, 178) if narrow else (300, 212)
    css, o, steps = "", [], 48
    cols = RING_COLORS if theme == "dark" else RING_COLORS_LIGHT
    for r, (_, rx, ry, *_x) in enumerate(RINGS):
        o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx * k:g}" ry="{ry * k:g}" fill="none" stroke="{cols[r]}" '
                 f'stroke-opacity=".45" stroke-width="1.5" stroke-dasharray="1 7" stroke-linecap="round"/>')
    o.append(monogram(cx, cy, 15.5 if narrow else 22))
    for r, (_, rx, ry, secs, sign, tools) in enumerate(RINGS):
        frames = []
        for s in range(steps + 1):
            a = 2 * math.pi * s / steps * sign
            depth = .86 + .14 * math.sin(a)
            frames.append(f"{100 * s / steps:.2f}%{{transform:translate({rx * k * math.cos(a):.1f}px,"
                          f"{ry * k * math.sin(a):.1f}px) scale({depth * (.8 if narrow else 1):.3f})}}")
        css += f"@keyframes o{r}{{{''.join(frames)}}}.o{r}{{animation:o{r} {secs}s linear infinite}}"
        for i, tool in enumerate(tools):
            phase = (i + (.5 if r == 1 else .25)) / len(tools)
            o.append(f'<g transform="translate({cx} {cy})"><g class="o{r}" style="animation-delay:-{secs * phase:.2f}s">'
                     f'{token(tool, t)}</g></g>')
    o.append(text(pad, 42 if not narrow else 36, "Tools I use", "bold", 23 if not narrow else 21, t["text"]))
    if narrow:
        y, x, lim = 316, pad, W - 2 * pad - 18
    else:
        y, x, lim = 112, 598, 846 - 598 - 32 - 22
    for r, (name, *_x) in enumerate(RINGS):
        o.append(f'<circle cx="{x + 5}" cy="{y - 5}" r="5" fill="{cols[r]}"/>')
        o.append(text(x + 18, y, name, "bold", 16.5, t["text"]))
        for line in wrap(RING_TEXT[r], "body", 15, lim):
            y += 20
            o.append(text(x + 18, y, line, "body", 15, t["soft"]))
        y += 32
    H = round(y - 8) if narrow else 400
    return document(W, H, shell(W, H, t) + "".join(o), "Tools I use",
                    ". ".join(f"{a[0]}: {b}" for a, b in zip(RINGS, RING_TEXT)), css)


# --------------------------------------------------------------- terrain

def mix(a, b, f):
    pa, pb = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * f):02x}" for x, y in zip(pa, pb))


def ramp(colors, v):
    v = max(0, min(1, v)) * (len(colors) - 1)
    i = min(int(v), len(colors) - 2)
    return mix(colors[i], colors[i + 1], v - i)


LANG = {"Python": "#ffb347", "TypeScript": "#b9e24d", "JavaScript": "#ff8d8d", "Other": "#9a9db3"}
LANG_LIGHT = {"Python": "#ee7a1b", "TypeScript": "#6f9d16", "JavaScript": "#d8455b", "Other": "#8d8575"}


def terrain(theme, narrow):
    t = THEMES[theme]
    data = json.loads((ROOT / "data" / "activity.json").read_text("utf-8"))
    days = [(dt.date.fromisoformat(d), n) for d, n in data["days"]]
    first = days[0][0]
    start = first - dt.timedelta((first.weekday() + 1) % 7)
    grid = {}
    for d, n in days:
        grid[(d - start).days // 7, (d - start).days % 7] = (n, d)
    weeks = max(w for w, _ in grid) + 1
    top_n, top_day = max((n, d) for d, n in days)
    active = sum(n > 0 for _, n in days)
    peak_key = next(key for key, v in grid.items() if v[1] == top_day)

    W, pad = (420, 20) if narrow else (846, 32)
    dx, dy = (7, 9) if narrow else (15, 13)              # one day back
    sx = (W - 2 * pad - 6 * dx) / (weeks - 1)            # one week along
    lift = 120 if narrow else 165
    base = (136 if narrow else 88) + lift + 6 * dy
    # square root keeps a 1-commit day visible next to the busiest one
    h = lambda w, d: math.sqrt(grid.get((w, d), (0, None))[0] / max(top_n, 1))
    P = lambda w, d: (pad + w * sx + (6 - d) * dx, base - (6 - d) * dy - h(w, d) * lift)
    base += max(0, (112 if narrow else 96) + 50 - P(*peak_key)[1])   # keep the peak label clear of the figures
    o = [text(pad, 42 if not narrow else 36, "A year of contributions, as terrain", "bold", 23 if not narrow else 20, t["text"])]
    stats = [(f"{data['total']:,}", "contributions"), (str(active), "active days"), (str(top_n), "on the busiest day")]
    x = pad
    ny = 84 if not narrow else 78
    for n, label in stats:
        if narrow:
            o += [text(x, ny, n, "name", 25, t["accent"]), text(x, ny + 18, label, "body", 13.5, t["soft"])]
            x += max(width(n, "name", 25), width(label, "body", 13.5)) + 24
        else:
            o += [text(x, ny, n, "name", 28, t["accent"])]
            x += width(n, "name", 28) + 8
            o += [text(x, ny, label, "body", 16, t["soft"])]
            x += width(label, "body", 16) + 28
    fl = [(pad, base), (pad + 6 * dx, base - 6 * dy), (pad + 6 * dx + (weeks - 1) * sx, base - 6 * dy), (pad + (weeks - 1) * sx, base)]
    o.append(f'<path d="M{"L".join(f"{a:.1f} {b:.1f}" for a, b in fl)}Z" fill="{t["floor"]}"/>')
    for d in range(6):                                   # back row first
        for w in range(weeks - 1):
            q = [P(w, d), P(w + 1, d), P(w + 1, d + 1), P(w, d + 1)]
            v = sum(h(a, b) for a, b in ((w, d), (w + 1, d), (w + 1, d + 1), (w, d + 1))) / 4
            # faces turned away from the light are a step darker
            turn = (h(w + 1, d) + h(w + 1, d + 1) - h(w, d) - h(w, d + 1)) / 2
            fill = ramp(t["ramp"], (v * 1.75) ** .85)
            if turn < 0:
                fill = mix(fill, "#8a2f1c" if theme == "dark" else "#7a2c10", min(.42, -turn * .75))
            o.append(f'<path d="M{"L".join(f"{a:.1f} {b:.1f}" for a, b in q)}Z" fill="{fill}" '
                     f'stroke="{t["mesh"]}" stroke-width=".6" stroke-linejoin="round"/>')
    seen = first.month if first.day > 8 else None                                          # month labels along the front edge
    last_x = -99
    for w in range(weeks):
        day = start + dt.timedelta(7 * w + 6)
        if day.month != seen:
            lx = pad + w * sx
            if lx - last_x > (44 if narrow else 40) and lx < W - pad - 6 * dx - 8:
                o.append(text(lx, base + 22, f"{day:%b}", "mono", 12, t["soft"]))
                last_x = lx
            seen = day.month
    px, py = P(*peak_key)
    tag = f"{top_n} on {top_day:%b} {top_day.day}"
    tw = width(tag, "bold", 14.5) + 24
    tx = min(max(px - tw / 2, pad), W - pad - tw)
    o.append(f'<path d="M{px:.1f} {py - 4:.1f}V{py - 18:.1f}" stroke="{t["accent"]}" stroke-width="2"/>'
             + rect(tx, py - 46, tw, 29, 10, "url(#amber)") + text(tx + tw / 2, py - 26.5, tag, "bold", 14.5, INK, "middle"))
    # a marker climbs the weekly high points, from the first one to the summit
    ridge = []
    for w in range(peak_key[0] + 1):
        best = max(range(7), key=lambda d: grid.get((w, d), (0, None))[0])
        if h(w, best) > 0 or w == 0:
            ridge.append(P(w, best))
    ridge[-1] = (px, py)
    css = ""
    if len(ridge) > 1:
        frames = "".join(f"{70 * i / (len(ridge) - 1):.2f}%{{transform:translate({a:.1f}px,{b:.1f}px);opacity:1}}"
                         for i, (a, b) in enumerate(ridge))
        a, b = ridge[-1]
        css = (f"@keyframes climb{{{frames}92%{{transform:translate({a:.1f}px,{b:.1f}px);opacity:1}}"
               f"100%{{transform:translate({a:.1f}px,{b:.1f}px);opacity:0}}}}.climb{{animation:climb 16s ease-in-out infinite}}")
        o.append(f'<g class="climb" transform="translate({a:.1f} {b:.1f})"><circle r="9" fill="{t["live"]}" opacity=".28"/>'
                 f'<circle r="4.6" fill="{t["live"]}" stroke="{t["bg"]}" stroke-width="1.5"/></g>')
    # languages
    langs = {k: v for k, v in data["languages"].items() if k != "Jupyter Notebook"}
    total = sum(langs.values()) or 1
    top3 = sorted(langs, key=langs.get, reverse=True)[:3]
    parts = [(k, langs[k] / total) for k in top3] + [("Other", sum(v for k, v in langs.items() if k not in top3) / total)]
    palette = LANG if theme == "dark" else LANG_LIGHT
    spare = ["#ffb347", "#b9e24d", "#ff8d8d"] if theme == "dark" else ["#ee7a1b", "#6f9d16", "#d8455b"]
    tint = {name: palette["Other"] if name == "Other" else spare[i] for i, (name, _) in enumerate(parts)}
    y = base + 48
    x, span = pad, W - 2 * pad
    o.append(f'<clipPath id="bar"><rect x="{pad}" y="{y}" width="{span}" height="12" rx="6"/></clipPath><g clip-path="url(#bar)">')
    for name, f in parts:
        o.append(rect(x, y, max(f * span - 2, 1), 12, 0, tint[name]))
        x += f * span
    o.append("</g>")
    x, y = pad, y + 36
    for name, f in parts:
        label = f"{name} {f * 100:.0f}%"
        if x + 16 + width(label, "body", 14.5 if not narrow else 13) > W - pad:
            x, y = pad, y + 20
        o += [f'<circle cx="{x + 5}" cy="{y - 5}" r="5" fill="{tint[name]}"/>',
              text(x + 16, y, label, "body", 14.5 if not narrow else 13, t["text"])]
        x += 16 + width(label, "body", 14.5 if not narrow else 13) + (24 if not narrow else 12)
    made = dt.date.fromisoformat(data["generated"])
    note = f"Height on a square-root scale. Languages by bytes in public repos, notebooks excluded. {made:%b} {made.day}, {made.year}." + (" Sample data." if data.get("sample") else "")
    for line in wrap(note, "body", 13, span):
        y += 22 if line == wrap(note, "body", 13, span)[0] else 17
        o.append(text(pad, y, line, "body", 13, t["soft"]))
    H = round(y + 24)
    desc = (f"{data['total']} contributions between {days[0][0]} and {days[-1][0]}, on {active} active days. "
            f"The busiest day was {top_day} with {top_n}. Languages: " + ", ".join(f"{k} {f:.0%}" for k, f in parts) + ".")
    return document(W, H, shell(W, H, t) + "".join(o), "A year of GitHub contributions drawn as a 3D terrain", desc, css)


# ---------------------------------------------------------------- cabinet

SHAPES = {"cup": "cup", "gold": "arch", "silver": "spark", "cap": "cap", "cubes": "chain"}
SHELF = [(SHAPES.get(c.get("shape"), "arch"), c["title"], [c["where"], c["when"]], c.get("mark", "")) for c in C["credentials"][:5]]


def trophy(kind, cx, by, mark=""):
    """Each piece stands with its foot on (cx, by) and is about 84 tall."""
    g = [f'<g transform="translate({cx:g} {by:g})">']
    if kind == "cup":
        g.append('<path d="M-21 -66C-40 -68 -38 -40 -15 -40M21 -66C40 -68 38 -40 15 -40" fill="none" stroke="#b06a35" stroke-width="5"/>'
                 '<path d="M-24 -76H24C24 -44 14 -32 5 -29V-16H-5V-29C-14 -32 -24 -44 -24 -76Z" fill="url(#bronze)"/>'
                 '<ellipse cy="-76" rx="24" ry="5.5" fill="#8a4c20"/><path d="M-15 -70C-15 -52 -11 -43 -6 -38" stroke="#ffe0bd" stroke-opacity=".75" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
                 '<path d="M-17 0L-13 -16H13L17 0Z" fill="url(#bronze)"/>' + text(0, -50, mark, "name", fit(mark, "name", 21, 34), "#3d1d08", "middle"))
    elif kind in ("arch", "spark"):
        grad = "url(#gold)" if kind == "arch" else "url(#silver)"
        dark = "#6b4300" if kind == "arch" else "#3a4054"
        hexa = "M0 -84L31 -66V-31L0 -13L-31 -31V-66Z"
        g.append(f'<path d="M-15 0L-9 -20H9L15 0Z" fill="{grad}"/><path d="{hexa}" fill="{dark}" transform="translate(3 2)"/>'
                 f'<path d="{hexa}" fill="{grad}"/><path d="M0 -76L24 -62V-35L0 -21L-24 -35V-62Z" fill="none" stroke="{dark}" stroke-opacity=".45" stroke-width="1.5"/>')
        g.append(text(0, -41, mark, "name", fit(mark, "name", 24, 40), dark, "middle"))
    elif kind == "cap":
        g.append('<path d="M-20 -48V-22C-20 -10 20 -10 20 -22V-48Z" fill="#c23a57"/><path d="M-20 -22C-20 -10 20 -10 20 -22V-29C20 -17 -20 -17 -20 -29Z" fill="#8e2440"/>'
                 '<path d="M0 -74L44 -55L0 -36L-44 -55Z" fill="#ff8a9d"/><path d="M0 -36L44 -55V-51L0 -32L-44 -51V-55Z" fill="#a92d4a"/>'
                 '<path d="M0 -55L31 -47V-25" fill="none" stroke="#ffcf48" stroke-width="3"/><path d="M27 -26H35L37 -11H25Z" fill="#ffcf48"/><path d="M-12 0L-8 -13H8L12 0Z" fill="#8e2440"/>')
    else:
        def cube(x, y, s, a, b, c):
            return (f'<path d="M{x} {y - s}L{x + s * .87:.1f} {y - s / 2}L{x} {y}L{x - s * .87:.1f} {y - s / 2}Z" fill="{a}"/>'
                    f'<path d="M{x - s * .87:.1f} {y - s / 2}L{x} {y}V{y + s}L{x - s * .87:.1f} {y + s / 2}Z" fill="{b}"/>'
                    f'<path d="M{x + s * .87:.1f} {y - s / 2}L{x} {y}V{y + s}L{x + s * .87:.1f} {y + s / 2}Z" fill="{c}"/>')
        g.append(cube(-21, -20, 20, "#d9f58e", "#8fba2a", "#6b9216") + cube(21, -20, 20, "#d9f58e", "#8fba2a", "#6b9216")
                 + '<path d="M-21 -40L0 -62L21 -40" fill="none" stroke="#6b9216" stroke-width="3"/>'
                 + cube(0, -58, 22, "#fff0a8", "#ffc13d", "#e88a1c"))
    return "".join(g) + "</g>"


def cabinet(theme, narrow):
    t = THEMES[theme]
    W, pad = (420, 20) if narrow else (846, 32)
    o = [text(pad, 42 if not narrow else 36, "On the shelf", "bold", 23 if not narrow else 21, t["text"])]
    rows = [k for k in (SHELF[:2], SHELF[2:4], SHELF[4:]) if k] if narrow else [SHELF]
    lamp = "#ffcf48" if theme == "dark" else "#ffb861"
    y = 62
    for row in rows:
        n = 2 if narrow else max(len(SHELF), 1)
        col = (W - 2 * pad) / n
        foot = y + 108
        for i, (kind, head, sub, mark) in enumerate(row):
            cx = pad + col * (i + .5) if len(row) > 1 else W / 2
            o.append(f'<path d="M{cx - 13:g} {y}H{cx + 13:g}L{cx + 56:g} {foot + 8}H{cx - 56:g}Z" fill="url(#beam)"/>')
            o.append(f'<ellipse cx="{cx:g}" cy="{foot + 3}" rx="50" ry="9" fill="{t["panel"]}" stroke="{lamp}" stroke-opacity=".55" stroke-width="1.5"/>'
                     f'<path d="M{cx - 50:g} {foot + 3}V{foot + 17}A50 9 0 0 0 {cx + 50:g} {foot + 17}V{foot + 3}A50 9 0 0 1 {cx - 50:g} {foot + 3}Z" fill="{t["line"]}"/>')
            o.append(trophy(kind, cx, foot + 2, mark))
            ty = foot + 50
            o.append(text(cx, ty, head, "bold", fit(head, "bold", 15.5, col - 8), t["text"], "middle"))
            for line in sub:
                ty += 19
                o.append(text(cx, ty, line, "body", fit(line, "body", 13, col - 8), t["soft"], "middle"))
        y = foot + 114
    H = y
    grads = "".join(f'<linearGradient id="{i}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{a}"/><stop offset=".5" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient>'
                    for i, a, b, c in (("gold", "#fff0a8", "#ffc13d", "#e08a12"), ("silver", "#ffffff", "#c9cede", "#8c93ab"),
                                       ("bronze", "#f3b27a", "#cd7f45", "#8f4f22")))
    grads += (f'<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{lamp}" stop-opacity=".34"/>'
              f'<stop offset="1" stop-color="{lamp}" stop-opacity=".05"/></linearGradient>')
    desc = ". ".join(f"{h}: {', '.join(s)}" for _, h, s, _ in SHELF)
    return document(W, H, shell(W, H, t) + "".join(o), "On the shelf", desc, "", grads)


# ---------------------------------------------------------- project cards

CW, CH = 410, 264
GRADIENTS = [("#ff9a3d", "#ffd84f"), ("#c6ee5a", "#8fe3b4"), ("#ffb3c9", "#ff9270"), ("#ffcf48", "#ff8f3f"), ("#8fe3c8", "#b7ec74"), ("#ffe25a", "#ffb04a")]
ROOM = CW - 44


def chart(spec, ink, inverse, pill, room=ROOM):
    """The picture in the middle of a project card, between y=84 and y=196."""
    kind, o = spec.get("type"), []
    if kind == "dots":
        done, total = int(spec["done"]), max(1, min(int(spec["total"]), 600))
        cols = next(c for c in range(10, 80) if math.ceil(total / c) * (room / c) <= 102)
        pitch = min(room / cols, 18)
        for i in range(total):
            x, y = 22 + pitch * (i % cols + .5), 88 + pitch * (i // cols + .5)
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{pitch * .36:.2f}" ' + (f'fill="{ink}"/>' if i < done else f'fill="none" stroke="{ink}" stroke-width="1.1"/>'))
    elif kind == "checks":
        rows = spec["rows"][:6]
        step = min(21, 112 / len(rows))
        for i, (name, value, bound) in enumerate(rows):
            y = 98 + i * step
            o += [f'<path d="M24 {y - 5:.1f}l4 4.5l8 -9" fill="none" stroke="{ink}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>',
                  text(46, y, name, "bold", fit(name, "bold", 14.5, 180), ink), text(298, y, value, "mono", 13, ink, "end"), text(CW - 22, y, bound, "mono", fit(bound, "mono", 12, 84), ink, "end")]
    elif kind == "bars":
        rows = spec["rows"][:4]
        top = max(float(r[1]) for r in rows) or 1
        lw = min(max(width(r[0], "body", 14.5) for r in rows), 130) + 12
        span = room - lw - 76
        for i, (label, value, shown) in enumerate(rows):
            y = 106 + i * 26
            w = max(span * float(value) / top, 3)
            o += [text(22, y, label, "body", fit(label, "body", 14.5, lw - 8), ink), rect(22 + lw, y - 12, w, 15, 4, ink), text(22 + lw + w + 8, y, shown, "mono", fit(shown, "mono", 13, 66), ink)]
    elif kind == "steps":
        steps = spec["steps"][:4]
        w = (room - 12 * (len(steps) - 1)) / len(steps)
        for i, s in enumerate(steps):
            x = 22 + i * (w + 12)
            o += [rect(x, 116, w, 40, 10, ink), text(x + w / 2, 141, s, "mono", fit(s, "mono", 13.5, w - 10), inverse, "middle")]
            if i:
                o.append(f'<path d="M{x - 11:.1f} 136h10" stroke="{ink}" stroke-width="2.6"/>')
    elif kind == "tags":
        x, y = 22, 90
        for on, words in ((False, spec.get("off", [])), (True, spec.get("on", []))):
            for word in words:
                w = width(word, "mono", 13.5) + 16
                if x + w > 22 + room:
                    x, y = 22, y + 34
                if y > 170:
                    break
                o.append(rect(x, y, w, 28, 8, ink if on else "none", "" if on else f'stroke="{ink}" stroke-width="1.3" stroke-dasharray="3 3"'))
                o.append(text(x + 8, y + 19, word, "mono", 13.5, inverse if on else ink))
                x += w + 6
    elif kind == "hub":
        spots = [(72, 102), (64, 142), (72, 182), (338, 102), (346, 142), (338, 182)]
        pairs = list(zip(spec["nodes"][:6], spots))
        o += [f'<path d="M205 142L{x} {y}" stroke="{ink}" stroke-width="1.8"/>' for _, (x, y) in pairs]
        for n, (x, y) in pairs:
            w = min(width(n, "body", 14) + 22, 100)
            o += [rect(x - w / 2, y - 14, w, 28, 14, pill), text(x, y + 5, n, "body", fit(n, "body", 14, w - 14), ink, "middle")]
        o += [rect(150, 114, 110, 56, 14, ink), text(205, 147, spec["center"], "bold", fit(spec["center"], "bold", 16, 98), inverse, "middle")]
    return "".join(o)


def facts(p, ink):
    return (text(22, 222, p["fact"], "bold", fit(p["fact"], "bold", 16.5, ROOM), ink)
            + text(22, 246, p["detail"], "mono", fit(p["detail"], "mono", 12.5, ROOM), ink))


def chat_card(i, p):
    a, b = GRADIENTS[i % len(GRADIENTS)]
    body = (rect(0, 0, CW, CH, 22, "url(#card)") + text(22, 42, p["name"], "name", fit(p["name"], "name", 25, 300), INK)
            + text(22, 64, p["tagline"], "body", fit(p["tagline"], "body", 15.5, 310), INK)
            + f'<circle cx="{CW - 36}" cy="37" r="17" fill="{INK}"/>' + arrow(CW - 41.5, 31.5, 11, "#fff4d8")
            + chart(p["chart"], INK, "#fff4d8", "#fff6cf") + facts(p, INK))
    grad = f'<linearGradient id="card" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
    return document(CW, CH, body, p["name"], f'{p["tagline"]}. {p["fact"]}.', "", grad)


def chat_button(label, theme, primary=False):
    t = THEMES[theme]
    w = round(width(label, "bold", 16) + 36)
    body = (rect(.75, .75, w - 1.5, 40.5, 14, "url(#amber)" if primary else t["bg"], "" if primary else f'stroke="{t["line"]}" stroke-width="1.5"')
            + text(w / 2, 26.5, label, "bold", 16, INK if primary else t["text"], "middle"))
    return document(w, 42, body, label, label)


PANELS = {"hero": hero, "skills": stack, "activity": terrain, "shelf": cabinet}
