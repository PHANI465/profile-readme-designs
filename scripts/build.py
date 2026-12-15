#!/usr/bin/env python3
"""Turn profile.json into a finished profile README.

    python3 scripts/build.py                 # draw your design, write README.md
    python3 scripts/build.py --design pixel  # try another one
    python3 scripts/build.py --examples      # redraw the gallery in examples/

Design by Phaneendra Gavara (github.com/PHANI465), CC BY 4.0. See LICENSE.
"""
import argparse
import shutil
import sys
from html import escape
from pathlib import Path

import designs as D
import render as R

C, ROOT = R.C, R.ROOT
CREDIT = ('<p align="center"><sub>Design by <a href="https://github.com/PHANI465/profile-readme-designs">Phaneendra Gavara</a></sub></p>\n'
          f"<!-- {R.MARK} -->")


def check():
    need = ["name", "nickname", "role", "location", "status", "pitch", "now", "about", "links", "chat", "projects", "skills", "credentials", "transit", "frontpage", "pixel"]
    missing = [k for k in need if not C.get(k)]
    if missing:
        sys.exit("profile.json is missing: " + ", ".join(missing))
    if C.get("design") not in D.NAMES:
        sys.exit(f"\"design\" must be one of: {', '.join(D.NAMES)}")
    if len(C["skills"]) != 3:
        sys.exit("profile.json needs exactly three skill groups")


def picture(design, part, alt, base):
    alt = escape(alt, quote=True)
    if design == "chat":
        return (f'<picture>\n  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="{base}chat-{part}-dark-phone.svg">\n'
                f'  <source media="(max-width: 600px)" srcset="{base}chat-{part}-light-phone.svg">\n'
                f'  <source media="(prefers-color-scheme: dark)" srcset="{base}chat-{part}-dark.svg">\n'
                f'  <img src="{base}chat-{part}-light.svg" width="846" alt="{alt}">\n</picture>')
    return (f'<picture>\n  <source media="(max-width: 600px)" srcset="{base}{design}-{part}-phone.svg">\n'
            f'  <img src="{base}{design}-{part}.svg" width="846" alt="{alt}">\n</picture>')


def readme(design, base):
    links = C["links"][:5]
    projects = C["projects"][:6]
    out = ['<div align="center">\n', "<p>", f'<a href="{escape(links[0]["url"], quote=True)}">',
           picture(design, "hero", f"{C['name']}, {C['role']}, {C['location']}. {C['pitch']} {C['now']} {C['status']}.", base), "</a>", "</p>\n", "<p>"]
    for i, l in enumerate(links, 1):
        url, label = escape(l["url"], quote=True), escape(l["label"], quote=True)
        if design == "chat":
            img = f'<picture><source media="(prefers-color-scheme: dark)" srcset="{base}chat-link-{i}-dark.svg"><img src="{base}chat-link-{i}-light.svg" alt="{label}"></picture>'
        else:
            img = f'<img src="{base}{design}-link-{i}.svg" alt="{label}">'
        out.append(f'<a href="{url}">{img}</a>')
    out += ["</p>\n", "</div>\n", C["about"] + "\n", "## Projects\n", '<div align="center">\n']
    for i, p in enumerate(projects, 1):
        alt = escape(f"{p['name']}: {p['tagline']}. {p['fact']}.", quote=True)
        out.append(f'<a href="{escape(p["url"], quote=True)}"><img src="{base}{design}-card-{i}.svg" width="410" alt="{alt}"></a>')
    out.append("\n</div>\n")
    for p in projects:
        more = " · ".join(f"[{m['label']}]({m['url']})" for m in p.get("more", []))
        out.append(f"- **{p['name']}** {p['summary']} {more}".rstrip())
    tools = ". ".join(f"{g['group']}: {', '.join(g['tools'])}" for g in C["skills"])
    shelf = ". ".join(f"{c['title']}, {c['where']}, {c['when']}" for c in C["credentials"][:5])
    for title, part, alt in (("Tools", "skills", tools + "."),
                             ("The past year", "activity", "My GitHub contributions over the past year, drawn from GitHub's own data, with the top languages in my public repositories."),
                             ("Credentials", "shelf", shelf + ".")):
        out += [f"\n## {title}\n", "<p>", picture(design, part, alt, base), "</p>"]
    out += ["", C.get("closing", ""), "", CREDIT, ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--design", choices=D.NAMES)
    ap.add_argument("--examples", action="store_true")
    a = ap.parse_args()
    if a.design:
        C["design"] = a.design
    check()
    if a.examples:
        shutil.rmtree(ROOT / "examples", ignore_errors=True)
        for name in D.NAMES:
            D.build(name, ROOT / "examples" / "assets")
            (ROOT / "examples" / f"{name}.md").write_text("[Back to all designs](../README.md)\n\n" + readme(name, "assets/"), "utf-8")
        return
    for old in (ROOT / "assets").glob("*.svg"):
        if old.name.split("-")[0] in D.NAMES:
            old.unlink()
    D.build(C["design"], ROOT / "assets")
    (ROOT / "README.md").write_text(readme(C["design"], "assets/"), "utf-8")
    print(f"Wrote README.md with the {C['design']} design.")


if __name__ == "__main__":
    main()
