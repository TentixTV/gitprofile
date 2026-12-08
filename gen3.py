#!/usr/bin/env python3
"""T3X // V4 — black & white, creepy, tiny red accents."""
import math
import random
import sys
from collections import deque
from pathlib import Path

import gen2 as g  # helpers (meshes, logo letters, decrypt, overlays)

OUT = Path(sys.argv[1])
random.seed(666)

# ---------------------------------------------------------------- palette (B/W + tiny red)
BG, PANEL = "#000000", "#0a0a0a"
W1, W2, W3, W4 = "#FFFFFF", "#BDBDBD", "#5c5c5c", "#161616"
GREY, DIM = "#8a8a8a", "#262626"
ACC = "#E0001B"          # the only colour. use sparingly.
MONO, DISPLAY = g.MONO, g.DISPLAY
esc = g.esc

# re-skin gen2 globals so its helpers render monochrome
g.BG, g.PANEL, g.RED, g.RED2, g.RED3, g.RED4 = BG, PANEL, W1, W2, W3, W4
g.HOT, g.WHITE, g.GREY, g.DIM = W2, W1, GREY, DIM

STYLE = g.COMMON_STYLE


def svg_open(w, h, label, style=""):
    return g.svg_open(w, h, label, style)


def defs_common(w, h):
    return g.defs_common(w, h)


def noise_layers(w, h, op=.07):
    """3 static noise frames toggled = cheap animated film grain."""
    f, out = [], []
    for i, seed in enumerate((3, 11, 29)):
        f.append(f'<filter id="nz{i}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="{seed}"/>'
                 f'<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1.1 -.15"/><feComposite operator="in" in2="SourceGraphic"/></filter>')
        vals = ";".join("1" if k == i else "0" for k in range(3))
        out.append(f'<rect width="{w}" height="{h}" fill="#fff" filter="url(#nz{i})" opacity="0">'
                   f'<animate attributeName="opacity" values="{vals.replace("1", str(op))}" dur=".24s" calcMode="discrete" repeatCount="indefinite"/></rect>')
    return "".join(f), "".join(out)


def vhs_bars(w, h):
    """rolling tracking-noise band."""
    return (f'<filter id="trk" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".004 .6" numOctaves="1" seed="4"/>'
            f'<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 2.2 -1"/><feComposite operator="in" in2="SourceGraphic"/></filter>',
            f'<rect x="0" y="-60" width="{w}" height="46" fill="#fff" filter="url(#trk)" opacity=".5">'
            f'<animate attributeName="y" values="-60;-60;{h + 20}" keyTimes="0;.55;1" dur="7s" repeatCount="indefinite"/></rect>')


def eye_icon(x, y, s=1.0, dur=5.0, delay=0.0):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M-14 0 Q0 -10 14 0 Q0 10 -14 0Z" fill="none" stroke="{W1}" stroke-width="1.6">'
            f'<animate attributeName="d" values="M-14 0 Q0 -10 14 0 Q0 10 -14 0Z;M-14 0 Q0 -10 14 0 Q0 10 -14 0Z;M-14 0 Q0 0 14 0 Q0 0 -14 0Z;M-14 0 Q0 -10 14 0 Q0 10 -14 0Z" '
            f'keyTimes="0;.9;.95;1" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/></path>'
            f'<circle r="3.6" fill="{W1}"><animate attributeName="r" values="3.6;3.6;0;3.6" keyTimes="0;.9;.95;1" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/></circle>'
            f'<circle r="1.3" fill="{ACC}"/></g>')


# ================================================================ SECTION HEADER (fixed beam)
def section(num, title, sub):
    W, H = 1200, 100
    tw = len(title) * 19.5
    xt = 150
    lx = xt + tw + 34
    style = f"""
  .gl {{ animation: gl 6s infinite steps(1); }}
  @keyframes gl {{ 0%,100% {{ transform: none; opacity: 0 }} 71% {{ opacity: .8; transform: translate(-5px,1px) }} 72.5% {{ transform: translate(4px,-1px) }} 74% {{ opacity: 0 }} }}
  .run {{ animation: run 3.4s cubic-bezier(.65,0,.35,1) infinite; }}
  @keyframes run {{ from {{ transform: translateX({lx - 140:.0f}px) }} to {{ transform: translateX({W}px) }} }}
  .flk {{ animation: flk 7s infinite steps(1); }}
  @keyframes flk {{ 0%,100% {{ opacity: 1 }} 40% {{ opacity: .35 }} 41% {{ opacity: 1 }} 42% {{ opacity: .6 }} 43% {{ opacity: 1 }} }}
"""
    return svg_open(W, H, f"{num} {title}", style) + f"""<defs>{defs_common(W, H)}
  <linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{W1}" stop-opacity=".7"/><stop offset="1" stop-color="{W1}" stop-opacity="0"/></linearGradient>
  <linearGradient id="bm" x1="0" x2="1"><stop offset="0" stop-color="{W1}" stop-opacity="0"/><stop offset="1" stop-color="{W1}"/></linearGradient>
  <linearGradient id="fadein" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".08" stop-color="#fff"/><stop offset=".9" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <mask id="lm"><rect x="{lx:.0f}" y="0" width="{W - lx - 30:.0f}" height="{H}" fill="url(#fadein)"/></mask>
</defs>
<rect width="{W}" height="{H}" rx="10" fill="#000"/>
<text x="18" y="76" font-family="{DISPLAY}" font-weight="900" font-size="72" fill="none" stroke="{W1}" stroke-width="1.4" class="flk">{num}</text>
<text x="18" y="76" font-family="{DISPLAY}" font-weight="900" font-size="72" fill="{W1}" fill-opacity=".06">{num}</text>
<g class="mono" font-weight="700" font-size="30" letter-spacing="4">
  <text x="{xt}" y="54" fill="{W3}" class="gl">{esc(title)}</text>
  <text x="{xt}" y="54" fill="{W1}">{esc(title)}</text>
</g>
<text x="{xt + 2}" y="82" class="mono" font-size="13" letter-spacing="3" fill="{GREY}">{esc(sub)}</text>
<g mask="url(#lm)">
  <rect x="{lx:.0f}" y="43" width="{W - lx:.0f}" height="1.2" fill="url(#ln)"/>
  <rect x="0" y="41.5" width="140" height="4" rx="2" fill="url(#bm)" class="run" filter="url(#glow)"/>
</g>
{eye_icon(W - 22, 44, .9, 5 + int(num) * .7, int(num) * .4)}
</svg>
"""


