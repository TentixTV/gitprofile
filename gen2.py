#!/usr/bin/env python3
"""T3X // INSANE RED — generates every animated SVG for the GitHub profile."""
import math
import random
import sys
from html import escape as _esc
from pathlib import Path

OUT = Path(sys.argv[1])
random.seed(1337)

# ---------------------------------------------------------------- palette
BG, PANEL = "#050507", "#0b0b10"
RED, RED2, RED3, RED4 = "#FF0033", "#C4001F", "#7A0014", "#2A0007"
HOT, WHITE, GREY, DIM = "#FF5A70", "#FFFFFF", "#8A8F98", "#2B2F36"
MONO = "Consolas,'SF Mono','JetBrains Mono','DejaVu Sans Mono','Liberation Mono',Menlo,monospace"
DISPLAY = "'Arial Black','Segoe UI Black','Helvetica Neue',Arial,sans-serif"


def esc(s: str) -> str:
    return _esc(s, quote=True)


def f(x: float) -> str:
    return f"{x:.1f}".rstrip("0").rstrip(".")


GLOW = """<filter id="{id}" x="-60%" y="-60%" width="220%" height="220%">
  <feGaussianBlur stdDeviation="{s}" result="b"/>
  <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>"""

COMMON_STYLE = f"""
  .mono {{ font-family: {MONO}; }}
  .blink {{ animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0 }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important }} }}
"""


def defs_common(w: int, h: int) -> str:
    return f"""
  {GLOW.format(id="glow", s=3)}
  {GLOW.format(id="glow2", s=7)}
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.4" fill="#000" opacity=".38"/></pattern>
  <radialGradient id="vig" cx="50%" cy="50%" r="75%">
    <stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".85"/>
  </radialGradient>
  <filter id="grain" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="7"/>
    <feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .9 0"/>
    <feComposite operator="in" in2="SourceGraphic"/>
  </filter>"""


def overlay(w: int, h: int, grain=True) -> str:
    g = f'<rect width="{w}" height="{h}" fill="#fff" filter="url(#grain)" opacity=".045"/>' if grain else ""
    return f"""{g}
<rect width="{w}" height="{h}" fill="url(#scan)"/>
<rect width="{w}" height="{h}" fill="url(#vig)"/>"""


def brackets(w: int, h: int, m=18, l=34, col=RED) -> str:
    return f"""<g stroke="{col}" stroke-width="2" fill="none" filter="url(#glow)">
  <path d="M{m} {m + l} V{m} H{m + l}"/><path d="M{w - m - l} {m} H{w - m} V{m + l}"/>
  <path d="M{m} {h - m - l} V{h - m} H{m + l}"/><path d="M{w - m - l} {h - m} H{w - m} V{h - m - l}"/>
</g>"""


def svg_open(w, h, label, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}">\n'
            f"<style>{COMMON_STYLE}{style}</style>\n")


