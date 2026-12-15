#!/usr/bin/env python3
"""Five alternative looks for the profile, built on the same facts as render.py.

    python scripts/designs.py transit -o assets/        # every graphic of one design
    python scripts/designs.py transit activity -o out/  # only the live-data graphic
"""
import argparse
import datetime as dt
import json
import math
import random
from pathlib import Path

import render as R

ROOT = R.ROOT
for f in (R.FONTS / "more").glob("*.json"):
    R.GLYPHS[f.stem] = json.loads(f.read_text("utf-8"))
SCALE = {}
_text, _width = R.text, R.width
R.width = lambda s, face, size: _width(s, face, size * SCALE.get(face, 1))


def _place(x, y, s, face="body", size=16, fill="#000", anchor="start"):
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * R.width(s, face, size)
    return _text(x, y, s, face, size * SCALE.get(face, 1), fill)


R.text = _place
T = lambda *a, **k: R.text(*a, **k)
rect, wrap = R.rect, R.wrap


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
                langs=[(k, langs[k] / tot) for k in lead], made=f"{made:%b} {made.day}, {made.year}",
                topday=f"{top[0]:%b} {top[0].day}")


def months(days):
    """Index of the first day of every month in the window."""
    return [(i, f"{d:%b}") for i, (d, _) in enumerate(days) if d.day == 1]


def langline(y):
    return "Languages by bytes: " + ", ".join(f"{k} {f:.0%}" for k, f in y["langs"]) + "."


SKILLS = [("Models and evaluation", ["LangChain", "LangGraph", "PyTorch", "MCP", "RAGAS"]),
          ("Services and data", ["Python", "SQL", "FastAPI", "TypeScript", "React", "Next.js", "Go", "PostgreSQL", "Redis", "Pinecone"]),
          ("Cloud and delivery", ["AWS", "Azure", "Docker", "Kubernetes", "Terraform", "Bicep", "GitHub Actions"])]
SHELF = [("3rd place", "Social Bias Hackathon, ASU", "Oct 2024"), ("M.S. Data Science", "ASU, 3.90 GPA", "May 2026"),
         ("AI Practitioner", "AWS Certified", "Jun 2026"), ("Solutions Architect", "AWS Certified, Associate", "Jul 2026"),
         ("Visiting Researcher", "ASU, AI and blockchain", "Aug 2026")]
PITCH = "I build agents, evaluation pipelines and the data systems underneath them."
NAME = "Phaneendra Gavara"


def cards(frame, ink, inv, inv_text, pill):
    """Reuse the evidence drawings from render.py inside another frame."""
    keep, R.card, R.INK = (R.card, R.INK), frame, ink
    out = {}
    try:
        for name, draw in R.CARDS.items():
            s = draw()
            for a, b in (("#fff6cf", pill), ("#ffe9b0", inv_text), ("#e9fbe0", inv_text), ('fill="#fff"', f'fill="{pill}"')):
                s = s.replace(a, b)
            out[name] = s
    finally:
        R.card, R.INK = keep
    return out


# =============================================================== 1 transit

