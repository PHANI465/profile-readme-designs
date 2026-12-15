#!/usr/bin/env python3
"""Small still pictures of the six designs, for the picker on the profile."""
import re

import render as R

LOOKS = [("chat", "Chat", "hero-dark"), ("transit", "Transit map", "transit-hero"), ("trace", "Agent trace", "trace-hero"),
         ("frontpage", "Front page", "frontpage-hero"), ("starchart", "Star chart", "starchart-hero"), ("pixel", "Pixel quest", "pixel-hero")]
for key, label, hero in LOOKS:
    art = (R.ROOT / "assets" / f"{hero}.svg").read_text("utf-8")
    art = re.sub(r"<(title|desc) .*?</\1>|@keyframes [^{]+\{(?:[^{}]*\{[^}]*\})*\}|animation(?:-delay)?:[^;}\"]+;?", "", art)
    art = art.replace('role="img" aria-labelledby="t d"', 'x="0" y="0" preserveAspectRatio="xMinYMin slice"').replace("class=\"typing\"", 'opacity="0"').replace('class="climb', 'opacity="0" class="climb')
    art = re.sub(r'(<svg [^>]*?) width="\d+" height="\d+"', r'\1 width="846" height="480"', art, count=1)
    label_size = 88
    body = (f'<clipPath id="k"><rect width="846" height="480" rx="30"/></clipPath><g clip-path="url(#k)">{art}</g>')
    for theme, ink in (("dark", "#f0f3f6"), ("light", "#1f2328")):
        svg = R.document(846, 620, body + R.text(423, 585, label, "bold", label_size, ink, "middle"), label, f"The {label} design")
        (R.ROOT / "assets" / f"pick-{key}-{theme}.svg").write_text(svg, "utf-8")
