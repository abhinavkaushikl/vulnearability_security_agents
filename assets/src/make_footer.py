#!/usr/bin/env python3
"""Footer banner: the same pipeline at a smaller scale with a one-line tagline,
matching make_banner.py's palette/typography. Run `python3 make_footer.py` to
regenerate footer-dark.svg / footer-light.svg."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgtext import Font, GlyphSheet
from make_banner import DARK, LIGHT, FONT_FILES, _num, doc_icon

W, H = 1200, 220
SCALE = 0.5

# source coordinates (same geometry language as the banner, smaller canvas)
URL = (70, 118)
LOAD = (170, 118)
PLAN = (270, 118)
COLLECT = (380, 118)
LANE_X0, LANE_X1 = 470, 760
EVAL_Y = 66
PERF_Y = 150
AGG = (850, 118)
OUT = (950, 118)


def build(p, mode):
    gs = GlyphSheet()
    fonts = {k: Font(v, f"f-{mode}-{k}") for k, v in FONT_FILES.items()}

    parts = [
        f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'role="img" aria-label="Website Security and Performance Assessment System footer">'
    ]
    parts.append(
        f'<defs><linearGradient id="{mode}-fv" x1="0" y1="0" x2="0.1" y2="1">'
        f'<stop offset="0" stop-color="{p["bg1"]}"/><stop offset="1" stop-color="{p["bg0"]}"/></linearGradient></defs>'
    )
    parts.append(f'<rect width="{W}" height="{H}" fill="url(#{mode}-fv)"/>')
    parts.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="none" stroke="{p["line"]}"/>')

    base = [
        f"M {URL[0]+7} {URL[1]} H {LOAD[0]-7}",
        f"M {LOAD[0]+7} {LOAD[1]} H {PLAN[0]-10}",
        f"M {PLAN[0]+10} {PLAN[1]} H {COLLECT[0]-7}",
        f"M {COLLECT[0]+7} {COLLECT[1]} L {LANE_X0} {EVAL_Y}",
        f"M {COLLECT[0]+7} {COLLECT[1]} L {LANE_X0} {PERF_Y}",
        f"M {LANE_X0} {EVAL_Y} H {LANE_X1}",
        f"M {LANE_X0} {PERF_Y} H {LANE_X1}",
        f"M {LANE_X1} {EVAL_Y} L {AGG[0]-9} {AGG[1]}",
        f"M {LANE_X1} {PERF_Y} L {AGG[0]-9} {AGG[1]}",
        f"M {AGG[0]+9} {AGG[1]} H {OUT[0]-7}",
    ]
    parts.append(f'<path d="{" ".join(base)}" fill="none" stroke="{p["phos_dk"]}" stroke-width="1.6" opacity="0.85"/>')

    for pt, r in ((URL, 3.4), (LOAD, 3.2), (COLLECT, 3.6), (AGG, 3.2)):
        parts.append(f'<circle cx="{pt[0]}" cy="{pt[1]}" r="{r}" fill="{p["node_fill"]}" stroke="{p["phos"]}" stroke-width="1.2"/>')
    sv = 9
    parts.append(
        f'<g transform="translate({PLAN[0]} {PLAN[1]}) rotate(45)">'
        f'<rect x="{-sv}" y="{-sv}" width="{2*sv}" height="{2*sv}" rx="2.5" fill="{p["node_fill"]}" stroke="{p["phos"]}" stroke-width="1.2"/>'
        f"</g>"
    )
    parts.append(doc_icon(OUT[0], OUT[1], p, scale=0.55, kind="out"))

    # mini coverage bar on the evaluate lane
    bar_w, bar_h = 70, 5
    bar_x = (LANE_X0 + LANE_X1) / 2 - bar_w / 2
    bar_y = EVAL_Y - 13
    tiers = [("P", 25, p["phos"], 1), ("P/M", 17, p["phos_dk"], 1), ("M", 96, p["ash_dim"], 0.6), ("No", 6, p["ash_dim"], 0.6)]
    xcur = bar_x
    seg_parts = []
    for _, n, c, op in tiers:
        seg_w = bar_w * n / 144
        seg_parts.append(f'<rect x="{_num(xcur)}" y="{_num(bar_y)}" width="{_num(seg_w)}" height="{bar_h}" fill="{c}" opacity="{op}"/>')
        xcur += seg_w
    parts.append(f'<rect x="{_num(bar_x)}" y="{_num(bar_y)}" width="{bar_w}" height="{bar_h}" rx="1.5" fill="none" stroke="{p["line"]}"/>')
    parts.append("".join(seg_parts))

    # 4 tiny performance bars
    heights = [8, 6, 4, 2.5]
    span = LANE_X1 - LANE_X0
    base_y = PERF_Y + 14
    for i, h in enumerate(heights):
        bx = LANE_X0 + span * (i + 0.5) / 4
        parts.append(f'<rect x="{_num(bx-2.5)}" y="{_num(base_y-h)}" width="5" height="{h}" rx="1" fill="{p["phos_dk"]}"/>')

    # tagline + wordmark
    tag, _ = gs.text(
        fonts["display_400"],
        "144 controls loaded, evaluated honestly — coverage reported, never a fabricated score",
        13,
        W / 2,
        H - 34,
        anchor="middle",
        attrs=f'fill="{p["sub"]}"',
    )
    parts.append(tag)
    name, _ = gs.text(
        fonts["mono_500"], "Website Security & Performance Assessment System", 11, W / 2, H - 14,
        anchor="middle", attrs=f'fill="{p["muted"]}"',
    )
    parts.append(name)

    parts.insert(1, f"<defs>{gs.defs_xml()}</defs>")
    parts.append("</svg>")
    return "".join(parts)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(out, exist_ok=True)
    for mode, p in (("dark", DARK), ("light", LIGHT)):
        svg = build(p, mode)
        with open(os.path.join(out, f"footer-{mode}.svg"), "w") as f:
            f.write(svg)
        print(f"wrote footer-{mode}.svg ({len(svg)} bytes)")