class transit:
    faces = dict(body="overpass-600", bold="overpass-800", name="overpass-800", mono="overpass-600")
    INK, BG, SOFT, RULE = "#14181f", "#ffffff", "#5b6470", "#d5dbe2"
    COL = dict(R="#f08a00", A="#e2383f", E="#1f6fd6", D="#13935a")
    of = {"VisionGuard": "E", "ASU LLM Eval": "E", "AgentForge Sentinel": "A", "AgentForge": "A", "Token Guru": "A", "InsightHub": "D"}

    @classmethod
    def shell(c, w, h):
        return rect(.75, .75, w - 1.5, h - 1.5, 10, c.BG, f'stroke="{c.RULE}" stroke-width="1.5"')

    @classmethod
    def badge(c, x, y, k, r=13):
        return circle(x, y, r, c.COL[k]) + T(x, y + r * .42, k, "bold", r * 1.2, c.INK if k == "R" else "#fff", "middle")

    LINES = [("R", [("B.Tech", "IIIT Bhubaneswar, 2024"), ("M.S.", "Arizona State, 2026"), ("Research", "ASU, since Aug 2026")]),
             ("A", [("AgentForge", "runs and limits agents"), ("Token Guru", "prices prompts"), ("Sentinel", "checks paperwork")]),
             ("E", [("ASU LLM Eval", "seven quality gates"), ("VisionGuard", "90.6% on 10 activities")]),
             ("D", [("InsightHub", "Azure analytics"), ("AWS certified", "architect and AI")])]

    @classmethod
    def hero(c, n):
        W = 420 if n else 846
        H = 640 if n else 560
        o = [c.shell(W, H), f'<path d="M0 10Q0 0 10 0H{W - 10}Q{W} 0 {W} 10V{84 if n else 92}H0Z" fill="{c.INK}"/>']
        o.append(T(20 if n else 32, 42 if n else 48, NAME, "name", 29 if n else 36, "#fff"))
        o.append(T(20 if n else 32, 66 if n else 75, "AI/LLM engineer, Tempe AZ", "body", 16, "#ffd23c"))
        if not n:
            o.append(T(W - 74, 56, "Open to AI/ML roles", "bold", 18, "#fff", "end"))
            o.append(circle(W - 46, 49, 16, "#ffd23c") + line(f"M{W - 54} 49h15m-6 -6l6 6l-6 6", c.INK, 3, 'stroke-linecap="round" stroke-linejoin="round"'))
        p, y = para(20 if n else 32, 112 if n else 124, PITCH, "body", 17 if not n else 16, c.INK, W - 40, 22)
        o.append(p)
        css = ""
        rows = [186, 276, 366, 456] if not n else [180, 268, 356, 444]
        for i, (k, stops) in enumerate(c.LINES):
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
                o.append(T(x, y - 17, a, "bold", 17 if not n else 15, c.INK))
                if n:
                    q, _ = para(x, y + 25, b, "body", 13, c.SOFT, (118 if x == 76 else 96) if len(stops) == 3 else 140, 15)
                    o.append(q)
                else:
                    o.append(T(x, y + 27, b, "body", 14, c.SOFT))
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
            o += [T(20, 545, "Your team", "name", 24, c.INK), T(20, 568, "next stop", "body", 16, c.SOFT),
                  T(20, 614, "Open to AI/ML roles", "bold", 17, c.INK)]
        else:
            o.append(rect(678, 286, 24, 70, 12, "#fff", f'stroke="{c.INK}" stroke-width="4"'))
            o.append(line("M708 321H760", c.INK, 6, 'stroke-dasharray="3 11" stroke-linecap="round"'))
            o.append(circle(776, 321, 11, "#ffd23c", f'stroke="{c.INK}" stroke-width="4"'))
            o += [T(814, 396, "Your team", "name", 25, c.INK, "end"), T(814, 418, "next stop", "body", 16, c.SOFT, "end")]
            x = 46
            for k, s in (("R", "Education and research"), ("A", "Agents and LLM tools"), ("E", "Evaluation and ML"), ("D", "Data and cloud")):
                o += [c.badge(x, 522, k, 11), T(x + 18, 527, s, "body", 14.5, c.INK)]
                x += 18 + R.width(s, "body", 14.5) + 34
        return R.document(W, H, "".join(o), NAME, "A transit map of my work. " + " ".join(f"{a}: {b}." for _, st in c.LINES for a, b in st), css)

    @classmethod
    def skills(c, n):
        W = 420 if n else 846
        ks, o = "AED", []
        ks = ["E", "A", "D"]
        if n:
            o.append(T(20, 40, "Stops on every line", "name", 23, c.INK))
            cols = [(40, SKILLS[0], "E", 92), (40, SKILLS[2], "D", 300), (252, SKILLS[1], "A", 92)]
            H = 560
            for x, (name, items), k, y in cols:
                o.append(line(f"M{x} {y}V{y + 26 * len(items) + 8}", c.COL[k], 8, 'stroke-linecap="round"') + c.badge(x, y - 8, k, 14))
                o.append(T(x + 24, y - 3, name, "bold", 14.5, c.INK))
                for i, s in enumerate(items):
                    yy = y + 28 + i * 26
                    o += [line(f"M{x} {yy}h12", c.COL[k], 6), T(x + 24, yy + 5, s, "body", 15.5, c.INK)]
            H = 518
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
                    o.append(line(f"M{x} {y}v{-13 if up else 13}", c.COL[k], 7) + T(x, y - 20 if up else y + 31, s, "body", 16, c.INK, "middle"))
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
            col = c.COL["A"] if i == best else c.COL["E"]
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
        ks = ["A", "R", "D", "D", "R"]
        if n:
            for i, (a, b, d) in enumerate(SHELF):
                fg = c.INK if ks[i] == "R" else "#fff"
                y = 66 + i * 76
                o += [rect(p, y, 380, 64, 8, c.COL[ks[i]]), circle(p + 290, y, 8, "#fff"), circle(p + 290, y + 64, 8, "#fff"),
                      line(f"M{p + 290} {y + 13}v40", fg, 2, 'stroke-dasharray="3 5"'), T(p + 16, y + 28, a, "bold", 18, fg),
                      T(p + 16, y + 49, b, "body", 14.5, fg), T(p + 335, y + 29, d[:3], "bold", 17, fg, "middle"), T(p + 335, y + 49, d[4:], "body", 15, fg, "middle")]
            H = 456
        else:
            w = (W - 2 * p - 4 * 12) / 5
            for i, (a, b, d) in enumerate(SHELF):
                fg = c.INK if ks[i] == "R" else "#fff"
                x = p + i * (w + 12)
                o += [rect(x, 66, w, 150, 8, c.COL[ks[i]]), circle(x, 172, 8, "#fff"), circle(x + w, 172, 8, "#fff"),
                      line(f"M{x + 12} 172h{w - 24}", fg, 2, 'stroke-dasharray="3 5"')]
                q, y = para(x + 13, 94, a, "bold", 17, fg, w - 22, 20)
                q2, _ = para(x + 13, y + 2, b, "body", 13.5, fg, w - 22, 16)
                o += [q, q2, T(x + 13, 202, d, "bold", 16, fg)]
            H = 244
        return R.document(W, H, c.shell(W, H) + "".join(o), "Credentials", "; ".join(", ".join(s) for s in SHELF))

    @classmethod
    def frame(c, title, kicker, colors, art, desc, css=""):
        k = c.of[title]
        o = [c.shell(R.CW, R.CH), f'<path d="M0 10Q0 0 10 0H{R.CW - 10}Q{R.CW} 0 {R.CW} 10V72H0Z" fill="{c.COL[k]}"/>',
             T(22, 34, title, "name", 24, "#fff"), T(22, 57, kicker, "body", 15.5, "#fff"), R.arrow(R.CW - 40, 22, 15, "#fff"), art]
        return R.document(R.CW, R.CH, "".join(o), title, desc, css)

    cards = classmethod(lambda c: cards(c.frame, c.INK, None, "#fff", "#e6ebf1"))

    @classmethod
    def button(c, label, primary):
        w = round(R.width(label, "bold", 16.5) + 34)
        return R.document(w, 42, rect(1, 1, w - 2, 40, 6, "#ffd23c" if primary else c.INK) + T(w / 2, 27, label, "bold", 16.5, c.INK if primary else "#fff", "middle"), label, label)