# ================================================================ HERO — THE WATCHER
def hero():
    W, H = 1200, 700
    cx, cy = 600, 250
    v, e = g.icosphere(1)
    sphere = g.mesh_svg(v, e, cx, cy, 200, 40, 30, tilt=.35, op_min=.04, op_max=.55, width=1, color=W1, wobble=.08, dot_r=1.6)

    # eye
    lid_open = "M-170 0 Q0 -150 170 0 Q0 150 -170 0Z"
    lid_shut = "M-170 0 Q0 -4 170 0 Q0 4 -170 0Z"
    lid_half = "M-170 0 Q0 -70 170 0 Q0 70 -170 0Z"
    blink_vals = f"{lid_open};{lid_open};{lid_shut};{lid_open};{lid_open};{lid_half};{lid_open};{lid_open}"
    blink_kt = "0;.42;.45;.48;.80;.84;.88;1"
    rays = "".join(f'<line x1="{30 * math.cos(a):.1f}" y1="{30 * math.sin(a):.1f}" x2="{76 * math.cos(a):.1f}" y2="{76 * math.sin(a):.1f}"/>'
                   for a in [i * 2 * math.pi / 48 for i in range(48)])
    look = ("0 0;0 0;-46 8;-46 8;38 -14;38 -14;12 22;12 22;0 0", "0;.08;.16;.34;.44;.6;.68;.86;1")
    eye = f"""<g transform="translate({cx} {cy})">
  <clipPath id="lid"><path d="{lid_open}"><animate attributeName="d" values="{blink_vals}" keyTimes="{blink_kt}" dur="9s" repeatCount="indefinite"/></path></clipPath>
  <g clip-path="url(#lid)">
    <rect x="-180" y="-130" width="360" height="260" fill="#e9e9e9"/>
    <rect x="-180" y="-130" width="360" height="260" fill="url(#sclera)"/>
    <g stroke="{W3}" stroke-width=".8" fill="none" opacity=".55">
      <path d="M-170 6 C-120 -2 -110 18 -84 10 S-60 -4 -52 8"/><path d="M-168 -10 C-140 -16 -120 -30 -96 -24"/>
      <path d="M170 -4 C130 4 120 -14 92 -6 S66 10 58 0"/><path d="M168 14 C140 22 118 30 96 24"/>
    </g>
    <g><animateTransform attributeName="transform" type="translate" values="{look[0]}" keyTimes="{look[1]}" dur="9s" repeatCount="indefinite" calcMode="spline"
        keySplines="0 0 1 1;.7 0 .2 1;0 0 1 1;.7 0 .2 1;0 0 1 1;.7 0 .2 1;0 0 1 1;.7 0 .2 1"/>
      <circle r="80" fill="#1a1a1a"/>
      <circle r="80" fill="url(#iris)"/>
      <g stroke="{W2}" stroke-opacity=".55" stroke-width="1">{rays}</g>
      <circle r="78" fill="none" stroke="#000" stroke-width="5"/>
      <circle r="52" fill="none" stroke="{W2}" stroke-opacity=".25" stroke-dasharray="2 4"/>
      <circle r="30" fill="#000"><animate attributeName="r" values="30;30;20;20;34;34;30" keyTimes="0;.3;.36;.6;.66;.9;1" dur="9s" repeatCount="indefinite"/></circle>
      <circle r="4" fill="{ACC}" opacity=".9"/>
      <ellipse cx="-22" cy="-24" rx="12" ry="8" fill="#fff" opacity=".85"/>
      <circle cx="18" cy="16" r="4" fill="#fff" opacity=".5"/>
    </g>
    <path d="{lid_open}" fill="url(#lidshade)"/>
  </g>
  <path d="{lid_open}" fill="none" stroke="{W1}" stroke-width="2.2"><animate attributeName="d" values="{blink_vals}" keyTimes="{blink_kt}" dur="9s" repeatCount="indefinite"/></path>
</g>"""

    # dust
    dust = []
    for _ in range(40):
        x, y = random.uniform(40, 1160), random.uniform(80, 640)
        d = random.uniform(8, 16)
        dx, dy = random.uniform(-40, 40), random.uniform(-60, -10)
        dust.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{random.choice((.8, 1, 1.3, 1.7))}" fill="#fff" opacity="0">'
                    f'<animateTransform attributeName="transform" type="translate" values="0 0;{dx:.0f} {dy:.0f}" dur="{d:.1f}s" begin="-{random.uniform(0, d):.1f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="0;.7;.2;.8;0" dur="{d:.1f}s" begin="-{random.uniform(0, d):.1f}s" repeatCount="indefinite"/></circle>')

    # logo (b/w extrude)
    s, gap = 1.02, 20
    lw, lh = 300 * s + 2 * gap, 130 * s
    lcx, lcy = 600, 488
    d = g.logo_paths(lcx - lw / 2, lcy - lh / 2, s, gap)
    extr = "".join(f'<path d="{d}" fill="#{int(0x10 + 0x30 * (1 - i / 14)):02x}{int(0x10 + 0x30 * (1 - i / 14)):02x}{int(0x10 + 0x30 * (1 - i / 14)):02x}" transform="translate({i * .9:.1f} {i * .9:.1f})"/>'
                   for i in range(14, 0, -1))
    glitch = ""
    for k, (y0, hh, col, dx) in enumerate(((lcy - 40, 14, W1, (-30, 24, -8)), (lcy + 6, 10, "#000", (36, -20, 10)), (lcy + 40, 9, W1, (-18, 28, -6)))):
        kt = f"0;{.78 + k * .01:.2f};{.79 + k * .01:.2f};{.81 + k * .01:.2f};{.83 + k * .01:.2f};{.84 + k * .01:.2f};1"
        glitch += (f'<clipPath id="hb{k}"><rect x="0" y="{y0}" width="1200" height="{hh}"/></clipPath>'
                   f'<g clip-path="url(#hb{k})"><path d="{d}" fill="{col}" stroke="{W1}" opacity="0">'
                   f'<animate attributeName="opacity" values="0;0;1;1;1;0;0" keyTimes="{kt}" dur="6.5s" calcMode="discrete" repeatCount="indefinite"/>'
                   f'<animateTransform attributeName="transform" type="translate" values="0;0;{dx[0]};{dx[1]};{dx[2]};0;0" keyTimes="{kt}" dur="6.5s" calcMode="discrete" repeatCount="indefinite"/></path></g>')
    logo = f"""<defs>
  <linearGradient id="lface" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#d8d8d8"/><stop offset="1" stop-color="#8f8f8f"/></linearGradient>
  <linearGradient id="lshine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <clipPath id="lclip"><path d="{d}"/></clipPath>
</defs>
<g transform="translate({lcx} {lcy}) skewX(-9) translate({-lcx} {-lcy})">
  {extr}
  <path d="{d}" fill="url(#lface)" stroke="#fff" stroke-width="1.2"/>
  <g clip-path="url(#lclip)"><rect y="{lcy - 90}" width="120" height="180" fill="url(#lshine)" transform="skewX(-20)">
    <animate attributeName="x" values="{lcx - 500};{lcx + 420};{lcx + 420}" keyTimes="0;.3;1" dur="5s" repeatCount="indefinite"/></rect></g>
  {glitch}
</g>"""

    # role cycler with a creepy interruption
    roles = [("SOFTWARE ARCHITECT", 3), ("3D TECHNICAL ARTIST", 3), ("SYSTEM ENGINEER", 3), ("VISUAL COMPOSITOR", 3), ("ER SIEHT DEINEN CODE.", .7)]
    tot = sum(d for _, d in roles)
    acc_t, rtx = 0.0, []
    for name, dd in roles:
        a, b = acc_t / tot, (acc_t + dd) / tot
        creepy = dd < 1
        col = ACC if creepy else W1
        if a == 0:
            vals, kt = "1;0;0", f"0;{b:.4f};1"
        else:
            vals, kt = "0;1;0;0", f"0;{a:.4f};{b:.4f};1"
        rtx.append(f'<text x="600" y="600" text-anchor="middle" fill="{col}" opacity="0">{esc(name)}'
                   f'<animate attributeName="opacity" values="{vals}" keyTimes="{kt}" dur="{tot}s" calcMode="discrete" repeatCount="indefinite"/></text>')
        acc_t += dd

    # marquee
    phrase = "SOFTWARE ARCHITECT ✕ 3D TECHNICAL ARTIST ✕ LEIPZIG ✕ HIGH PERFORMANCE ✕ CLEAN ARCHITECTURE ✕ ZERO COMPROMISE ✕ "
    marquee = f"""<clipPath id="mq"><rect x="0" y="628" width="{W}" height="28"/></clipPath>
<g clip-path="url(#mq)" class="mono" font-size="12" letter-spacing="4" fill="{W3}">
  <text x="0" y="647">{esc(phrase * 3)}<animateTransform attributeName="transform" type="translate" values="0 0;-{len(phrase) * 11.2:.0f} 0" dur="22s" repeatCount="indefinite"/></text>
</g>
<line x1="0" y1="628" x2="{W}" y2="628" stroke="{DIM}"/><line x1="0" y1="656" x2="{W}" y2="656" stroke="{DIM}"/>"""

    # VHS clock 03:33:3x
    clock = "".join(f'<text x="1148" y="{H - 92}" text-anchor="end" font-size="15" opacity="0">03:33:3{i} AM'
                    f'<animate attributeName="opacity" values="{";".join("1" if k == i else "0" for k in range(10))}" dur="10s" calcMode="discrete" repeatCount="indefinite"/></text>'
                    for i in range(10))
    nfilt, nlayers = noise_layers(W, H, .09)
    tfilt, tband = vhs_bars(W, H)
    style = """
  .shake { animation: shk 6.5s infinite steps(1); }
  @keyframes shk { 0%,100% { transform: none } 78% { transform: translate(-3px,1px) } 79% { transform: translate(3px,-2px) } 80% { transform: translate(-1px,0) } 81% { transform: none } }
  .flick { animation: fl 4s infinite steps(1); }
  @keyframes fl { 0%,100% { opacity: 1 } 47% { opacity: .82 } 48% { opacity: 1 } 73% { opacity: .9 } 74% { opacity: 1 } }
"""
    return svg_open(W, H, "T3X — Software Architect & 3D Technical Artist. A wireframe eye watches you.", style) + f"""<defs>{defs_common(W, H)}{nfilt}{tfilt}
  <radialGradient id="sclera"><stop offset=".35" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".85"/></radialGradient>
  <radialGradient id="iris"><stop offset="0" stop-color="#444"/><stop offset=".6" stop-color="#9a9a9a"/><stop offset=".95" stop-color="#2a2a2a"/></radialGradient>
  <linearGradient id="lidshade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".75"/><stop offset=".3" stop-color="#000" stop-opacity="0"/><stop offset=".8" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></linearGradient>
  <radialGradient id="halo" cx="50%" cy="36%" r="55%"><stop offset="0" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".9" fill="#fff" fill-opacity=".09"/></pattern>
</defs>
<rect width="{W}" height="{H}" fill="{BG}"/>
<rect width="{W}" height="{H}" fill="url(#dots)"/>
<rect width="{W}" height="{H}" fill="url(#halo)"/>
<g class="shake">
  <g class="flick">
    <g filter="url(#glow)">{sphere}</g>
    {eye}
  </g>
  {"".join(dust)}
  {logo}
</g>
<g class="mono" font-size="19" font-weight="700" letter-spacing="7">{"".join(rtx)}</g>
<rect x="822" y="584" width="11" height="20" fill="{W1}" class="blink"/>
{marquee}
<!-- VHS HUD -->
<g class="mono" font-size="20" font-weight="700" letter-spacing="3" fill="{W1}">
  <text x="52" y="66">▶ PLAY</text>
  <text x="52" y="92" font-size="13" fill="{GREY}">SP  //  T3X.SYS</text>
  <text x="1148" y="66" text-anchor="end"><tspan fill="{ACC}" class="blink">●</tspan> REC</text>
  <text x="1148" y="92" text-anchor="end" font-size="13" fill="{GREY}">CH 03 // LEIPZIG</text>
  <text x="52" y="{H - 92}" font-size="15">DEZ. 08 2026</text>
  {clock}
</g>
{tband}
{nlayers}
<rect width="{W}" height="{H}" fill="url(#scan)"/>
<rect width="{W}" height="{H}" fill="url(#vig)"/>
</svg>
"""


