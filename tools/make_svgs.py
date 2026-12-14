"""Generates the SVG assets for the svpg10 profile README. Usage: python gen.py <out_dir>"""
import os, random, sys
from xml.sax.saxutils import escape as esc

OUT = sys.argv[1]
os.makedirs(os.path.join(OUT, "cards"), exist_ok=True)

FONT = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
BG, PANEL, LINE = "#0b0f14", "#111821", "#243040"
GOLD, COPPER, TEAL = "#e3b341", "#c98a4b", "#3ddbb8"
TEXT, MUTED, DIM = "#e6edf3", "#8b949e", "#4a5563"

def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
            f'<style>text{{font-family:{FONT}}}</style>{body}</svg>')

def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)

def t(x, y, s, size=12, fill=MUTED, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'

DOTS = (f'<defs><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">'
        f'<circle cx="1.5" cy="1.5" r="1.1" fill="#1a2330"/></pattern></defs>')

# glitch: red/cyan copies clipped to horizontal slices, shown only in short bursts
def glitch_name(cx, y):
    attrs = 'font-size="62" font-weight="800" letter-spacing="12" text-anchor="middle"'
    css = ("<style>.gm{animation:gm 4.5s infinite steps(1)}.gr,.gc{opacity:0;animation:gr 4.5s infinite steps(1)}.gc{animation-name:gc}"
           "@keyframes gm{0%,86%,100%{transform:none}87%{transform:translate(2px,0)}90%{transform:translate(-2px,0)}93%{transform:none}}"
           "@keyframes gr{0%,86%,96%,100%{opacity:0;transform:none}87%{opacity:.9;transform:translate(-6px,0)}90%{opacity:.9;transform:translate(4px,0)}93%{opacity:.9;transform:translate(-3px,0)}}"
           "@keyframes gc{0%,86%,96%,100%{opacity:0;transform:none}87%{opacity:.9;transform:translate(6px,0)}90%{opacity:.9;transform:translate(-4px,0)}93%{opacity:.9;transform:translate(3px,0)}}</style>")
    clips = (f'<clipPath id="ga"><rect x="0" y="{y-48}" width="1000" height="20"/></clipPath>'
             f'<clipPath id="gb"><rect x="0" y="{y-24}" width="1000" height="26"/></clipPath>')
    return (css + f'<defs>{clips}</defs>'
            f'<g clip-path="url(#ga)"><text class="gr" x="{cx}" y="{y}" fill="#ff3b6b" {attrs}>SVPG</text></g>'
            f'<g clip-path="url(#gb)"><text class="gc" x="{cx}" y="{y}" fill="#22d3ee" {attrs}>SVPG</text></g>'
            f'<text class="gm" x="{cx}" y="{y}" fill="{TEXT}" {attrs}>SVPG</text>')

# typewriter: each line is revealed one character at a time by a stepped clip, then cleared
def typewriter(W, y):
    lines = ["electronics student who learns physics by building the software that simulates it",
             "ECE @ SRM IST · full-stack builder · routing a path into VLSI",
             "next up: an ML safety paper, a VLSI paper and a VLSI × ML project"]
    cw, slot, T = 7.8, 6.0, 18.0                 # char width (forced via textLength), seconds per line, cycle
    out = []
    for i, line in enumerate(lines):
        n, L = len(line), len(line) * cw
        x0, start, dt = (W - L) / 2, i * slot + 0.3, 2.6 / len(line)
        keys = [(0, 0)] + [(start + k * dt, k * cw) for k in range(1, n + 1)] + [(start + 5.4, 0)]
        kt = ";".join(f"{a / T:.4f}" for a, _ in keys)
        widths = ";".join(f"{w:.1f}" for _, w in keys)
        xs = ";".join(f"{x0 + w:.1f}" for _, w in keys)
        vis = f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" calcMode="discrete" values="0;1;0" keyTimes="0;{start/T:.4f};{(start+5.4)/T:.4f}"/>'
        out.append(
            f'<clipPath id="tw{i}"><rect x="{x0:.1f}" y="{y-14}" width="0" height="20">'
            f'<animate attributeName="width" dur="{T}s" repeatCount="indefinite" calcMode="discrete" values="{widths}" keyTimes="{kt}"/></rect></clipPath>'
            f'<text x="{x0:.1f}" y="{y}" font-size="13" fill="{MUTED}" textLength="{L:.1f}" lengthAdjust="spacingAndGlyphs" clip-path="url(#tw{i})">{esc(line)}</text>'
            f'<rect x="{x0:.1f}" y="{y-12}" width="8" height="15" fill="{TEAL}" opacity="0">'
            f'<animate attributeName="x" dur="{T}s" repeatCount="indefinite" calcMode="discrete" values="{xs}" keyTimes="{kt}"/>{vis}</rect>')
    return "".join(out)

# ---------------------------------------------------------------- hero
def hero():
    W, H = 1000, 460
    dx, dy, dw, dh = 335, 80, 330, 290          # die
    rnd = random.Random(10)
    b = [DOTS, f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>',
         f'<rect width="{W}" height="{H}" rx="18" fill="url(#dots)"/>',
         """<style>
         .pulse{fill:none;stroke:%s;stroke-width:2.4;stroke-linecap:round;stroke-dasharray:26 700;
                stroke-dashoffset:726;animation:flow 3.2s linear infinite;filter:drop-shadow(0 0 4px %s)}
         @keyframes flow{to{stroke-dashoffset:0}}
         .led{animation:blink 1.6s steps(2,start) infinite}@keyframes blink{to{opacity:.15}}
         .scan{animation:scan 5s ease-in-out infinite alternate}@keyframes scan{from{transform:translateY(0)}to{transform:translateY(%dpx)}}
         </style>""" % (TEAL, TEAL, dh - 40)]
    # header strip
    b += [t(34, 40, "SVPG-10", 13, GOLD, extra='font-weight="700" letter-spacing="2"'),
          t(112, 40, "/  ELECTRONICS × SOFTWARE  /  DATASHEET REV 2026.12", 12, MUTED, extra='letter-spacing="1"'),
          t(W - 34, 40, "github.com/svpg10", 12, MUTED, "end"),
          f'<line x1="34" y1="54" x2="{W-34}" y2="54" stroke="{LINE}"/>']
    ins = ["coffee", "curiosity", "what if?", "late nights", "deadlines"]
    outs = ["Python · NumPy", "TypeScript · React", "Node · FastAPI", "C# · PowerShell", "VLSI (next)"]
    n = len(ins)
    for side, labels in (("L", ins), ("R", outs)):
        for i, lab in enumerate(labels):
            py = dy + 50 + i * (dh - 100) / (n - 1)          # pad y on the die
            ly = 110 + i * 62                                 # label lane y
            if side == "L":
                d = f"M40 {ly} H190 L{190+abs(py-ly)} {py} H{dx}"
                tag, lx, anchor = f"IN{i}", 40, "start"
            else:
                d = f"M{dx+dw} {py} H{W-190-abs(py-ly)} L{W-190} {ly} H{W-40}"
                tag, lx, anchor = f"OUT{i}", W - 40, "end"
            hot = lab.startswith("VLSI")
            b.append(f'<path d="{d}" fill="none" stroke="{COPPER}" stroke-opacity=".55" stroke-width="1.6"/>')
            b.append(f'<path class="pulse" d="{d}" style="animation-delay:{-i*0.63 - (0.3 if side=="R" else 0):.2f}s"/>')
            b.append(t(lx, ly - 9, f"{tag}  {lab}" if side == "L" else f"{lab}  {tag}", 12,
                       TEAL if hot else MUTED, anchor))
            px = dx + 6 if side == "L" else dx + dw - 18
            b.append(f'<rect x="{px}" y="{py-6}" width="12" height="12" fill="{GOLD}" rx="1.5"/>')
    # package + die
    b += [f'<rect x="{dx-22}" y="{dy-22}" width="{dw+44}" height="{dh+44}" rx="12" fill="#0d1218" stroke="{LINE}" stroke-width="1.5"/>',
          f'<rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" rx="4" fill="#121b25" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.4"/>']
    # standard-cell rows (faint)
    for row in range(14):
        y = dy + 22 + row * 18
        x = dx + 28
        while x < dx + dw - 40:
            w = rnd.choice([8, 12, 16, 22, 30])
            b.append(f'<rect x="{x}" y="{y}" width="{w}" height="11" fill="{rnd.choice([TEAL, GOLD, "#5b7bd5"])}" opacity="{rnd.choice([.05, .08, .11])}"/>')
            x += w + 3
    cx = dx + dw / 2
    b += [f'<rect class="scan" x="{dx+1}" y="{dy+20}" width="{dw-2}" height="2" fill="{TEAL}" opacity=".18"/>',
          f'<circle cx="{dx+22}" cy="{dy+20}" r="5" fill="none" stroke="{GOLD}"/>',
          t(dx + 34, dy + 24, "PIN 1", 9, GOLD),
          f'<circle class="led" cx="{dx+dw-26}" cy="{dy+20}" r="4" fill="{TEAL}"/>',
          t(dx + dw - 36, dy + 24, "PWR", 9, TEAL, "end"),
          f'<rect x="{cx-128}" y="{dy+92}" width="256" height="104" rx="6" fill="#0f161f" opacity=".92"/>',
          glitch_name(cx, dy + 150),
          t(cx, dy + 174, "SRIKAKULAM VENKAT PRANAV GUPTHA", 10, MUTED, "middle", 'letter-spacing="1.2"'),
          t(cx, dy + 190, "ECE · SRM IST · CHENNAI", 10, TEAL, "middle", 'letter-spacing="2"'),
          t(cx, dy + dh - 16, "REV 2026 · TAPE-OUT IN PROGRESS", 9, DIM, "middle", 'letter-spacing="1.5"'),
          typewriter(W, H - 22)]
    write("hero.svg", svg(W, H, "".join(b), "SVPG — Srikakulam Venkat Pranav Guptha, ECE at SRM IST Chennai, drawn as a chip die"))

# ---------------------------------------------------------------- forward pass (skills -> projects)
def network():
    skills = ["Device physics · Electromagnetics", "Thin-film CVD · Numerical models", "VLSI ▸ loading",
              "Python · NumPy · Matplotlib", "TypeScript · JavaScript", "C# · PowerShell", "HTML · CSS · Tailwind",
              "React · Next.js · Vite", "Node · Express · FastAPI", "PostgreSQL · Prisma",
              "WebGL · Puppeteer · Chrome MV3", "Gemini API · Vercel"]
    outs = [("CVD Studio", [0, 1, 3, 7]), ("TaxSense", [4, 7, 8, 11]), ("SiliconSetu", [4, 6, 7]),
            ("Argo", [5]), ("Zenith", [4, 7, 8]), ("WhatIf", [4, 8, 11]), ("Explain This Repo", [4, 7, 8, 11]),
            ("ClaimNirnay", [4, 7]), ("VLSI × ML ▸ training", [2, 3])]
    W, H, slot = 1000, 620, 2.4
    T = slot * len(outs)
    xin, x1, x2, xout = 290, 470, 640, 790
    col = lambda n: [100 + i * (460 / (n - 1)) for i in range(n)]
    yin, y1, y2, yout = col(len(skills)), col(7), col(6), col(len(outs))
    on = 100 / len(outs)
    b = [DOTS, f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>', f'<rect width="{W}" height="{H}" rx="18" fill="url(#dots)"/>',
         f'<style>.p{{opacity:0;animation:on {T}s linear infinite}}'
         f'@keyframes on{{0%{{opacity:0}}1.5%,{on-1:.2f}%{{opacity:1}}{on:.2f}%,100%{{opacity:0}}}}'
         f'.f{{fill:none;stroke:{TEAL};stroke-width:1.8;stroke-dasharray:10 7;animation:f .7s linear infinite}}'
         f'@keyframes f{{to{{stroke-dashoffset:-17}}}}</style>',
         t(34, 40, "FIG. 2", 12, GOLD, extra='font-weight="700" letter-spacing="2"'),
         t(96, 40, "FORWARD PASS · SKILLS IN, PROJECTS OUT", 12, MUTED, extra='letter-spacing="1"'),
         t(W - 34, 40, "model: SVPG-10 · always training", 12, DIM, "end"),
         f'<line x1="34" y1="54" x2="{W-34}" y2="54" stroke="{LINE}"/>']
    # dense layer weights
    for ax, ay, bx, by in ((xin, yin, x1, y1), (x1, y1, x2, y2), (x2, y2, xout, yout)):
        b += [f'<line x1="{ax}" y1="{a:.0f}" x2="{bx}" y2="{c:.0f}" stroke="{LINE}" stroke-opacity=".45"/>' for a in ay for c in by]
    for x, ys in ((x1, y1), (x2, y2)):
        b += [f'<circle cx="{x}" cy="{y:.0f}" r="9" fill="{PANEL}" stroke="{COPPER}" stroke-width="1.4"/>' for y in ys]
    for i, (name, y) in enumerate(zip(skills, yin)):
        b += [f'<circle cx="{xin}" cy="{y:.0f}" r="7" fill="{PANEL}" stroke="{GOLD}" stroke-width="1.4"/>',
              t(xin - 18, y + 4, name, 12, MUTED, "end")]
    for (name, _), y in zip(outs, yout):
        dash = ' stroke-dasharray="3 3"' if "training" in name else ""
        b += [f'<circle cx="{xout}" cy="{y:.0f}" r="9" fill="{PANEL}" stroke="{TEAL}" stroke-width="1.4"{dash}/>',
              t(xout + 18, y + 4, name, 13, TEXT)]
    # one highlighted inference per project, in turn
    for k, (name, used) in enumerate(outs):
        g = [f'<g class="p" style="animation-delay:{k*slot - T:.1f}s">']
        for i in used:
            a, c = y1[i * len(y1) // len(skills)], y2[(k * len(y2)) // len(outs)]
            g += [f'<path class="f" d="M{xin} {yin[i]:.0f} L{x1} {a:.0f} L{x2} {c:.0f} L{xout} {yout[k]:.0f}"/>',
                  f'<circle cx="{xin}" cy="{yin[i]:.0f}" r="7" fill="{GOLD}"/>',
                  t(xin - 18, yin[i] + 4, skills[i], 12, TEXT, "end"),
                  f'<circle cx="{x1}" cy="{a:.0f}" r="6" fill="{TEAL}"/>', f'<circle cx="{x2}" cy="{c:.0f}" r="6" fill="{TEAL}"/>']
        g += [f'<circle cx="{xout}" cy="{yout[k]:.0f}" r="9" fill="{TEAL}"/>',
              t(xout + 18, yout[k] + 4, name, 13, TEAL), '</g>']
        b += g
    for x, lab in ((xin, "INPUT"), (x1, "HIDDEN 1"), (x2, "HIDDEN 2"), (xout, "OUTPUT")):
        b.append(t(x, H - 24, lab, 10, GOLD, "middle", 'letter-spacing="3"'))
    write("network.svg", svg(W, H, "".join(b), "A neural network: skills as input neurons, projects as outputs"))

# ---------------------------------------------------------------- timing diagram
def timing():
    W, H = 1000, 344
    x0, x1 = 210, 966
    rows = ["clk", "ece@srm_ist", "ship.projects[ ]", "vlsi.learning", "sleep"]
    ys = [92, 136, 186, 250, 296]
    hi, lo = -14, 14
    b = [DOTS, f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>', f'<rect width="{W}" height="{H}" rx="18" fill="url(#dots)"/>',
         f'<style>.cur{{animation:cur 9s linear infinite}}@keyframes cur{{from{{transform:translateX(0)}}to{{transform:translateX({x1-x0}px)}}}}'
         f'.w{{fill:none;stroke-width:1.8}}</style>',
         t(34, 40, "FIG. 4", 12, GOLD, extra='font-weight="700" letter-spacing="2"'),
         t(96, 40, "TIMING DIAGRAM · JUN → DEC 2026 · ONE EDGE PER REPO", 12, MUTED, extra='letter-spacing="1"'),
         t(W - 34, 40, "t = now ▸", 12, TEAL, "end"),
         f'<line x1="34" y1="54" x2="{W-34}" y2="54" stroke="{LINE}"/>']
    for r, y in zip(rows, ys):
        b.append(t(34, y + 4, r, 13, TEXT if r != "sleep" else DIM))
        b.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{LINE}" stroke-dasharray="2 6"/>')
    # clk
    y, p, d = ys[0], 18, ""
    x = x0; lvl = lo; d = f"M{x} {y+lvl}"
    while x < x1:
        lvl = hi if lvl == lo else lo
        d += f" V{y+lvl} H{min(x+p, x1)}"; x += p
    b.append(f'<path class="w" d="{d}" stroke="{MUTED}"/>')
    # ece: high the whole window
    y = ys[1]
    b.append(f'<path class="w" d="M{x0} {y+lo} H{x0+10} V{y+hi} H{x1}" stroke="{GOLD}"/>')
    # bus with one segment per repo, in creation order
    y = ys[2]
    segs = ["TAXSENSE", "ZENITH", "EXPLAIN", "PRICE·CMP", "WHATIF", "CVD STUDIO", "SLIDES", "ARGO", "SETU", "CLAIM"]
    sw = (x1 - x0) / len(segs); s = 7
    for i, name in enumerate(segs):
        a, z = x0 + i * sw, x0 + (i + 1) * sw
        last = i == len(segs) - 1
        b.append(f'<path d="M{a} {y} L{a+s} {y+hi} H{z-s} L{z} {y} L{z-s} {y+lo} H{a+s} Z" '
                 f'fill="{TEAL if last else "#14202a"}" fill-opacity="{.22 if last else 1}" stroke="{TEAL}" stroke-width="1.5"/>')
        b.append(t((a + z) / 2, y + 4, name, 11, TEXT, "middle", 'font-weight="600"' if last else ""))
    months = ["JUN", "JUL", "JUL", "AUG", "OCT", "OCT", "NOV", "DEC", "DEC", "DEC"]
    for i, m in enumerate(months):
        b.append(t(x0 + (i + .5) * sw, y + 30, m, 9, DIM, "middle", 'letter-spacing="1"'))
    # vlsi rises after the CVD/solid-state work
    y = ys[3]; rise = x0 + 5 * sw
    b.append(f'<path class="w" d="M{x0} {y+lo} H{rise} V{y+hi} H{x1-60}" stroke="{TEAL}"/>')
    b.append(f'<path class="w" d="M{x1-60} {y+hi} H{x1}" stroke="{TEAL}" stroke-dasharray="4 4"/>')
    b.append(t(rise + 8, y + hi - 6, "▲ rising edge", 10, TEAL))
    # sleep: mostly low, a few glitches
    y = ys[4]; d = f"M{x0} {y+lo}"
    for g in (0.17, 0.41, 0.66, 0.9):
        gx = x0 + g * (x1 - x0)
        d += f" H{gx} V{y+hi} H{gx+5} V{y+lo}"
    b.append(f'<path class="w" d="{d} H{x1}" stroke="{DIM}"/>')
    # scanning cursor
    b.append(f'<g class="cur"><line x1="{x0}" y1="68" x2="{x0}" y2="{H-24}" stroke="{TEAL}" stroke-opacity=".5"/>'
             f'<circle cx="{x0}" cy="68" r="3" fill="{TEAL}"/></g>')
    write("timing.svg", svg(W, H, "".join(b), "Timing diagram: projects shipped from June to December 2026"))

# ---------------------------------------------------------------- upcoming (product preview)
def upcoming():
    items = [("P1", "Research paper", "ML safety", "ML", "IN PREPARATION"),
             ("P2", "Research paper", "VLSI", "SILICON", "ONGOING"),
             ("P3", "Mini project", "VLSI × ML integration", "SILICON × ML", "LOADING")]
    W, H = 1000, 306
    b = [DOTS, f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>', f'<rect width="{W}" height="{H}" rx="18" fill="url(#dots)"/>',
         '<style>.sh{animation:sh 2.4s ease-in-out infinite}@keyframes sh{from{transform:translateX(-120px)}to{transform:translateX(330px)}}'
         '.led{animation:blink 1.2s ease-in-out infinite alternate}@keyframes blink{to{opacity:.15}}</style>',
         t(34, 40, "FIG. 3", 12, GOLD, extra='font-weight="700" letter-spacing="2"'),
         t(96, 40, "PRODUCT PREVIEW · ADVANCE INFORMATION", 12, MUTED, extra='letter-spacing="1"'),
         t(W - 34, 40, "not yet released", 12, DIM, "end"),
         f'<line x1="34" y1="54" x2="{W-34}" y2="54" stroke="{LINE}"/>']
    for i, (ref, kind, name, tag, status) in enumerate(items):
        y = 78 + i * 72
        acc = TEAL if tag.startswith("SILICON") else GOLD
        b += [f'<rect x="34" y="{y}" width="{W-68}" height="58" rx="10" fill="{PANEL}" stroke="{LINE}"/>',
              f'<rect x="34" y="{y+12}" width="3" height="34" fill="{acc}"/>',
              t(56, y + 26, ref, 11, GOLD, extra='font-weight="700"'),
              t(56, y + 45, tag, 9, acc, extra='letter-spacing="1.5"'),
              t(170, y + 26, kind.upper(), 10, MUTED, extra='letter-spacing="2"'),
              t(170, y + 46, name, 17, TEXT, extra='font-weight="700"'),
              f'<svg x="560" y="{y+25}" width="210" height="8"><rect width="210" height="8" rx="4" fill="#1a2330"/>'
              f'<rect class="sh" style="animation-delay:{-i*0.8}s" width="110" height="8" rx="4" fill="{acc}" opacity=".55"/></svg>',
              f'<circle class="led" style="animation-delay:{-i*0.4}s" cx="800" cy="{y+29}" r="4" fill="{acc}"/>',
              t(814, y + 33, status, 11, acc, extra='letter-spacing="1.5"')]
    write("upcoming.svg", svg(W, H, "".join(b), "Upcoming: an ML safety research paper, a VLSI research paper and a VLSI and ML mini project"))

# ---------------------------------------------------------------- project cards
CARDS = [
    ('cvd-studio', 'CVD Studio', 'SILICON', 'REPO', ['LPCVD reactor modelling: set up a furnace and', 'see film thickness on every wafer, in 3-D.'], 'Next.js · Three.js · Plotly · Python'),
    ('taxsense', 'TaxSense', 'HACKATHON', 'REPO', ['Conversational ITR filing copilot: Form 16', 'import, old vs new regime, deduction finder.'], 'React 19 · TypeScript · Gemini · Zustand'),
    ('siliconsetu', 'SiliconSetu', 'SILICON', 'REPO', ["Guide to India's semiconductor ecosystem:", 'fabs, schemes, open calls, student routes.'], 'Next.js · TypeScript · Leaflet · Zod'),
    ('argo', 'Argo', 'ON-DEVICE ML', 'REPO', ['A robot on your Windows desktop that finds', 'AI skills by meaning. MiniLM in plain C#.'], 'C# · .NET 4.8 · sentence embeddings'),
    ('zenith', 'Zenith', 'SPACE', 'LIVE', ['A live 3D sky map of what is over your head:', 'the ISS, planets, stars and constellations.'], 'React 19 · three.js · satellite.js · Express'),
    ('whatif', 'WhatIf', 'AI × MATH', 'LIVE', ['One decision, possible futures. Gemini writes', 'the scenario; explicit equations simulate it.'], 'Vanilla JS · Node · Gemini · zero deps'),
    ('explain', 'Explain This Repo', 'OPEN SOURCE', 'LIVE', ['A route to your first pull request: what a', 'repo does, how to run it, where to start.'], 'React · TypeScript · Gemini · Express'),
    ('claimnirnay', 'ClaimNirnay', 'OCR · IN-BROWSER', 'LIVE', ["Claim rejected? Checks if it's fair against", 'fixed rules. Nothing leaves your browser.'], 'Next.js · tesseract.js · pdf.js · Zod'),
]

def anim(attr, values, dur, begin=0):
    return f'<animate attributeName="{attr}" values="{values}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'

def visual(slug):
    """Mini animated picture of what the project does, in a 432 x 86 box."""
    o = []
    if slug == "cvd-studio":                     # wafers in a furnace, film growing
        o.append(f'<rect x="20" y="12" width="392" height="62" rx="31" fill="none" stroke="{COPPER}" stroke-width="1.5"/>')
        for i in range(15):
            h = 44 - abs(i - 7) * 2
            o.append(f'<rect x="{62+i*22}" y="{43-h/2}" width="7" height="{h}" rx="2" fill="{TEAL}">{anim("opacity", ".15;1;.15", 3, i*.15)}</rect>')
    elif slug == "siliconsetu":                  # twelve approved units, pinging
        pts = [(40,50),(74,24),(108,62),(142,36),(176,66),(210,20),(244,48),(278,70),(312,32),(346,58),(378,22),(402,52)]
        o.append(f'<path d="M{" L".join(f"{x} {y}" for x, y in pts)}" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
        for i, (x, y) in enumerate(pts):
            o.append(f'<rect x="{x-5}" y="{y-5}" width="10" height="10" fill="{GOLD}"/>'
                     f'<circle cx="{x}" cy="{y}" r="5" fill="none" stroke="{TEAL}">{anim("r", "5;16", 2.4, i*.2)}{anim("opacity", "1;0", 2.4, i*.2)}</circle>')
    elif slug == "argo":                         # embedding space, query finds neighbours
        near = [(196,30),(232,58),(168,62)]
        rnd = random.Random(7)
        for i in range(60):
            o.append(f'<circle cx="{rnd.randint(8, 424)}" cy="{rnd.randint(6, 80)}" r="2.5" fill="{DIM}"/>')
        for i, (x, y) in enumerate(near):
            o.append(f'<line x1="200" y1="48" x2="{x}" y2="{y}" stroke="{TEAL}" stroke-width="1.5">{anim("opacity", "0;1;0", 2.4, i*.3)}</line>'
                     f'<circle cx="{x}" cy="{y}" r="4.5" fill="{TEAL}"/>')
        o.append(f'<circle cx="200" cy="48" r="6" fill="{GOLD}">{anim("r", "5;8;5", 1.6)}</circle>')
        o.append(t(268, 22, "query → nearest skill", 11, MUTED))
    elif slug == "zenith":                       # orbits
        o.append(f'<circle cx="216" cy="43" r="17" fill="#1d3b4a" stroke="{TEAL}"/>')
        for i, (rx, ry, rot) in enumerate(((70, 20, -12), (120, 30, 9), (180, 36, -4))):
            d = f"M{216-rx} 43a{rx} {ry} 0 1 0 {2*rx} 0a{rx} {ry} 0 1 0 {-2*rx} 0"
            o.append(f'<g transform="rotate({rot} 216 43)"><path d="{d}" fill="none" stroke="{LINE}" stroke-width="1.3"/>'
                     f'<circle r="4" fill="{GOLD if i == 0 else TEXT}"><animateMotion dur="{4+i*2}s" repeatCount="indefinite" path="{d}"/></circle></g>')
    elif slug == "whatif":                       # three futures
        for i, y in enumerate((14, 43, 72)):
            d = f"M40 43 C150 43 150 {y} 260 {y} H360"
            o.append(f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
                     f'<circle r="4" fill="{(TEAL, GOLD, COPPER)[i]}"><animateMotion dur="{2.6+i*.5}s" repeatCount="indefinite" path="{d}"/></circle>')
            o.append(t(372, y + 4, f"future {i+1}", 10, MUTED))
        o.append(f'<circle cx="40" cy="43" r="7" fill="{TEXT}"/>')
    elif slug == "taxsense":                     # old vs new regime
        for y, lab, c, w in ((24, "old regime", COPPER, 290), (58, "new regime", TEAL, 220)):
            o.append(t(20, y + 4, lab, 11, MUTED))
            o.append(f'<rect x="108" y="{y-8}" width="{w}" height="15" rx="3" fill="{c}" opacity=".8">{anim("width", f"30;{w};{w}", 3.2)}</rect>')
    elif slug == "explain":                      # walk the repo tree to a first PR
        for i, name in enumerate(("README.md", "src/", "server.ts", "good-first-issue")):
            x, y = 24 + i * 18, 16 + i * 19
            o.append(f'<g>{anim("opacity", ".35;1;.35", 3.2, i*.5)}<rect x="{x}" y="{y-7}" width="8" height="8" fill="{TEAL}"/>{t(x+16, y+2, name, 11, TEXT)}</g>')
        o.append(f'<path d="M224 73 H286 m-8 -6 l8 6 l-8 6" fill="none" stroke="{COPPER}" stroke-width="1.6"/>')
        o.append(f'<rect x="300" y="58" width="110" height="24" rx="6" fill="none" stroke="{GOLD}"/>' + t(355, 74, "first PR", 12, GOLD, "middle"))
    else:                                        # claimnirnay: scan a letter, give a verdict
        o.append(f'<rect x="30" y="6" width="120" height="76" rx="4" fill="#0f161f" stroke="{LINE}"/>')
        for i in range(6):
            o.append(f'<rect x="42" y="{16+i*11}" width="{96 - (i%3)*18}" height="4" fill="{DIM}"/>')
        o.append(f'<rect x="32" y="10" width="116" height="2" fill="{TEAL}">{anim("y", "10;78;10", 3)}</rect>')
        o.append(f'<path d="M165 43 H228 m-8 -6 l8 6 l-8 6" fill="none" stroke="{COPPER}" stroke-width="1.6"/>')
        o.append(f'<g>{anim("opacity", ".25;1;1;.25", 3)}<rect x="246" y="24" width="160" height="38" rx="6" fill="none" stroke="{TEAL}" stroke-width="1.6"/>'
                 f'{t(326, 48, "CHALLENGEABLE?", 13, TEAL, "middle", chr(32).join(["letter-spacing=" + chr(34) + "1.5" + chr(34)]))}</g>')
    return "".join(o)

def card(ref, slug, title, tag, status, lines, stack):
    W, H = 480, 280
    scol = TEAL if status == "LIVE" else MUTED
    acc = TEAL if tag == "SILICON" else GOLD
    led = ' class="led"' if status == "LIVE" else ""
    b = ['<style>.led{animation:blink 1.4s ease-in-out infinite alternate}@keyframes blink{to{opacity:.2}}</style>',
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{PANEL}" stroke="{LINE}" stroke-width="1.5"/>',
         f'<circle cx="26" cy="28" r="4" fill="none" stroke="{GOLD}"/>',
         t(38, 32, ref, 11, GOLD, extra='font-weight="700"'),
         t(66, 32, tag, 10, acc, extra='letter-spacing="2"'),
         f'<circle{led} cx="{W-70}" cy="28" r="3.5" fill="{scol}"/>',
         t(W - 24, 32, status, 10, scol, "end", 'letter-spacing="1.5"'),
         f'<rect x="24" y="46" width="{W-48}" height="86" rx="8" fill="{BG}"/>',
         f'<svg x="24" y="46" width="432" height="86" viewBox="0 0 432 86">{visual(slug)}</svg>',
         t(24, 168, title, 24, TEXT, extra='font-weight="800"'),
         t(24 + len(title) * 14.5 + 14, 167, "× Santosh Raj Murali", 11, TEAL) if slug == "cvd-studio" else "",
         t(24, 196, lines[0], 13, MUTED), t(24, 215, lines[1], 13, MUTED),
         f'<line x1="24" y1="234" x2="{W-24}" y2="234" stroke="{LINE}"/>',
         t(24, 257, stack, 11, "#a8b3bf"), t(W - 24, 257, "↗", 14, acc, "end")]
    write(f"cards/{slug}.svg", svg(W, H, "".join(b), f"{title}: {' '.join(lines)}"))

hero(); network(); timing(); upcoming()
for n, c in enumerate(CARDS, 1):
    card(f"U{n}", *c)
print("ok")