# ================================================================= 2 trace

class trace:
    faces = dict(body="ibm-plex-sans-500", bold="ibm-plex-sans-700", name="ibm-plex-sans-700", mono="ibm-plex-mono-500")
    BG, PANEL, RULE, INK, SOFT = "#0f2a36", "#17394a", "#2b5266", "#f0f6f7", "#9fbac4"
    CORAL, SKY, SAND, MINT = "#ff8a75", "#78cdf5", "#f4d58d", "#86e3c0"
    PC = {"VisionGuard": MINT, "ASU LLM Eval": SKY, "AgentForge": CORAL, "Sentinel": "#ffc2b5", "InsightHub": SAND, "Token Guru": "#d9c8ff"}
    SPANS = [("industrial-copilot", "2026-04-11", "2026-12-10", "#9fbac4"), ("asu-llm-eval", "2026-05-28", "2026-12-10", SKY),
             ("insighthub", "2026-06-03", "2026-12-10", SAND), ("visiting researcher", "2026-08-01", None, INK),
             ("agentforge", "2026-08-10", "2026-10-20", CORAL), ("agentforge-sentinel", "2026-10-23", "2026-12-10", "#ffc2b5"),
             ("honest-learn", "2026-11-05", "2026-12-10", "#9fbac4"), ("visionguard", "2026-12-03", "2026-12-14", MINT)]

    @classmethod
    def shell(c, w, h):
        return rect(0, 0, w, h, 12, c.BG)

    @classmethod
    def hero(c, n):
        W, p = (420, 18) if n else (846, 32)
        o = [T(p, 50 if not n else 44, NAME, "name", 36 if not n else 30, c.INK)]
        o.append(T(p, 77 if not n else 69, "AI/LLM engineer, open to AI/ML roles, Tempe AZ", "body", 17 if not n else 15.5, c.MINT))
        q, y = para(p, 108 if not n else 98, PITCH, "body", 17 if not n else 16, c.INK, W - 2 * p, 22)
        o.append(q)
        y += 10
        x0, x1 = (p, W - p) if n else (214, W - p)
        a, b = dt.date(2026, 4, 1), dt.date(2026, 12, 31)
        X = lambda d: x0 + (d - a).days / (b - a).days * (x1 - x0)
        top = y + 24
        rowh = 44 if n else 33
        bottom = top + rowh * len(c.SPANS) + 6
        for m in range(4, 13):
            x = X(dt.date(2026, m, 1))
            o.append(line(f"M{x:.1f} {top - 12}V{bottom}", c.RULE, 1))
            if not n or m % 2 == 0:
                o.append(T(x + 5, top - 12, f"{dt.date(2026, m, 1):%b}", "mono", 12.5, c.SOFT))
        for i, (name, s, e, col) in enumerate(c.SPANS):
            yy = top + i * rowh + (22 if n else 4)
            xs, xe = X(dt.date.fromisoformat(s)), X(dt.date.fromisoformat(e)) if e else x1
            w = max(xe - xs, 9)
            if n:
                lx = min(xs, W - p - R.width(name, "mono", 13.5))
                o.append(T(lx, yy - 6, name, "mono", 13.5, c.INK))
            else:
                o.append(T(p, yy + 15, name, "mono", 14, c.INK))
            o.append(f'<g class="in" style="animation-delay:{.15 + i * .22:.2f}s;transform-origin:{xs:.0f}px 0">' + rect(xs, yy, w, 15 if n else 21, 4, col)
                     + ("" if e else line(f"M{xe - 12:.1f} {yy + 5}l6 5.5l-6 5.5", c.BG, 2.4)) + "</g>")
        y = bottom + 24
        note = "Each project bar runs from its first commit to its latest. Research began in August and is still running."
        q, y = para(p, y, note, "body", 14, c.SOFT, W - 2 * p, 18)
        o.append(q)
        H = round(y + 8)
        css = "@keyframes in{from{transform:scaleX(0)}}.in{animation:in .6s cubic-bezier(.2,.8,.2,1) both}"
        return R.document(W, H, c.shell(W, H) + "".join(o), NAME, PITCH + " " + note, css)

    USES = [("VisionGuard", "Python PyTorch FastAPI PostgreSQL Redis TypeScript Docker GitHub_Actions"), ("ASU LLM Eval", "Python LangChain RAGAS Pinecone GitHub_Actions"),
            ("AgentForge", "Python Go FastAPI PostgreSQL Redis TypeScript Docker Kubernetes Terraform AWS GitHub_Actions"),
            ("Sentinel", "Python FastAPI PostgreSQL TypeScript GitHub_Actions"), ("InsightHub", "Python SQL FastAPI TypeScript Azure Bicep Docker"),
            ("Token Guru", "TypeScript React")]
    NODES = "LangChain RAGAS Pinecone PyTorch Python SQL FastAPI PostgreSQL Redis TypeScript Go React Docker GitHub_Actions Kubernetes Terraform AWS Azure Bicep".split()

    @classmethod
    def skills(c, n):
        W, p = (420, 18) if n else (846, 32)
        pc = [c.PC[u] for u, _ in c.USES]
        o = [T(p, 42, "Which project uses what", "name", 24 if not n else 22, c.INK)]
        rh = 23
        y0 = 74
        H = y0 + rh * len(c.NODES) + 46
        lx, rx = (112, 288) if n else (210, 600)
        ys = {s: y0 + i * rh + 8 for i, s in enumerate(c.NODES)}
        span = rh * (len(c.NODES) - 1)
        for i, (name, uses) in enumerate(c.USES):
            y = y0 + 30 + i * (span - 44) / (len(c.USES) - 1)
            uses = uses.split()
            if "TypeScript" in uses and "React" not in uses:
                uses.append("React")
            if name == "ASU LLM Eval":
                uses.append("React")
            for u in uses:
                m = (lx + rx) / 2
                o.append(line(f"M{lx} {y:.0f}C{m} {y:.0f} {m} {ys[u]} {rx} {ys[u]}", pc[i], 1.8, 'stroke-opacity=".72"'))
            o += [circle(lx, y, 6, pc[i]), T(lx - 14, y + 5, name, "bold", 16.5 if not n else 14, c.INK, "end")]
        for s in c.NODES:
            o += [circle(rx, ys[s], 4, c.INK), T(rx + 13, ys[s] + 5, s.replace("_", " "), "mono", 14 if not n else 13, c.INK)]
        o.append(T(p, H - 18, "Also: LangGraph, MCP, Next.js in other projects", "body", 14, c.SOFT))
        return R.document(W, H, c.shell(W, H) + "".join(o), "Tools by project", "; ".join(f"{a}: {b.replace('_', ' ')}" for a, b in c.USES))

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
        for a, b, d in SHELF:
            o.append(rect(p, y, W - 2 * p, h - 6, 6, c.PANEL))
            live = a.startswith("Visiting")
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
    def frame(c, title, kicker, colors, art, desc, css=""):
        col = c.PC[title.replace("AgentForge Sentinel", "Sentinel")]
        o = [rect(0, 0, R.CW, R.CH, 12, c.BG), rect(22, 20, 10, 24, 3, col), T(42, 41, title, "name", 24, c.INK), T(22, 66, kicker, "body", 15.5, c.SOFT),
             R.arrow(R.CW - 40, 24, 14, col), art.replace(f'fill="{c.INK}" />', f'fill="{col}" />')]
        return R.document(R.CW, R.CH, "".join(o), title, desc, css)

    cards = classmethod(lambda c: cards(c.frame, c.INK, None, c.BG, c.PANEL))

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

    STORY = ["Phani Gavara, an AI/LLM engineer in Tempe, builds agents, evaluation pipelines and the data systems underneath them.",
             "The RAG pipeline faces seven quality gates on every push. If one fails, so does the build."]
    BRIEF = [("Agents on a budget", "AgentForge stops a run that overspends."), ("Paper trail", "Sentinel finds a $20 gap in an invoice."),
             ("On campus", "Researching AI for blockchain at Arizona State.")]

    @classmethod
    def hero(c, n):
        W, p = (420, 18) if n else (846, 32)
        o = []
        if n:
            o.append(T(W / 2, 28, "Tempe, Arizona. Open to AI/ML roles.", "body", 14.5, c.SOFT, "middle"))
        else:
            o += [T(p, 30, "Tempe, Arizona", "body", 15, c.SOFT), T(W / 2, 30, "AI and machine learning edition", "body", 15, c.SOFT, "middle"),
                  T(W - p, 30, "Open to AI/ML roles", "bold", 15, c.BLUE, "end")]
        size = (W - 2 * p) / R.width(NAME, "name", 1)
        o.append(line(f"M{p} 42H{W - p}", c.INK, 1))
        y = 42 + size * .98
        o.append(T(p, y, NAME, "name", size, c.INK))
        y += size * .34
        o.append(line(f"M{p} {y:.1f}H{W - p}", c.INK, 4) + line(f"M{p} {y + 5:.1f}H{W - p}", c.INK, 1))
        css = "@keyframes roll{0%,15%{transform:none}50%,65%{transform:translateY(-7px)}}.roll{animation:roll 2.4s ease-in-out infinite}"
        if n:
            q, y = para(p, y + 44, "Engineer builds AI that shows its work", "name", 32, c.INK, W - 2 * p, 36)
            o += [q, c.gates(p, y - 14, W - 2 * p, 230)]
            y += 236
            o.append(T(p, y, "Seven gates stand between a model and a release.", "body", 14, c.SOFT))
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
            o.append(T(W / 2, y, "Engineer builds AI that shows its work", "name", 41, c.INK, "middle"))
            y += 26
            t0 = y
            yy = t0 + 18
            for s in c.STORY:
                q, yy = para(p, yy, s, "body", 17, c.INK, 222, 22.5)
                o.append(q)
                yy += 10
            o += [c.gates(278, t0, 314, 262), T(278, t0 + 284, "Seven gates stand between a model and a release.", "body", 14, c.SOFT)]
            yy = t0 + 18
            for a, b in c.BRIEF:
                o.append(T(616, yy, a, "bold", 18, c.BLUE))
                q, yy = para(616, yy + 23, b, "body", 16.5, c.INK, 196, 21)
                o.append(q)
                yy += 4
                o.append(line(f"M616 {yy - 10}H{W - p}", c.INK, .8) if a != "On campus" else "")
                yy += 17
            H = round(t0 + 310)
        return R.document(W, H, c.shell(W, H) + "".join(o), NAME, "Engineer builds AI that shows its work. " + " ".join(c.STORY), css)

    @classmethod
    def skills(c, n):
        W, p = (420, 18) if n else (846, 32)
        o = [line(f"M{p} 20H{W - p}", c.INK, 4), T(p, 60, "Tools wanted, found and used", "name", 30 if not n else 24, c.INK)]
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
        marks = ["3rd", "3.90", "AI", "SA", "ASU"]
        if n:
            y = 84
            for m, (a, b, d) in zip(marks, SHELF):
                o += [circle(p + 27, y + 25, 26, c.BLUE), circle(p + 27, y + 25, 22, "none", f'stroke="{c.BG}" stroke-width="1.2"'), T(p + 27, y + 31, m, "name", 17, c.BG, "middle"),
                      T(p + 66, y + 18, a, "bold", 18.5, c.INK), T(p + 66, y + 39, f"{b}, {d}", "body", 15, c.SOFT)]
                y += 66
            H = y
        else:
            w = (W - 2 * p) / 5
            for i, (m, (a, b, d)) in enumerate(zip(marks, SHELF)):
                x = p + w * (i + .5)
                o += [circle(x, 120, 36, c.BLUE), circle(x, 120, 31, "none", f'stroke="{c.BG}" stroke-width="1.4"'), T(x, 128, m, "name", 23, c.BG, "middle"),
                      T(x, 182, a, "bold", 15.5, c.INK, "middle")]
                q, y = para(x, 203, b, "body", 14.5, c.SOFT, w - 14, 18, "middle")
                o += [q, T(x, y, d, "body", 14.5, c.SOFT, "middle")]
            H = 258
        return R.document(W, H, c.shell(W, H) + "".join(o), "Credentials", "; ".join(", ".join(s) for s in SHELF))

    @classmethod
    def frame(c, title, kicker, colors, art, desc, css=""):
        o = [c.shell(R.CW, R.CH), line(f"M22 12H{R.CW - 22}", c.INK, 4), T(22, 45, title, "name", 26, c.INK), T(22, 68, kicker, "body", 16, c.SOFT),
             R.arrow(R.CW - 38, 27, 14, c.BLUE), art]
        return R.document(R.CW, R.CH, "".join(o), title, desc, css)

    cards = classmethod(lambda c: cards(c.frame, c.INK, None, c.BG, "#dfe3f4"))

    @classmethod
    def button(c, label, primary):
        w = round(R.width(label, "bold", 17) + 34)
        return R.document(w, 42, rect(0, 0, w, 42, 0, c.BLUE if primary else c.INK) + T(w / 2, 27, label, "bold", 17, "#fff", "middle"), label, label)


