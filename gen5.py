#!/usr/bin/env python3
"""T3X.VHS — analog horror profile. Black & white, tiny red."""
import math
import random
import sys
from pathlib import Path

import gen3 as g3          # also re-skins gen2 to b/w
import gen2 as g

OUT = Path(sys.argv[1])
random.seed(303)

BG, W1, W2, W3, GREY, DIM = "#000000", "#FFFFFF", "#BDBDBD", "#5c5c5c", "#8a8a8a", "#262626"
ACC = "#E0001B"
MONO, DISPLAY = g.MONO, g.DISPLAY
SERIF = "Georgia,'Times New Roman',Times,serif"
esc = g.esc


def head(w, h, label, style=""):
    return g.svg_open(w, h, label, style)


def base_defs(w, h, noise_op=.07):
    nf, nl = g3.noise_layers(w, h, noise_op)
    tf, tb = g3.vhs_bars(w, h)
    return g.defs_common(w, h) + nf + tf, nl, tb


def finish(w, h, nl, tb, vig=1.0):
    return f"""{tb}
{nl}
<rect width="{w}" height="{h}" fill="url(#scan)"/>
<rect width="{w}" height="{h}" fill="url(#vig)" opacity="{vig}"/>
</svg>
"""


def logo_bw(cx, cy, s, gap, depth=14, idp="L", glitch=True, wobble=True, dur=6.5):
    lw, lh = 300 * s + 2 * gap, 130 * s
    d = g.logo_paths(cx - lw / 2, cy - lh / 2, s, gap)
    extr = "".join(
        f'<path d="{d}" fill="#{v:02x}{v:02x}{v:02x}" transform="translate({i * .9:.1f} {i * .9:.1f})"/>'
        for i in range(depth, 0, -1) for v in [int(0x0c + 0x34 * (1 - i / depth))])
    gl = ""
    if glitch:
        for k, (dy, hh, col, dx) in enumerate(((-lh * .3, lh * .1, W1, (-34, 26, -9)), (lh * .04, lh * .07, "#000", (40, -22, 12)),
                                               (lh * .3, lh * .07, W1, (-20, 30, -7)))):
            kt = f"0;{.78 + k * .01:.2f};{.79 + k * .01:.2f};{.81 + k * .01:.2f};{.83 + k * .01:.2f};{.84 + k * .01:.2f};1"
            gl += (f'<clipPath id="{idp}c{k}"><rect x="0" y="{cy + dy:.0f}" width="1200" height="{hh:.0f}"/></clipPath>'
                   f'<g clip-path="url(#{idp}c{k})"><path d="{d}" fill="{col}" stroke="#fff" opacity="0">'
                   f'<animate attributeName="opacity" values="0;0;1;1;1;0;0" keyTimes="{kt}" dur="{dur}s" calcMode="discrete" repeatCount="indefinite"/>'
                   f'<animateTransform attributeName="transform" type="translate" values="0;0;{dx[0]};{dx[1]};{dx[2]};0;0" keyTimes="{kt}" dur="{dur}s" calcMode="discrete" repeatCount="indefinite"/></path></g>')
    filt = f' filter="url(#{idp}wob)"' if wobble else ""
    return f"""<defs>
  <linearGradient id="{idp}f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#d4d4d4"/><stop offset="1" stop-color="#7d7d7d"/></linearGradient>
  <linearGradient id="{idp}s" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <clipPath id="{idp}cl"><path d="{d}"/></clipPath>
  <filter id="{idp}wob" x="-10%" y="-20%" width="120%" height="140%">
    <feTurbulence type="fractalNoise" baseFrequency=".003 .06" numOctaves="1" seed="2" result="t">
      <animate attributeName="baseFrequency" values=".003 .06;.004 .11;.002 .04;.003 .06" dur="3.3s" repeatCount="indefinite"/></feTurbulence>
    <feDisplacementMap in="SourceGraphic" in2="t" scale="9" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
</defs>
<g{filt}><g transform="translate({cx} {cy}) skewX(-9) translate({-cx} {-cy})">
  {extr}
  <path d="{d}" fill="url(#{idp}f)" stroke="#fff" stroke-width="1.2"/>
  <g clip-path="url(#{idp}cl)"><rect y="{cy - lh}" width="{lh * .7:.0f}" height="{lh * 2:.0f}" fill="url(#{idp}s)" transform="skewX(-20)">
    <animate attributeName="x" values="{cx - lw * 1.2:.0f};{cx + lw:.0f};{cx + lw:.0f}" keyTimes="0;.3;1" dur="5s" repeatCount="indefinite"/></rect></g>
  {gl}
</g></g>"""


def watcher(x, y, s=1.0, col="#141414", eyes=True):
    """tall thin silhouette. it is always there."""
    e = (f'<circle cx="-5" cy="-118" r="1.6" fill="{ACC}"/><circle cx="5" cy="-118" r="1.6" fill="{ACC}"/>' if eyes else "")
    return (f'<g transform="translate({x} {y}) scale({s})" fill="{col}">'
            f'<ellipse cx="0" cy="-118" rx="13" ry="16"/>'
            f'<path d="M-6 -104 L6 -104 L16 -86 L19 -40 L30 30 L25 32 L13 -30 L11 0 L13 60 L5 60 L1 2 L-1 2 L-5 60 L-13 60 L-11 0 L-13 -30 L-25 32 L-30 30 L-19 -40 L-16 -86 Z"/>'
            f'{e}</g>')