# ================================================================ 3D MESHES
def icosahedron():
    p = (1 + 5 ** 0.5) / 2
    v = [(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p),
         (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4),
             (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8),
             (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    v = [tuple(c / math.sqrt(sum(k * k for k in x)) for c in x) for x in v]
    return v, faces


def icosphere(level=1):
    v, faces = icosahedron()
    v = list(v)
    for _ in range(level):
        cache, nf = {}, []

        def mid(a, b):
            key = tuple(sorted((a, b)))
            if key not in cache:
                m = [(v[a][i] + v[b][i]) / 2 for i in range(3)]
                n = math.sqrt(sum(c * c for c in m))
                v.append(tuple(c / n for c in m))
                cache[key] = len(v) - 1
            return cache[key]

        for a, b, c in faces:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            nf += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        faces = nf
    edges = sorted({tuple(sorted(e)) for a, b, c in faces for e in ((a, b), (b, c), (c, a))})
    return v, edges


def rot(p, ax, ay, az):
    x, y, z = p
    # x
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    # y
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    # z
    x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
    return x, y, z


def mesh_svg(verts, edges, cx, cy, R, frames, dur, tilt=0.35, spin=1, cam=3.4,
             op_min=.08, op_max=.95, width=1.3, color=RED, dots=True, wobble=0.12, dot_r=2.2):
    """Precomputes a rotating perspective wireframe as SMIL keyframes."""
    proj = []  # proj[frame][vertex] = (x, y, z)
    for k in range(frames + 1):
        t = (k % frames) / frames * 2 * math.pi
        fr = []
        for p in verts:
            x, y, z = rot(p, tilt + wobble * math.sin(t), spin * t, 0.15 * math.sin(t))
            s = cam / (cam - z)
            fr.append((cx + R * x * s, cy - R * y * s, z))
        proj.append(fr)
    out = [f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round">']
    for a, b in edges:
        ds = ";".join(f"M{fr[a][0]:.0f} {fr[a][1]:.0f}L{fr[b][0]:.0f} {fr[b][1]:.0f}" for fr in proj)
        ops = ";".join(f"{op_min + (op_max - op_min) * ((fr[a][2] + fr[b][2]) / 2 + 1) / 2:.2f}" for fr in proj)
        out.append(f'<path d="{ds.split(";")[0]}" stroke-opacity="{ops.split(";")[0]}">'
                   f'<animate attributeName="d" values="{ds}" dur="{dur}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="stroke-opacity" values="{ops}" dur="{dur}s" repeatCount="indefinite"/></path>')
    out.append("</g>")
    if dots:
        out.append(f'<g fill="{HOT}">')
        for i in range(len(verts)):
            xs = ";".join(f"{fr[i][0]:.0f}" for fr in proj)
            ys = ";".join(f"{fr[i][1]:.0f}" for fr in proj)
            os_ = ";".join(f"{.15 + .85 * (fr[i][2] + 1) / 2:.2f}" for fr in proj)
            out.append(f'<circle r="{dot_r}" cx="{xs.split(";")[0]}" cy="{ys.split(";")[0]}">'
                       f'<animate attributeName="cx" values="{xs}" dur="{dur}s" repeatCount="indefinite"/>'
                       f'<animate attributeName="cy" values="{ys}" dur="{dur}s" repeatCount="indefinite"/>'
                       f'<animate attributeName="opacity" values="{os_}" dur="{dur}s" repeatCount="indefinite"/></circle>')
        out.append("</g>")
    return "\n".join(out)


# ================================================================ LOGO
LETTERS = {
    "T": [(0, 12), (12, 0), (100, 0), (100, 26), (63, 26), (63, 118), (51, 130), (37, 130), (37, 26), (0, 26)],
    "3": [(0, 0), (86, 0), (100, 14), (100, 50), (86, 65), (100, 80), (100, 116), (86, 130), (0, 130),
          (0, 104), (74, 104), (74, 78), (22, 78), (22, 52), (74, 52), (74, 26), (0, 26)],
    "X": [(0, 0), (30, 0), (50, 38), (70, 0), (100, 0), (66, 65), (100, 130), (70, 130), (50, 92),
          (30, 130), (0, 130), (34, 65)],
}


def logo_paths(x0, y0, s, gap=28, word="T3X"):
    ds = []
    for i, ch in enumerate(word):
        ox = x0 + i * (100 * s + gap)
        pts = " ".join(f"{ox + px * s:.1f},{y0 + py * s:.1f}" for px, py in LETTERS[ch])
        ds.append(f"M{pts}Z")
    return " ".join(ds)


def logo(cx, cy, s=1.55, gap=28, depth=16, idp="lg", glitch=True, shine=True):
    W = 300 * s + 2 * gap
    H = 130 * s
    x0, y0 = cx - W / 2, cy - H / 2
    d = logo_paths(x0, y0, s, gap)
    out = [f"""<defs>
  <linearGradient id="{idp}face" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#FF6A80"/><stop offset=".45" stop-color="{RED}"/><stop offset="1" stop-color="#8E0018"/>
  </linearGradient>
  <linearGradient id="{idp}shine" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="{idp}clip"><path d="{d}"/></clipPath>
  <clipPath id="{idp}b1"><rect x="0" y="{cy - H * .32:.0f}" width="1200" height="{H * .12:.0f}"/></clipPath>
  <clipPath id="{idp}b2"><rect x="0" y="{cy + H * .08:.0f}" width="1200" height="{H * .09:.0f}"/></clipPath>
  <clipPath id="{idp}b3"><rect x="0" y="{cy + H * .3:.0f}" width="1200" height="{H * .07:.0f}"/></clipPath>
</defs>
<g transform="translate({cx} {cy}) skewX(-9) translate({-cx} {-cy})">"""]
    # extrusion (back to front)
    for i in range(depth, 0, -1):
        t = i / depth
        r = int(0x7A * (1 - t) + 0x12 * t)
        out.append(f'<path d="{d}" fill="#{r:02x}0008" transform="translate({i * 1.15:.2f} {i * 1.15:.2f})"/>')
    out.append(f'<path d="{d}" fill="url(#{idp}face)" stroke="#FF9AAA" stroke-width="1.4" stroke-linejoin="round"/>')
    if shine:
        out.append(f'<g clip-path="url(#{idp}clip)"><rect x="{x0 - 200:.0f}" y="{y0 - 20:.0f}" width="160" height="{H + 40:.0f}" '
                   f'fill="url(#{idp}shine)" transform="skewX(-20)"><animate attributeName="x" values="{x0 - 400:.0f};{x0 + W + 300:.0f};{x0 + W + 300:.0f}" '
                   f'keyTimes="0;.35;1" dur="4.5s" repeatCount="indefinite"/></rect></g>')
    if glitch:
        for k, (b, col, dx) in enumerate((("b1", WHITE, (-34, 22, -10)), ("b2", RED, (40, -18, 12)), ("b3", WHITE, (-20, 30, -6)))):
            vals = f"0;0;{dx[0]};{dx[1]};{dx[2]};0;0"
            ops = "0;0;1;1;1;0;0"
            kt = f"0;{.80 + k * .01:.2f};{.81 + k * .01:.2f};{.83 + k * .01:.2f};{.85 + k * .01:.2f};{.86 + k * .01:.2f};1"
            out.append(f'<g clip-path="url(#{idp}{b})"><path d="{d}" fill="{col}" opacity="0">'
                       f'<animate attributeName="opacity" values="{ops}" keyTimes="{kt}" dur="5.5s" calcMode="discrete" repeatCount="indefinite"/>'
                       f'<animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{kt}" dur="5.5s" calcMode="discrete" repeatCount="indefinite"/></path></g>')
        # RGB split ghost
        out.append(f'<path d="{d}" fill="none" stroke="{RED}" stroke-width="2" opacity=".0">'
                   f'<animate attributeName="opacity" values="0;0;.9;.9;0;0" keyTimes="0;.8;.81;.86;.87;1" dur="5.5s" calcMode="discrete" repeatCount="indefinite"/>'
                   f'<animateTransform attributeName="transform" type="translate" values="0;0;-9 0;7 0;0;0" keyTimes="0;.8;.81;.84;.87;1" dur="5.5s" calcMode="discrete" repeatCount="indefinite"/></path>')
    out.append("</g>")
    return "\n".join(out)


# ================================================================ HERO
def hero() -> str:
    W, H = 1200, 640
    cx, cy = 600, 285
    v, e = icosphere(1)
    sphere = mesh_svg(v, e, cx, cy, 232, 40, 26, tilt=.38, wobble=.1)
    iv, ifaces = icosahedron()
    ie = sorted({tuple(sorted(x)) for a, b, c in ifaces for x in ((a, b), (b, c), (c, a))})
    inner = mesh_svg(iv, ie, cx, cy, 120, 30, 14, tilt=-.5, spin=-1, op_min=.05, op_max=.45, width=1,
                     color=HOT, dots=False, wobble=.2)

    # embers
    emb = []
    for _ in range(46):
        x = random.uniform(60, 1140)
        rise = random.uniform(260, 520)
        drift = random.uniform(-70, 70)
        dur = random.uniform(5, 11)
        beg = -random.uniform(0, dur)
        r = random.choice((1, 1.3, 1.6, 2, 2.6))
        col = random.choice((RED, RED, HOT, "#FF8A9A"))
        emb.append(f'<circle r="{r}" fill="{col}" cx="0" cy="0" opacity="0">'
                   f'<animateMotion path="M{x:.0f} {H + 10} c{drift / 2:.0f} -{rise / 3:.0f} {-drift / 2:.0f} -{2 * rise / 3:.0f} {drift:.0f} -{rise:.0f}" '
                   f'dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="0;1;.6;1;0" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/></circle>')

    # orbit ring around sphere
    ring = f"""<g transform="translate({cx} {cy}) rotate(-14)" filter="url(#glow)">
  <ellipse rx="300" ry="62" fill="none" stroke="{RED}" stroke-opacity=".35" stroke-width="1" stroke-dasharray="2 6"/>
  <ellipse rx="330" ry="70" fill="none" stroke="{RED}" stroke-opacity=".18" stroke-width="1"/>
  <circle r="4" fill="{WHITE}"><animateMotion path="M300 0 A300 62 0 1 1 -300 0 A300 62 0 1 1 300 0" dur="7s" repeatCount="indefinite"/></circle>
  <circle r="3" fill="{RED}"><animateMotion path="M-330 0 A330 70 0 1 0 330 0 A330 70 0 1 0 -330 0" dur="11s" repeatCount="indefinite"/></circle>
</g>"""

    # role cycler
    roles = ["SOFTWARE ARCHITECT", "3D TECHNICAL ARTIST", "SYSTEM ENGINEER", "VISUAL COMPOSITOR"]
    n, rd = len(roles), 12
    role_svg = []
    for i, r in enumerate(roles):
        a, b = i / n, (i + 1) / n
        kt = f"0;{a:.3f};{a + .01:.3f};{b - .015:.3f};{b:.3f};1" if i else f"0;.01;{b - .015:.3f};{b:.3f};1"
        vals = "0;0;1;1;0;0" if i else "0;1;1;0;0"
        role_svg.append(f'<text x="{cx}" y="478" text-anchor="middle" opacity="0">{esc(r)}'
                        f'<animate attributeName="opacity" values="{vals}" keyTimes="{kt}" dur="{rd}s" repeatCount="indefinite"/></text>')

    # EKG
    seg = "M0 0 h140 l8 -6 l8 6 h54 l6 10 l9 -46 l10 62 l8 -26 h57 l10 -8 l10 8 h280"
    ekg = f"""<g transform="translate(0 562)">
  <clipPath id="ekgc"><rect x="40" y="-60" width="1120" height="90"/></clipPath>
  <g clip-path="url(#ekgc)">
    <g filter="url(#glow)" stroke="{RED}" stroke-width="2" fill="none">
      <path d="{seg} {seg.replace('M0 0', 'M600 0')} {seg.replace('M0 0', 'M1200 0')} {seg.replace('M0 0', 'M1800 0')}">
        <animateTransform attributeName="transform" type="translate" values="0 0;-600 0" dur="2.6s" repeatCount="indefinite"/>
      </path>
    </g>
  </g>
  <rect x="40" y="-60" width="200" height="90" fill="url(#fadeL)"/>
  <rect x="960" y="-60" width="200" height="90" fill="url(#fadeR)"/>
</g>"""

    # hex stream (left)
    hexlines = "".join(f'<tspan x="0" dy="15">{random.getrandbits(32):08X} {random.getrandbits(16):04X}</tspan>' for _ in range(40))
    hexs = f"""<clipPath id="hexc"><rect x="40" y="96" width="140" height="300"/></clipPath>
<g clip-path="url(#hexc)" class="mono" font-size="11" fill="{RED}" fill-opacity=".45">
  <text x="44" y="96"><animateTransform attributeName="transform" type="translate" values="0 0;0 -300" dur="14s" repeatCount="indefinite"/>{hexlines}</text>
</g>"""

    stats = [("MESH", "ICOSPHERE.L1"), ("VERTS", str(len(v))), ("EDGES", str(len(e))),
             ("SHADER", "WIRE.EMIT"), ("ENGINE", "CYCLES"), ("STATE", "ROTATING")]
    stats_svg = "".join(f'<text x="1160" y="{120 + i * 19}" text-anchor="end"><tspan fill="{GREY}">{k} </tspan><tspan fill="{RED}">{esc(val)}</tspan></text>'
                        for i, (k, val) in enumerate(stats))

    style = """
  .boot { opacity: 0; animation: boot .5s ease-out forwards; }
  @keyframes boot { from { opacity: 0 } to { opacity: 1 } }
  .flick { animation: flick 5.5s infinite steps(1); }
  @keyframes flick { 0%,100% { opacity: 1 } 80% { opacity: .2 } 81.5% { opacity: 1 } 83% { opacity: .5 } 84% { opacity: 1 } }
  .sweep { animation: sweep 7s linear infinite; }
  @keyframes sweep { from { transform: translateY(-40px) } to { transform: translateY(680px) } }
  .pulse { animation: pulse 3s ease-in-out infinite; transform-origin: 600px 285px; }
  @keyframes pulse { 50% { opacity: .55; transform: scale(1.06) } }
"""
    return svg_open(W, H, "T3X — Software Architect & 3D Technical Artist", style) + f"""<defs>{defs_common(W, H)}
  <radialGradient id="core" cx="50%" cy="47.5%" r="50%">
    <stop offset="0" stop-color="{RED}" stop-opacity=".55"/><stop offset=".35" stop-color="{RED3}" stop-opacity=".25"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="fadeL" x1="0" x2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>
  <linearGradient id="fadeR" x1="1" x2="0"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>
  <linearGradient id="fadeT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>
  <linearGradient id="fadeB" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>
  <linearGradient id="sw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{RED}" stop-opacity="0"/><stop offset="1" stop-color="{RED}" stop-opacity=".22"/></linearGradient>
  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{RED}" fill-opacity=".14"/></pattern>
</defs>
<rect width="{W}" height="{H}" fill="{BG}"/>
<rect width="{W}" height="{H}" fill="url(#dots)"/>
<ellipse cx="{cx}" cy="{cy}" rx="520" ry="330" fill="url(#core)" class="pulse"/>

<g filter="url(#glow)">{inner}</g>
<g filter="url(#glow)">{sphere}</g>
{ring}
<g filter="url(#glow)">{"".join(emb)}</g>

{logo(cx, cy - 6)}

<g class="mono" font-size="19" font-weight="700" letter-spacing="7" fill="{WHITE}">
  <rect x="{cx - 250}" y="453" width="500" height="36" fill="{BG}" fill-opacity=".75" stroke="{RED}" stroke-opacity=".5"/>
  <text x="{cx - 232}" y="478" fill="{RED}">&gt;</text>
  {"".join(role_svg)}
  <rect x="{cx + 222}" y="462" width="10" height="20" fill="{RED}" class="blink"/>
</g>

{ekg}
{hexs}
<rect x="36" y="94" width="150" height="40" fill="url(#fadeT)"/>
<rect x="36" y="356" width="150" height="42" fill="url(#fadeB)"/>
<g class="mono" font-size="12" letter-spacing="1.5">{stats_svg}</g>

<!-- top HUD -->
<g class="mono" font-size="12" letter-spacing="3">
  <circle cx="52" cy="56" r="5" fill="{RED}" class="blink" filter="url(#glow)"/>
  <text x="66" y="60" fill="{WHITE}">T3X://CORE.SYS <tspan fill="{RED}">// ONLINE</tspan></text>
  <text x="600" y="60" text-anchor="middle" fill="{GREY}">SIGNAL <tspan fill="{RED}">▮▮▮▮▮▮▮</tspan><tspan fill="{DIM}">▮▮</tspan></text>
  <text x="1148" y="60" text-anchor="end" fill="{GREY}">LEIPZIG <tspan fill="{RED}">//</tspan> 51.34°N 12.37°E</text>
  <text x="52" y="{H - 26}" fill="{GREY}">BUILD 2026.12 <tspan fill="{RED}">// REV 3 // INSANE</tspan></text>
  <text x="1148" y="{H - 26}" text-anchor="end" fill="{GREY}">github.com/<tspan fill="{RED}">TentixTV</tspan></text>
</g>
{brackets(W, H, 22, 40)}
<rect class="sweep" x="0" y="0" width="{W}" height="40" fill="url(#sw)"/>
{overlay(W, H)}
</svg>
"""


# ================================================================ SECTION HEADERS
def section(num: str, title: str, sub: str) -> str:
    W, H = 1200, 96
    tw = len(title) * 19.5
    x_title = 150
    line_x = x_title + tw + 30
    style = """
  .gl { animation: gl 4.5s infinite steps(1); }
  @keyframes gl { 0%,100% { transform: translate(0,0); opacity: 0 } 70% { opacity: .9; transform: translate(-5px,1px) } 72% { transform: translate(4px,-1px) } 74% { opacity: 0 } }
  .run { animation: run 2.8s cubic-bezier(.7,0,.3,1) infinite; }
"""
    style += f"  @keyframes run {{ from {{ transform: translateX({line_x - 120:.0f}px) }} to {{ transform: translateX(1180px) }} }}\n"
    return svg_open(W, H, f"{num} — {title}", style) + f"""<defs>{defs_common(W, H)}
  <linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{RED}"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></linearGradient>
  <linearGradient id="bm" x1="0" x2="1"><stop offset="0" stop-color="{RED}" stop-opacity="0"/><stop offset="1" stop-color="{WHITE}"/></linearGradient>
</defs>
<text x="20" y="72" font-family="{DISPLAY}" font-weight="900" font-size="70" fill="none" stroke="{RED}" stroke-width="1.6" filter="url(#glow)" letter-spacing="2">{num}</text>
<text x="20" y="72" font-family="{DISPLAY}" font-weight="900" font-size="70" fill="{RED}" fill-opacity=".08" letter-spacing="2">{num}</text>
<g class="mono" font-weight="700" font-size="30" letter-spacing="4">
  <text x="{x_title}" y="52" fill="{RED}" class="gl">{esc(title)}</text>
  <text x="{x_title}" y="52" fill="{WHITE}">{esc(title)}</text>
</g>
<text x="{x_title + 2}" y="78" class="mono" font-size="13" letter-spacing="3" fill="{GREY}">{esc(sub)}</text>
<rect x="{line_x:.0f}" y="41" width="{1180 - line_x:.0f}" height="1.5" fill="url(#ln)"/>
<rect x="0" y="39.5" width="120" height="4.5" rx="2" fill="url(#bm)" class="run" filter="url(#glow)"/>
<rect x="{line_x - 12:.0f}" y="36" width="10" height="10" fill="{RED}" class="blink" filter="url(#glow)"/>
</svg>
"""


# ================================================================ IDENTITY (dossier + radar)
SCR = "!<>-_\\/[]{}=+*^?#ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$%&@"


def decrypt(x, y, final_tspans: str, length: int, start: float, attrs="", frames=9, step=.055):
    out = []
    for k in range(frames):
        junk = "".join(random.choice(SCR) for _ in range(length))
        b, e = start + k * step, start + (k + 1) * step
        out.append(f'<text x="{x}" y="{y}" opacity="0" fill="{RED}" {attrs}>{esc(junk)}'
                   f'<set attributeName="opacity" to="1" begin="{b:.2f}s"/><set attributeName="opacity" to="0" begin="{e:.2f}s"/></text>')
    out.append(f'<text x="{x}" y="{y}" opacity="0" {attrs}>{final_tspans}'
               f'<set attributeName="opacity" to="1" begin="{start + frames * step:.2f}s"/></text>')
    return "".join(out)


def identity() -> str:
    W, H = 1200, 470
    fields = [
        ("CODENAME", "T3X", WHITE),
        ("CLASS", "SOFTWARE ARCHITECT // 3D TECHNICAL ARTIST", WHITE),
        ("BASE", "LEIPZIG, DE  [51.34°N 12.37°E]", WHITE),
        ("CORE", "PYTHON · C++ · JAVA · LUA · TS · JS · SQL", WHITE),
        ("CRAFT", "BLENDER · C4D · REDSHIFT · AE · PS · PR", WHITE),
        ("MISSION", "Hochperformante Systeme. Komplexe 3D-Pipelines.", WHITE),
        ("DIRECTIVE", "ZERO COMPROMISE ON EXECUTION QUALITY", RED),
    ]
    rows = []
    for i, (k, val, col) in enumerate(fields):
        y = 132 + i * 40
        rows.append(f'<text x="64" y="{y}" fill="{GREY}" font-size="12" letter-spacing="3">{k}</text>')
        rows.append(f'<line x1="64" y1="{y + 13}" x2="660" y2="{y + 13}" stroke="{DIM}" stroke-dasharray="2 4"/>')
        rows.append(decrypt(200, y, f'<tspan fill="{col}">{esc(val)}</tspan>', len(val), .4 + i * .22,
                            attrs='font-size="15" font-weight="700" letter-spacing="1"'))
    status_y = 132 + len(fields) * 40

    # radar
    rx, ry, R, P = 935, 245, 160, 4.0
    blips = [(35, .62, "HIGH-PERF SYSTEMS"), (155, .78, "MODULAR ARCHITECTURE"), (262, .55, "3D PROCEDURAL ENG.")]
    bl = []
    for ang, dist, lab in blips:
        a = math.radians(ang)
        bx, by = rx + R * dist * math.cos(a), ry + R * dist * math.sin(a)
        t = ang / 360
        kt = f"0;{t:.3f};{min(t + .02, .99):.3f};{min(t + .45, .995):.3f};1"
        bl.append(f'<g><circle cx="{bx:.0f}" cy="{by:.0f}" r="5" fill="{WHITE}" filter="url(#glow)" opacity=".25">'
                  f'<animate attributeName="opacity" values=".25;.25;1;.25;.25" keyTimes="{kt}" dur="{P}s" repeatCount="indefinite"/></circle>'
                  f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="5" fill="none" stroke="{RED}" stroke-width="2" opacity="0">'
                  f'<animate attributeName="r" values="5;5;5;26;26" keyTimes="{kt}" dur="{P}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="{kt}" dur="{P}s" repeatCount="indefinite"/></circle>')
        lx = bx + (14 if math.cos(a) >= -0.2 else -14)
        anchor = "start" if math.cos(a) >= -0.2 else "end"
        bl.append(f'<text x="{lx:.0f}" y="{by + 4:.0f}" text-anchor="{anchor}" font-size="11" letter-spacing="2" fill="{WHITE}">{lab}</text></g>')

    style = """
  .spin { animation: spin 4s linear infinite; transform-origin: 935px 245px; }
  @keyframes spin { to { transform: rotate(360deg) } }
  .ping { animation: ping 2.4s ease-out infinite; transform-origin: 935px 245px; }
  @keyframes ping { from { transform: scale(.1); opacity: .9 } to { transform: scale(1); opacity: 0 } }
"""
    wedge_end = (rx + R * math.cos(math.radians(-55)), ry + R * math.sin(math.radians(-55)))
    return svg_open(W, H, "T3X personnel file: Software Architect and 3D Technical Artist from Leipzig", style) + f"""<defs>{defs_common(W, H)}
  <linearGradient id="wedge" x1="0" y1="1" x2="1" y2="0">
    <stop offset="0" stop-color="{RED}" stop-opacity=".0"/><stop offset="1" stop-color="{RED}" stop-opacity=".55"/>
  </linearGradient>
  <radialGradient id="rbg"><stop offset="0" stop-color="{RED4}"/><stop offset="1" stop-color="{BG}"/></radialGradient>
  <pattern id="g2" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="{RED}" stroke-opacity=".06"/></pattern>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>
<rect width="{W}" height="{H}" rx="16" fill="url(#g2)"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="none" stroke="{RED}" stroke-opacity=".4"/>

<g class="mono">
  <rect x="40" y="40" width="640" height="40" fill="{RED}" fill-opacity=".1"/>
  <rect x="40" y="40" width="5" height="40" fill="{RED}" filter="url(#glow)"/>
  <text x="62" y="66" fill="{WHITE}" font-size="15" font-weight="700" letter-spacing="4">PERSONNEL FILE <tspan fill="{RED}">// T3X</tspan></text>
  <text x="668" y="66" text-anchor="end" fill="{RED}" font-size="12" letter-spacing="3" class="blink">■ ACCESS GRANTED</text>
  {"".join(rows)}
  <text x="64" y="{status_y}" fill="{GREY}" font-size="12" letter-spacing="3">STATUS</text>
  <circle cx="206" cy="{status_y - 5}" r="5" fill="{RED}" class="blink" filter="url(#glow)"/>
  <text x="220" y="{status_y}" fill="{WHITE}" font-size="15" font-weight="700" letter-spacing="2">ACTIVE — BUILDING</text>
</g>

<!-- radar -->
<g class="mono">
  <circle cx="{rx}" cy="{ry}" r="{R}" fill="url(#rbg)"/>
  <g fill="none" stroke="{RED}" stroke-opacity=".35">
    <circle cx="{rx}" cy="{ry}" r="{R}" stroke-opacity=".8" filter="url(#glow)"/>
    <circle cx="{rx}" cy="{ry}" r="{R * .75:.0f}"/><circle cx="{rx}" cy="{ry}" r="{R * .5:.0f}"/><circle cx="{rx}" cy="{ry}" r="{R * .25:.0f}"/>
    <path d="M{rx - R} {ry}H{rx + R}M{rx} {ry - R}V{ry + R}" stroke-dasharray="3 5"/>
  </g>
  <circle cx="{rx}" cy="{ry}" r="{R}" fill="none" stroke="{RED}" stroke-width="2" class="ping"/>
  <g class="spin">
    <path d="M{rx} {ry} L{rx + R} {ry} A{R} {R} 0 0 0 {wedge_end[0]:.1f} {wedge_end[1]:.1f} Z" fill="url(#wedge)"/>
    <rect x="{rx}" y="{ry - 1.5}" width="{R}" height="3" fill="{WHITE}" filter="url(#glow)"/>
  </g>
  {"".join(bl)}
  <circle cx="{rx}" cy="{ry}" r="4" fill="{RED}" filter="url(#glow)"/>
  <text x="{rx}" y="{ry + R + 30}" text-anchor="middle" fill="{GREY}" font-size="11" letter-spacing="4">ARCHITECTURAL PILLARS // SCAN</text>
  <text x="{rx - R}" y="{ry - R - 12}" fill="{RED}" font-size="11" letter-spacing="2">RNG 360°</text>
</g>
{overlay(W, H, grain=False)}
</svg>
"""


# ================================================================ ORBIT ARSENAL
def ellipse_pts(cx, cy, a, b, tilt, n, reverse=False, phase=0.0):
    pts = []
    ct, st = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    for i in range(n + 1):
        th = 2 * math.pi * (i / n) * (-1 if reverse else 1) + phase
        x, y = a * math.cos(th), b * math.sin(th)
        pts.append((cx + x * ct - y * st, cy + x * st + y * ct, math.sin(th)))
    return pts


def orbit() -> str:
    W, H = 1200, 600
    cx, cy = 600, 300
    iv, ifaces = icosahedron()
    ie = sorted({tuple(sorted(x)) for a, b, c in ifaces for x in ((a, b), (b, c), (c, a))})
    core = mesh_svg(iv, ie, cx, cy, 64, 30, 10, tilt=.4, op_min=.2, op_max=1, width=1.6, dot_r=2.6)
    orbits = [
        dict(a=245, b=66, tilt=-10, dur=26, rev=False, col=RED, fill=RED, tcol=WHITE,
             items=["Python", "C++", "Java", "Lua", "TypeScript", "JavaScript", "PostgreSQL"]),
        dict(a=420, b=118, tilt=7, dur=40, rev=True, col=HOT, fill=RED4, tcol=WHITE,
             items=["Blender", "Geometry Nodes", "Cinema 4D", "Redshift", "Cycles", "EEVEE Next", "After Effects", "Photoshop", "Premiere Pro"]),
        dict(a=548, b=192, tilt=-3, dur=58, rev=False, col=RED2, fill=BG, tcol=GREY,
             items=["VS Code", "IntelliJ", "PyCharm", "CLion", "Git", "GitHub Actions", "CMake", "Maven", "Gradle", "pnpm"]),
    ]
    N = 40
    back, front, rings, defs = [], [], [], []
    for oi, o in enumerate(orbits):
        pts = ellipse_pts(cx, cy, o["a"], o["b"], o["tilt"], N, o["rev"])
        segs = [math.dist(pts[i][:2], pts[i + 1][:2]) for i in range(N)]
        L = sum(segs)
        cum = [0.0]
        for s in segs:
            cum.append(cum[-1] + s)
        kp = ";".join(f"{c / L:.4f}" for c in cum)
        kt = ";".join(f"{i / N:.4f}" for i in range(N + 1))
        path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y, _ in pts)
        defs.append(f'<path id="o{oi}" d="{path}"/>')
        zs = [z for _, _, z in pts]
        op_front = ";".join(f"{(.55 + .45 * z) if z >= 0 else 0:.2f}" for z in zs)
        op_back = ";".join(f"{0 if z >= 0 else (.38 + .25 * z):.2f}" for z in zs)
        sc = ";".join(f"{.78 + .3 * (z + 1) / 2:.3f}" for z in zs)
        # ring drawing: back half dim, full ellipse
        rings.append(f'<g transform="translate({cx} {cy}) rotate({o["tilt"]})"><ellipse rx="{o["a"]}" ry="{o["b"]}" fill="none" '
                     f'stroke="{o["col"]}" stroke-opacity=".28" stroke-dasharray="{3 + oi} {6 + oi * 2}"/></g>')
        rings.append(f'<circle r="3.5" fill="{WHITE}" filter="url(#glow)"><animateMotion dur="{o["dur"] / 3:.1f}s" repeatCount="indefinite" '
                     f'keyPoints="{kp}" keyTimes="{kt}" calcMode="linear"><mpath xlink:href="#o{oi}" href="#o{oi}"/></animateMotion></circle>')
        n = len(o["items"])
        for j, name in enumerate(o["items"]):
            beg = -o["dur"] * j / n
            w = len(name) * 8.2 + 30
            pill = (f'<rect x="{-w / 2:.0f}" y="-15" width="{w:.0f}" height="30" rx="15" fill="{o["fill"]}" '
                    f'fill-opacity="{.9 if oi == 0 else .85}" stroke="{o["col"]}" stroke-width="1.4"/>'
                    f'<circle cx="{-w / 2 + 14:.0f}" cy="0" r="3.5" fill="{WHITE if oi == 0 else o["col"]}"/>'
                    f'<text x="{7}" y="5" text-anchor="middle" fill="{o["tcol"]}" font-size="13" font-weight="700">{esc(name)}</text>')
            for target, ops in ((front, op_front), (back, op_back)):
                target.append(
                    f'<g opacity="0"><animateMotion dur="{o["dur"]}s" begin="{beg:.2f}s" repeatCount="indefinite" keyPoints="{kp}" '
                    f'keyTimes="{kt}" calcMode="linear"><mpath xlink:href="#o{oi}" href="#o{oi}"/></animateMotion>'
                    f'<animate attributeName="opacity" values="{ops}" keyTimes="{kt}" dur="{o["dur"]}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
                    f'<g><animateTransform attributeName="transform" type="scale" values="{sc}" keyTimes="{kt}" dur="{o["dur"]}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
                    f'{pill}</g></g>')

    style = """
  .pulse { animation: pulse 2.6s ease-in-out infinite; transform-origin: 600px 300px; }
  @keyframes pulse { 50% { transform: scale(1.18); opacity: .5 } }
  .wave { animation: wave 3.2s ease-out infinite; transform-origin: 600px 300px; }
  .w2 { animation-delay: 1.6s }
  @keyframes wave { from { transform: scale(.4); opacity: .8 } to { transform: scale(2.4); opacity: 0 } }
"""
    legend = [("CORE STACK", RED), ("3D & POST", HOT), ("TOOLING & BUILD", RED2)]
    leg = "".join(f'<circle cx="{410 + i * 150}" cy="{H - 34}" r="5" fill="{c}"/><text x="{422 + i * 150}" y="{H - 30}" fill="{GREY}" font-size="12" letter-spacing="2">{esc(t)}</text>'
                  for i, (t, c) in enumerate(legend))
    return svg_open(W, H, "T3X arsenal: Python, C++, Java, Lua, TypeScript, JavaScript, PostgreSQL, Blender, Cinema 4D, Redshift, Adobe suite and tooling", style) + f"""<defs>{defs_common(W, H)}
  {"".join(defs)}
  <radialGradient id="cg"><stop offset="0" stop-color="{RED}" stop-opacity=".7"/><stop offset=".5" stop-color="{RED3}" stop-opacity=".25"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient>
  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{RED}" fill-opacity=".12"/></pattern>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>
<rect width="{W}" height="{H}" rx="16" fill="url(#dots)"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="none" stroke="{RED}" stroke-opacity=".4"/>
<g class="mono">
{"".join(rings)}
{"".join(back)}
<circle cx="{cx}" cy="{cy}" r="150" fill="url(#cg)" class="pulse"/>
<circle cx="{cx}" cy="{cy}" r="60" fill="none" stroke="{RED}" stroke-width="2" class="wave"/>
<circle cx="{cx}" cy="{cy}" r="60" fill="none" stroke="{RED}" stroke-width="2" class="wave w2"/>
<g filter="url(#glow)">{core}</g>
<text x="{cx}" y="{cy + 5}" text-anchor="middle" fill="{WHITE}" font-size="15" font-weight="700" letter-spacing="4" filter="url(#glow)">T3X</text>
{"".join(front)}
<text x="40" y="52" fill="{WHITE}" font-size="15" font-weight="700" letter-spacing="4">ORBITAL LOADOUT <tspan fill="{RED}">// {sum(len(o["items"]) for o in orbits)} MODULES ONLINE</tspan></text>
<text x="1160" y="52" text-anchor="end" fill="{GREY}" font-size="12" letter-spacing="3">GRAVITY WELL <tspan fill="{RED}" class="blink">●</tspan></text>
{leg}
</g>
{overlay(W, H, grain=False)}
</svg>
"""


# ================================================================ RENDER PIPELINE
def pipeline() -> str:
    W, H = 1200, 360
    nodes = [("KONZEPT", "Idee & Blockout", ""), ("GEOMETRY", "Nodes · Prozedural", ""),
             ("SHADING", "PBR · physikalisch", "korrekt"), ("RENDER", "Cycles · EEVEE", "Redshift"),
             ("EXR", "Multi-Pass · AOVs", ""), ("COMP", "Cryptomatte", "Masken"),
             ("FINAL", "After Effects", "Premiere Pro")]
    n = len(nodes)
    nw, nh, gap = 136, 118, 168
    y = 170
    xs = [600 + (i - (n - 1) / 2) * gap for i in range(n)]
    T = 9.0
    link, dwell = .85, .22
    # timeline (fractions)
    arrive = []
    t = .3
    for i in range(n):
        arrive.append(t / T)
        t += dwell + (link if i < n - 1 else 0)
    done = t / T
    # packet path through node centres
    path = "M" + " L".join(f"{x:.0f} {y}" for x in xs)
    kp, kt = ["0"], ["0"]
    for i in range(n):
        frac = i / (n - 1)
        kp += [f"{frac:.4f}", f"{frac:.4f}"]
        kt += [f"{arrive[i]:.4f}", f"{arrive[i] + dwell / T:.4f}"]
    kp += [kp[-1]]
    kt += ["1"]
    # first key: packet waits at start
    kp[1], kt[1] = "0", f"{arrive[0]:.4f}"
    packet = (f'<g filter="url(#glow2)"><circle r="7" fill="{WHITE}"><animateMotion path="{path}" dur="{T}s" repeatCount="indefinite" '
              f'keyPoints="{";".join(kp)}" keyTimes="{";".join(kt)}" calcMode="linear"/>'
              f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{done:.3f};{done + .02:.3f};1" dur="{T}s" repeatCount="indefinite"/></circle></g>')

    out = []
    for i, (title, s1, s2) in enumerate(nodes):
        x = xs[i]
        a = arrive[i]
        kt_on = f"0;{a:.3f};{a + .01:.3f};{done + .02:.3f};{done + .06:.3f};1"
        out.append(f'<g transform="translate({x:.0f} {y})">')
        out.append(f'<rect x="{-nw / 2}" y="{-nh / 2}" width="{nw}" height="{nh}" rx="10" fill="{PANEL}" stroke="{RED}" stroke-opacity=".3" stroke-width="1.5">'
                   f'<animate attributeName="stroke-opacity" values=".3;.3;1;1;.3;.3" keyTimes="{kt_on}" dur="{T}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="fill" values="{PANEL};{PANEL};#3a0010;#1a0007;{PANEL};{PANEL}" keyTimes="{kt_on}" dur="{T}s" repeatCount="indefinite"/></rect>')
        out.append(f'<rect x="{-nw / 2}" y="{-nh / 2}" width="{nw}" height="{nh}" rx="10" fill="none" stroke="{RED}" stroke-width="3" filter="url(#glow2)" opacity="0">'
                   f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{a:.3f};{a + .01:.3f};{a + .12:.3f};1" dur="{T}s" repeatCount="indefinite"/></rect>')
        out.append(f'<text x="{-nw / 2 + 12}" y="{-nh / 2 + 22}" fill="{RED}" font-size="12" font-weight="700">0{i + 1}</text>')
        out.append(f'<rect x="{nw / 2 - 22}" y="{-nh / 2 + 12}" width="10" height="10" rx="2" fill="{DIM}">'
                   f'<animate attributeName="fill" values="{DIM};{DIM};{RED};{RED};{DIM};{DIM}" keyTimes="{kt_on}" dur="{T}s" repeatCount="indefinite"/></rect>')
        out.append(f'<text x="0" y="4" text-anchor="middle" fill="{WHITE}" font-size="16" font-weight="700" letter-spacing="2">{title}</text>')
        out.append(f'<text x="0" y="28" text-anchor="middle" fill="{GREY}" font-size="11">{esc(s1)}</text>')
        if s2:
            out.append(f'<text x="0" y="43" text-anchor="middle" fill="{GREY}" font-size="11">{esc(s2)}</text>')
        out.append("</g>")
    links = []
    for i in range(n - 1):
        x1, x2 = xs[i] + nw / 2, xs[i + 1] - nw / 2
        links.append(f'<line x1="{x1:.0f}" y1="{y}" x2="{x2:.0f}" y2="{y}" stroke="{RED}" stroke-opacity=".35" stroke-width="2" stroke-dasharray="4 5" class="flow"/>'
                     f'<path d="M{x2 - 7:.0f} {y - 5} L{x2:.0f} {y} L{x2 - 7:.0f} {y + 5}" fill="none" stroke="{RED}" stroke-width="2"/>')
    # progress bar
    bar = (f'<rect x="60" y="288" width="1080" height="6" rx="3" fill="{DIM}"/>'
           f'<rect x="60" y="288" width="0" height="6" rx="3" fill="{RED}" filter="url(#glow)">'
           f'<animate attributeName="width" values="0;0;1080;1080;0" keyTimes="0;{arrive[0]:.3f};{done:.3f};.97;1" dur="{T}s" repeatCount="indefinite"/></rect>')
    complete = (f'<text x="1140" y="320" text-anchor="end" fill="{RED}" font-size="13" font-weight="700" letter-spacing="3" opacity="0">✓ FRAME RENDERED'
                f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{done:.3f};{done + .01:.3f};.97;1" dur="{T}s" repeatCount="indefinite"/></text>'
                f'<text x="1140" y="320" text-anchor="end" fill="{GREY}" font-size="13" letter-spacing="3">'
                f'RENDERING<tspan class="blink">_</tspan>'
                f'<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;{done:.3f};{done + .01:.3f};.97;1" dur="{T}s" repeatCount="indefinite"/></text>')
    style = """
  .flow { animation: flow .7s linear infinite; }
  @keyframes flow { to { stroke-dashoffset: -18 } }
"""
    return svg_open(W, H, "T3X 3D render pipeline: concept, geometry nodes, PBR shading, render, multi-pass EXR, cryptomatte comp, final", style) + f"""<defs>{defs_common(W, H)}
  <pattern id="bp" width="30" height="30" patternUnits="userSpaceOnUse"><path d="M30 0H0V30" fill="none" stroke="{RED}" stroke-opacity=".07"/></pattern>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>
<rect width="{W}" height="{H}" rx="16" fill="url(#bp)"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="none" stroke="{RED}" stroke-opacity=".4"/>
<g class="mono">
  <text x="40" y="52" fill="{WHITE}" font-size="15" font-weight="700" letter-spacing="4">RENDER_PIPELINE<tspan fill="{RED}">.blend</tspan></text>
  <text x="1160" y="52" text-anchor="end" fill="{GREY}" font-size="12" letter-spacing="3">MULTI-PASS <tspan fill="{RED}">//</tspan> CRYPTOMATTE <tspan fill="{RED}">//</tspan> EXR</text>
  {"".join(links)}
  {packet}
  {"".join(out)}
  {bar}
  <text x="60" y="320" fill="{GREY}" font-size="13" letter-spacing="3">FRAME <tspan fill="{WHITE}">0001</tspan> / 0240</text>
  {complete}
</g>
{overlay(W, H, grain=False)}
</svg>
"""


# ================================================================ REPO DEVOURER (snake)
REPOS = ["Chess-solver", "MannisBuzzerBot", "Discord-Quest-Spoofer", "tipper-schneideprogramm",
         "TENTIX-Client", "CinepalastManager", "TentixTV"]


def snake() -> str:
    W, H = 1200, 620
    C = 20               # cell size
    ox, oy = 40, 96      # arena origin
    cols, rows = 56, 24
    # rectilinear loop, in cell coords
    wp = [(3, 3), (52, 3), (52, 10), (9, 10), (9, 16), (52, 16), (52, 21), (3, 21), (3, 3)]
    pts = [(ox + c * C + C / 2, oy + r * C + C / 2) for c, r in wp]
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    L = sum(segs)
    speed = 210.0
    T = L / speed
    path = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)

    def at(s):
        s %= L
        for i, sl in enumerate(segs):
            if s <= sl:
                (x1, y1), (x2, y2) = pts[i], pts[i + 1]
                return x1 + (x2 - x1) * s / sl, y1 + (y2 - y1) * s / sl
            s -= sl
        return pts[-1]

    nseg, gap = 24, 19.0
    H0 = nseg * gap / speed + 1.0         # head lead (seconds), keeps every segment "started"

    def hit_time(s):                      # time (in [0,T)) when head reaches arc length s
        return ((s / speed) - H0) % T

    # repo cards: arc positions
    card_s = [0.09, 0.24, 0.36, 0.47, 0.62, 0.76, 0.90]
    cards, fx, meals = [], [], []
    hits = []
    for name, fr in zip(REPOS, card_s):
        s = fr * L
        x, y = at(s)
        th = hit_time(s)
        hits.append((th, name))
        w = len(name) * 8.1 + 52
        pre = .06
        b = th - pre * T
        kt = f"0;{pre - .012:.3f};{pre:.3f};{pre + .006:.3f};{pre + .5:.3f};{pre + .52:.3f};{pre + .53:.3f};{pre + .56:.3f};1"
        card = (f'<g transform="translate({x:.0f} {y:.0f})">'
                f'<g><animateTransform attributeName="transform" type="scale" values="1;1;1.18;.2;.2;1.1;.9;1;1" keyTimes="{kt}" dur="{T:.2f}s" begin="{b:.2f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="1;1;1;0;0;1;.3;1;1" keyTimes="{kt}" dur="{T:.2f}s" begin="{b:.2f}s" repeatCount="indefinite"/>'
                f'<rect x="{-w / 2:.0f}" y="-19" width="{w:.0f}" height="38" rx="7" fill="{PANEL}" stroke="{RED}" stroke-width="1.5">'
                f'<animate attributeName="fill" values="{PANEL};{PANEL};#fff;{PANEL};{PANEL}" keyTimes="0;{pre - .012:.3f};{pre:.3f};{pre + .006:.3f};1" dur="{T:.2f}s" begin="{b:.2f}s" repeatCount="indefinite"/></rect>'
                # repo glyph
                f'<g transform="translate({-w / 2 + 14:.0f} -8)" fill="none" stroke="{RED}" stroke-width="1.6">'
                f'<path d="M2 0 H14 V14 H4 a2 2 0 0 1 -2 -2 Z M2 12 a2 2 0 0 1 2 -2 H14"/></g>'
                f'<text x="{-w / 2 + 38:.0f}" y="5" fill="{WHITE}" font-size="13" font-weight="700">{esc(name)}</text>'
                f'</g></g>')
        cards.append(card)
        # explosion shards
        for k in range(16):
            ang = 2 * math.pi * k / 16 + random.uniform(-.2, .2)
            dist = random.uniform(40, 95)
            sz = random.choice((3, 4, 5, 6))
            col = random.choice((RED, RED, HOT, WHITE))
            dx, dy = dist * math.cos(ang), dist * math.sin(ang)
            kt2 = f"0;{pre:.3f};{pre + .05:.3f};1"
            fx.append(f'<rect x="{x - sz / 2:.0f}" y="{y - sz / 2:.0f}" width="{sz}" height="{sz}" fill="{col}" opacity="0">'
                      f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;{dx:.0f} {dy:.0f};{dx:.0f} {dy:.0f}" keyTimes="{kt2}" dur="{T:.2f}s" begin="{b:.2f}s" repeatCount="indefinite"/>'
                      f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="{kt2}" dur="{T:.2f}s" begin="{b:.2f}s" repeatCount="indefinite"/></rect>')
        # shockwave
        fx.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="10" fill="none" stroke="{RED}" stroke-width="3" opacity="0">'
                  f'<animate attributeName="r" values="10;10;90;90" keyTimes="0;{pre:.3f};{pre + .04:.3f};1" dur="{T:.2f}s" begin="{b:.2f}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{pre:.3f};{pre + .04:.3f};1" dur="{T:.2f}s" begin="{b:.2f}s" repeatCount="indefinite"/></circle>')
        # popup text
        fx.append(f'<text x="{x:.0f}" y="{y - 30:.0f}" text-anchor="middle" fill="{RED}" font-size="14" font-weight="700" letter-spacing="2" opacity="0">+1 REPO DEVOURED'
                  f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -40;0 -40" keyTimes="0;{pre:.3f};{pre + .08:.3f};1" dur="{T:.2f}s" begin="{b:.2f}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{pre:.3f};{pre + .08:.3f};1" dur="{T:.2f}s" begin="{b:.2f}s" repeatCount="indefinite"/></text>')

    # pellets (contribution cells along the track)
    pellets = []
    s = 30.0
    card_zone = [fr * L for fr in card_s]
    while s < L - 10:
        if all(abs(s - cz) > 95 for cz in card_zone):
            x, y = at(s)
            th = hit_time(s)
            col = random.choice((RED3, RED2, RED, "#4d000e"))
            b = th - .002 * T
            pellets.append(f'<rect x="{x - 5:.0f}" y="{y - 5:.0f}" width="10" height="10" rx="2" fill="{col}">'
                           f'<animate attributeName="opacity" values="1;0;0;1" keyTimes="0;.003;.55;.6" dur="{T:.2f}s" begin="{b:.2f}s" repeatCount="indefinite"/></rect>')
        s += 40

    # background contribution grid
    grid = []
    for r in range(rows):
        for c in range(cols):
            v = random.random()
            if v < .6:
                continue
            elif v < .85:
                col, op = RED, .08
            elif v < .96:
                col, op = RED, .15
            else:
                col, op = RED, .26
            grid.append(f'<rect x="{ox + c * C + 3}" y="{oy + r * C + 3}" width="{C - 6}" height="{C - 6}" rx="2" fill="{col}" fill-opacity="{op}"/>')

    # snake body
    body = []
    for k in range(nseg, 0, -1):
        t = k / nseg
        sz = 16 - 6 * t
        r = int(255 * (1 - t) + 0x60 * t)
        g = int(0x50 * (1 - t) ** 3)
        col = f"#{r:02x}{g:02x}{int(0x60 * (1 - t) ** 2 + 0x12 * t):02x}"
        beg = -(H0 - k * gap / speed)
        body.append(f'<rect x="{-sz / 2:.1f}" y="{-sz / 2:.1f}" width="{sz:.1f}" height="{sz:.1f}" rx="3" fill="{col}">'
                    f'<animateMotion path="{path}" dur="{T:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite" rotate="auto"/></rect>')
    head = (f'<g><animateMotion path="{path}" dur="{T:.2f}s" begin="{-H0:.2f}s" repeatCount="indefinite" rotate="auto"/>'
            f'<path d="M-13 -13 H7 L15 -6 V6 L7 13 H-13 Z" fill="{RED}" stroke="#FFB3BF" stroke-width="1.5"/>'
            f'<rect x="0" y="-10" width="7" height="6" fill="{WHITE}"/><rect x="0" y="4" width="7" height="6" fill="{WHITE}"/>'
            f'<rect x="4" y="-9" width="3" height="4" fill="{BG}"/><rect x="4" y="5" width="3" height="4" fill="{BG}"/>'
            f'<path d="M15 0 H26 M26 0 l5 -4 M26 0 l5 4" stroke="{WHITE}" stroke-width="1.8" fill="none">'
            f'<animate attributeName="opacity" values="1;0;1;1;0" dur=".9s" repeatCount="indefinite"/></path></g>')

    # LAST MEAL ticker + screen shake
    hits.sort()
    meal_txt = []
    for i, (th, name) in enumerate(hits):
        a = th / T
        bnext = hits[(i + 1) % len(hits)][0] / T
        if bnext > a:
            vals, kt = "0;1;0;0", f"0;{a:.4f};{bnext:.4f};1"
            vals, kt = "0;0;1;0;0", f"0;{max(a - .0001, 0):.4f};{a:.4f};{bnext:.4f};1"
        else:  # wraps around
            vals, kt = "1;0;1;1", f"0;{bnext:.4f};{a:.4f};1"
        meal_txt.append(f'<text x="935" y="66" fill="{WHITE}" font-size="13" font-weight="700" letter-spacing="1" opacity="0">{esc(name)}'
                        f'<animate attributeName="opacity" values="{vals}" keyTimes="{kt}" dur="{T:.2f}s" calcMode="discrete" repeatCount="indefinite"/></text>')
    meals = "".join(meal_txt)

    sh_v, sh_k = ["0 0"], ["0"]
    for th, _ in hits:
        a = th / T
        for d, off in ((0, "0 0"), (.003, "-5 3"), (.006, "4 -3"), (.009, "-2 1"), (.012, "0 0")):
            t = a + d
            if 0 < t < 1 and float(sh_k[-1]) < t:
                sh_v.append(off)
                sh_k.append(f"{t:.4f}")
    sh_v.append("0 0")
    sh_k.append("1")
    shake = f'<animateTransform attributeName="transform" type="translate" values="{";".join(sh_v)}" keyTimes="{";".join(sh_k)}" dur="{T:.2f}s" calcMode="discrete" repeatCount="indefinite"/>'

    # hunger bar: drains, refills at each hit
    hb_v, hb_k = [], []
    prev_a, prev_val = 0.0, None
    seq = [(th / T) for th, _ in hits]
    # value just after a hit = 1, linear drain to .25 until next hit
    first = seq[0]
    last = seq[-1]
    gap_wrap = (1 - last) + first
    v0 = 1 - .75 * ((1 - last) / gap_wrap)
    hb_v.append(f"{v0 * 300:.0f}")
    hb_k.append("0")
    for i, a in enumerate(seq):
        nxt = seq[i + 1] if i + 1 < len(seq) else None
        hb_v.append(f"{.25 * 300:.0f}" if i else f"{.25 * 300:.0f}")
        hb_k.append(f"{a:.4f}")
        hb_v.append("300")
        hb_k.append(f"{a + .004:.4f}")
    hb_v.append(f"{v0 * 300:.0f}")
    hb_k.append("1")

    style = """
  .scanline { animation: sl 3.5s linear infinite; }
  @keyframes sl { from { transform: translateY(96px) } to { transform: translateY(576px) } }
"""
    return svg_open(W, H, "Repo Devourer: an animated red snake eating T3X's GitHub repositories", style) + f"""<defs>{defs_common(W, H)}
  <linearGradient id="slg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{RED}" stop-opacity="0"/><stop offset="1" stop-color="{RED}" stop-opacity=".25"/></linearGradient>
  <linearGradient id="hb" x1="0" x2="1"><stop offset="0" stop-color="{RED3}"/><stop offset="1" stop-color="{RED}"/></linearGradient>
  <pattern id="cell" x="{ox}" y="{oy}" width="{C}" height="{C}" patternUnits="userSpaceOnUse"><rect x="3" y="3" width="{C - 6}" height="{C - 6}" rx="2" fill="{RED}" fill-opacity=".05"/></pattern>
  <clipPath id="arena"><rect x="{ox}" y="{oy}" width="{cols * C}" height="{rows * C}" rx="8"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="none" stroke="{RED}" stroke-opacity=".45"/>
<g class="mono">
  <text x="40" y="52" fill="{WHITE}" font-size="18" font-weight="700" letter-spacing="5">REPO_DEVOURER<tspan fill="{RED}">.exe</tspan></text>
  <text x="40" y="74" fill="{GREY}" font-size="12" letter-spacing="3">TARGET: github.com/<tspan fill="{RED}">TentixTV</tspan> // {len(REPOS)} REPOS IN RANGE</text>
  <text x="820" y="52" fill="{GREY}" font-size="12" letter-spacing="3">HUNGER</text>
  <rect x="820" y="62" width="100" height="8" rx="2" fill="{DIM}"/>
  <rect x="820" y="62" width="100" height="8" rx="2" fill="url(#hb)" filter="url(#glow)">
    <animate attributeName="width" values="{";".join(str(int(int(v) / 3)) for v in hb_v)}" keyTimes="{";".join(hb_k)}" dur="{T:.2f}s" repeatCount="indefinite"/>
  </rect>
  <text x="935" y="48" fill="{GREY}" font-size="11" letter-spacing="3">LAST MEAL</text>
  {meals}
  <circle cx="1150" cy="47" r="6" fill="{RED}" class="blink" filter="url(#glow)"/>
  <text x="1138" y="52" text-anchor="end" fill="{RED}" font-size="12" letter-spacing="3">LIVE</text>

  <g>{shake}
    <g clip-path="url(#arena)">
      <rect x="{ox}" y="{oy}" width="{cols * C}" height="{rows * C}" fill="#08080b"/>
      <rect x="{ox}" y="{oy}" width="{cols * C}" height="{rows * C}" fill="url(#cell)"/>
      {"".join(grid)}
      <path d="{path}" fill="none" stroke="{RED}" stroke-opacity=".12" stroke-width="20" stroke-linejoin="round"/>
      <path d="{path}" fill="none" stroke="{RED}" stroke-opacity=".35" stroke-width="1" stroke-dasharray="2 8"/>
      {"".join(pellets)}
      {"".join(cards)}
      <g filter="url(#glow)">{"".join(body)}{head}</g>
      {"".join(fx)}
      <rect class="scanline" x="{ox}" y="0" width="{cols * C}" height="30" fill="url(#slg)"/>
    </g>
    <rect x="{ox}" y="{oy}" width="{cols * C}" height="{rows * C}" rx="8" fill="none" stroke="{RED}" stroke-opacity=".6" filter="url(#glow)"/>
  </g>
  <text x="40" y="{H - 14}" fill="{GREY}" font-size="11" letter-spacing="3">SNAKE.LEN <tspan fill="{RED}">{nseg + 1}</tspan>  //  SPEED <tspan fill="{RED}">{speed:.0f}px/s</tspan>  //  LOOP <tspan fill="{RED}">{T:.1f}s</tspan></text>
  <text x="1160" y="{H - 14}" text-anchor="end" fill="{GREY}" font-size="11" letter-spacing="3">Kein Repo ist sicher.<tspan fill="{RED}" class="blink"> █</tspan></text>
</g>
{overlay(W, H, grain=False)}
</svg>
"""


# ================================================================ FOOTER
def footer() -> str:
    W, H = 1200, 220
    seg = "M0 0 h120 l8 -8 l8 8 h54 l6 12 l10 -56 l11 74 l9 -30 h64 l10 -10 l10 10 h290"
    ekg = " ".join(seg.replace("M0 0", f"M{k * 600} 0") for k in range(4))
    return svg_open(W, H, "End of transmission — T3X, Leipzig") + f"""<defs>{defs_common(W, H)}
  <linearGradient id="fl" x1="0" x2="1"><stop offset="0" stop-color="{BG}"/><stop offset=".15" stop-color="{BG}" stop-opacity="0"/><stop offset=".85" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="{BG}"/>
<g transform="translate(0 70)" filter="url(#glow)" stroke="{RED}" stroke-width="2" fill="none">
  <path d="{ekg}"><animateTransform attributeName="transform" type="translate" values="0 0;-600 0" dur="2.4s" repeatCount="indefinite"/></path>
</g>
<rect width="{W}" height="120" fill="url(#fl)"/>
{logo(600, 140, s=.28, gap=6, depth=6, idp="fl", glitch=False, shine=True)}
<g class="mono" text-anchor="middle">
  <text x="600" y="190" fill="{RED}" font-size="14" font-weight="700" letter-spacing="7">[ END OF TRANSMISSION ]<tspan class="blink" fill="{WHITE}"> █</tspan></text>
  <text x="600" y="210" fill="{GREY}" font-size="11" letter-spacing="4">T3X // SOFTWARE ARCHITECTURE &amp; 3D ART • LEIPZIG, GERMANY</text>
</g>
{overlay(W, H, grain=False)}
</svg>
"""


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "hero.svg": hero(),
        "identity.svg": identity(),
        "arsenal.svg": orbit(),
        "pipeline.svg": pipeline(),
        "devourer.svg": snake(),
        "footer.svg": footer(),
        "sec-01.svg": section("01", "IDENTITY", "WHO IS T3X // PERSONNEL FILE"),
        "sec-02.svg": section("02", "ARSENAL", "LANGUAGES · 3D · TOOLING // ORBITAL LOADOUT"),
        "sec-03.svg": section("03", "RENDER PIPELINE", "FROM CONCEPT TO FINAL FRAME"),
        "sec-04.svg": section("04", "REPO DEVOURER", "NOTHING IS SAFE"),
        "sec-05.svg": section("05", "LIVE FEED", "DISCORD // COMMIT TELEMETRY"),
    }
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
        print(f"{name:14} {len(content.encode()) / 1024:7.1f} KB")