# ============================================================= 4 starchart

class starchart:
    faces = dict(body="alegreya-sans-500", bold="alegreya-sans-700", name="marcellus-400", mono="alegreya-sans-500")
    scale = dict(body=1.07, bold=1.07, mono=1.12)
    BG, DISC, RULE, INK, SOFT, GOLD = "#1b2150", "#232b66", "#5d68b4", "#f2f3ff", "#b9c0ec", "#ffdf8e"
    FIG = [  # name, label offset, stars (x, y, size), edges; coordinates on a unit disc
        ("VisionGuard", (0, .14), [(-.62, -.42, 3), (-.42, -.52, 2.2), (-.24, -.42, 3), (-.43, -.33, 4.2)], [(0, 1), (1, 2), (2, 3), (3, 0)]),
        ("ASU LLM Eval", (0, .15), [(.12, -.72, 2), (.24, -.6, 2.4), (.36, -.5, 3.6), (.5, -.66, 2.4), (.64, -.8 + .22, 2)], [(0, 1), (1, 2), (2, 3), (3, 4)]),
        ("AgentForge", (.0, .16), [(-.12, -.12, 4.4), (.1, -.22, 2.4), (.26, -.06, 3), (.12, .1, 2.4), (-.1, .08, 2.8)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]),
        ("Sentinel", (.02, .14), [(.5, .0, 3.4), (.7, -.08, 2.2), (.76, .12, 2.6), (.6, .22, 2.2)], [(0, 1), (1, 2), (2, 3), (3, 0)]),
        ("Token Guru", (0, .14), [(-.74, .12, 2.2), (-.6, .22, 3), (-.46, .12, 2.2), (-.34, .24, 3.4)], [(0, 1), (1, 2), (2, 3)]),
        ("InsightHub", (0, .17), [(.1, .5, 4.2), (-.06, .4, 2), (-.08, .58, 2), (.1, .36, 2), (.27, .41, 2), (.28, .59, 2), (.1, .66, 2)], [(0, i) for i in range(1, 7)])]

    @classmethod
    def star(c, x, y, r, fill=None):
        k = r * .28
        return f'<path d="M{x:.1f} {y - r * 1.9:.1f}L{x + k:.1f} {y - k:.1f}L{x + r * 1.9:.1f} {y:.1f}L{x + k:.1f} {y + k:.1f}L{x:.1f} {y + r * 1.9:.1f}L{x - k:.1f} {y + k:.1f}L{x - r * 1.9:.1f} {y:.1f}L{x - k:.1f} {y - k:.1f}Z" fill="{fill or c.GOLD}"/>'

    @classmethod
    def shell(c, w, h):
        return rect(0, 0, w, h, 18, c.BG)

    @classmethod
    def disc(c, cx, cy, r, lab):
        rnd = random.Random(465)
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
        for name, (ox, oy), st, ed in c.FIG:
            P = [(cx + x * r, cy + y * r) for x, y, _ in st]
            o.append(line("".join(f"M{P[a][0]:.1f} {P[a][1]:.1f}L{P[b][0]:.1f} {P[b][1]:.1f}" for a, b in ed), c.SOFT, 1.3))
            o += [c.star(x, y, s[2] * (1.15 if r > 190 else .95)) for (x, y), s in zip(P, st)]
            mx, my = sum(x for x, _ in P) / len(P), max(y for _, y in P)
            o.append(T(mx + ox * r, my + oy * r * .66 + 4, name, "bold", lab, c.INK, "middle"))
        return "".join(o)

    CSS = "@keyframes tw{50%{opacity:.12}}.tw{animation:tw 4s ease-in-out infinite}"

    @classmethod
    def hero(c, n):
        if n:
            W, H = 420, 640
            o = [T(W / 2, 54, NAME, "name", 34, c.INK, "middle"), T(W / 2, 82, "AI/LLM engineer, Tempe AZ", "body", 17, c.GOLD, "middle"),
                 c.disc(W / 2, 296, 192, 14.5)]
            q, y = para(W / 2, 524, PITCH, "body", 17.5, c.INK, 370, 23, "middle")
            q2, _ = para(W / 2, y + 8, "Researching AI for blockchain at Arizona State. Open to AI/ML roles.", "body", 16, c.SOFT, 370, 21, "middle")
            o += [q, q2]
        else:
            W, H = 846, 480
            o = [T(40, 150, "Phaneendra", "name", 54, c.INK), T(40, 206, "Gavara", "name", 54, c.INK), T(41, 242, "AI/LLM engineer, Tempe AZ", "body", 19, c.GOLD)]
            q, y = para(41, 284, PITCH, "body", 18.5, c.INK, 320, 25)
            q2, _ = para(41, y + 10, "Researching AI for blockchain at Arizona State. Open to AI/ML roles.", "body", 17, c.SOFT, 320, 23)
            o += [q, q2, c.disc(604, 240, 212, 16)]
        return R.document(W, H, c.shell(W, H) + "".join(o), NAME, PITCH + " A star chart with six projects drawn as constellations.", c.CSS)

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
                    o += [c.star(xx + 6, yy - 5, 3), T(xx + 20, yy, s, "body", 17.5, c.INK)]
            H = 262
        return R.document(W, H, c.shell(W, H) + "".join(o), "Tools", "; ".join(f"{a}: {', '.join(b)}" for a, b in SKILLS))

    @classmethod
    def activity(c, n):
        Y = year()
        W, H = (420, 600) if n else (846, 440)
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
    def frame(c, title, kicker, colors, art, desc, css=""):
        o = [c.shell(R.CW, R.CH), rect(8, 8, R.CW - 16, R.CH - 16, 12, "none", f'stroke="{c.RULE}" stroke-width="1.2"'),
             T(22, 43, title, "name", 26, c.GOLD), T(22, 67, kicker, "body", 16, c.SOFT), R.arrow(R.CW - 40, 26, 14, c.GOLD), art]
        return R.document(R.CW, R.CH, "".join(o), title, desc, css)

    cards = classmethod(lambda c: cards(c.frame, c.INK, None, c.BG, "#39438c"))

    @classmethod
    def button(c, label, primary):
        w = round(R.width(label, "bold", 17) + 38)
        return R.document(w, 42, rect(.75, .75, w - 1.5, 40.5, 20, c.GOLD if primary else c.BG) + T(w / 2, 27, label, "bold", 17, c.BG if primary else c.INK, "middle"), label, label)