# ====================================================================== HERO
def hero():
    W, H, P = 1200, 680, 15.0
    defs, nl, tb = base_defs(W, H, .08)
    # --- test card
    bars = [191, 180, 150, 133, 105, 87, 49]
    bw = W / 7
    tc = "".join(f'<rect x="{i * bw:.1f}" y="0" width="{bw + 1:.1f}" height="440" fill="#{v:02x}{v:02x}{v:02x}"/>' for i, v in enumerate(bars))
    tc += "".join(f'<rect x="{i * bw:.1f}" y="440" width="{bw + 1:.1f}" height="50" fill="#{v:02x}{v:02x}{v:02x}"/>'
                  for i, v in enumerate([49, 16, 105, 16, 150, 16, 191]))
    low = [(0, 214, 40), (214, 428, 235), (428, 642, 60), (642, 1000, 10), (1000, 1066, 4), (1066, 1133, 14), (1133, 1200, 10)]
    tc += "".join(f'<rect x="{a}" y="490" width="{b - a + 1}" height="190" fill="#{v:02x}{v:02x}{v:02x}"/>' for a, b, v in low)
    tc += f"""<g fill="none" stroke="#fff" stroke-width="2" opacity=".85">
  <circle cx="600" cy="300" r="190"/><circle cx="600" cy="300" r="120" stroke-dasharray="4 6"/>
  <path d="M410 300 H790 M600 110 V490"/></g>
<rect x="330" y="262" width="540" height="76" fill="#000" stroke="#fff" stroke-width="2"/>
<text x="600" y="296" text-anchor="middle" class="mono" fill="#fff" font-size="22" font-weight="700" letter-spacing="6">BITTE BLEIBEN SIE DRAN</text>
<text x="600" y="322" text-anchor="middle" class="mono" fill="{GREY}" font-size="13" letter-spacing="5">T3X // KANAL 03 // LEIPZIG</text>"""
    testcard = (f'<g><animate attributeName="opacity" values="1;0" keyTimes="0;.2" dur="{P}s" calcMode="discrete" repeatCount="indefinite"/>'
                f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -4;2 0;0 3;0 0" dur=".9s" calcMode="discrete" repeatCount="indefinite"/>{tc}</g></g>')

    # --- main broadcast
    rays = "".join(f'<line x1="{600 + 240 * math.cos(a):.0f}" y1="{290 + 240 * math.sin(a):.0f}" x2="{600 + 900 * math.cos(a):.0f}" y2="{290 + 900 * math.sin(a):.0f}"/>'
                   for a in [i * math.pi / 18 for i in range(36)])
    dust = "".join(
        f'<circle cx="{random.uniform(30, 1170):.0f}" cy="{random.uniform(60, 640):.0f}" r="{random.choice((.8, 1.1, 1.5))}" fill="#fff" opacity="0">'
        f'<animate attributeName="opacity" values="0;.8;0;.5;0" dur="{random.uniform(3, 7):.1f}s" begin="-{random.uniform(0, 6):.1f}s" repeatCount="indefinite"/></circle>'
        for _ in range(55))
    lines = ["SOFTWARE ARCHITECT", "3D TECHNICAL ARTIST", "SYSTEM ENGINEER", "VISUAL COMPOSITOR"]
    cyc = 8.0
    role = "".join(
        f'<text x="600" y="488" text-anchor="middle" opacity="0">{esc(t)}'
        f'<animate attributeName="opacity" values="{"1;0" if i == 0 else "0;1;0"}" keyTimes="{f"0;{(i + 1) / 4:.3f}" if i == 0 else f"0;{i / 4:.3f};{(i + 1) / 4:.3f}"}" '
        f'dur="{cyc}s" calcMode="discrete" repeatCount="indefinite"/></text>' for i, t in enumerate(lines))
    flash_kt = "0;.71;.72"
    main = f"""<g opacity="0"><animate attributeName="opacity" values="0;1;0" keyTimes="0;.23;.88" dur="{P}s" calcMode="discrete" repeatCount="indefinite"/>
  <rect width="{W}" height="{H}" fill="#000"/>
  <rect width="{W}" height="{H}" fill="url(#hdots)"/>
  <g stroke="#fff" stroke-opacity=".05">{rays}<animateTransform attributeName="transform" type="rotate" values="0 600 290;10 600 290" dur="40s" repeatCount="indefinite"/></g>
  <circle cx="600" cy="290" r="320" fill="url(#hhalo)"/>
  <!-- the watcher: slowly fades in, gone at the flash -->
  <g opacity="0"><animate attributeName="opacity" values="0;0;.95;.95;0;0" keyTimes="0;.3;.66;.71;.711;1" dur="{P}s" repeatCount="indefinite"/>
    {watcher(1040, 560, 1.55, "#1b1b1b")}
  </g>
  {dust}
  <g><animate attributeName="opacity" values="1;0;1" keyTimes="{flash_kt}" dur="{P}s" calcMode="discrete" repeatCount="indefinite"/>
    {logo_bw(600, 300, 1.55, 30, 16, "H")}
    <g class="mono" font-size="20" font-weight="700" letter-spacing="9" fill="#fff">{role}</g>
    <text x="600" y="526" text-anchor="middle" class="mono" font-size="12" letter-spacing="6" fill="{GREY}">HIGH PERFORMANCE ✕ CLEAN ARCHITECTURE ✕ ZERO COMPROMISE</text>
  </g>
  <g opacity="0"><animate attributeName="opacity" values="0;1;0" keyTimes="{flash_kt}" dur="{P}s" calcMode="discrete" repeatCount="indefinite"/>
    <rect width="{W}" height="{H}" fill="#fff"/>
    <text x="600" y="330" text-anchor="middle" font-family="{DISPLAY}" font-weight="900" font-size="96" fill="#000" letter-spacing="6">ICH SEHE DICH</text>
    {watcher(600, 600, 2.6, "#000", eyes=False)}
  </g>
</g>"""
    nosig = f"""<g opacity="0"><animate attributeName="opacity" values="0;1" keyTimes="0;.91" dur="{P}s" calcMode="discrete" repeatCount="indefinite"/>
  <rect width="{W}" height="{H}" fill="#000"/>
  <text x="600" y="330" text-anchor="middle" class="mono" fill="#fff" font-size="30" font-weight="700" letter-spacing="14">KEIN SIGNAL</text>
  <text x="600" y="366" text-anchor="middle" class="mono" fill="{ACC}" font-size="13" letter-spacing="8">…ODER DOCH?</text>
</g>"""
    burst = (f'<rect width="{W}" height="{H}" fill="#fff" filter="url(#nz0)" opacity="0">'
             f'<animate attributeName="opacity" values="0;1;0;1;0" keyTimes="0;.2;.23;.88;.91" dur="{P}s" calcMode="discrete" repeatCount="indefinite"/></rect>'
             f'<rect width="{W}" height="{H}" fill="#fff" filter="url(#nz1)" opacity="0">'
             f'<animate attributeName="opacity" values="0;1;0;1;0;1;0" keyTimes="0;.21;.22;.89;.895;.9;.905" dur="{P}s" calcMode="discrete" repeatCount="indefinite"/></rect>')
    clock = "".join(f'<text x="1148" y="{H - 40}" text-anchor="end" opacity="0">SP 00:03:3{i}'
                    f'<animate attributeName="opacity" values="{";".join("1" if k == i else "0" for k in range(10))}" dur="10s" calcMode="discrete" repeatCount="indefinite"/></text>'
                    for i in range(10))
    style = """
  .jit { animation: jit 4.2s infinite steps(1); }
  @keyframes jit { 0%,100% { transform: none } 33% { transform: translate(-2px,0) } 34% { transform: none } 66% { transform: translate(0,2px) } 67% { transform: none } }
"""
    return head(W, H, "T3X.VHS — a recovered broadcast. Software Architect and 3D Technical Artist from Leipzig.", style) + f"""<defs>{defs}
  <pattern id="hdots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".9" fill="#fff" fill-opacity=".08"/></pattern>
  <radialGradient id="hhalo"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
</defs>
<g class="jit">
{testcard}
{main}
{nosig}
</g>
{burst}
<g class="mono" font-size="20" font-weight="700" letter-spacing="3" fill="#fff" style="paint-order:stroke" stroke="#000" stroke-width="4">
  <text x="48" y="62">▶ PLAY</text>
  <text x="1152" y="62" text-anchor="end"><tspan fill="{ACC}" class="blink">●</tspan> REC</text>
  <text x="48" y="{H - 40}" font-size="15">KANAL 03 // T3X.VHS</text>
  <g font-size="15">{clock}</g>
</g>
""" + finish(W, H, nl, tb)


# ====================================================================== TAPE HEADER
def tape(num, title, sub, tc):
    W, H = 1200, 124
    reel = lambda x: (f'<g transform="translate({x} 62)"><circle r="17" fill="#000" stroke="#fff" stroke-width="1.5"/>'
                      f'<g stroke="#fff" stroke-width="2"><line x1="0" y1="-13" x2="0" y2="-5"/><line x1="11" y1="6.5" x2="4.5" y2="2.5"/><line x1="-11" y1="6.5" x2="-4.5" y2="2.5"/>'
                      f'<animateTransform attributeName="transform" type="rotate" values="0;360" dur="2.4s" repeatCount="indefinite"/></g>'
                      f'<circle r="3" fill="#fff"/></g>')
    style = """
  .gl { animation: gl 5.5s infinite steps(1); }
  @keyframes gl { 0%,100% { transform: none; opacity: 0 } 70% { opacity: .85; transform: translate(-6px,1px) } 71.5% { transform: translate(5px,-1px) } 73% { opacity: 0 } }
  .fl { animation: fl 6s infinite steps(1); }
  @keyframes fl { 0%,100% { opacity: 1 } 41% { opacity: .3 } 42% { opacity: 1 } 43% { opacity: .55 } 44% { opacity: 1 } }
"""
    nf, nl = g3.noise_layers(W, H, .1)
    tw = len(title) * 26.5
    return head(W, H, f"Tape {num}: {title}", style) + f"""<defs>{g.defs_common(W, H)}{nf}
  <linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <clipPath id="cp"><rect width="{W}" height="{H}" rx="10"/></clipPath>
</defs>
<g clip-path="url(#cp)">
<rect width="{W}" height="{H}" fill="#000"/>
<!-- cassette -->
<g transform="translate(24 0)">
  <rect x="0" y="24" width="132" height="78" rx="7" fill="#0b0b0b" stroke="#fff" stroke-width="1.6"/>
  <rect x="12" y="32" width="108" height="20" rx="2" fill="#e9e9e9"/>
  <text x="66" y="46" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="#000" letter-spacing="2">T3X // {num}</text>
  <rect x="26" y="50" width="80" height="26" rx="12" fill="#000" stroke="#fff" stroke-opacity=".5"/>
  {reel(40)}{reel(92)}
  <path d="M34 102 L42 90 H90 L98 102" fill="none" stroke="#fff" stroke-opacity=".6"/>
</g>
<g class="mono">
  <text x="184" y="40" fill="{GREY}" font-size="13" letter-spacing="6">TAPE {num}</text>
  <text x="182" y="80" fill="#5c5c5c" font-size="34" font-weight="700" letter-spacing="5" class="gl">{esc(title)}</text>
  <text x="182" y="80" fill="#fff" font-size="34" font-weight="700" letter-spacing="5" class="fl">{esc(title)}</text>
  <text x="184" y="106" fill="{GREY}" font-size="12" letter-spacing="4">{esc(sub)}</text>
  <rect x="{200 + tw:.0f}" y="66" width="{max(60, 900 - tw):.0f}" height="1.2" fill="url(#ln)"/>
  <text x="1170" y="40" text-anchor="end" fill="#fff" font-size="14" letter-spacing="3">▶ {tc}</text>
  <text x="1170" y="106" text-anchor="end" fill="{GREY}" font-size="12" letter-spacing="3"><tspan fill="{ACC}" class="blink">●</tspan> REC</text>
</g>
{nl}
<rect width="{W}" height="{H}" fill="url(#scan)"/>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="none" stroke="#fff" stroke-opacity=".22"/>
</svg>
"""


# ====================================================================== CASE FILE
def casefile():
    W, H = 1200, 600
    defs, nl, tb = base_defs(W, H, .05)
    fields = [
        ("DECKNAME", "T3X", False),
        ("ROLLE", "SOFTWARE ARCHITECT & 3D TECHNICAL ARTIST", False),
        ("STANDORT", "LEIPZIG, DEUTSCHLAND", False),
        ("CODE", "PYTHON · C++ · JAVA · LUA · TYPESCRIPT · JS", True),
        ("DATEN", "POSTGRESQL", False),
        ("3D", "BLENDER · CINEMA 4D · REDSHIFT · CYCLES · EEVEE", True),
        ("POST", "AFTER EFFECTS · PHOTOSHOP · PREMIERE PRO", False),
        ("LEITSATZ", "HIGH PERFORMANCE. CLEAN ARCHITECTURE.", False),
        ("", "ZERO COMPROMISE.", False),
    ]
    x0, y0, lh, cw = 420, 150, 40, 10.4
    out, t = [], .6
    for i, (k, v, red) in enumerate(fields):
        y = y0 + i * lh
        n = len(v)
        typ = .022 * n
        vals = ";".join(f"{j * cw:.0f}" for j in range(n + 1)) + ";700"
        out.append(f'<text x="{x0}" y="{y}" fill="{GREY}" font-size="12" letter-spacing="3">{k}</text>')
        out.append(f'<clipPath id="ty{i}"><rect x="{x0 + 130}" y="{y - 18}" width="0" height="26">'
                   f'<animate attributeName="width" values="{vals}" dur="{typ:.2f}s" begin="{t:.2f}s" fill="freeze" calcMode="discrete"/></rect></clipPath>')
        out.append(f'<text x="{x0 + 130}" y="{y}" fill="#fff" font-size="15" font-weight="700" letter-spacing=".5" clip-path="url(#ty{i})">{esc(v)}</text>')
        if red:
            rw = n * cw + 6
            out.append(f'<rect x="{x0 + 127}" y="{y - 17}" width="{rw:.0f}" height="23" fill="#000" stroke="#333">'
                       f'<animate attributeName="x" values="{x0 + 127};{x0 + 127 + rw:.0f}" begin="{t + typ + 1.4:.2f}s" dur=".7s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".7 0 .3 1"/>'
                       f'<animate attributeName="width" values="{rw:.0f};0" begin="{t + typ + 1.4:.2f}s" dur=".7s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".7 0 .3 1"/></rect>')
            out.append(f'<text x="{x0 + 136}" y="{y}" fill="#555" font-size="11" letter-spacing="3" opacity="0">[GESCHWÄRZT]'
                       f'<set attributeName="opacity" to="1" begin="{t + typ:.2f}s"/><set attributeName="opacity" to="0" begin="{t + typ + 1.4:.2f}s"/></text>')
        t += typ + .1
    stamp_t = t + 1.2
    photo = f"""<g transform="translate(60 120)">
  <rect width="300" height="370" fill="#111" stroke="#fff" stroke-width="1.5"/>
  <rect x="12" y="12" width="276" height="300" fill="#2a2a2a"/>
  <rect x="12" y="12" width="276" height="300" fill="#fff" filter="url(#nz2)" opacity=".35"/>
  <radialGradient id="ph" cx="50%" cy="35%" r="70%"><stop offset="0" stop-color="#777"/><stop offset="1" stop-color="#111"/></radialGradient>
  <rect x="12" y="12" width="276" height="300" fill="url(#ph)" opacity=".7"/>
  <g transform="translate(150 312)" fill="#000">
    <ellipse cx="0" cy="-170" rx="52" ry="64"/>
    <path d="M-120 0 C-118 -70 -70 -100 -34 -108 L34 -108 C70 -100 118 -70 120 0 Z"/>
    <g fill="#fff"><ellipse cx="-20" cy="-176" rx="5" ry="3"><animate attributeName="ry" values="3;3;.2;3;3" keyTimes="0;.9;.93;.96;1" dur="5s" repeatCount="indefinite"/></ellipse>
      <ellipse cx="20" cy="-176" rx="5" ry="3"><animate attributeName="ry" values="3;3;.2;3;3" keyTimes="0;.9;.93;.96;1" dur="5s" repeatCount="indefinite"/></ellipse></g>
  </g>
  <rect x="12" y="12" width="276" height="300" fill="url(#scan)"/>
  <text x="150" y="342" text-anchor="middle" class="mono" fill="#fff" font-size="13" font-weight="700" letter-spacing="4">SUBJEKT: T3X</text>
  <text x="150" y="360" text-anchor="middle" class="mono" fill="{GREY}" font-size="10" letter-spacing="3">FOTO BESCHÄDIGT</text>
  <path d="M-8 30 L30 -8 M262 -8 L308 38" stroke="#bbb" stroke-width="14" stroke-opacity=".25"/>
</g>"""
    stamp = f"""<g transform="translate(1000 470) rotate(-13)" opacity="0">
  <set attributeName="opacity" to=".92" begin="{stamp_t:.2f}s"/>
  <animateTransform attributeName="transform" type="scale" additive="sum" values="2.4;1;1.06;1" keyTimes="0;.6;.8;1" begin="{stamp_t:.2f}s" dur=".35s" fill="freeze"/>
  <rect x="-130" y="-34" width="260" height="68" rx="6" fill="none" stroke="{ACC}" stroke-width="4"/>
  <rect x="-122" y="-26" width="244" height="52" rx="3" fill="none" stroke="{ACC}" stroke-width="1.5"/>
  <text x="0" y="11" text-anchor="middle" font-family="{DISPLAY}" font-weight="900" font-size="30" fill="{ACC}" letter-spacing="4">BEOBACHTET</text>
</g>"""
    return head(W, H, "Case file: T3X, Software Architect and 3D Technical Artist from Leipzig", "") + f"""<defs>{defs}</defs>
<rect width="{W}" height="{H}" rx="14" fill="#060606"/>
<rect width="{W}" height="{H}" rx="14" fill="url(#cfg)"/>
<defs><pattern id="cfg" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#fff" stroke-opacity=".035"/></pattern></defs>
<g class="mono">
  <text x="60" y="70" fill="#fff" font-size="18" font-weight="700" letter-spacing="6">FALLAKTE <tspan fill="{GREY}">// NR. 03-T3X-26</tspan></text>
  <text x="1140" y="70" text-anchor="end" fill="{GREY}" font-size="12" letter-spacing="5">VERTRAULICH · NICHT KOPIEREN</text>
  <line x1="60" y1="90" x2="1140" y2="90" stroke="#fff" stroke-opacity=".3"/>
  {photo}
  {"".join(out)}
  <text x="{x0}" y="{y0 + len(fields) * lh + 22}" fill="{GREY}" font-size="12" letter-spacing="2" font-style="italic">Notiz: Nicht direkt in die Kamera sehen.</text>
  {stamp}
</g>
""" + finish(W, H, nl, tb, .8)


# ====================================================================== OUIJA
def ouija():
    W, H = 1200, 680
    defs, nl, tb = base_defs(W, H, .05)
    pos = {}
    letters = []
    cx, cyc = 600, 930
    row1, row2 = "ABCDEFGHIJKLM", "NOPQRSTUVWXYZ"
    for row, R, a0, a1, fs in ((row1, 700, -122, -58, 46), (row2, 600, -121, -59, 46)):
        for i, ch in enumerate(row):
            a = math.radians(a0 + (a1 - a0) * i / (len(row) - 1))
            x, y = cx + R * math.cos(a), cyc + R * math.sin(a)
            pos[ch] = (x, y)
            letters.append(f'<text x="{x:.1f}" y="{y:.1f}" dy=".35em" text-anchor="middle" transform="rotate({math.degrees(a) + 90:.1f} {x:.1f} {y:.1f})" '
                           f'font-family="{SERIF}" font-size="{fs}" fill="#e6e6e6">{ch}</text>')
    for i, ch in enumerate("1234567890"):
        x, y = 330 + i * 60, 470
        pos[ch] = (x, y)
        letters.append(f'<text x="{x}" y="{y}" dy=".35em" text-anchor="middle" font-family="{SERIF}" font-size="38" fill="#e6e6e6">{ch}</text>')
    pos["JA"], pos["NEIN"] = (190, 150), (1010, 150)
    words = ["T3X", "PYTHON", "BLENDER", "LUA", "JAVA", "REDSHIFT"]
    home = (600, 360)
    kf = [(0.0, home)]
    t = 1.0
    kf.append((t, home))
    reveal = []  # (word_idx, letter_idx, ch, t_on, t_off)
    word_spans = []
    for wi, w in enumerate(words):
        start = t
        for li, ch in enumerate(w):
            p = pos[ch]
            t += .62
            kf.append((t, p))
            reveal.append((wi, li, ch, t))
            t += .38
            kf.append((t, p))
        t += .3
        word_spans.append((start, t + .9))
        t += .55
        kf.append((t, home))
        t += .5
        kf.append((t, home))
    P = t + .4
    kf.append((P, home))
    vals = ";".join(f"{x:.0f} {y + 26:.0f}" for _, (x, y) in kf)
    kts = ";".join(f"{tt / P:.4f}" for tt, _ in kf)
    splines = ";".join(".45 0 .55 1" for _ in range(len(kf) - 1))
    planchette = f"""<g><animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{kts}" dur="{P:.2f}s" repeatCount="indefinite" calcMode="spline" keySplines="{splines}"/>
  <g><animateTransform attributeName="transform" type="rotate" values="-3;2;-1;3;-3" dur="3.1s" repeatCount="indefinite"/>
    <path d="M0 -92 C46 -92 74 -48 70 4 C66 56 36 86 0 86 C-36 86 -66 56 -70 4 C-74 -48 -46 -92 0 -92Z" fill="#0c0c0c" fill-opacity=".88" stroke="#fff" stroke-width="2"/>
    <path d="M0 -80 C38 -80 60 -42 58 2 C55 46 30 72 0 72 C-30 72 -55 46 -58 2 C-60 -42 -38 -80 0 -80Z" fill="none" stroke="#fff" stroke-opacity=".3"/>
    <circle cx="0" cy="-26" r="26" fill="#fff" fill-opacity=".06" stroke="#fff" stroke-width="2.2"/>
    <circle cx="0" cy="-26" r="31" fill="none" stroke="#fff" stroke-opacity=".35" stroke-dasharray="2 4"/>
    <ellipse cx="-9" cy="-35" rx="7" ry="4" fill="#fff" opacity=".35"/>
    <circle cx="0" cy="44" r="3" fill="{ACC}"/>
    <circle cx="-44" cy="40" r="5" fill="#000" stroke="#fff"/><circle cx="44" cy="40" r="5" fill="#000" stroke="#fff"/><circle cx="0" cy="76" r="5" fill="#000" stroke="#fff"/>
  </g>
</g>"""
    # spelled output
    outp = []
    for wi, w in enumerate(words):
        ws, we = word_spans[wi]
        sx = 600 - (len(w) - 1) * 46 / 2
        for li, ch in enumerate(w):
            ton = [r for r in reveal if r[0] == wi and r[1] == li][0][3]
            outp.append(f'<text x="{sx + li * 46:.0f}" y="640" text-anchor="middle" font-family="{SERIF}" font-size="38" fill="#fff" opacity="0">{ch}'
                        f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{ton / P:.4f};{we / P:.4f}" dur="{P:.2f}s" calcMode="discrete" repeatCount="indefinite"/></text>')
    board = f"""<rect x="40" y="40" width="1120" height="540" rx="26" fill="#0b0b0b" stroke="#fff" stroke-width="2"/>
<rect x="56" y="56" width="1088" height="508" rx="18" fill="none" stroke="#fff" stroke-opacity=".35"/>
<rect x="40" y="40" width="1120" height="540" rx="26" fill="url(#wood)"/>
<g fill="none" stroke="#fff" stroke-width="1.6">
  <circle cx="110" cy="110" r="28"/><g stroke-opacity=".7">{"".join(f'<line x1="{110 + 34 * math.cos(a):.0f}" y1="{110 + 34 * math.sin(a):.0f}" x2="{110 + 44 * math.cos(a):.0f}" y2="{110 + 44 * math.sin(a):.0f}"/>' for a in [k * math.pi / 6 for k in range(12)])}</g>
  <path d="M1105 82 a30 30 0 1 0 0 58 a24 24 0 1 1 0 -58Z"/>
</g>
<text x="{pos['JA'][0]}" y="{pos['JA'][1] + 12}" text-anchor="middle" font-family="{SERIF}" font-size="34" fill="#fff" letter-spacing="4">JA</text>
<text x="{pos['NEIN'][0]}" y="{pos['NEIN'][1] + 12}" text-anchor="middle" font-family="{SERIF}" font-size="34" fill="#fff" letter-spacing="4">NEIN</text>
{"".join(letters)}
<text x="600" y="540" text-anchor="middle" font-family="{SERIF}" font-size="30" fill="#fff" letter-spacing="10">AUF WIEDERSEHEN</text>
<text x="600" y="196" text-anchor="middle" font-family="{SERIF}" font-size="16" fill="{GREY}" letter-spacing="12" font-style="italic">frag, und es antwortet</text>"""
    return head(W, H, "A Ouija board spells out T3X's stack: Python, Blender, Lua, Java, Redshift") + f"""<defs>{defs}
  <radialGradient id="wood" cx="50%" cy="45%" r="65%"><stop offset="0" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>
  <radialGradient id="candle" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
</defs>
<rect width="{W}" height="{H}" rx="14" fill="#000"/>
<ellipse cx="600" cy="330" rx="620" ry="360" fill="url(#candle)"><animate attributeName="opacity" values="1;.75;.95;.7;1;.85;1" dur="2.6s" repeatCount="indefinite"/></ellipse>
{board}
{planchette}
<text x="60" y="640" class="mono" fill="{GREY}" font-size="12" letter-spacing="4">DAS BRETT SAGT:</text>
{"".join(outp)}
""" + finish(W, H, nl, tb, .9)


# ====================================================================== HALLWAY (pipeline)
def hallway():
    W, H = 1200, 620
    defs, nl, tb = base_defs(W, H, .05)
    vx, vy = 600, 300
    hw, hh = 640, 360
    M, P = 14, 21.0
    zf, zn = 13.0, .78
    ns = 36
    zs = [zf - (zf - zn) * i / (ns - 1) for i in range(ns)]
    sc = ";".join(f"{1 / z:.4f}" for z in zs)
    op = ";".join(f"{min(1, i / (ns * .25)) * (1 if i < ns - 3 else .0):.2f}" for i in range(ns))
    lop = ";".join(f"{0 if z > 4.2 else min(1, (4.2 - z) / 1.6):.2f}" for z in zs)
    stages = [("KONZEPT", "Idee und Blockout"), ("GEOMETRY NODES", "Prozedurale Geometrie"), ("SHADING", "Physikalisch korrekte Shader"),
              ("TEXTUREN", "Prozedurale Textursynthese"), ("RENDER", "Cycles · EEVEE Next · Redshift"),
              ("COMPOSITING", "Multi-Pass EXR · Cryptomatte"), ("FINAL", "After Effects · Premiere Pro")]
    label_of = {M - 1 - 2 * j: (j, s) for j, s in enumerate(stages)}
    frames = []
    for k in range(M):
        beg = -(k / M) * P
        lab = ""
        if k in label_of:
            j, (t1, t2) = label_of[k]
            lab = (f'<g opacity="0"><animate attributeName="opacity" values="{lop}" dur="{P}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
                   f'<text x="0" y="{-hh + 70}" text-anchor="middle" class="mono" font-size="15" letter-spacing="8" fill="{GREY}">TÜR 0{j + 1} / 07</text>'
                   f'<text x="0" y="{-hh + 118}" text-anchor="middle" font-family="{DISPLAY}" font-weight="900" font-size="48" letter-spacing="6" fill="#fff">{esc(t1)}</text>'
                   f'<text x="0" y="{-hh + 150}" text-anchor="middle" class="mono" font-size="17" letter-spacing="3" fill="{W2}">{esc(t2)}</text></g>')
        lamp = (f'<rect x="-60" y="{-hh + 2}" width="120" height="8" fill="#fff">'
                f'<animate attributeName="opacity" values="{"1;.2;1;1;.1;1" if k % 3 == 0 else "1"}" dur="{1.3 + k * .17:.2f}s" repeatCount="indefinite"/></rect>')
        frames.append(f'<g opacity="0" transform="translate({vx} {vy})"><animate attributeName="opacity" values="{op}" dur="{P}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
                      f'<g><animateTransform attributeName="transform" type="scale" values="{sc}" dur="{P}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
                      f'<rect x="{-hw}" y="{-hh}" width="{2 * hw}" height="{2 * hh}" fill="none" stroke="#fff" stroke-width="1.4" vector-effect="non-scaling-stroke"/>'
                      f'<rect x="{-hw + 30}" y="{-hh + 30}" width="{2 * hw - 60}" height="{2 * hh - 30}" fill="none" stroke="#fff" stroke-opacity=".35" vector-effect="non-scaling-stroke"/>'
                      f'{lamp}{lab}</g></g>')
    rails = "".join(f'<line x1="{vx}" y1="{vy}" x2="{vx + dx}" y2="{vy + dy}"/>' for dx, dy in
                    ((-1300, -730), (1300, -730), (-1300, 730), (1300, 730), (-450, 730), (450, 730), (-1300, -260), (1300, -260)))
    figure = f"""<g><animateTransform attributeName="transform" type="scale" values="1;1;1.7;1.7;2.6;2.6;1" keyTimes="0;.3;.31;.62;.63;.95;1" dur="{P}s" calcMode="discrete" repeatCount="indefinite" additive="sum"/>
  {watcher(0, 0, .22, "#000")}
</g>"""
    style = ""
    return head(W, H, "An endless hallway. Every door is a step of T3X's 3D pipeline. Something stands at the end.", style) + f"""<defs>{defs}
  <radialGradient id="endlight" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset=".25" stop-color="#fff" stop-opacity=".25"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
  <clipPath id="hc"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#hc)">
<rect width="{W}" height="{H}" fill="#000"/>
<g stroke="#fff" stroke-opacity=".18">{rails}</g>
<ellipse cx="{vx}" cy="{vy}" rx="120" ry="90" fill="url(#endlight)"/>
<g transform="translate({vx} {vy + 16})">{figure}</g>
{"".join(frames)}
<g class="mono" style="paint-order:stroke" stroke="#000" stroke-width="4">
  <text x="40" y="52" fill="#fff" font-size="15" font-weight="700" letter-spacing="5">DER FLUR <tspan fill="{GREY}">// 7 TÜREN</tspan></text>
  <text x="1160" y="52" text-anchor="end" fill="{GREY}" font-size="12" letter-spacing="4">NICHT STEHEN BLEIBEN</text>
  <text x="40" y="{H - 30}" fill="{GREY}" font-size="12" letter-spacing="4">KAMERA 2 // FLUR B</text>
  <text x="1160" y="{H - 30}" text-anchor="end" fill="{GREY}" font-size="12" letter-spacing="3"><tspan fill="{ACC}" class="blink">●</tspan> ER KOMMT NÄHER</text>
</g>
</g>
""" + finish(W, H, nl, tb)


# ====================================================================== SNAKE (from v4, re-labelled)
def snake():
    svg, T, S, ml = g3.snake()
    svg = svg.replace("REPO_DEVOURER<tspan", "DER_HUNGER<tspan")
    return svg, T, S, ml


# ====================================================================== END OF TAPE
def footer():
    W, H, P = 1200, 340, 11.0
    defs, nl, tb = base_defs(W, H, .06)
    face = f"""<g transform="translate(600 122) scale(.82)">
  <ellipse cx="-70" cy="-30" rx="22" ry="12" fill="#fff"/><ellipse cx="70" cy="-30" rx="22" ry="12" fill="#fff"/>
  <circle cx="-66" cy="-30" r="5" fill="#000"/><circle cx="74" cy="-30" r="5" fill="#000"/><circle cx="-66" cy="-30" r="1.6" fill="{ACC}"/><circle cx="74" cy="-30" r="1.6" fill="{ACC}"/>
  <path d="M-190 30 Q0 140 190 30 Q0 96 -190 30Z" fill="#fff"/>
  <g stroke="#000" stroke-width="3">{"".join(f'<line x1="{x}" y1="{36 + 60 * (1 - (x / 190) ** 2) * .4:.0f}" x2="{x}" y2="{50 + 60 * (1 - (x / 190) ** 2):.0f}"/>' for x in range(-150, 151, 25))}</g>
</g>"""
    return head(W, H, "End of tape.") + f"""<defs>{defs}</defs>
<rect width="{W}" height="{H}" fill="#000"/>
<g class="mono" text-anchor="middle">
  <g><animate attributeName="opacity" values="1;0;1" keyTimes="0;.55;.8" dur="{P}s" calcMode="discrete" repeatCount="indefinite"/>
    <text x="600" y="150" fill="#fff" font-size="30" font-weight="700" letter-spacing="14">ENDE DES BANDES</text>
    <text x="600" y="186" fill="{GREY}" font-size="13" letter-spacing="6">DANKE FÜRS ZUSCHAUEN.</text>
  </g>
  <g opacity="0"><animate attributeName="opacity" values="0;0;1;0" keyTimes="0;.8;.81;1" dur="{P}s" calcMode="discrete" repeatCount="indefinite"/>
    <text x="600" y="186" fill="{ACC}" font-size="13" letter-spacing="6">DU KANNST JETZT GEHEN. ICH BLEIBE.</text>
  </g>
</g>
<g opacity="0"><animate attributeName="opacity" values="0;0;.92;.92;0;0" keyTimes="0;.56;.74;.79;.7901;1" dur="{P}s" repeatCount="indefinite"/>{face}</g>
<rect width="{W}" height="{H}" fill="#fff" filter="url(#nz1)" opacity="0">
  <animate attributeName="opacity" values="0;1;0" keyTimes="0;.79;.81" dur="{P}s" calcMode="discrete" repeatCount="indefinite"/></rect>
{logo_bw(600, 262, .3, 7, 6, "F", glitch=False, wobble=False)}
<g class="mono" text-anchor="middle">
  <text x="600" y="316" fill="{GREY}" font-size="11" letter-spacing="5">T3X // SOFTWARE ARCHITECTURE &amp; 3D ART // LEIPZIG</text>
  <text x="48" y="40" text-anchor="start" fill="#fff" font-size="16" font-weight="700" letter-spacing="3">■ STOP</text>
  <text x="1152" y="40" text-anchor="end" fill="{GREY}" font-size="13" letter-spacing="3">SP 00:06:66</text>
</g>
""" + finish(W, H, nl, tb)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    sn, T, S, ml = snake()
    files = {
        "hero.svg": hero(),
        "tape-01.svg": tape("01", "SUBJEKT", "WER IST T3X", "00:01:13"),
        "akte.svg": casefile(),
        "tape-02.svg": tape("02", "DAS BRETT", "WOMIT ER ARBEITET", "00:02:47"),
        "ouija.svg": ouija(),
        "tape-03.svg": tape("03", "DER FLUR", "DIE PIPELINE", "00:03:33"),
        "flur.svg": hallway(),
        "tape-04.svg": tape("04", "DER HUNGER", "ER FRISST REPOS", "00:04:20"),
        "hunger.svg": sn,
        "tape-05.svg": tape("05", "LIVE", "IST ER GERADE DA?", "00:05:55"),
        "ende.svg": footer(),
    }
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
        print(f"{name:14} {len(content.encode()) / 1024:7.1f} KB")
