#!/usr/bin/env python3
"""Builds banner-dark.svg / banner-light.svg for the Website Security &
Performance Assessment System README.

Depicts the real pipeline (CLAUDE.md §3): LOAD_RULES -> PLAN -> COLLECT_EVIDENCE,
which forks into EVALUATE (144 controls, parallel, zero traffic) and PERFORMANCE
(network profiles, strictly in series, because they share one uplink) and
converges into AGGREGATE/PERSIST. The EVALUATE lane's bar is the pack's own
automation-tier split (25 P / 17 P-M / 96 M / 6 No) from the README's own
honest-headline chart, not an invented decoration.

Palette matches web/app/globals.css: a near-black "void", warm bone text, one
amber "phosphor" accent (the agent's own light), and the anomaly red reserved
for a block/unknown signal, exactly as that file uses it.

Edit EVAL_TIERS / PROFILES below and run `python3 make_banner.py` (optionally
with an output dir argument) to regenerate.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgtext import Font, GlyphSheet

W, H = 1200, 320

FS = os.environ.get(
    "FONTSOURCE_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "node_modules", "@fontsource"),
)

FONT_FILES = {
    "display_700": f"{FS}/ibm-plex-sans/files/ibm-plex-sans-latin-700-normal.woff2",
    "display_500": f"{FS}/ibm-plex-sans/files/ibm-plex-sans-latin-500-normal.woff2",
    "display_400": f"{FS}/ibm-plex-sans/files/ibm-plex-sans-latin-400-normal.woff2",
    "mono_500": f"{FS}/ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2",
    "mono_400": f"{FS}/ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2",
}

# the pack's own Auto? split (README's "honest headline" chart), 144 total
EVAL_TIERS = [("P", 25), ("P/M", 17), ("M", 96), ("No", 6)]
PROFILES = ["fast", "4g", "3g", "slow"]  # heights fall off in this order

URL = (76, 178)
LOAD = (206, 178)
PLAN = (340, 178)
COLLECT = (480, 178)
LANE_X0, LANE_X1 = 640, 900
EVAL_Y = 108
PERF_Y = 234
AGG = (1000, 178)
OUT = (1128, 178)

DARK = dict(
    bg0="#050506", bg1="#0a0a0d", bg2="#0c0c0f",
    grid="rgba(139,139,147,0.05)",
    title="#edeae3", sub="#8b8b93", muted="#55555e",
    phos="#ffb000", phos_dk="#7a5400", phos_dim="rgba(255,176,0,0.28)",
    anomaly="#ff2d55",
    ash="#8b8b93", ash_dim="#3a3a42",
    node_fill="#0c0c0f", node_stroke="rgba(237,234,227,0.18)",
    line="rgba(139,139,147,0.18)",
)
LIGHT = dict(
    bg0="#f3f1ec", bg1="#ecece6", bg2="#e4e2da",
    grid="rgba(20,20,20,0.05)",
    title="#171612", sub="#5b584f", muted="#8d897d",
    phos="#9a6400", phos_dk="#c99a3e", phos_dim="rgba(154,100,0,0.22)",
    anomaly="#c4123f",
    ash="#716d61", ash_dim="#cfcabb",
    node_fill="#ffffff", node_stroke="rgba(20,20,20,0.16)",
    line="rgba(20,20,20,0.14)",
)

T = 9.2
T_URL = 0.3
T_LOAD = 0.9
T_PLAN = 1.6
T_COLLECT = 2.3
T_EVAL = 2.9          # evaluate lane: instant/parallel
T_PERF_START = 2.3
T_PERF_END = 5.6       # performance lane: 4 sequential steps
T_CONVERGE = 6.4
T_OUT = 7.0
T_HOLD = 8.3
T_FADE = 8.9


def pct(t):
    return f"{(t / T) * 100:.2f}%"


def _num(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def doc_icon(x, y, p, scale=1.0, kind="in"):
    w, h = 32 * scale, 40 * scale
    x0, y0 = x - w / 2, y - h / 2
    fold = 9 * scale
    path = (
        f"M {_num(x0)} {_num(y0)} H {_num(x0+w-fold)} L {_num(x0+w)} {_num(y0+fold)} "
        f"V {_num(y0+h)} H {_num(x0)} Z"
    )
    out = [
        f'<path d="{path}" fill="{p["node_fill"]}" stroke="{p["node_stroke"]}" stroke-width="1.4"/>',
        f'<path d="M {_num(x0+w-fold)} {_num(y0)} L {_num(x0+w-fold)} {_num(y0+fold)} L {_num(x0+w)} {_num(y0+fold)} Z" fill="{p["line"]}"/>',
    ]
    lw = w * 0.56
    for i, dy in enumerate((0.40, 0.56, 0.72)):
        yy = y0 + h * dy
        ww = lw if i < 2 else lw * 0.6
        out.append(
            f'<line x1="{_num(x0+w*0.22)}" y1="{_num(yy)}" x2="{_num(x0+w*0.22+ww)}" y2="{_num(yy)}" '
            f'stroke="{p["muted"]}" stroke-width="1.8" stroke-linecap="round"/>'
        )
    if kind == "out":
        cx, cy = x, y + h * 0.02
        out.append(f'<circle cx="{_num(cx)}" cy="{_num(cy)}" r="{_num(8.5*scale)}" fill="none" stroke="{p["phos"]}" stroke-width="2"/>')
        out.append(
            f'<path d="M {_num(cx-3.6*scale)} {_num(cy)} L {_num(cx-0.8*scale)} {_num(cy+2.8*scale)} L {_num(cx+4*scale)} {_num(cy-3.6*scale)}" '
            f'fill="none" stroke="{p["phos"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    return "".join(out)


def build(p, mode):
    gs = GlyphSheet()
    fonts = {k: Font(v, f"{mode}-{k}") for k, v in FONT_FILES.items()}
    kf_blocks = []

    parts = [
        f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'role="img" aria-labelledby="t d">'
        f'<title id="t">Website Security &amp; Performance Assessment System</title>'
        f'<desc id="d">A target URL is loaded against the rule pack and planned, evidence is collected once, '
        f"then evaluated across 144 controls in parallel with zero further traffic while performance is measured "
        f"across network profiles strictly in series, converging into a coverage report.</desc>"
    ]
    parts.append("<defs>")
    parts.append(
        f'<linearGradient id="{mode}-bgv" x1="0" y1="0" x2="0.1" y2="1">'
        f'<stop offset="0" stop-color="{p["bg1"]}"/><stop offset="1" stop-color="{p["bg0"]}"/></linearGradient>'
    )
    parts.append(
        f'<radialGradient id="{mode}-glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{p["phos"]}" stop-opacity="0.6"/>'
        f'<stop offset="1" stop-color="{p["phos"]}" stop-opacity="0"/></radialGradient>'
    )
    parts.append("</defs>")

    # ---------------- background ----------------
    parts.append(f'<rect width="{W}" height="{H}" fill="url(#{mode}-bgv)"/>')
    # faint scanlines -- a CRT/phosphor cue, very subtle
    scan = []
    for gy in range(0, H, 4):
        scan.append(f'<line x1="0" y1="{gy}" x2="{W}" y2="{gy}" stroke="{p["grid"]}" stroke-width="1"/>')
    parts.append(f'<g>{"".join(scan)}</g>')
    parts.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{p["line"]}"/>')

    # ---------------- title ----------------
    title_g, _ = gs.text(fonts["display_700"], "Security & Performance Assessment", 27, 44, 46, attrs=f'fill="{p["title"]}"')
    parts.append(title_g)
    sub_g, _ = gs.text(
        fonts["display_400"],
        "144 controls loaded, evaluated honestly — coverage reported, never a fabricated score",
        13.5,
        44,
        69,
        attrs=f'fill="{p["sub"]}"',
    )
    parts.append(sub_g)

    # ---------------- base (unlit) lines ----------------
    base = [
        f"M {URL[0]+20} {URL[1]} H {LOAD[0]-20}",
        f"M {LOAD[0]+20} {LOAD[1]} H {PLAN[0]-26}",
        f"M {PLAN[0]+26} {PLAN[1]} H {COLLECT[0]-18}",
        f"M {COLLECT[0]+18} {COLLECT[1]} L {LANE_X0} {EVAL_Y}",
        f"M {COLLECT[0]+18} {COLLECT[1]} L {LANE_X0} {PERF_Y}",
        f"M {LANE_X0} {EVAL_Y} H {LANE_X1}",
        f"M {LANE_X0} {PERF_Y} H {LANE_X1}",
        f"M {LANE_X1} {EVAL_Y} L {AGG[0]-24} {AGG[1]}",
        f"M {LANE_X1} {PERF_Y} L {AGG[0]-24} {AGG[1]}",
        f"M {AGG[0]+24} {AGG[1]} H {OUT[0]-18}",
    ]
    parts.append(f'<path d="{" ".join(base)}" fill="none" stroke="{p["line"]}" stroke-width="2"/>')

    # ---------------- grow/flash helpers ----------------
    def grow(d, key, start, end, color=None, width=2.4, dash=True):
        color = color or p["phos"]
        name = f"grow-{mode}-{key}"
        s0, s1, s2, s3 = pct(start), pct(end), pct(T_HOLD), pct(T_FADE)
        dash_css = "stroke-dashoffset: 100;" if dash else ""
        dash_css_end = "stroke-dashoffset: 0;" if dash else ""
        kf_blocks.append(
            f"@keyframes {name} {{0%,{s0} {{ opacity:0; {dash_css} }} {s1} {{ opacity:1; {dash_css_end} }} "
            f"{s2} {{ opacity:1; {dash_css_end} }} {s3},100% {{ opacity:0; {dash_css_end} }} }}"
        )
        extra = ' pathLength="100" stroke-dasharray="100"' if dash else ""
        return (
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{extra} '
            f'style="animation: {name} {T}s linear infinite;"/>'
        )

    flash_n = [0]

    def flash_style(t_on, quick=False, color_tag="a"):
        flash_n[0] += 1
        name = f"flash-{mode}-{color_tag}-{flash_n[0]}"
        s0 = pct(t_on)
        if quick:
            s1 = pct(min(t_on + 0.4, T_HOLD))
            kf_blocks.append(f"@keyframes {name} {{0%,{s0} {{ opacity:0; }} {s1} {{ opacity:1; }} 100% {{ opacity:0; }} }}")
        else:
            s1, s2, s3 = pct(min(t_on + 0.25, T_HOLD)), pct(T_HOLD), pct(T_FADE)
            kf_blocks.append(
                f"@keyframes {name} {{0%,{s0} {{ opacity:0; }} {s1} {{ opacity:1; }} {s2} {{ opacity:1; }} {s3},100% {{ opacity:0; }} }}"
            )
        return f"animation: {name} {T}s linear infinite;"

    # ---------------- animated trunk ----------------
    parts.append(grow(f"M {URL[0]+20} {URL[1]} H {LOAD[0]-20}", "a", 0, T_URL))
    parts.append(grow(f"M {LOAD[0]+20} {LOAD[1]} H {PLAN[0]-26}", "b", T_URL, T_LOAD))
    parts.append(grow(f"M {PLAN[0]+26} {PLAN[1]} H {COLLECT[0]-18}", "c", T_LOAD, T_PLAN))
    parts.append(grow(f"M {COLLECT[0]+18} {COLLECT[1]} L {LANE_X0} {EVAL_Y}", "d1", T_COLLECT, T_COLLECT + 0.3))
    parts.append(grow(f"M {COLLECT[0]+18} {COLLECT[1]} L {LANE_X0} {PERF_Y}", "d2", T_COLLECT, T_COLLECT + 0.3))
    # evaluate lane: whole span lights almost at once (parallel)
    parts.append(grow(f"M {LANE_X0} {EVAL_Y} H {LANE_X1}", "eval", T_COLLECT + 0.3, T_EVAL, width=3))
    # performance lane: drawn gradually across the whole T_PERF window (sequential feel)
    parts.append(grow(f"M {LANE_X0} {PERF_Y} H {LANE_X1}", "perf", T_PERF_START + 0.3, T_PERF_END, color=p["phos_dk"], width=3))
    parts.append(grow(f"M {LANE_X1} {EVAL_Y} L {AGG[0]-24} {AGG[1]}", "e1", T_EVAL, T_CONVERGE))
    parts.append(grow(f"M {LANE_X1} {PERF_Y} L {AGG[0]-24} {AGG[1]}", "e2", T_PERF_END, T_CONVERGE, color=p["phos_dk"]))
    parts.append(grow(f"M {AGG[0]+24} {AGG[1]} H {OUT[0]-18}", "f", T_CONVERGE, T_OUT))

    # ---------------- nodes ----------------
    def ring(pt, r, t_on, quick=True):
        x, y = pt
        g = f'<circle cx="{x}" cy="{y}" r="{r+9}" fill="url(#{mode}-glow)" style="{flash_style(t_on, quick=True)}"/>'
        g += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{p["node_fill"]}" stroke="{p["node_stroke"]}" stroke-width="1.3"/>'
        g += f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{p["phos"]}" stroke-width="1.6" style="{flash_style(t_on)}"/>'
        return g

    parts.append(ring(URL, 8, 0))
    url_lab, _ = gs.text(fonts["mono_500"], "url", 11, URL[0], URL[1] - 20, anchor="middle", attrs=f'fill="{p["sub"]}"')
    parts.append(url_lab)

    parts.append(ring(LOAD, 7.5, T_URL))
    load_lab, _ = gs.text(fonts["mono_500"], "load_rules", 11, LOAD[0], LOAD[1] - 19, anchor="middle", attrs=f'fill="{p["sub"]}"')
    parts.append(load_lab)

    # PLAN diamond -- the agent's own decision point
    sv = 24
    parts.append(
        f'<g transform="translate({PLAN[0]} {PLAN[1]}) rotate(45)">'
        f'<rect x="{-sv}" y="{-sv}" width="{2*sv}" height="{2*sv}" rx="6" fill="{p["node_fill"]}" stroke="{p["phos"]}" stroke-width="1.6"/>'
        f'<rect x="{-sv}" y="{-sv}" width="{2*sv}" height="{2*sv}" rx="6" fill="url(#{mode}-glow)" style="{flash_style(T_LOAD, quick=True)}"/>'
        f"</g>"
    )
    parts.append(f'<circle cx="{PLAN[0]}" cy="{PLAN[1]}" r="3.4" fill="{p["phos"]}"/>')
    plan_lab, _ = gs.text(fonts["mono_500"], "plan", 11, PLAN[0], PLAN[1] - 34, anchor="middle", attrs=f'fill="{p["sub"]}"')
    parts.append(plan_lab)

    parts.append(ring(COLLECT, 8.5, T_PLAN))
    coll_lab, _ = gs.text(fonts["mono_500"], "collect_evidence", 11, COLLECT[0], COLLECT[1] - 20, anchor="middle", attrs=f'fill="{p["sub"]}"')
    parts.append(coll_lab)
    coll_sub, _ = gs.text(fonts["display_400"], "1 page load", 10, COLLECT[0], COLLECT[1] + 26, anchor="middle", attrs=f'fill="{p["muted"]}"')
    parts.append(coll_sub)

    # ---------------- evaluate lane: honest-coverage bar ----------------
    bar_w, bar_h = 150, 9
    bar_x = (LANE_X0 + LANE_X1) / 2 - bar_w / 2
    bar_y = EVAL_Y - 30
    eval_lab, _ = gs.text(
        fonts["mono_500"], "evaluate — 144 controls, parallel, 0 traffic", 11, LANE_X0, EVAL_Y - 46,
        attrs=f'fill="{p["phos"]}"',
    )
    parts.append(eval_lab)
    xcur = bar_x
    tier_colors = {"P": p["phos"], "P/M": p["phos_dk"], "M": p["ash_dim"], "No": p["ash_dim"]}
    total = sum(n for _, n in EVAL_TIERS)
    bar_segs = []
    for name, n in EVAL_TIERS:
        seg_w = bar_w * n / total
        bar_segs.append(
            f'<rect x="{_num(xcur)}" y="{_num(bar_y)}" width="{_num(seg_w)}" height="{bar_h}" '
            f'fill="{tier_colors[name]}" opacity="{1 if name in ("P","P/M") else 0.55}"/>'
        )
        xcur += seg_w
    bar_g = (
        f'<g style="{flash_style(T_EVAL, quick=False)}">'
        f'<rect x="{_num(bar_x)}" y="{_num(bar_y)}" width="{bar_w}" height="{bar_h}" rx="2" fill="none" stroke="{p["line"]}"/>'
        + "".join(bar_segs)
        + "</g>"
    )
    parts.append(bar_g)
    bar_cap, _ = gs.text(
        fonts["display_400"], "25 of 144 fully automatable", 10, LANE_X0 + (LANE_X1 - LANE_X0) / 2, bar_y + bar_h + 13,
        anchor="middle", attrs=f'fill="{p["muted"]}"',
    )
    parts.append(bar_cap)

    # a small anomaly marker: a block is reported, not bypassed
    ax, ay = LANE_X1 + 10, EVAL_Y
    parts.append(f'<circle cx="{ax}" cy="{ay}" r="3.2" fill="{p["anomaly"]}" style="{flash_style(T_EVAL + 0.1, quick=False)}"/>')
    anomaly_lab, _ = gs.text(
        fonts["display_400"], "blocked, never bypassed", 9.5, ax + 8, ay + 3,
        attrs=f'fill="{p["muted"]}"',
    )
    parts.append(anomaly_lab)

    # ---------------- performance lane: 4 sequential profiles ----------------
    perf_lab, _ = gs.text(
        fonts["mono_500"], "performance — network profiles, in series", 11, LANE_X0, PERF_Y - 16,
        attrs=f'fill="{p["phos_dk"]}"',
    )
    parts.append(perf_lab)
    n = len(PROFILES)
    bar_base_y = PERF_Y + 36
    heights = [20, 15, 10, 6]
    span = LANE_X1 - LANE_X0
    for i, (prof, h) in enumerate(zip(PROFILES, heights)):
        bx = LANE_X0 + span * (i + 0.5) / n
        t_on = T_PERF_START + (T_PERF_END - T_PERF_START) * (i + 1) / n
        parts.append(
            f'<rect x="{_num(bx-5)}" y="{_num(bar_base_y-h)}" width="10" height="{h}" rx="1.5" '
            f'fill="{p["phos_dk"]}" style="{flash_style(t_on, quick=False)}"/>'
        )
        plab, _ = gs.text(fonts["display_400"], prof, 9.5, bx, bar_base_y + 14, anchor="middle", attrs=f'fill="{p["muted"]}"')
        parts.append(plab)

    # ---------------- output ----------------
    parts.append(doc_icon(OUT[0], OUT[1], p, kind="out"))
    out_lab, _ = gs.text(fonts["mono_500"], "coverage report", 11, OUT[0], OUT[1] + 32, anchor="middle", attrs=f'fill="{p["muted"]}"')
    parts.append(out_lab)
    parts.append(f'<circle cx="{OUT[0]}" cy="{OUT[1]}" r="24" fill="url(#{mode}-glow)" style="{flash_style(T_OUT)}"/>')
    agg_ring = ring(AGG, 7.5, T_CONVERGE)
    parts.append(agg_ring)
    agg_lab, _ = gs.text(fonts["mono_500"], "aggregate", 11, AGG[0], AGG[1] - 19, anchor="middle", attrs=f'fill="{p["sub"]}"')
    parts.append(agg_lab)

    # ---------------- legend ----------------
    lx, ly = 44, H - 24
    for name, color in (("phosphor — agent trace", p["phos"]), ("sequential (slower)", p["phos_dk"]), ("block / unknown", p["anomaly"])):
        parts.append(f'<circle cx="{lx}" cy="{ly-4}" r="4" fill="{color}"/>')
        lab, w = gs.text(fonts["display_400"], name, 11, lx + 12, ly, attrs=f'fill="{p["muted"]}"')
        parts.append(lab)
        lx += 12 + w + 26
    right_lab = "Rules/  ·  Qwen (local)  ·  Playwright"
    rg, _ = gs.text(fonts["mono_400"], right_lab, 11, W - 40, ly, anchor="end", attrs=f'fill="{p["muted"]}"')
    parts.append(rg)

    # ---------------- assemble ----------------
    defs_xml = f"<defs>{gs.defs_xml()}</defs>"
    parts.insert(1, defs_xml)
    style = (
        "<style>"
        + "".join(kf_blocks)
        + "@media (prefers-reduced-motion: reduce){[style*='animation']{animation:none !important;opacity:1 !important;}}"
        + "</style>"
    )
    parts.insert(2, style)
    parts.append("</svg>")
    return "".join(parts)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(out, exist_ok=True)
    for mode, p in (("dark", DARK), ("light", LIGHT)):
        svg = build(p, mode)
        with open(os.path.join(out, f"banner-{mode}.svg"), "w") as f:
            f.write(svg)
        print(f"wrote banner-{mode}.svg ({len(svg)} bytes)")
