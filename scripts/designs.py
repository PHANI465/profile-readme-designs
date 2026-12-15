"""The other five designs, drawn from the same profile.json.

Design by Phaneendra Gavara (github.com/PHANI465), CC BY 4.0. See LICENSE.
"""
import datetime as dt
import json
import math
import random
from pathlib import Path

import render as R

ROOT, C = R.ROOT, R.C
SCALE = {}
_text, _width = R.text, R.width
R.width = lambda s, face, size: _width(s, face, size * SCALE.get(face, 1))


def _place(x, y, s, face="body", size=16, fill="#000", anchor="start"):
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * R.width(s, face, size)
    return _text(x, y, s, face, size * SCALE.get(face, 1), fill)


R.text = _place
T = lambda *a, **k: R.text(*a, **k)
rect, wrap, fit = R.rect, R.wrap, R.fit


def line(d, color, w=2, extra=""):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" {extra}/>'


def circle(x, y, r, fill, extra=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{fill}" {extra}/>'


def para(x, y, s, face, size, fill, limit, lead, anchor="start"):
    ls = wrap(s, face, size, limit)
    return "".join(T(x, y + i * lead, l, face, size, fill, anchor) for i, l in enumerate(ls)), y + len(ls) * lead


def year():
    data = json.loads((ROOT / "data" / "activity.json").read_text("utf-8"))
    days = [(dt.date.fromisoformat(d), n) for d, n in data["days"]]
    start = days[0][0] - dt.timedelta((days[0][0].weekday() + 1) % 7)
    weeks = {}
    for d, n in days:
        k = (d - start).days // 7
        weeks[k] = weeks.get(k, 0) + n
    wk = [(start + dt.timedelta(7 * k), weeks[k]) for k in sorted(weeks)]
    top = max(days, key=lambda v: v[1])
    langs = {k: v for k, v in data["languages"].items() if k != "Jupyter Notebook"}
    tot = sum(langs.values()) or 1
    lead = sorted(langs, key=langs.get, reverse=True)[:3]
    made = dt.date.fromisoformat(data["generated"])
    return dict(days=days, weeks=wk, total=data["total"], active=sum(n > 0 for _, n in days), top=top,
                langs=[(k, langs[k] / tot) for k in lead], made=f"{made:%b} {made.day}, {made.year}" + (". Sample data" if data.get("sample") else ""),
                topday=f"{top[0]:%b} {top[0].day}")


def months(days):
    """Index of the first day of every month in the window."""
    return [(i, f"{d:%b}") for i, (d, _) in enumerate(days) if d.day == 1]


def langline(y):
    return "Languages by bytes: " + ", ".join(f"{k} {f:.0%}" for k, f in y["langs"]) + "."


SKILLS = [(g["group"], g["tools"]) for g in C["skills"][:3]]
SHELF = [(c["title"], c["where"], c["when"]) for c in C["credentials"][:5]]
MARKS = [c.get("mark", "") for c in C["credentials"][:5]]
PROJECTS = C["projects"][:6]
GOAL = C["transit"]["destination"]
PITCH, NAME, ROLE = C["pitch"], C["name"], f"{C['role']}, {C['location']}"


# =============================================================== 1 transit

class transit:
    faces = dict(body="overpass-600", bold="overpass-800", name="overpass-800", mono="overpass-600")
    INK, BG, SOFT, RULE = "#14181f", "#ffffff", "#5b6470", "#d5dbe2"
    PAINT = ["#f08a00", "#e2383f", "#1f6fd6", "#13935a"]
    LINES = [(l["letter"][:1], l["stops"][:3], l["name"]) for l in C["transit"]["lines"][:4]]
    COL = {l[0]: p for l, p in zip(LINES, PAINT)}
    ON = {l[0]: "#14181f" if p == "#f08a00" else "#fff" for l, p in zip(LINES, PAINT)}

    @classmethod
    def line_of(c, project):
        return next((k for k, stops, _ in c.LINES if any(s[0] == project for s in stops)), c.LINES[-1][0])

    @classmethod
    def shell(c, w, h):
        return rect(.75, .75, w - 1.5, h - 1.5, 10, c.BG, f'stroke="{c.RULE}" stroke-width="1.5"')

    @classmethod
    def badge(c, x, y, k, r=13):
        return circle(x, y, r, c.COL[k]) + T(x, y + r * .42, k, "bold", r * 1.2, c.ON[k], "middle")

    @classmethod
    def hero(c, n):
        W = 420 if n else 846
        H = 640 if n else 560
        o = [c.shell(W, H), f'<path d="M0 10Q0 0 10 0H{W - 10}Q{W} 0 {W} 10V{84 if n else 92}H0Z" fill="{c.INK}"/>']
        o.append(T(20 if n else 32, 42 if n else 48, NAME, "name", fit(NAME, "name", 29 if n else 36, 380 if n else 480), "#fff"))
        o.append(T(20 if n else 32, 66 if n else 75, ROLE, "body", fit(ROLE, "body", 16, 380 if n else 480), "#ffd23c"))
        if not n:
            o.append(T(W - 74, 56, C["status"], "bold", fit(C["status"], "bold", 18, 250), "#fff", "end"))
            o.append(circle(W - 46, 49, 16, "#ffd23c") + line(f"M{W - 54} 49h15m-6 -6l6 6l-6 6", c.INK, 3, 'stroke-linecap="round" stroke-linejoin="round"'))
        p, y = para(20 if n else 32, 112 if n else 124, PITCH, "body", 17 if not n else 16, c.INK, W - 40, 22)
        o.append(p)
        css = ""
        rows = [186, 276, 366, 456] if not n else [180, 268, 356, 444]
        for i, (k, stops, _) in enumerate(c.LINES):
            y = rows[i]
            hub = [300, 314, 328, 342][i]
            if n:
                xr = 398 - i * 11
                pts = [(34, y), (xr, y), (xr, 548)]
            else:
                d = abs(hub - y)
                pts = [(46, y), (662 - d, y), (662, hub), (690, hub)]
            o.append(line("M" + "L".join(f"{a} {b}" for a, b in pts), c.COL[k], 8, 'stroke-linejoin="round" stroke-linecap="round"'))
            o.append(c.badge(pts[0][0], y, k, 14))
            xs = ([76, 196, 296] if len(stops) == 3 else [76, 224]) if n else ([96, 276, 420] if len(stops) == 3 else [96, 330])
            for x, (a, b) in zip(xs, stops):
                o.append(circle(x + 8, y, 7.5, "#fff", f'stroke="{c.INK}" stroke-width="3.5"'))
                o.append(T(x, y - 17, a, "bold", fit(a, "bold", 17 if not n else 15, (92 if n else 130) if len(stops) == 3 else 140), c.INK))
                if n:
                    q, _ = para(x, y + 25, b, "body", 13, c.SOFT, (118 if x == 76 else 96) if len(stops) == 3 else 140, 15)
                    o.append(q)
                else:
                    o.append(T(x, y + 27, b, "body", fit(b, "body", 14, 138 if len(stops) == 3 else 200), c.SOFT))
            L = [0]
            for (a, b), (e, f) in zip(pts, pts[1:]):
                L.append(L[-1] + math.hypot(e - a, f - b))
            css += f"@keyframes t{i}{{" + "".join(f"{94 * l / L[-1]:.1f}%{{transform:translate({a}px,{b}px);opacity:1}}" for l, (a, b) in zip(L, pts)) \
                + f"100%{{transform:translate({pts[-1][0]}px,{pts[-1][1]}px);opacity:0}}}}.t{i}{{animation:t{i} {11 + i * 2}s linear {i * 1.1}s infinite both}}"
            o.append(f'<g class="climb t{i}">{rect(-10, -5.5, 20, 11, 5.5, "#fff", f'stroke="{c.INK}" stroke-width="2.5"')}</g>')
        if n:
            o.append(rect(356, 536, 51, 24, 12, "#fff", f'stroke="{c.INK}" stroke-width="4"'))
            o.append(line("M352 548H230", c.INK, 6, 'stroke-dasharray="3 11" stroke-linecap="round"'))
            o.append(circle(218, 548, 9, "#ffd23c", f'stroke="{c.INK}" stroke-width="4"'))
            o += [T(20, 545, GOAL, "name", fit(GOAL, "name", 24, 180), c.INK), T(20, 568, "the next stop", "body", 16, c.SOFT),
                  T(20, 614, C["status"], "bold", fit(C["status"], "bold", 17, 380), c.INK)]
        else:
            o.append(rect(678, 286, 24, 70, 12, "#fff", f'stroke="{c.INK}" stroke-width="4"'))
            o.append(line("M708 321H760", c.INK, 6, 'stroke-dasharray="3 11" stroke-linecap="round"'))
            o.append(circle(776, 321, 11, "#ffd23c", f'stroke="{c.INK}" stroke-width="4"'))
            o += [T(814, 396, GOAL, "name", fit(GOAL, "name", 25, 134), c.INK, "end"), T(814, 418, "the next stop", "body", 16, c.SOFT, "end")]
            x = 46
            for k, _, s in c.LINES:
                size = fit(s, "body", 14.5, 158)
                o += [c.badge(x, 522, k, 11), T(x + 18, 527, s, "body", size, c.INK)]
                x += 18 + R.width(s, "body", size) + 22
        return R.document(W, H, "".join(o), NAME, "A transit map of my work. " + " ".join(f"{a}: {b}." for _, st, _ in c.LINES for a, b in st), css)

    @classmethod
    def skills(c, n):
        W = 420 if n else 846
        o, ks = [], [k for k, _, _ in (c.LINES[1:] + c.LINES)[:3]]
        if n:
            o.append(T(20, 40, "Stops on every line", "name", 23, c.INK))
            cols = [(x, g, k, y) for g, k, (x, y) in zip(SKILLS, ks, [(40, 92), (252, 92), (40, 170 + 26 * len(SKILLS[0][1]))])]
            for x, (name, items), k, y in cols:
                o.append(line(f"M{x} {y}V{y + 26 * len(items) + 8}", c.COL[k], 8, 'stroke-linecap="round"') + c.badge(x, y - 8, k, 14))
                o.append(T(x + 24, y - 3, name, "bold", fit(name, "bold", 14.5, 146), c.INK))
                for i, s in enumerate(items):
                    yy = y + 28 + i * 26
                    o += [line(f"M{x} {yy}h12", c.COL[k], 6), T(x + 24, yy + 5, s, "body", 15.5, c.INK)]
            H = max(y + 26 * len(g[1]) for _, g, _, y in cols) + 38
        else:
            o.append(T(32, 46, "Stops on every line", "name", 25, c.INK))
            H = 400
            for r, ((name, items), k) in enumerate(zip(SKILLS, ks)):
                y = 122 + r * 104
                o.append(line(f"M46 {y}H800", c.COL[k], 8, 'stroke-linecap="round"') + c.badge(46, y, k, 15))
                step = 734 / len(items)
                for i, s in enumerate(items):
                    x = 84 + step * i + step * .3
                    up = i % 2 == 0
                    o.append(line(f"M{x} {y}v{-13 if up else 13}", c.COL[k], 7) + T(x, y - 20 if up else y + 31, s, "body", fit(s, "body", 16, step * 1.9), c.INK, "middle"))
        return R.document(W, H, c.shell(W, H) + "".join(o), "Tools", "; ".join(f"{a}: {', '.join(b)}" for a, b in SKILLS))

    @classmethod
    def activity(c, n):
        Y = year()
        W, p = (420, 20) if n else (846, 32)
        base, up = (262, 130) if n else (268, 150)
        m = max(v for _, v in Y["weeks"]) or 1
        step = (W - 2 * p) / len(Y["weeks"])
        o = [T(p, 42, "Service frequency, past year", "name", 25 if not n else 21, c.INK)]
        o.append(T(p, 70, f"{Y['total']:,} contributions on {Y['active']} days", "body", 17 if not n else 15.5, c.SOFT))
        seen = None
        best = max(range(len(Y["weeks"])), key=lambda i: Y["weeks"][i][1])
        lastx = -99
        for i, (d, v) in enumerate(Y["weeks"]):
            x = p + i * step
            h = v / m * up
            col = c.PAINT[1] if i == best else c.PAINT[2]
            o.append(rect(x + step * .14, base - h, step * .72, h, min(2, h / 2), col) if v else circle(x + step / 2, base - 3, 1.6, "#b7c0ca"))
            e = d + dt.timedelta(6)
            if e.month != seen:
                if seen and x - lastx > (44 if n else 36):
                    o.append(T(x, base + 24, f"{e:%b}", "body", 13.5, c.SOFT))
                    lastx = x
                seen = e.month
        o.append(line(f"M{p} {base + 2}H{W - p}", c.INK, 3))
        bx = p + (best + .5) * step
        tag = f"{Y['weeks'][best][1]} in one week"
        tw = R.width(tag, "bold", 15) + 20
        o.append(rect(bx - tw - 12, base - up - 2, tw, 27, 4, c.INK) + T(bx - tw - 2, base - up + 17, tag, "bold", 15, "#fff"))
        q, y = para(p, base + 54, f"One bar per week. {langline(Y)} {Y['made']}.", "body", 14, c.SOFT, W - 2 * p, 18)
        o.append(q)
        H = round(y + 8)
        return R.document(W, H, c.shell(W, H) + "".join(o), "A year of contributions by week", f"{Y['total']} contributions. Busiest day {Y['topday']} with {Y['top'][1]}.")

    @classmethod
    def shelf(c, n):
        W, p = (420, 20) if n else (846, 32)
        o = [T(p, 44, "Stamped tickets", "name", 25 if not n else 22, c.INK)]
        ks = [c.LINES[j % len(c.LINES)][0] for j in (1, 0, 3, 3, 0)]
        if n:
            for i, (a, b, d) in enumerate(SHELF):
                fg = c.ON[ks[i]]
                y = 66 + i * 76
                o += [rect(p, y, 380, 64, 8, c.COL[ks[i]]), circle(p + 290, y, 8, "#fff"), circle(p + 290, y + 64, 8, "#fff"),
                      line(f"M{p + 290} {y + 13}v40", fg, 2, 'stroke-dasharray="3 5"'), T(p + 16, y + 28, a, "bold", 18, fg),
                      T(p + 16, y + 49, b, "body", 14.5, fg), T(p + 335, y + 29, d.split(" ")[0], "bold", 17, fg, "middle"), T(p + 335, y + 49, " ".join(d.split(" ")[1:]), "body", 15, fg, "middle")]
            H = 76 + 76 * len(SHELF)
        else:
            w = (W - 2 * p - 12 * (len(SHELF) - 1)) / len(SHELF)
            for i, (a, b, d) in enumerate(SHELF):
                fg = c.ON[ks[i]]
                x = p + i * (w + 12)
                o += [rect(x, 66, w, 150, 8, c.COL[ks[i]]), circle(x, 172, 8, "#fff"), circle(x + w, 172, 8, "#fff"),
                      line(f"M{x + 12} 172h{w - 24}", fg, 2, 'stroke-dasharray="3 5"')]
                q, y = para(x + 13, 94, a, "bold", 17, fg, w - 22, 20)
                q2, _ = para(x + 13, y + 2, b, "body", 13.5, fg, w - 22, 16)
                o += [q, q2, T(x + 13, 202, d, "bold", 16, fg)]
            H = 244
        return R.document(W, H, c.shell(W, H) + "".join(o), "Credentials", "; ".join(", ".join(s) for s in SHELF))

    @classmethod
    def card(c, i, p):
        room = 310
        k = c.line_of(p["name"])
        fg = c.ON[k]
        o = [c.shell(R.CW, R.CH), f'<path d="M0 10Q0 0 10 0H{R.CW - 10}Q{R.CW} 0 {R.CW} 10V72H0Z" fill="{c.COL[k]}"/>',
             T(22, 34, p["name"], "name", fit(p["name"], "name", 24, room), fg), T(22, 57, p["tagline"], "body", fit(p["tagline"], "body", 15.5, room), fg),
             R.arrow(R.CW - 40, 22, 15, fg), R.chart(p["chart"], c.INK, "#fff", "#e6ebf1"), R.facts(p, c.INK)]
        return R.document(R.CW, R.CH, "".join(o), p["name"], f'{p["tagline"]}. {p["fact"]}.')

    @classmethod
    def button(c, label, primary):
        w = round(R.width(label, "bold", 16.5) + 34)
        return R.document(w, 42, rect(1, 1, w - 2, 40, 6, "#ffd23c" if primary else c.INK) + T(w / 2, 27, label, "bold", 16.5, c.INK if primary else "#fff", "middle"), label, label)


# ================================================================= 2 trace

class trace:
    faces = dict(body="ibm-plex-sans-500", bold="ibm-plex-sans-700", name="ibm-plex-sans-700", mono="ibm-plex-mono-500")
    BG, PANEL, RULE, INK, SOFT = "#0f2a36", "#17394a", "#2b5266", "#f0f6f7", "#9fbac4"
    CORAL, SKY, SAND, MINT = "#ff8a75", "#78cdf5", "#f4d58d", "#86e3c0"
    PAINT = [MINT, SKY, CORAL, "#ffc2b5", SAND, "#d9c8ff"]

    @classmethod
    def shell(c, w, h):
        return rect(0, 0, w, h, 12, c.BG)

    @classmethod
    def hero(c, n):
        W, p = (420, 18) if n else (846, 32)
        o = [T(p, 50 if not n else 44, NAME, "name", fit(NAME, "name", 36 if not n else 30, W - 2 * p), c.INK)]
        line2 = f"{ROLE}. {C['status']}"
        o.append(T(p, 77 if not n else 69, line2, "body", fit(line2, "body", 17 if not n else 15.5, W - 2 * p), c.MINT))
        q, y = para(p, 108 if not n else 98, PITCH, "body", 17 if not n else 16, c.INK, W - 2 * p, 22)
        o.append(q)
        y += 10
        x0, x1 = (p, W - p) if n else (214, W - p)
        day = dt.date.fromisoformat
        spans = sorted((q["start"], q["end"], q["repo"], c.PAINT[i]) for i, q in enumerate(PROJECTS))
        a = day(spans[0][0]).replace(day=1)
        z = max(day(e) for _, e, _, _ in spans)
        count = (z.year - a.year) * 12 + z.month - a.month + 1
        month = lambda k: dt.date(a.year + (a.month - 1 + k) // 12, (a.month - 1 + k) % 12 + 1, 1)
        b, every = month(count), math.ceil(count / (5 if n else 10))
        X = lambda d: x0 + (d - a).days / (b - a).days * (x1 - x0)
        top = y + 24
        rowh = 44 if n else 33
        bottom = top + rowh * len(spans) + 6
        for k in range(0, count, every):
            x = X(month(k))
            o.append(line(f"M{x:.1f} {top - 12}V{bottom}", c.RULE, 1))
            o.append(T(x + 5, top - 12, f"{month(k):%b}" if count <= 12 else f"{month(k):%b %y}", "mono", 12.5, c.SOFT))
        for i, (s, e, name, col) in enumerate(spans):
            yy = top + i * rowh + (22 if n else 4)
            xs, xe = X(day(s)), X(day(e))
            w = max(xe - xs, 9)
            if n:
                lx = min(xs, W - p - R.width(name, "mono", 13.5))
                o.append(T(lx, yy - 6, name, "mono", 13.5, c.INK))
            else:
                o.append(T(p, yy + 15, name, "mono", fit(name, "mono", 14, 174), c.INK))
            o.append(f'<g class="in" style="animation-delay:{.15 + i * .22:.2f}s;transform-origin:{xs:.0f}px 0">' + rect(xs, yy, w, 15 if n else 21, 4, col) + "</g>")
        y = bottom + 24
        note = C["now"] + " Each bar runs from the start of a project to its latest change."
        q, y = para(p, y, note, "body", 14, c.SOFT, W - 2 * p, 18)
        o.append(q)
        H = round(y + 8)
        css = "@keyframes in{from{transform:scaleX(0)}}.in{animation:in .6s cubic-bezier(.2,.8,.2,1) both}"
        return R.document(W, H, c.shell(W, H) + "".join(o), NAME, PITCH + " " + note, css)

    USES = [(p["name"], p["tools"]) for p in PROJECTS]
    NODES = list(dict.fromkeys(t for _, b in USES for t in b))[:22]

    @classmethod
    def skills(c, n):
        W, p = (420, 18) if n else (846, 32)
        pc = c.PAINT
        o = [T(p, 42, "Which project uses what", "name", 24 if not n else 22, c.INK)]
        rh = 23 if len(c.NODES) > 13 else 28
        y0 = 74
        H = y0 + rh * len(c.NODES) + 20
        lx, rx = (112, 288) if n else (210, 600)
        ys = {s: y0 + i * rh + 8 for i, s in enumerate(c.NODES)}
        span = rh * (len(c.NODES) - 1)
        for i, (name, uses) in enumerate(c.USES):
            y = y0 + 30 + i * (span - 44) / max(len(c.USES) - 1, 1)
            uses = [u for u in uses if u in c.NODES]
            for u in uses:
                m = (lx + rx) / 2
                o.append(line(f"M{lx} {y:.0f}C{m} {y:.0f} {m} {ys[u]} {rx} {ys[u]}", pc[i], 1.8, 'stroke-opacity=".72"'))
            o += [circle(lx, y, 6, pc[i]), T(lx - 14, y + 5, name, "bold", fit(name, "bold", 16.5 if not n else 14, lx - 24), c.INK, "end")]
        for s in c.NODES:
            o += [circle(rx, ys[s], 4, c.INK), T(rx + 13, ys[s] + 5, s, "mono", fit(s, "mono", 14 if not n else 13, 112 if n else 220), c.INK)]
        return R.document(W, H, c.shell(W, H) + "".join(o), "Tools by project", "; ".join(f"{a}: {', '.join(b)}" for a, b in c.USES))

    @classmethod
    def activity(c, n):
        Y = year()
        W, p = (420, 18) if n else (846, 32)
        o, base, up = [T(p, 42, "Event volume, past year", "name", 24 if not n else 22, c.INK)], 232, 130
        o.append(T(p, 68, f"{Y['total']:,} contributions, {Y['active']} active days, peak {Y['top'][1]} on {Y['topday']}", "body", 16.5 if not n else 14, c.MINT))
        m, N = math.sqrt(Y["top"][1]) or 1, len(Y["days"])
        step = (W - 2 * p) / N
        for g in (25, 100):
            gy = base - math.sqrt(g) / m * up
            if g <= Y["top"][1]:
                o.append(line(f"M{p} {gy:.1f}H{W - p}", c.RULE, 1) + T(p, gy - 5, str(g), "mono", 12.5, c.SOFT))
        for i, (d, v) in enumerate(Y["days"]):
            if v:
                h = math.sqrt(v) / m * up
                o.append(rect(p + i * step, base - h, max(step * .86, 1.1), h, 0, c.CORAL if v == Y["top"][1] else c.SKY))
        o.append(line(f"M{p} {base + 1}H{W - p}", c.SOFT, 1.5))
        for j, (i, s) in enumerate(months(Y["days"])):
            if not n or j % 2 == 0:
                if p + i * step < W - p - 26:
                    o.append(T(p + i * step, base + 21, s, "mono", 12.5, c.SOFT))
        q, y = para(p, base + 48, f"One bar per day, square-root scale. {langline(Y)} {Y['made']}.", "body", 14, c.SOFT, W - 2 * p, 18)
        o.append(q)
        H = round(y + 8)
        return R.document(W, H, c.shell(W, H) + "".join(o), "A year of contributions by day", f"{Y['total']} contributions.")

    @classmethod
    def shelf(c, n):
        W, p = (420, 18) if n else (846, 32)
        o = [T(p, 42, "Completed, with receipts", "name", 24 if not n else 22, c.INK)]
        y = 62
        h = 58 if n else 42
        for k, (a, b, d) in enumerate(SHELF):
            o.append(rect(p, y, W - 2 * p, h - 6, 6, c.PANEL))
            live = C["credentials"][k].get("shape") == "cubes"
            my = y + (h - 6) / 2
            o.append(circle(p + 19, my, 9, c.SAND if live else c.MINT) + (circle(p + 19, my, 3.5, c.BG) if live else line(f"M{p + 14.5} {my}l3.4 3.6l6 -6.6", c.BG, 2.4)))
            if n:
                o += [T(p + 38, y + 22, a, "bold", 16, c.INK), T(p + 38, y + 41, b, "body", 14, c.SOFT), T(W - p - 12, y + 22, d, "mono", 13, c.SAND, "end")]
            else:
                o += [T(p + 40, my + 6, a, "bold", 17, c.INK), T(p + 262, my + 6, b, "body", 16, c.SOFT), T(W - p - 14, my + 5, ("since " if live else "") + d, "mono", 14, c.SAND, "end")]
            y += h
        H = y + 14
        return R.document(W, H, c.shell(W, H) + "".join(o), "Credentials", "; ".join(", ".join(s) for s in SHELF))

    @classmethod
    def card(c, i, p):
        room = 310
        col = c.PAINT[i]
        o = [rect(0, 0, R.CW, R.CH, 12, c.BG), rect(22, 20, 10, 24, 3, col), T(42, 41, p["name"], "name", fit(p["name"], "name", 24, 290), c.INK),
             T(22, 66, p["tagline"], "body", fit(p["tagline"], "body", 15.5, room), c.SOFT), R.arrow(R.CW - 40, 24, 14, col),
             R.chart(p["chart"], c.INK, c.BG, c.PANEL), R.facts(p, c.INK)]
        return R.document(R.CW, R.CH, "".join(o), p["name"], f'{p["tagline"]}. {p["fact"]}.')

    @classmethod
    def button(c, label, primary):
        w = round(R.width(label, "bold", 16) + 34)
        return R.document(w, 42, rect(0, 0, w, 42, 8, c.CORAL if primary else c.BG) + T(w / 2, 27, label, "bold", 16, c.BG if primary else c.INK, "middle"), label, label)


# ============================================================= 3 frontpage

class frontpage:
    faces = dict(body="source-serif-4-500", bold="source-serif-4-700", name="playfair-display-900", mono="source-serif-4-500")
    BG, INK, SOFT, BLUE = "#f3f3f1", "#131313", "#55554f", "#1c3fc4"

    @classmethod
    def shell(c, w, h):
        return rect(0, 0, w, h, 0, c.BG)

    @classmethod
    def gates(c, x, y, w, h):
        o = [rect(x, y, w, h, 0, c.BLUE)]
        for i in range(7):
            f = .84 ** i
            ww, hh = w * .86 * f, h * .9 * f
            cx, by = x + w / 2, y + h - (h * .1) * (1 - f) * 2.2
            fill = c.INK if i % 2 == 0 else c.BG
            o.append(f'<path d="M{cx - ww / 2:.1f} {by:.1f}V{by - hh + ww / 2:.1f}A{ww / 2:.1f} {min(ww / 2, hh * .6):.1f} 0 0 1 {cx + ww / 2:.1f} {by - hh + ww / 2:.1f}V{by:.1f}Z" fill="{fill}"/>')
        f = .84 ** 7
        ww, hh = w * .86 * f, h * .9 * f
        by = y + h - h * .1 * (1 - f) * 2.2
        o.append(f'<path d="M{x + w / 2 - ww / 2:.1f} {by:.1f}V{by - hh + ww / 2:.1f}A{ww / 2:.1f} {ww / 2:.1f} 0 0 1 {x + w / 2 + ww / 2:.1f} {by - hh + ww / 2:.1f}V{by:.1f}Z" fill="{c.BLUE}"/>')
        o.append(f'<g class="roll">{circle(x + w / 2, by - 9, 8, "#ffffff")}</g>')
        return "".join(o)

    F = C["frontpage"]
    STORY, BRIEF = F["story"][:2], F["briefs"][:3]

    @classmethod
    def hero(c, n):
        W, p = (420, 18) if n else (846, 32)
        o = []
        if n:
            o.append(T(W / 2, 28, f"{C['location']}. {C['status']}.", "body", 14.5, c.SOFT, "middle"))
        else:
            o += [T(p, 30, C["location"], "body", 15, c.SOFT), T(W / 2, 30, c.F["edition"], "body", 15, c.SOFT, "middle"),
                  T(W - p, 30, C["status"], "bold", 15, c.BLUE, "end")]
        size = min((W - 2 * p) / R.width(NAME, "name", 1), 60 if n else 104)
        o.append(line(f"M{p} 42H{W - p}", c.INK, 1))
        y = 42 + size * .98
        o.append(T(W / 2, y, NAME, "name", size, c.INK, "middle"))
        y += size * .34
        o.append(line(f"M{p} {y:.1f}H{W - p}", c.INK, 4) + line(f"M{p} {y + 5:.1f}H{W - p}", c.INK, 1))
        css = "@keyframes roll{0%,15%{transform:none}50%,65%{transform:translateY(-7px)}}.roll{animation:roll 2.4s ease-in-out infinite}"
        if n:
            q, y = para(p, y + 44, c.F["headline"], "name", 32, c.INK, W - 2 * p, 36)
            o += [q, c.gates(p, y - 14, W - 2 * p, 230)]
            y += 236
            o.append(T(p, y, c.F["caption"], "body", 14, c.SOFT))
            y += 30
            for s in c.STORY:
                q, y = para(p, y, s, "body", 17, c.INK, W - 2 * p, 22)
                o.append(q)
                y += 8
            o.append(line(f"M{p} {y}H{W - p}", c.INK, 1))
            y += 26
            for a, b in c.BRIEF:
                o.append(T(p, y, a, "bold", 17, c.BLUE))
                q, y = para(p, y + 21, b, "body", 16, c.INK, W - 2 * p, 20)
                o.append(q)
                y += 10
            H = round(y + 2)
        else:
            y += 56
            o.append(T(W / 2, y, c.F["headline"], "name", fit(c.F["headline"], "name", 41, W - 2 * p), c.INK, "middle"))
            y += 26
            t0 = y
            yy = t0 + 18
            for s in c.STORY:
                q, yy = para(p, yy, s, "body", 17, c.INK, 222, 22.5)
                o.append(q)
                yy += 10
            o += [c.gates(278, t0, 314, 262), T(278, t0 + 284, c.F["caption"], "body", 14, c.SOFT)]
            yy = t0 + 18
            for a, b in c.BRIEF:
                o.append(T(616, yy, a, "bold", 18, c.BLUE))
                q, yy = para(616, yy + 23, b, "body", 16.5, c.INK, 196, 21)
                o.append(q)
                yy += 4
                o.append(line(f"M616 {yy - 10}H{W - p}", c.INK, .8) if a != c.BRIEF[-1][0] else "")
                yy += 17
            H = round(max(t0 + 310, yy + 10))
        return R.document(W, H, c.shell(W, H) + "".join(o), NAME, c.F["headline"] + ". " + " ".join(c.STORY), css)

    @classmethod
    def skills(c, n):
        W, p = (420, 18) if n else (846, 32)
        o = [line(f"M{p} 20H{W - p}", c.INK, 4), T(p, 60, "Tools in daily use", "name", 30 if not n else 24, c.INK)]
        if n:
            y = 92
            for a, b in SKILLS:
                o.append(T(p, y, a, "bold", 18, c.BLUE))
                q, y = para(p, y + 23, ", ".join(b) + ".", "body", 17, c.INK, W - 2 * p, 22)
                o += [q]
                y += 14
            H = round(y - 8)
        else:
            w = (W - 2 * p - 48) / 3
            end = 0
            for i, (a, b) in enumerate(SKILLS):
                x = p + i * (w + 24)
                o.append(T(x, 98, a, "bold", 19, c.BLUE))
                q, y = para(x, 123, ", ".join(b) + ".", "body", 17.5, c.INK, w, 23)
                o.append(q)
                end = max(end, y)
            for i in (1, 2):
                o.append(line(f"M{p + i * (w + 24) - 12} 82V{end - 12:.0f}", c.INK, .8))
            H = round(end + 10)
        return R.document(W, H, c.shell(W, H) + "".join(o), "Tools", "; ".join(f"{a}: {', '.join(b)}" for a, b in SKILLS))

    @classmethod
    def activity(c, n):
        Y = year()
        W, p = (420, 18) if n else (846, 32)
        o = [line(f"M{p} 20H{W - p}", c.INK, 4)]
        q, y = para(p, 60, f"{Y['total']:,} contributions in a year", "name", 30 if not n else 26, c.INK, W - 2 * p, 30)
        o.append(q)
        o.append(T(p, y, f"{Y['active']} active days. The busiest was {Y['topday']}, with {Y['top'][1]}.", "body", 17 if not n else 16, c.INK))
        up = 170 if not n else 140
        base = y + 30 + up
        m, N = max(v for _, v in Y["weeks"]) or 1, len(Y["weeks"])
        X = lambda i: p + i * (W - 2 * p) / (N - 1)
        pts = [(X(i), base - v / m * up) for i, (_, v) in enumerate(Y["weeks"])]
        d = "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in pts)
        area = d + f"L{W - p} {base}L{p} {base}Z"
        hatch = "".join(f"M{x} {base}v-{up + 4}" for x in [p + k * 3.2 for k in range(int((W - 2 * p) / 3.2))])
        o.append(f'<clipPath id="a"><path d="{area}"/></clipPath><g clip-path="url(#a)">' + line(hatch, c.BLUE, 1.5) + "</g>" + line(d, c.INK, 2.4, 'stroke-linejoin="round"'))
        o.append(line(f"M{p} {base}H{W - p}", c.INK, 1.5))
        bi = max(range(N), key=lambda i: Y["weeks"][i][1])
        o.append(T(pts[bi][0] - 12, pts[bi][1] + 14, f"{m} in one week", "bold", 16, c.INK, "end"))
        last = -99
        seen = None
        for i, (dd, _) in enumerate(Y["weeks"]):
            e = dd + dt.timedelta(6)
            if e.month != seen:
                if seen and X(i) - last > (48 if n else 40) and X(i) < W - p - 20:
                    o.append(T(X(i), base + 20, f"{e:%b}", "body", 14, c.SOFT))
                    last = X(i)
                seen = e.month
        q, y = para(p, base + 46, f"Contributions per week. {langline(Y)} {Y['made']}.", "body", 14.5, c.SOFT, W - 2 * p, 18)
        o.append(q)
        H = round(y + 6)
        return R.document(W, H, c.shell(W, H) + "".join(o), "A year of contributions", f"{Y['total']} contributions.")

    @classmethod
    def shelf(c, n):
        W, p = (420, 18) if n else (846, 32)
        o = [line(f"M{p} 20H{W - p}", c.INK, 4), T(p, 60, "Honors and appointments", "name", 30 if not n else 25, c.INK)]
        marks = MARKS
        if n:
            y = 84
            for m, (a, b, d) in zip(marks, SHELF):
                o += [circle(p + 27, y + 25, 26, c.BLUE), circle(p + 27, y + 25, 22, "none", f'stroke="{c.BG}" stroke-width="1.2"'), T(p + 27, y + 31, m, "name", fit(m, "name", 17, 40), c.BG, "middle"),
                      T(p + 66, y + 18, a, "bold", 18.5, c.INK), T(p + 66, y + 39, f"{b}, {d}", "body", 15, c.SOFT)]
                y += 66
            H = y
        else:
            w = (W - 2 * p) / len(SHELF)
            for i, (m, (a, b, d)) in enumerate(zip(marks, SHELF)):
                x = p + w * (i + .5)
                o += [circle(x, 120, 36, c.BLUE), circle(x, 120, 31, "none", f'stroke="{c.BG}" stroke-width="1.4"'), T(x, 128, m, "name", fit(m, "name", 23, 54), c.BG, "middle"),
                      T(x, 182, a, "bold", 15.5, c.INK, "middle")]
                q, y = para(x, 203, b, "body", 14.5, c.SOFT, w - 14, 18, "middle")
                o += [q, T(x, y, d, "body", 14.5, c.SOFT, "middle")]
            H = 258
        return R.document(W, H, c.shell(W, H) + "".join(o), "Credentials", "; ".join(", ".join(s) for s in SHELF))

    @classmethod
    def card(c, i, p):
        room = 310
        o = [c.shell(R.CW, R.CH), line(f"M22 12H{R.CW - 22}", c.INK, 4), T(22, 45, p["name"], "name", fit(p["name"], "name", 26, room), c.INK),
             T(22, 68, p["tagline"], "body", fit(p["tagline"], "body", 16, room), c.SOFT), R.arrow(R.CW - 38, 27, 14, c.BLUE),
             R.chart(p["chart"], c.INK, c.BG, "#dfe3f4"), R.facts(p, c.INK)]
        return R.document(R.CW, R.CH, "".join(o), p["name"], f'{p["tagline"]}. {p["fact"]}.')

    @classmethod
    def button(c, label, primary):
        w = round(R.width(label, "bold", 17) + 34)
        return R.document(w, 42, rect(0, 0, w, 42, 0, c.BLUE if primary else c.INK) + T(w / 2, 27, label, "bold", 17, "#fff", "middle"), label, label)


# ============================================================= 4 starchart

class starchart:
    faces = dict(body="alegreya-sans-500", bold="alegreya-sans-700", name="marcellus-400", mono="alegreya-sans-500")
    scale = dict(body=1.07, bold=1.07, mono=1.12)
    BG, DISC, RULE, INK, SOFT, GOLD = "#1b2150", "#232b66", "#5d68b4", "#f2f3ff", "#b9c0ec", "#ffdf8e"
    FIG = [  # project, label offset, stars (x, y, size), edges; coordinates on a unit disc
        (0, (0, .14), [(-.62, -.42, 3), (-.42, -.52, 2.2), (-.24, -.42, 3), (-.43, -.33, 4.2)], [(0, 1), (1, 2), (2, 3), (3, 0)]),
        (1, (0, .15), [(.12, -.72, 2), (.24, -.6, 2.4), (.36, -.5, 3.6), (.5, -.66, 2.4), (.64, -.8 + .22, 2)], [(0, 1), (1, 2), (2, 3), (3, 4)]),
        (2, (.0, .16), [(-.12, -.12, 4.4), (.1, -.22, 2.4), (.26, -.06, 3), (.12, .1, 2.4), (-.1, .08, 2.8)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]),
        (3, (.02, .14), [(.5, .0, 3.4), (.7, -.08, 2.2), (.76, .12, 2.6), (.6, .22, 2.2)], [(0, 1), (1, 2), (2, 3), (3, 0)]),
        (4, (0, .14), [(-.74, .12, 2.2), (-.6, .22, 3), (-.46, .12, 2.2), (-.34, .24, 3.4)], [(0, 1), (1, 2), (2, 3)]),
        (5, (0, .17), [(.1, .5, 4.2), (-.06, .4, 2), (-.08, .58, 2), (.1, .36, 2), (.27, .41, 2), (.28, .59, 2), (.1, .66, 2)], [(0, i) for i in range(1, 7)])]

    @classmethod
    def star(c, x, y, r, fill=None):
        k = r * .28
        return f'<path d="M{x:.1f} {y - r * 1.9:.1f}L{x + k:.1f} {y - k:.1f}L{x + r * 1.9:.1f} {y:.1f}L{x + k:.1f} {y + k:.1f}L{x:.1f} {y + r * 1.9:.1f}L{x - k:.1f} {y + k:.1f}L{x - r * 1.9:.1f} {y:.1f}L{x - k:.1f} {y - k:.1f}Z" fill="{fill or c.GOLD}"/>'

    @classmethod
    def shell(c, w, h):
        return rect(0, 0, w, h, 18, c.BG)

    @classmethod
    def disc(c, cx, cy, r, lab):
        rnd = random.Random(NAME)
        o = [circle(cx, cy, r, c.DISC, f'stroke="{c.GOLD}" stroke-width="1.6"'), circle(cx, cy, r - 9, "none", f'stroke="{c.RULE}" stroke-width="1"')]
        for f in (.33, .66):
            o.append(circle(cx, cy, r * f, "none", f'stroke="{c.RULE}" stroke-width=".8" stroke-dasharray="2 5"'))
        for a in range(0, 360, 5):
            t = math.radians(a)
            q = r - (9 if a % 30 else 16)
            o.append(line(f"M{cx + r * math.cos(t):.1f} {cy + r * math.sin(t):.1f}L{cx + q * math.cos(t):.1f} {cy + q * math.sin(t):.1f}", c.GOLD if a % 30 == 0 else c.RULE, 1))
        for _ in range(170):
            a, q = rnd.random() * 6.283, math.sqrt(rnd.random()) * (r - 16)
            cl = ' class="tw" style="animation-delay:-%.1fs"' % (rnd.random() * 5) if rnd.random() < .22 else ""
            o.append(circle(cx + q * math.cos(a), cy + q * math.sin(a), rnd.choice([.7, .8, 1, 1.5]), c.INK, f'opacity=".7"{cl}'))
        for k, (ox, oy), st, ed in c.FIG[:len(PROJECTS)]:
            name = PROJECTS[k]["name"]
            P = [(cx + x * r, cy + y * r) for x, y, _ in st]
            o.append(line("".join(f"M{P[a][0]:.1f} {P[a][1]:.1f}L{P[b][0]:.1f} {P[b][1]:.1f}" for a, b in ed), c.SOFT, 1.3))
            o += [c.star(x, y, s[2] * (1.15 if r > 190 else .95)) for (x, y), s in zip(P, st)]
            mx, my = sum(x for x, _ in P) / len(P), max(y for _, y in P)
            o.append(T(mx + ox * r, my + oy * r * .66 + 4, name, "bold", fit(name, "bold", lab, r * .5), c.INK, "middle"))
        return "".join(o)

    CSS = "@keyframes tw{50%{opacity:.12}}.tw{animation:tw 4s ease-in-out infinite}"

    @classmethod
    def hero(c, n):
        if n:
            W, H = 420, 640
            o = [T(W / 2, 54, NAME, "name", fit(NAME, "name", 34, 380), c.INK, "middle"), T(W / 2, 82, ROLE, "body", fit(ROLE, "body", 17, 370), c.GOLD, "middle"),
                 c.disc(W / 2, 296, 192, 14.5)]
            q, y = para(W / 2, 524, PITCH, "body", 17.5, c.INK, 370, 23, "middle")
            q2, _ = para(W / 2, y + 8, f"{C['now']} {C['status']}.", "body", 16, c.SOFT, 370, 21, "middle")
            o += [q, q2]
        else:
            W, H = 846, 480
            first, _, rest = NAME.rpartition(" ")
            two = [first, rest] if first else [rest]
            big = min(fit(w, "name", 54, 320) for w in two)
            o = [*(T(40, 206 - 56 * (len(two) - 1 - k), w, "name", big, c.INK) for k, w in enumerate(two)), T(41, 242, ROLE, "body", fit(ROLE, "body", 19, 320), c.GOLD)]
            q, y = para(41, 284, PITCH, "body", 18.5, c.INK, 320, 25)
            q2, _ = para(41, y + 10, f"{C['now']} {C['status']}.", "body", 17, c.SOFT, 320, 23)
            o += [q, q2, c.disc(604, 240, 212, 16)]
        return R.document(W, H, c.shell(W, H) + "".join(o), NAME, PITCH + " A star chart with my projects drawn as constellations.", c.CSS)

    @classmethod
    def skills(c, n):
        W, p = (420, 24) if n else (846, 40)
        o = [T(p, 52, "Instruments aboard", "name", 30 if not n else 26, c.INK)]
        if n:
            y = 92
            for a, b in SKILLS:
                o += [c.star(p + 6, y - 5, 4), T(p + 22, y, a, "bold", 18, c.GOLD)]
                q, y = para(p + 22, y + 24, ", ".join(b), "body", 17, c.INK, W - 2 * p - 22, 22)
                o.append(q)
                y += 16
            H = round(y - 4)
        else:
            w = (W - 2 * p) / 3
            for i, (a, b) in enumerate(SKILLS):
                x = p + i * w
                o.append(T(x, 96, a, "bold", 19, c.GOLD))
                two = len(b) > 5
                half = math.ceil(len(b) / 2) if two else len(b)
                for j, s in enumerate(b):
                    xx, yy = x + (w * .47 if j >= half else 0), 126 + (j % half) * 27
                    o += [c.star(xx + 6, yy - 5, 3), T(xx + 20, yy, s, "body", fit(s, "body", 17.5, (w * .47 if two else w) - 28), c.INK)]
            rows = max(math.ceil(len(b) / 2) if len(b) > 5 else len(b) for _, b in SKILLS)
            H = 127 + 27 * rows
        return R.document(W, H, c.shell(W, H) + "".join(o), "Tools", "; ".join(f"{a}: {', '.join(b)}" for a, b in SKILLS))

    @classmethod
    def activity(c, n):
        Y = year()
        W, H = (420, 618) if n else (846, 440)
        cx, cy, r0, L = (210, 340, 62, 104) if n else (604, 220, 66, 122)
        N, m = len(Y["days"]), math.sqrt(Y["top"][1]) or 1
        o = [circle(cx, cy, r0, c.GOLD), circle(cx, cy, r0 + L + 4, "none", f'stroke="{c.RULE}" stroke-width="1"')]
        ang = lambda i: -math.pi / 2 + 2 * math.pi * i / N
        for i, (d, v) in enumerate(Y["days"]):
            a = ang(i)
            q = r0 + 5 + (math.sqrt(v) / m * (L - 6) if v else 2)
            col = R.mix("#8f9be6", c.GOLD, min(1, math.sqrt(v) / m * 1.6)) if v else c.RULE
            o.append(line(f"M{cx + (r0 + 4) * math.cos(a):.1f} {cy + (r0 + 4) * math.sin(a):.1f}L{cx + q * math.cos(a):.1f} {cy + q * math.sin(a):.1f}", col, 2 if v else 1, 'stroke-linecap="round"'))
        for i, s in months(Y["days"]):
            a = ang(i)
            q = r0 + L + 19
            o.append(T(cx + q * math.cos(a), cy + q * math.sin(a) + 5, s, "body", 14, c.SOFT, "middle"))
        o += [T(cx, cy + 4, f"{Y['total']:,}", "name", 36, c.BG, "middle"), T(cx, cy + 25, "contributions", "bold", 14.5, c.BG, "middle")]
        facts = f"{Y['active']} active days. Brightest on {Y['topday']}, with {Y['top'][1]}."
        note = f"One ray per day, length on a square-root scale. {langline(Y)} {Y['made']}."
        if n:
            o.append(T(24, 52, "One year, one orbit", "name", 26, c.INK))
            q, y = para(24, 84, facts, "body", 17, c.GOLD, 372, 22)
            q2, _ = para(24, 556, note, "body", 14, c.SOFT, 372, 18)
        else:
            o.append(T(40, 120, "One year, one orbit", "name", 34, c.INK))
            q, y = para(40, 160, facts, "body", 19, c.GOLD, 300, 26)
            q2, _ = para(40, y + 14, note, "body", 15.5, c.SOFT, 300, 21)
        o += [q, q2]
        return R.document(W, H, c.shell(W, H) + "".join(o), "A year of contributions as rays around a sun", f"{Y['total']} contributions.")

    @classmethod
    def shelf(c, n):
        W, p = (420, 24) if n else (846, 40)
        o = [T(p, 52, "Bearings taken", "name", 30 if not n else 26, c.INK)]
        k = len(SHELF)
        if n:
            o.append(line(f"M{p + 24} 100V{100 + 74 * (k - 1)}", c.RULE, 1.5, 'stroke-dasharray="2 5"'))
        else:
            o.append(line(f"M{p + 70} 122H{W - p - 70}", c.RULE, 1.5, 'stroke-dasharray="2 5"'))
        for i, (a, b, d) in enumerate(SHELF):
            x, y = (p + 24, 100 + 74 * i) if n else (p + (W - 2 * p) / k * (i + .5), 122)
            r = 22 if n else 32
            f = (i + 1) / k       # a moon that waxes as the years go on
            o.append(circle(x, y, r, c.DISC, f'stroke="{c.GOLD}" stroke-width="1.5"'))
            rx = abs(1 - 2 * f) * r
            o.append(f'<path d="M{x} {y - r}A{r} {r} 0 0 1 {x} {y + r}A{rx:.1f} {r} 0 0 {1 if f > .5 else 0} {x} {y - r}Z" fill="{c.GOLD}"/>')
            if n:
                o += [T(x + 40, y - 3, a, "bold", 18.5, c.INK), T(x + 40, y + 18, f"{b}, {d}", "body", 15.5, c.SOFT)]
            else:
                o += [T(x, 186, a, "bold", 16.5, c.INK, "middle")]
                q, yy = para(x, 207, b, "body", 15, c.SOFT, 148, 18, "middle")
                o += [q, T(x, yy, d, "body", 15, c.GOLD, "middle")]
        H = 100 + 74 * k - 26 if n else 264
        return R.document(W, H, c.shell(W, H) + "".join(o), "Credentials", "; ".join(", ".join(s) for s in SHELF))

    @classmethod
    def card(c, i, p):
        room = 310
        o = [c.shell(R.CW, R.CH), rect(8, 8, R.CW - 16, R.CH - 16, 12, "none", f'stroke="{c.RULE}" stroke-width="1.2"'),
             T(22, 43, p["name"], "name", fit(p["name"], "name", 26, room), c.GOLD), T(22, 67, p["tagline"], "body", fit(p["tagline"], "body", 16, room), c.SOFT),
             R.arrow(R.CW - 40, 26, 14, c.GOLD), R.chart(p["chart"], c.INK, c.BG, "#39438c"), R.facts(p, c.INK)]
        return R.document(R.CW, R.CH, "".join(o), p["name"], f'{p["tagline"]}. {p["fact"]}.')

    @classmethod
    def button(c, label, primary):
        w = round(R.width(label, "bold", 17) + 38)
        return R.document(w, 42, rect(.75, .75, w - 1.5, 40.5, 20, c.GOLD if primary else c.BG) + T(w / 2, 27, label, "bold", 17, c.BG if primary else c.INK, "middle"), label, label)


# ================================================================= 5 pixel

class pixel:
    faces = dict(body="vt323-400", bold="jersey-15-400", name="press-start-2p-400", mono="vt323-400")
    scale = dict(name=.66, mono=1.3, body=1.22, bold=1.2)
    NAVY, INK, SOFT, GOLD, RED, MINT, SLOT = "#232a6b", "#ffffff", "#c3cbf7", "#ffd23f", "#ff6f7d", "#5fe3a9", "#39429a"
    LOOK = C["pixel"]
    COL = {"H": LOOK["hair"], "S": LOOK["skin"], "E": "#1b1330", "J": LOOK["jacket"], "W": "#f4f4ff", "L": "#c9d2e8", "G": "#8fa0c4", "C": "#5fe3a9", "R": "#ff6f7d", "D": "#8a5a34", "B": "#5d3a20", "Y": "#ffd23f", "K": "#26314f"}
    HERO = ["....HHHHHH....", "...HHHHHHHH...", "..HHHHHHHHHH..", "..HHSSSSSSHH..", "..HSSSSSSSSH..", "..SEEESSEEES..", "..SEWESSEWES..", "..SSSSSSSSSS..",
             "...SSSRRSSS...", "....SSSSSS....", "...JJJWWJJJ...", "..JJJJWWJJJJ..", ".JJJJJWWJJJJJ.", ".JJJJJWWJJJJJ.", ".SSJJJWWJJJSS.", "...KKKKKKKK...", "...KKK..KKK...", "...KKK..KKK...", "...BBB..BBB..."]
    BOT = [".....Y......", ".....L......", "..LLLLLLLL..", ".LKKKKKKKKL.", ".LKCCKKCCKL.", ".LKCCKKCCKL.", ".LKKKKKKKKL.", "..LLLLLLLL..", "....GGGG....", ".LLLLLLLLLL.", "L.LLRRLLLL.L", "L.LLLLLLLL.L", "..LLLLLLLL..", "...GG..GG...", "...GG..GG...", "..KKK..KKK.."]

    @classmethod
    def sprite(c, rows, x, y, s):
        o = []
        for j, row in enumerate(rows):
            i = 0
            while i < len(row):
                k = i
                while k < len(row) and row[k] == row[i]:
                    k += 1
                if row[i] != ".":
                    o.append(f'<path d="M{x + i * s:g} {y + j * s:g}h{(k - i) * s:g}v{s:g}h-{(k - i) * s:g}z" fill="{c.COL[row[i]]}"/>')
                i = k
        return f'<g shape-rendering="crispEdges">{"".join(o)}</g>'

    @classmethod
    def box(c, x, y, w, h, fill, edge="#ffffff", s=4):
        step = lambda g: f"M{x + g + s} {y + g}H{x + w - g - s}v{s}h{s}V{y + h - g - s}h-{s}v{s}H{x + g + s}v-{s}h-{s}V{y + g + s}h{s}z"
        return f'<path d="{step(0)}" fill="{edge}" shape-rendering="crispEdges"/><path d="{step(s)}" fill="{fill}" shape-rendering="crispEdges"/>'

    @classmethod
    def hero(c, n):
        W, H, sc = (420, 500, 250) if n else (846, 456, 270)
        o = [f'<clipPath id="r">{rect(0, 0, W, H, 8)}</clipPath><g clip-path="url(#r)">', rect(0, 0, W, H, 0, c.NAVY)]
        for i, col in enumerate(["#4ba3ee", "#64b5f5", "#83c8fa", "#a6dbfd", "#c9ecff"]):
            o.append(rect(0, sc / 5 * i, W, sc / 5 + 1, 0, col))
        sx, lvl = W - (90 if n else 150), f"Level: {C['role']}"
        o.append(f'<g shape-rendering="crispEdges"><path d="M{sx} {92 if n else 40}h40v8h8v40h-8v8h-40v-8h-8v-40h8z" fill="{c.GOLD}"/></g>')
        cloud = lambda x, y: f'<path d="M{x} {y}h16v-8h16v-8h32v8h16v8h16v16h-96z" fill="#fff" shape-rendering="crispEdges"/>'
        o.append(f'<g class="cl">{cloud(60, 150 if n else 130)}{cloud(W * .55, 190 if n else 120)}</g>')
        g = 8
        hills = lambda col, base, amp, f, ph: "".join(f'<path d="M{x} {sc}V{base - round((math.sin(x / f + ph) + math.sin(x / f * 2.3 + ph)) * amp / g) * g}h{g + .5}V{sc}z" fill="{col}"/>' for x in range(0, W, g))
        o.append('<g shape-rendering="crispEdges">' + hills("#6cc58a", sc - 70, 16, 95, 1) + hills("#3fa56c", sc - 42, 11, 60, 4) + rect(0, sc - 26, W, 26, 0, "#2f7d4f") + rect(0, sc - 26, W, 6, 0, "#57c27c") + "</g>")
        s = 5 if n else 6
        px = 40 if n else 90
        o.append(c.sprite(c.HERO, px, sc - 20 - len(c.HERO) * s, s))
        o.append(f'<g class="bob">{c.sprite(c.BOT, px + (100 if n else 130), sc - 20 - len(c.BOT) * s, s)}</g>')
        # seven gates in the distance
        for i in range(7):
            x = (W - 196 if n else 430) + i * (26 if n else 52)
            hh = 40 if n else 64
            o.append(f'<g shape-rendering="crispEdges">{rect(x, sc - 22 - hh, 5 if n else 8, hh, 0, "#5d3a20")}{rect(x + (13 if n else 28), sc - 22 - hh, 5 if n else 8, hh, 0, "#5d3a20")}{rect(x - 3, sc - 26 - hh, 24 if n else 42, 8 if n else 12, 0, c.RED)}</g>')
        o.append(T(18 if n else 30, 46 if n else 58, NAME, "name", fit(NAME, "name", 25 if n else 35, 290 if n else 620), c.NAVY))
        o.append(T(18 if n else 30, 70 if n else 84, lvl, "bold", fit(lvl, "bold", 18 if n else 20, 290 if n else 600), c.NAVY))
        by = sc + 10
        o.append(c.box(12, by, W - 24, H - by - 12, c.NAVY))
        lines = [f"Hi, I'm {C['nickname']}. {PITCH}", C["now"], C["status"] + "."]
        y = by + 38
        for i, s_ in enumerate(lines):
            q, y2 = para(44 if n else 50, y, s_, "body", 18 if n else 19, c.INK, W - (76 if n else 100), 23 if n else 24)
            o.append(f'<g class="in" style="animation-delay:{.3 + i * 1.1:.1f}s">{q}<path d="M{28 if n else 32} {y - 12}h4v4h4v4h-4v4h-4z" fill="{c.GOLD}"/></g>')
            y = y2 + 11
        o.append(f'<path class="pulse" d="M{W - 48} {H - 38}h16v4h-4v4h-4v4h-0v-4h-4v-4h-4z" fill="{c.GOLD}"/></g>')
        css = ("@keyframes in{from{opacity:0}}.in{animation:in .4s steps(3) both}@keyframes bob{50%{transform:translateY(-6px)}}.bob{animation:bob 1.2s steps(2) infinite}"
               "@keyframes pulse{50%{opacity:0}}.pulse{animation:pulse 1s steps(1) infinite}@keyframes cl{from{transform:translateX(-30px)}to{transform:translateX(60px)}}.cl{animation:cl 24s steps(45) infinite alternate}")
        return R.document(W, H, "".join(o), NAME, " ".join(lines), css)

    @classmethod
    def shell(c, w, h):
        return c.box(0, 0, w, h, c.NAVY, c.SLOT)

    @classmethod
    def skills(c, n):
        W, p, cols = (420, 26, 4) if n else (846, 32, 8)
        items = [s for _, b in SKILLS for s in b]
        o = [T(p, 48, "Inventory", "name", 24 if not n else 22, c.GOLD)]
        step = (W - 2 * p) / cols
        for i, s in enumerate(items):
            x, y = p + step * (i % cols + .5), 72 + (i // cols) * 98
            o.append(c.box(x - 30, y, 60, 60, "#f4f4ff", c.SLOT))
            icon = R.ICON_BY_NAME.get("".join(k for k in s.lower() if k.isalnum() or k in "+#"))
            if icon:
                ic = R.ICONS[icon]
                col = "#1c3c3c" if icon.startswith("lang") else "#" + ic["hex"]
                o.append(f'<path transform="translate({x - 15:.1f} {y + 15}) scale(1.25)" d="{ic["d"]}" fill="{col}"/>')
            else:
                o.append(T(x, y + 36, s[:5], "bold", fit(s[:5], "bold", 18, 44), c.NAVY, "middle"))
            o.append(T(x, y + 79, s, "body", fit(s, "body", 14.5, step - 8), c.INK, "middle"))
        H = 72 + math.ceil(len(items) / cols) * 98 + 14
        return R.document(W, H, c.shell(W, H) + "".join(o), "Tools", ", ".join(items))

    @classmethod
    def activity(c, n):
        Y = year()
        W, p = (420, 26) if n else (846, 32)
        base, up = 300 if not n else 290, 176 if not n else 150
        o = [T(p, 48, "One-year skyline", "name", 24 if not n else 19, c.GOLD), T(p, 78, f"{Y['total']:,} contributions, {Y['active']} active days", "body", 18 if not n else 17, c.INK)]
        wk = Y["weeks"]
        m, N = math.sqrt(max(v for _, v in wk)) or 1, len(wk)
        step = (W - 2 * p) / N
        rnd = random.Random(7)
        for i, (d, v) in enumerate(wk):
            h = round(math.sqrt(v) / m * up / 4) * 4
            x = p + i * step
            if not v:
                o.append(rect(x, base - 4, step * .9, 4, 0, "#2f7d4f"))
                continue
            col = [c.RED, "#6f8cff", c.MINT, "#ffa552"][i % 4]
            o.append(rect(x, base - h, step * .92, h, 0, col))
            if not n:
                for yy in range(int(base - h + 6), base - 5, 10):
                    for k in (.18, .56):
                        if rnd.random() < .75:
                            o.append(rect(x + step * k, yy, step * .2, 4, 0, "#fff3b0"))
        b = max(range(N), key=lambda i: wk[i][1])
        bx = p + (b + .46) * step
        o.append(line(f"M{bx:.1f} {base - up}v-22", c.INK, 3) + f'<path class="flag" d="M{bx + 1:.1f} {base - up - 22}h20v12h-20z" fill="{c.GOLD}"/>')
        o.append(T(bx - 10, base - up - 8, f"best week: {wk[b][1]}", "bold", 17, c.GOLD, "end"))
        o.append(rect(p, base, W - 2 * p, 6, 0, "#57c27c"))
        last, seen = -99, None
        for i, (d, _) in enumerate(wk):
            e = d + dt.timedelta(6)
            x = p + i * step
            if e.month != seen:
                if seen and x - last > (48 if n else 38):
                    o.append(T(x, base + 26, f"{e:%b}", "body", 14.5, c.SOFT))
                    last = x
                seen = e.month
        q, y = para(p, base + 54, f"One tower per week, square-root scale. {langline(Y)} {Y['made']}.", "body", 15, c.SOFT, W - 2 * p, 19)
        o.append(q)
        H = round(y + 12)
        return R.document(W, H, c.shell(W, H) + "".join(o), "A year of contributions as a pixel skyline", f"{Y['total']} contributions.")

    CUP = ["YYYYYYYYYY", "YWYYYYYYYY", "YWYYYYYYYY", ".YWYYYYYY.", "..YYYYYY..", "...YYYY...", "....YY....", "....YY....", "..BBBBBB..", ".BBBBBBBB."]
    GEM = ["...CCCC...", "..CWCCCC..", ".CWCCCCCC.", "CCCCCCCCCC", "CCCCCCCCCC", ".CCCCCCCC.", "..CCCCCC..", "...CCCC...", "....CC....", ".........."]
    CAP = ["....RR....", "..RRRRRR..", "RRRRRRRRRR", "..RRRRRR.Y", "..KKKKKK.Y", "..KKKKKK.Y", "..KKKKKK..", "...KKKK...", "..........", ".........."]
    CUBE = ["....LL....", "..LLLLLL..", "LLLLLLLLLL", "GGLLLLLLKK", "GGGGLLKKKK", "GGGGGKKKKK", "GGGGGKKKKK", "GGGGGKKKKK", "..GGGKKK..", "....GK...."]

    @classmethod
    def shelf(c, n):
        W, p = (420, 26) if n else (846, 32)
        o = [T(p, 48, "Achievements unlocked", "name", 24 if not n else 16.5, c.GOLD)]
        art = [{"cup": c.CUP, "cap": c.CAP, "cubes": c.CUBE}.get(k.get("shape"), c.GEM) for k in C["credentials"][:5]]
        if n:
            y = 68
            for a, (h, b, d) in zip(art, SHELF):
                o += [rect(p, y, W - 2 * p, 64, 0, c.SLOT), c.sprite(a, p + 12, y + 12, 4), T(p + 64, y + 28, h, "bold", 19, c.INK), T(p + 64, y + 50, f"{b}, {d}", "body", 14.5, c.SOFT)]
                y += 72
            H = y + 12
        else:
            w = (W - 2 * p - 10 * (len(SHELF) - 1)) / len(SHELF)
            for i, (a, (h, b, d)) in enumerate(zip(art, SHELF)):
                x = p + i * (w + 10)
                o += [rect(x, 70, w, 182, 0, c.SLOT), c.sprite(a, x + w / 2 - 30, 84, 6)]
                q, y = para(x + w / 2, 168, h, "bold", 18, c.INK, w - 8, 19, "middle")
                q2, y = para(x + w / 2, y + 1, b, "body", 14.5, c.SOFT, w - 8, 17, "middle")
                o += [q, q2, T(x + w / 2, 244, d, "body", 14.5, c.GOLD, "middle")]
            H = 274
        return R.document(W, H, c.shell(W, H) + "".join(o), "Credentials", "; ".join(", ".join(s) for s in SHELF))

    @classmethod
    def card(c, i, p):
        room = 310
        col = [c.GOLD, c.MINT, "#ffa7b0", "#ffb066", "#8fd8ff", "#e9e36a"][i]
        o = [c.box(0, 0, R.CW, R.CH, col, c.NAVY, 5), T(22, 44, p["name"], "name", fit(p["name"], "name", 21, room), c.NAVY),
             T(22, 68, p["tagline"], "body", fit(p["tagline"], "body", 16.5, room), c.NAVY),
             f'<path d="M{R.CW - 42} 24h6v6h6v6h6v6h-6v6h-6v6h-6z" fill="{c.NAVY}" shape-rendering="crispEdges"/>',
             R.chart(p["chart"], c.NAVY, "#ffffff", "#ffffff"), R.facts(p, c.NAVY)]
        return R.document(R.CW, R.CH, "".join(o), p["name"], f'{p["tagline"]}. {p["fact"]}.')

    @classmethod
    def button(c, label, primary):
        w = round(R.width(label, "bold", 18) + 38)
        return R.document(w, 42, c.box(0, 0, w, 42, c.GOLD if primary else c.NAVY, c.NAVY if primary else c.SLOT) + T(w / 2, 27, label, "bold", 18, c.NAVY if primary else c.INK, "middle"), label, label)


DESIGNS = dict(transit=transit, trace=trace, frontpage=frontpage, starchart=starchart, pixel=pixel)


NAMES = ["chat", *DESIGNS]


def build(name, out, only=()):
    """Draw one design into `out`. Files are named <design>-<part>.svg."""
    want = lambda part: not only or part in only
    out.mkdir(parents=True, exist_ok=True)
    save = lambda stem, svg: (out / f"{name}-{stem}.svg").write_text(svg, "utf-8")
    SCALE.clear()
    if name == "chat":
        R.FACES = dict(R.CHAT_FACES)
        for part, draw in R.PANELS.items():
            if want(part):
                for theme in R.THEMES:
                    for n in (False, True):
                        save(f"{part}-{theme}{'-phone' if n else ''}", draw(theme, n))
        card = R.chat_card
    else:
        d = DESIGNS[name]
        R.FACES = dict(d.faces)
        SCALE.update(getattr(d, "scale", {}))
        for part in R.PANELS:
            if want(part):
                for n in (False, True):
                    save(f"{part}{'-phone' if n else ''}", getattr(d, part)(n))
        card = d.card
    if want("cards"):
        for i, p in enumerate(PROJECTS):
            save(f"card-{i + 1}", card(i, p))
    if want("links"):
        for i, l in enumerate(C["links"][:5]):
            if name == "chat":
                for theme in R.THEMES:
                    save(f"link-{i + 1}-{theme}", R.chat_button(l["label"], theme, i == 0))
            else:
                save(f"link-{i + 1}", d.button(l["label"], i == 0))