# ================================================================= 5 pixel

class pixel:
    faces = dict(body="vt323-400", bold="jersey-15-400", name="press-start-2p-400", mono="vt323-400")
    scale = dict(name=.66, mono=1.3, body=1.22, bold=1.2)
    NAVY, INK, SOFT, GOLD, RED, MINT, SLOT = "#232a6b", "#ffffff", "#c3cbf7", "#ffd23f", "#ff6f7d", "#5fe3a9", "#39429a"
    COL = {"H": "#2b1b17", "S": "#c98a5e", "E": "#1b1330", "J": "#3b4a8f", "W": "#f4f4ff", "L": "#c9d2e8", "G": "#8fa0c4", "C": "#5fe3a9", "R": "#ff6f7d", "D": "#8a5a34", "B": "#5d3a20", "Y": "#ffd23f", "K": "#26314f"}
    PHANI = ["....HHHHHH....", "...HHHHHHHH...", "..HHHHHHHHHH..", "..HHSSSSSSHH..", "..HSSSSSSSSH..", "..SEEESSEEES..", "..SEWESSEWES..", "..SSSSSSSSSS..",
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
        sx = W - (90 if n else 150)
        o.append(f'<g shape-rendering="crispEdges"><path d="M{sx} {92 if n else 40}h40v8h8v40h-8v8h-40v-8h-8v-40h8z" fill="{c.GOLD}"/></g>')
        cloud = lambda x, y: f'<path d="M{x} {y}h16v-8h16v-8h32v8h16v8h16v16h-96z" fill="#fff" shape-rendering="crispEdges"/>'
        o.append(f'<g class="cl">{cloud(60, 150 if n else 130)}{cloud(W * .55, 190 if n else 120)}</g>')
        g = 8
        hills = lambda col, base, amp, f, ph: "".join(f'<path d="M{x} {sc}V{base - round((math.sin(x / f + ph) + math.sin(x / f * 2.3 + ph)) * amp / g) * g}h{g + .5}V{sc}z" fill="{col}"/>' for x in range(0, W, g))
        o.append('<g shape-rendering="crispEdges">' + hills("#6cc58a", sc - 70, 16, 95, 1) + hills("#3fa56c", sc - 42, 11, 60, 4) + rect(0, sc - 26, W, 26, 0, "#2f7d4f") + rect(0, sc - 26, W, 6, 0, "#57c27c") + "</g>")
        s = 5 if n else 6
        px = 40 if n else 90
        o.append(c.sprite(c.PHANI, px, sc - 20 - len(c.PHANI) * s, s))
        o.append(f'<g class="bob">{c.sprite(c.BOT, px + (100 if n else 130), sc - 20 - len(c.BOT) * s, s)}</g>')
        # a desk of seven gates in the distance, one per quality check
        for i in range(7):
            x = (W - 196 if n else 430) + i * (26 if n else 52)
            hh = 40 if n else 64
            o.append(f'<g shape-rendering="crispEdges">{rect(x, sc - 22 - hh, 5 if n else 8, hh, 0, "#5d3a20")}{rect(x + (13 if n else 28), sc - 22 - hh, 5 if n else 8, hh, 0, "#5d3a20")}{rect(x - 3, sc - 26 - hh, 24 if n else 42, 8 if n else 12, 0, c.RED)}</g>')
        o.append(T(18 if n else 30, 46 if n else 58, NAME, "name", 25 if n else 35, c.NAVY))
        o.append(T(18 if n else 30, 70 if n else 84, "Level: AI/LLM engineer", "bold", 18 if n else 20, c.NAVY))
        by = sc + 10
        o.append(c.box(12, by, W - 24, H - by - 12, c.NAVY))
        lines = ["Hi, I'm Phani. " + PITCH, "Seven quality gates guard my RAG pipeline. Miss one and the build fails.", "I research AI for blockchain at Arizona State, and I'm open to AI/ML roles."]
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

    ICON = dict(LangChain="langchain", LangGraph="langgraph", PyTorch="pytorch", MCP="modelcontextprotocol", Python="python", FastAPI="fastapi", TypeScript="typescript",
                React="react", Go="go", PostgreSQL="postgresql", Redis="redis", Docker="docker", Kubernetes="kubernetes", Terraform="terraform")
    ICON.update({"Next.js": "nextdotjs", "GitHub Actions": "githubactions"})

    @classmethod
    def skills(c, n):
        W, p, cols = (420, 26, 4) if n else (846, 32, 8)
        items = [s for _, b in SKILLS for s in b]
        o = [T(p, 48, "Inventory", "name", 24 if not n else 22, c.GOLD)]
        step = (W - 2 * p) / cols
        for i, s in enumerate(items):
            x, y = p + step * (i % cols + .5), 72 + (i // cols) * 98
            o.append(c.box(x - 30, y, 60, 60, "#f4f4ff", c.SLOT))
            if s in c.ICON:
                ic = R.ICONS[c.ICON[s]]
                col = "#1c3c3c" if s.startswith("Lang") else "#" + ic["hex"]
                o.append(f'<path transform="translate({x - 15:.1f} {y + 15}) scale(1.25)" d="{ic["d"]}" fill="{col}"/>')
            else:
                o.append(T(x, y + 36, {"Pinecone": "Pine"}.get(s, s[:5]), "bold", 15 if len(s) > 4 else 18, c.NAVY, "middle"))
            o.append(T(x, y + 79, "Actions" if s.startswith("GitHub") else s, "body", 14.5, c.INK, "middle"))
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
        art = [c.CUP, c.CAP, c.GEM, c.GEM, c.CUBE]
        if n:
            y = 68
            for a, (h, b, d) in zip(art, SHELF):
                o += [rect(p, y, W - 2 * p, 64, 0, c.SLOT), c.sprite(a, p + 12, y + 12, 4), T(p + 64, y + 28, h, "bold", 19, c.INK), T(p + 64, y + 50, f"{b}, {d}", "body", 14.5, c.SOFT)]
                y += 72
            H = y + 12
        else:
            w = (W - 2 * p - 40) / 5
            for i, (a, (h, b, d)) in enumerate(zip(art, SHELF)):
                x = p + i * (w + 10)
                o += [rect(x, 70, w, 182, 0, c.SLOT), c.sprite(a, x + w / 2 - 30, 84, 6)]
                q, y = para(x + w / 2, 168, h, "bold", 18, c.INK, w - 8, 19, "middle")
                q2, y = para(x + w / 2, y + 1, b, "body", 14.5, c.SOFT, w - 8, 17, "middle")
                o += [q, q2, T(x + w / 2, 244, d, "body", 14.5, c.GOLD, "middle")]
            H = 274
        return R.document(W, H, c.shell(W, H) + "".join(o), "Credentials", "; ".join(", ".join(s) for s in SHELF))

    @classmethod
    def frame(c, title, kicker, colors, art, desc, css=""):
        col = {"VisionGuard": c.GOLD, "ASU LLM Eval": c.MINT, "AgentForge Sentinel": "#ffa7b0", "AgentForge": "#ffb066", "Token Guru": "#8fd8ff", "InsightHub": "#e9e36a"}[title]
        o = [c.box(0, 0, R.CW, R.CH, col, c.NAVY, 5), T(22, 44, title, "name", 21 if len(title) < 14 else 19, c.NAVY), T(22, 68, kicker, "body", 16.5, c.NAVY),
             f'<path d="M{R.CW - 42} 24h6v6h6v6h6v6h-6v6h-6v6h-6z" fill="{c.NAVY}" shape-rendering="crispEdges"/>', art]
        return R.document(R.CW, R.CH, "".join(o), title, desc, css)

    cards = classmethod(lambda c: cards(c.frame, c.NAVY, None, "#ffffff", "#ffffff"))

    @classmethod
    def button(c, label, primary):
        w = round(R.width(label, "bold", 18) + 38)
        return R.document(w, 42, c.box(0, 0, w, 42, c.GOLD if primary else c.NAVY, c.NAVY if primary else c.SLOT) + T(w / 2, 27, label, "bold", 18, c.NAVY if primary else c.INK, "middle"), label, label)


DESIGNS = dict(transit=transit, trace=trace, frontpage=frontpage, starchart=starchart, pixel=pixel)


def build(name, out, only=()):
    d = DESIGNS[name]
    R.FACES = dict(d.faces)
    SCALE.clear()
    SCALE.update(getattr(d, "scale", {}))
    out.mkdir(parents=True, exist_ok=True)
    for part in ("hero", "skills", "activity", "shelf"):
        if not only or part in only:
            for n in (False, True):
                (out / f"{name}-{part}{'-phone' if n else ''}.svg").write_text(getattr(d, part)(n), "utf-8")
    if not only or "cards" in only:
        for k, s in d.cards().items():
            (out / f"{name}-{k}.svg").write_text(s, "utf-8")
    if not only or "buttons" in only:
        for k, (label, primary) in R.BUTTONS.items():
            (out / f"{name}-link-{k}.svg").write_text(d.button(label, primary), "utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("design", choices=[*DESIGNS, "all"])
    ap.add_argument("only", nargs="*")
    ap.add_argument("-o", "--out", default=str(ROOT / "assets"))
    a = ap.parse_args()
    for k in (DESIGNS if a.design == "all" else [a.design]):
        build(k, Path(a.out), a.only)