# ================================================================ SNAKE — a real, growing game
REPOS = g.REPOS


def simulate(cols, rows):
    body = [(9, 9), (8, 9), (7, 9), (6, 9)]
    d = (1, 0)
    grow = 0
    rnd = random.Random(31)
    foods = []

    def spawn():
        for _ in range(4000):
            c, r = rnd.randint(3, cols - 4), rnd.randint(3, rows - 2)
            hx, hy = body[0]
            if (c, r) in body or abs(c - hx) + abs(r - hy) < 14:
                continue
            if any(abs(c - fc) < 6 and abs(r - fr) < 3 for fc, fr, *_ in foods[-3:]):
                continue
            return (c, r)
        return (cols // 2, rows // 2)

    def bfs(start, goal, blocked):
        q, prev = deque([start]), {start: None}
        while q:
            cur = q.popleft()
            if cur == goal:
                break
            # prefer straight moves → fewer, cleaner turns
            dirs = [d] + [x for x in ((1, 0), (-1, 0), (0, 1), (0, -1)) if x != d]
            for dx, dy in dirs:
                n = (cur[0] + dx, cur[1] + dy)
                if 0 <= n[0] < cols and 0 <= n[1] < rows and n not in prev and n not in blocked:
                    prev[n] = cur
                    q.append(n)
        if goal not in prev:
            return None
        p = goal
        while prev[p] != start:
            p = prev[p]
        return p

    def area(start, blocked):
        seen, q = {start}, deque([start])
        while q and len(seen) < 300:
            x, y = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if 0 <= n[0] < cols and 0 <= n[1] < rows and n not in seen and n not in blocked:
                    seen.add(n)
                    q.append(n)
        return len(seen)

    frames = [dict(body=list(body), dir=d)]
    events = []           # (step, food_index)
    spawns = [0]
    target = spawn()
    foods.append((*target, 0))
    eaten = 0
    extra = 0
    while True:
        blocked = set(body if grow else body[:-1])
        nxt = bfs(body[0], target, blocked) if eaten < len(REPOS) else bfs(body[0], body[-1], set(body[:-1]))
        if nxt is None:
            opts = []
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (body[0][0] + dx, body[0][1] + dy)
                if 0 <= n[0] < cols and 0 <= n[1] < rows and n not in blocked:
                    opts.append((area(n, blocked | {n}), n))
            if not opts:
                break
            nxt = max(opts)[1]
        d = (nxt[0] - body[0][0], nxt[1] - body[0][1])
        body.insert(0, nxt)
        if grow:
            grow -= 1
        else:
            body.pop()
        step = len(frames)
        if eaten < len(REPOS) and nxt == target:
            events.append((step, eaten))
            eaten += 1
            grow += 4
            if eaten < len(REPOS):
                target = spawn()
                foods.append((*target, step))
                spawns.append(step)
        frames.append(dict(body=list(body), dir=d))
        if eaten == len(REPOS):
            extra += 1
            if extra > 14:
                break
        if len(frames) > 900:
            break
    return frames, foods, events


def snake():
    W, H = 1200, 680
    C = 24
    cols, rows = 46, 19
    ox, oy = 48, 118
    frames, foods, events = simulate(cols, rows)
    S = len(frames)
    dt = .1
    END = 46                       # end-sequence frames (~3.9 s)
    N = S + END                    # total discrete slots
    T = N * dt
    maxlen = max(len(f["body"]) for f in frames)

    def px(c):
        return ox + c[0] * C + C / 2, oy + c[1] * C + C / 2

    def frac(step):
        return step / N

    # ---------- segments
    segs = []
    for i in range(maxlen - 1, -1, -1):
        pos, vis = [], []
        first = None
        for f in frames:
            b = f["body"]
            if i < len(b):
                p = px(b[i])
                if first is None:
                    first = p
                pos.append(p)
                vis.append("1")
            else:
                pos.append(None)
                vis.append("0")
        # back-fill hidden positions with the first visible one (no sliding in)
        lastp = first
        for k in range(len(pos)):
            if pos[k] is None:
                pos[k] = lastp
            else:
                lastp = pos[k]
        pos += [pos[-1]] * (END + 1)
        vis += [vis[-1]] * END
        tv = ";".join(f"{x:.0f} {y:.0f}" for x, y in pos)
        t = i / max(maxlen - 1, 1)
        if i == 0:
            continue
        shade = int(255 - 150 * t)
        sz = 18 - 5 * t
        col = f"#{shade:02x}{shade:02x}{shade:02x}"
        segs.append(f'<g opacity="{vis[0]}"><animateTransform attributeName="transform" type="translate" values="{tv}" dur="{T:.2f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="{";".join(vis)}" dur="{T:.2f}s" calcMode="discrete" repeatCount="indefinite"/>'
                    f'<rect x="{-sz / 2:.1f}" y="{-sz / 2:.1f}" width="{sz:.1f}" height="{sz:.1f}" rx="3" fill="{col}"/></g>')
    # head
    hp = [px(f["body"][0]) for f in frames] + [px(frames[-1]["body"][0])] * (END + 1)
    ang = {(1, 0): 0, (0, 1): 90, (-1, 0): 180, (0, -1): 270}
    ha = [str(ang[f["dir"]]) for f in frames] + [str(ang[frames[-1]["dir"]])] * END
    head = (f'<g><animateTransform attributeName="transform" type="translate" values="{";".join(f"{x:.0f} {y:.0f}" for x, y in hp)}" dur="{T:.2f}s" repeatCount="indefinite"/>'
            f'<g><animateTransform attributeName="transform" type="rotate" values="{";".join(ha)}" dur="{T:.2f}s" calcMode="discrete" repeatCount="indefinite"/>'
            f'<path d="M-11 -11 H6 L12 -5 V5 L6 11 H-11 Z" fill="#fff"/>'
            f'<rect x="-1" y="-8" width="7" height="6" fill="#000"/><rect x="-1" y="2" width="7" height="6" fill="#000"/>'
            f'<rect x="3" y="-6" width="2" height="2" fill="{ACC}"/><rect x="3" y="4" width="2" height="2" fill="{ACC}"/>'
            f'<path d="M12 0 H22 M22 0 l4 -3 M22 0 l4 3" stroke="{ACC}" stroke-width="1.5" fill="none">'
            f'<animate attributeName="opacity" values="1;0;0;1;0" dur="1.1s" repeatCount="indefinite"/></path></g></g>')

    # ---------- the arena fills up: every visited cell stays lit
    visited = {}
    for k, f in enumerate(frames):
        c = f["body"][0]
        visited.setdefault(c, k)
    trail = []
    for c, k in visited.items():
        x, y = ox + c[0] * C, oy + c[1] * C
        a = frac(k)
        trail.append(f'<rect x="{x + 2}" y="{y + 2}" width="{C - 4}" height="{C - 4}" rx="2" fill="#fff" opacity="0">'
                     f'<animate attributeName="opacity" values="0;.11" keyTimes="0;{a:.4f}" dur="{T:.2f}s" calcMode="discrete" repeatCount="indefinite"/></rect>')

    # ---------- food / repos
    eat_step = {fi: st for st, fi in events}
    foods_svg, fx = [], []
    for fi, (c, r, sp) in enumerate(foods):
        if fi not in eat_step:
            continue
        name = REPOS[fi]
        x, y = px((c, r))
        es = eat_step[fi]
        a, b = frac(sp), frac(es)
        if sp == 0:
            vis_v, vis_k = "1;0", f"0;{b:.4f}"
        else:
            vis_v, vis_k = "0;1;0", f"0;{a:.4f};{b:.4f}"
        w = len(name) * 7.8 + 22
        lx = min(max(x, ox + w / 2 + 4), ox + cols * C - w / 2 - 4)
        foods_svg.append(
            f'<g opacity="0"><animate attributeName="opacity" values="{vis_v}" keyTimes="{vis_k}" dur="{T:.2f}s" calcMode="discrete" repeatCount="indefinite"/>'
            f'<line x1="{x:.0f}" y1="{y - 12:.0f}" x2="{lx:.0f}" y2="{y - 30:.0f}" stroke="{W3}"/>'
            f'<rect x="{lx - w / 2:.0f}" y="{y - 52:.0f}" width="{w:.0f}" height="24" rx="4" fill="#000" stroke="{W1}" stroke-width="1.2"/>'
            f'<text x="{lx:.0f}" y="{y - 35:.0f}" text-anchor="middle" fill="{W1}" font-size="12" font-weight="700" class="glt">{g.esc(name)}</text>'
            f'<rect x="{x - 9:.0f}" y="{y - 9:.0f}" width="18" height="18" rx="2" fill="#000" stroke="#fff" stroke-width="1.6">'
            f'<animate attributeName="stroke-opacity" values="1;.25;1" dur=".8s" repeatCount="indefinite"/></rect>'
            f'<path transform="translate({x - 5:.0f} {y - 6:.0f})" d="M1 0 H10 V11 H3 a2 2 0 0 1 -2 -2 Z M1 9 a2 2 0 0 1 2 -2 H10" fill="none" stroke="#fff" stroke-width="1.3"/>'
            f'<rect x="{x - 15:.0f}" y="{y - 15:.0f}" width="30" height="30" rx="4" fill="none" stroke="#fff" stroke-width="1">'
            f'<animate attributeName="opacity" values=".7;0" dur="1.2s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="scale" values="1;1" dur="1.2s" repeatCount="indefinite"/></rect></g>')
        # burst
        k0 = b
        k1 = min(b + .045, .999)
        for _ in range(14):
            an = random.uniform(0, 2 * math.pi)
            dist = random.uniform(30, 80)
            sz = random.choice((3, 4, 5))
            col = ACC if random.random() < .18 else "#fff"
            fx.append(f'<rect x="{x - sz / 2:.0f}" y="{y - sz / 2:.0f}" width="{sz}" height="{sz}" fill="{col}" opacity="0">'
                      f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;{dist * math.cos(an):.0f} {dist * math.sin(an):.0f};{dist * math.cos(an):.0f} {dist * math.sin(an):.0f}" keyTimes="0;{k0:.4f};{k1:.4f};1" dur="{T:.2f}s" repeatCount="indefinite"/>'
                      f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{k0 - .0001:.4f};{k0:.4f};{k1:.4f};1" dur="{T:.2f}s" repeatCount="indefinite"/></rect>')
        fx.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="8" fill="none" stroke="#fff" stroke-width="2" opacity="0">'
                  f'<animate attributeName="r" values="8;8;70;70" keyTimes="0;{k0:.4f};{k1:.4f};1" dur="{T:.2f}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{k0 - .0001:.4f};{k0:.4f};{k1:.4f};1" dur="{T:.2f}s" repeatCount="indefinite"/></circle>')
        k2 = min(b + .08, .999)
        fx.append(f'<text x="{x:.0f}" y="{y - 24:.0f}" text-anchor="middle" fill="{ACC}" font-size="13" font-weight="700" letter-spacing="2" opacity="0">+1 REPO // +4 LÄNGE'
                  f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -36;0 -36" keyTimes="0;{k0:.4f};{k2:.4f};1" dur="{T:.2f}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{k0 - .0001:.4f};{k0:.4f};{k2:.4f};1" dur="{T:.2f}s" repeatCount="indefinite"/></text>')

    # ---------- flash + shake on each meal
    fl_v, fl_k, sh_v, sh_k = ["0"], ["0"], ["0 0"], ["0"]
    for st, _ in events:
        a = frac(st)
        for dd, v in ((-.0002, "0"), (0, ".22"), (.006, "0")):
            if float(fl_k[-1]) < a + dd < 1:
                fl_v.append(v)
                fl_k.append(f"{a + dd:.4f}")
        for dd, off in ((0, "-4 2"), (.003, "4 -2"), (.006, "-2 1"), (.009, "0 0")):
            if float(sh_k[-1]) < a + dd < 1:
                sh_v.append(off)
                sh_k.append(f"{a + dd:.4f}")
    fl_v.append("0"); fl_k.append("1"); sh_v.append("0 0"); sh_k.append("1")

    # ---------- HUD counters
    def counter(x, y, values_at, fmt, anchor="start", size=15, col=W1):
        """values_at: list of (step, value) sorted; first at step 0."""
        out = []
        for i, (st, val) in enumerate(values_at):
            a = frac(st)
            b = frac(values_at[i + 1][0]) if i + 1 < len(values_at) else 1.0
            if a == 0:
                vv, kk = ("1;0", f"0;{b:.4f}") if b < 1 else ("1", "0")
            else:
                vv, kk = ("0;1;0", f"0;{a:.4f};{b:.4f}") if b < 1 else ("0;1", f"0;{a:.4f}")
            out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="700" fill="{col}" opacity="0">{fmt(val)}'
                       f'<animate attributeName="opacity" values="{vv}" keyTimes="{kk}" dur="{T:.2f}s" calcMode="discrete" repeatCount="indefinite"/></text>')
        return "".join(out)

    repo_cnt = [(0, 0)] + [(st, i + 1) for i, (st, _) in enumerate(events)]
    lens, last = [], None
    for k, f in enumerate(frames):
        L = len(f["body"])
        if L != last:
            lens.append((k, L))
            last = L
    meals = [(0, "—")] + [(st, REPOS[fi]) for st, fi in events]

    # satiation bar (the thing that fills)
    bw = 220
    sb_v, sb_k = ["0"], ["0"]
    for i, (st, _) in enumerate(events):
        a = frac(st)
        sb_v += [f"{bw * i / len(REPOS):.0f}", f"{bw * (i + 1) / len(REPOS):.0f}"]
        sb_k += [f"{a:.4f}", f"{min(a + .012, .999):.4f}"]
    sb_v.append(sb_v[-1]); sb_k.append("1")

    # ---------- end sequence
    e0 = frac(S)
    end = f"""<g opacity="0">
  <animate attributeName="opacity" values="0;0;1;1" keyTimes="0;{e0:.4f};{e0 + .012:.4f};1" dur="{T:.2f}s" repeatCount="indefinite"/>
  <rect x="{ox}" y="{oy}" width="{cols * C}" height="{rows * C}" fill="#000" opacity=".86"/>
  <text x="600" y="{oy + 190}" text-anchor="middle" fill="#fff" font-size="30" font-weight="700" letter-spacing="10">ALLE REPOS GEFRESSEN</text>
  <text x="600" y="{oy + 236}" text-anchor="middle" fill="{GREY}" font-size="15" letter-spacing="6">{len(REPOS)}/{len(REPOS)}  //  LÄNGE {maxlen}  //  SATT: 100%</text>
  <text x="600" y="{oy + 300}" text-anchor="middle" fill="{ACC}" font-size="18" font-weight="700" letter-spacing="8" opacity="0">…ER IST IMMER NOCH HUNGRIG.
    <animate attributeName="opacity" values="0;0;1;.2;1;1" keyTimes="0;{e0 + .05:.4f};{e0 + .052:.4f};{e0 + .06:.4f};{e0 + .065:.4f};1" dur="{T:.2f}s" calcMode="discrete" repeatCount="indefinite"/></text>
</g>"""

    grid_bg = []
    for r in range(rows):
        for c in range(cols):
            v = random.random()
            if v > .86:
                grid_bg.append(f'<rect x="{ox + c * C + 2}" y="{oy + r * C + 2}" width="{C - 4}" height="{C - 4}" rx="2" fill="#fff" fill-opacity="{random.choice((.03, .05, .07))}"/>')

    nfilt, nlayers = noise_layers(W, H, .06)
    style = """
  .glt { animation: glt 3s infinite steps(1); }
  @keyframes glt { 0%,100% { opacity: 1 } 61% { opacity: .2 } 62% { opacity: 1 } 63% { opacity: .5 } 64% { opacity: 1 } }
  .sl { animation: sl 4s linear infinite; }
  @keyframes sl { from { transform: translateY(118px) } to { transform: translateY(574px) } }
"""
    return svg_open(W, H, "Repo Devourer: a black and white Snake game that eats T3X's GitHub repositories and grows with every meal", style) + f"""<defs>{defs_common(W, H)}{nfilt}
  <pattern id="cell" x="{ox}" y="{oy}" width="{C}" height="{C}" patternUnits="userSpaceOnUse"><rect x="2" y="2" width="{C - 4}" height="{C - 4}" rx="2" fill="#fff" fill-opacity=".025"/></pattern>
  <linearGradient id="slg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".07"/></linearGradient>
  <clipPath id="arena"><rect x="{ox}" y="{oy}" width="{cols * C}" height="{rows * C}" rx="6"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="none" stroke="#fff" stroke-opacity=".25"/>
<g class="mono">
  <text x="48" y="54" fill="#fff" font-size="19" font-weight="700" letter-spacing="5">REPO_DEVOURER<tspan fill="{GREY}">.exe</tspan></text>
  <text x="48" y="80" fill="{GREY}" font-size="12" letter-spacing="3">TARGET: github.com/TentixTV  //  {len(REPOS)} REPOS IN REICHWEITE</text>

  <text x="600" y="50" fill="{GREY}" font-size="11" letter-spacing="3">REPOS</text>
  {counter(600, 74, repo_cnt, lambda v: f"{v}/{len(REPOS)}")}
  <text x="700" y="50" fill="{GREY}" font-size="11" letter-spacing="3">LÄNGE</text>
  {counter(700, 74, lens, lambda v: f"{v:02d}")}
  <text x="800" y="50" fill="{GREY}" font-size="11" letter-spacing="3">SÄTTIGUNG</text>
  <rect x="800" y="62" width="{bw}" height="12" rx="2" fill="none" stroke="#fff" stroke-opacity=".5"/>
  <rect x="802" y="64" width="0" height="8" rx="1" fill="#fff">
    <animate attributeName="width" values="{";".join(str(max(int(v) - 4, 0)) for v in sb_v)}" keyTimes="{";".join(sb_k)}" dur="{T:.2f}s" repeatCount="indefinite"/>
  </rect>
  <circle cx="1140" cy="48" r="5" fill="{ACC}" class="blink"/>
  <text x="1152" y="53" fill="#fff" font-size="12" letter-spacing="2" text-anchor="end" dx="-20">LIVE</text>

  <g>
    <animateTransform attributeName="transform" type="translate" values="{";".join(sh_v)}" keyTimes="{";".join(sh_k)}" dur="{T:.2f}s" calcMode="discrete" repeatCount="indefinite"/>
    <g clip-path="url(#arena)">
      <rect x="{ox}" y="{oy}" width="{cols * C}" height="{rows * C}" fill="#050505"/>
      <rect x="{ox}" y="{oy}" width="{cols * C}" height="{rows * C}" fill="url(#cell)"/>
      {"".join(grid_bg)}
      {"".join(trail)}
      {"".join(foods_svg)}
      <g filter="url(#glow)">{"".join(segs)}{head}</g>
      {"".join(fx)}
      <rect x="{ox}" y="{oy}" width="{cols * C}" height="{rows * C}" fill="#fff" opacity="0">
        <animate attributeName="opacity" values="{";".join(fl_v)}" keyTimes="{";".join(fl_k)}" dur="{T:.2f}s" repeatCount="indefinite"/></rect>
      <rect class="sl" x="{ox}" y="0" width="{cols * C}" height="40" fill="url(#slg)"/>
      {end}
    </g>
    <rect x="{ox}" y="{oy}" width="{cols * C}" height="{rows * C}" rx="6" fill="none" stroke="#fff" stroke-opacity=".55"/>
  </g>

  <text x="48" y="{H - 52}" fill="{GREY}" font-size="11" letter-spacing="3">LETZTE MAHLZEIT</text>
  {counter(48, H - 30, meals, lambda v: g.esc(v), size=14)}
  <text x="1152" y="{H - 30}" text-anchor="end" fill="{GREY}" font-size="12" letter-spacing="3">Kein Repo ist sicher.<tspan fill="#fff" class="blink"> █</tspan></text>
</g>
{nlayers}
<rect width="{W}" height="{H}" fill="url(#scan)"/>
<rect width="{W}" height="{H}" fill="url(#vig)" opacity=".7"/>
</svg>
""", T, S, maxlen


# ================================================================ ARSENAL (B/W orbit)
def arsenal():
    W, H = 1200, 600
    cx, cy = 600, 300
    iv, ifaces = g.icosahedron()
    ie = sorted({tuple(sorted(x)) for a, b, c in ifaces for x in ((a, b), (b, c), (c, a))})
    core = g.mesh_svg(iv, ie, cx, cy, 62, 30, 11, tilt=.4, op_min=.15, op_max=1, width=1.4, color=W1, dot_r=2.2)
    orbits = [
        dict(a=245, b=66, tilt=-10, dur=26, rev=False, stroke=W1, fill=W1, tcol="#000", dot="#000",
             items=["Python", "C++", "Java", "Lua", "TypeScript", "JavaScript", "PostgreSQL"]),
        dict(a=420, b=118, tilt=7, dur=40, rev=True, stroke=W1, fill="#000", tcol=W1, dot=ACC,
             items=["Blender", "Geometry Nodes", "Cinema 4D", "Redshift", "Cycles", "EEVEE Next", "After Effects", "Photoshop", "Premiere Pro"]),
        dict(a=548, b=192, tilt=-3, dur=58, rev=False, stroke=W3, fill="#000", tcol=W2, dot=W3,
             items=["VS Code", "IntelliJ", "PyCharm", "CLion", "Git", "GitHub Actions", "CMake", "Maven", "Gradle", "pnpm"]),
    ]
    N = 40
    back, front, rings, defs = [], [], [], []
    for oi, o in enumerate(orbits):
        pts = g.ellipse_pts(cx, cy, o["a"], o["b"], o["tilt"], N, o["rev"])
        segs = [math.dist(pts[i][:2], pts[i + 1][:2]) for i in range(N)]
        L = sum(segs)
        cum = [0.0]
        for s_ in segs:
            cum.append(cum[-1] + s_)
        kp = ";".join(f"{c / L:.4f}" for c in cum)
        kt = ";".join(f"{i / N:.4f}" for i in range(N + 1))
        defs.append(f'<path id="o{oi}" d="M' + " L".join(f"{x:.1f} {y:.1f}" for x, y, _ in pts) + '"/>')
        zs = [z for _, _, z in pts]
        op_f = ";".join(f"{(.6 + .4 * z) if z >= 0 else 0:.2f}" for z in zs)
        op_b = ";".join(f"{0 if z >= 0 else (.32 + .22 * z):.2f}" for z in zs)
        sc = ";".join(f"{.78 + .3 * (z + 1) / 2:.3f}" for z in zs)
        rings.append(f'<g transform="translate({cx} {cy}) rotate({o["tilt"]})"><ellipse rx="{o["a"]}" ry="{o["b"]}" fill="none" stroke="#fff" stroke-opacity=".16" stroke-dasharray="{2 + oi} {6 + oi * 2}"/></g>')
        rings.append(f'<circle r="3" fill="#fff" filter="url(#glow)"><animateMotion dur="{o["dur"] / 3:.1f}s" repeatCount="indefinite" keyPoints="{kp}" keyTimes="{kt}" calcMode="linear"><mpath xlink:href="#o{oi}" href="#o{oi}"/></animateMotion></circle>')
        n = len(o["items"])
        for j, name in enumerate(o["items"]):
            beg = -o["dur"] * j / n
            w = len(name) * 8.2 + 30
            pill = (f'<rect x="{-w / 2:.0f}" y="-15" width="{w:.0f}" height="30" rx="3" fill="{o["fill"]}" stroke="{o["stroke"]}" stroke-width="1.3"/>'
                    f'<rect x="{-w / 2 + 10:.0f}" y="-3" width="6" height="6" fill="{o["dot"]}"/>'
                    f'<text x="7" y="5" text-anchor="middle" fill="{o["tcol"]}" font-size="13" font-weight="700">{esc(name)}</text>')
            for target, ops in ((front, op_f), (back, op_b)):
                target.append(f'<g opacity="0"><animateMotion dur="{o["dur"]}s" begin="{beg:.2f}s" repeatCount="indefinite" keyPoints="{kp}" keyTimes="{kt}" calcMode="linear"><mpath xlink:href="#o{oi}" href="#o{oi}"/></animateMotion>'
                              f'<animate attributeName="opacity" values="{ops}" keyTimes="{kt}" dur="{o["dur"]}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
                              f'<g><animateTransform attributeName="transform" type="scale" values="{sc}" keyTimes="{kt}" dur="{o["dur"]}s" begin="{beg:.2f}s" repeatCount="indefinite"/>{pill}</g></g>')
    style = """
  .wave { animation: wave 3.4s ease-out infinite; transform-origin: 600px 300px; }
  .w2 { animation-delay: 1.7s }
  @keyframes wave { from { transform: scale(.4); opacity: .6 } to { transform: scale(2.6); opacity: 0 } }
"""
    legend = [("CORE STACK", "#fff", "#fff"), ("3D & POST", "#000", "#fff"), ("TOOLING & BUILD", "#000", W3)]
    leg = "".join(f'<rect x="{400 + i * 150}" y="{H - 40}" width="11" height="11" fill="{f_}" stroke="{s_}"/><text x="{418 + i * 150}" y="{H - 30}" fill="{GREY}" font-size="12" letter-spacing="2">{esc(t)}</text>'
                  for i, (t, f_, s_) in enumerate(legend))
    nfilt, nlayers = noise_layers(W, H, .05)
    return svg_open(W, H, "T3X arsenal orbiting a wireframe core: languages, 3D and post-production tools, tooling", style) + f"""<defs>{defs_common(W, H)}{nfilt}
  {"".join(defs)}
  <radialGradient id="cg"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".9" fill="#fff" fill-opacity=".07"/></pattern>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>
<rect width="{W}" height="{H}" rx="16" fill="url(#dots)"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="none" stroke="#fff" stroke-opacity=".25"/>
<g class="mono">
{"".join(rings)}
{"".join(back)}
<circle cx="{cx}" cy="{cy}" r="150" fill="url(#cg)"/>
<circle cx="{cx}" cy="{cy}" r="60" fill="none" stroke="#fff" stroke-width="1.4" class="wave"/>
<circle cx="{cx}" cy="{cy}" r="60" fill="none" stroke="#fff" stroke-width="1.4" class="wave w2"/>
<g filter="url(#glow)">{core}</g>
{eye_icon(cx, cy, 1.4, 4.2)}
{"".join(front)}
<text x="40" y="52" fill="#fff" font-size="15" font-weight="700" letter-spacing="4">ORBITAL LOADOUT <tspan fill="{GREY}">// {sum(len(o["items"]) for o in orbits)} MODULE ONLINE</tspan></text>
<text x="1160" y="52" text-anchor="end" fill="{GREY}" font-size="12" letter-spacing="3">GRAVITATION <tspan fill="{ACC}" class="blink">●</tspan></text>
{leg}
</g>
{nlayers}
<rect width="{W}" height="{H}" fill="url(#scan)"/>
</svg>
"""


# ================================================================ IDENTITY / PIPELINE (re-skinned gen2)
def mono_fix(svg):
    import re
    svg = re.sub(r"#([0-9a-f]{2})0008", lambda m: "#" + m.group(1) * 3, svg)
    rep = {"#3a0010": "#2a2a2a", "#1a0007": "#141414", "#08080b": "#050505", "#FF9AAA": "#ffffff",
           "#FF6A80": "#ffffff", "#8E0018": "#8f8f8f", "#FF8A9A": "#ffffff"}
    for a, b in rep.items():
        svg = svg.replace(a, b)
    return svg


def identity():
    svg = mono_fix(g.identity())
    # one tiny red accent: the status dot + "ACCESS GRANTED" square
    svg = svg.replace('class="blink">■ ACCESS GRANTED', 'class="blink"><tspan fill="' + ACC + '">■</tspan> ACCESS GRANTED')
    svg = svg.replace('ACTIVE — BUILDING', 'ACTIVE — BEOBACHTET')
    return svg


def pipeline():
    svg = mono_fix(g.pipeline())
    svg = svg.replace("✓ FRAME RENDERED", "■ FRAME RENDERED")
    return svg


# ================================================================ FOOTER — heartbeat that flatlines
def footer():
    W, H = 1200, 240
    seg = "M0 0 h120 l8 -8 l8 8 h54 l6 12 l10 -56 l11 74 l9 -30 h64 l10 -10 l10 10 h290"
    ekg = " ".join(seg.replace("M0 0", f"M{k * 600} 0") for k in range(4))
    P = 9
    nfilt, nlayers = noise_layers(W, H, .05)
    return svg_open(W, H, "End of transmission — T3X, Leipzig") + f"""<defs>{defs_common(W, H)}{nfilt}
  <linearGradient id="fl" x1="0" x2="1"><stop offset="0" stop-color="#000"/><stop offset=".15" stop-color="#000" stop-opacity="0"/><stop offset=".85" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="#000"/>
<g transform="translate(0 74)" filter="url(#glow)" stroke="#fff" stroke-width="2" fill="none">
  <g><animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.62;.625;.98;1" dur="{P}s" repeatCount="indefinite"/>
    <path d="{ekg}"><animateTransform attributeName="transform" type="translate" values="0 0;-600 0" dur="2.4s" repeatCount="indefinite"/></path></g>
  <line x1="0" y1="0" x2="{W}" y2="0" opacity="0" stroke="{ACC}"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.62;.625;.98;1" dur="{P}s" repeatCount="indefinite"/></line>
</g>
<rect width="{W}" height="130" fill="url(#fl)"/>
<text x="600" y="62" text-anchor="middle" class="mono" fill="{ACC}" font-size="12" font-weight="700" letter-spacing="8" opacity="0">— SIGNAL VERLOREN —
  <animate attributeName="opacity" values="0;0;1;.3;1;1;0" keyTimes="0;.63;.64;.7;.71;.97;1" dur="{P}s" calcMode="discrete" repeatCount="indefinite"/></text>
{g.logo(600, 150, s=.28, gap=6, depth=6, idp="fl", glitch=False, shine=True)}
<g class="mono" text-anchor="middle">
  <text x="600" y="204" fill="#fff" font-size="14" font-weight="700" letter-spacing="7">[ ENDE DER ÜBERTRAGUNG ]<tspan class="blink"> █</tspan></text>
  <text x="600" y="226" fill="{GREY}" font-size="11" letter-spacing="4">T3X // SOFTWARE ARCHITECTURE &amp; 3D ART • LEIPZIG, GERMANY</text>
</g>
{nlayers}
<rect width="{W}" height="{H}" fill="url(#scan)"/>
</svg>
"""


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    sn, T, S, ml = snake()
    files = {
        "hero.svg": hero(), "identity.svg": identity(), "arsenal.svg": arsenal(),
        "pipeline.svg": pipeline(), "devourer.svg": sn, "footer.svg": mono_fix(footer()),
        "sec-01.svg": section("01", "IDENTITY", "WER IST T3X // SUBJEKTAKTE"),
        "sec-02.svg": section("02", "ARSENAL", "SPRACHEN · 3D · TOOLING"),
        "sec-03.svg": section("03", "RENDER PIPELINE", "VOM KONZEPT ZUM FINALEN FRAME"),
        "sec-04.svg": section("04", "REPO DEVOURER", "KEIN REPO IST SICHER"),
        "sec-05.svg": section("05", "LIVE FEED", "DISCORD // COMMIT-TELEMETRIE"),
    }
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
        print(f"{name:14} {len(content.encode()) / 1024:7.1f} KB")
    print(f"snake: loop {T:.1f}s, {S} steps, max length {ml}")
