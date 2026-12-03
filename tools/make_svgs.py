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
    ins = ["device physics", "electromagnetics", "thin-film CVD", "curiosity", "late nights"]
    outs = ["simulations", "web apps", "desktop tools", "browser extensions", "VLSI (next)"]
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

# ---------------------------------------------------------------- pinout
def pinout():
    banks = {
        "L": ("SILICON", ["Device physics", "Thin-film CVD", "Electromagnetics", "Numerical models", "NumPy · Matplotlib", "VLSI ▸ loading"]),
        "B": ("SYSTEMS", ["PostgreSQL · Prisma", "Puppeteer", "WebGL", "Chrome MV3", "Gemini API", "Vercel"]),
        "R": ("FRAMEWORKS", ["React", "Next.js", "Vite", "Tailwind CSS", "Node · Express", "FastAPI"]),
        "T": ("LANGUAGES", ["TypeScript", "JavaScript", "Python", "C#", "HTML · CSS", "PowerShell"]),
    }
    W, H = 1000, 680
    bx, by, bw, bh = 300, 220, 400, 240
    lead, gap = 26, 8
    b = [DOTS, f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>', f'<rect width="{W}" height="{H}" rx="18" fill="url(#dots)"/>',
         f'<style>.hot{{animation:hot 1.4s ease-in-out infinite alternate}}@keyframes hot{{from{{opacity:1}}to{{opacity:.35}}}}</style>',
         t(34, 40, "FIG. 2", 12, GOLD, extra='font-weight="700" letter-spacing="2"'),
         t(96, 40, "PIN CONFIGURATION · QFP-24 · TOP VIEW", 12, MUTED, extra='letter-spacing="1"'),
         t(W - 34, 40, "pins = things I have actually built with", 12, DIM, "end"),
         f'<line x1="34" y1="54" x2="{W-34}" y2="54" stroke="{LINE}"/>',
         f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="#141c26" stroke="{LINE}" stroke-width="2"/>',
         f'<circle cx="{bx+20}" cy="{by+20}" r="6" fill="#0b0f14" stroke="{GOLD}"/>',
         t(bx + bw / 2, by + bh / 2 - 2, "SVPG-10", 30, TEXT, "middle", 'font-weight="800" letter-spacing="6"'),
         t(bx + bw / 2, by + bh / 2 + 22, "full-stack · silicon-curious", 11, MUTED, "middle", 'letter-spacing="1"')]
    pin = 1
    for side in "LBRT":                       # QFP numbering: counter-clockwise from pin 1
        bank, names = banks[side]
        k = len(names)
        for i, name in enumerate(names):
            hot = "VLSI" in name
            col = TEAL if hot else TEXT
            cls = ' class="hot"' if hot else ""
            if side in "LR":
                step = bh / (k + 1)
                y = by + step * (i + 1) if side == "L" else by + bh - step * (i + 1)
                x0 = bx - lead if side == "L" else bx + bw
                b.append(f'<rect{cls} x="{x0}" y="{y-5}" width="{lead}" height="10" rx="1.5" fill="{TEAL if hot else COPPER}"/>')
                nx = bx + 12 if side == "L" else bx + bw - 12
                b.append(t(nx, y + 4, str(pin), 10, DIM, "start" if side == "L" else "end"))
                lx = x0 - gap if side == "L" else x0 + lead + gap
                b.append(t(lx, y + 4, name, 14, col, "end" if side == "L" else "start", 'font-weight="600"' if hot else ""))
            else:
                step = bw / (k + 1)
                x = bx + step * (i + 1) if side == "B" else bx + bw - step * (i + 1)
                y0 = by + bh if side == "B" else by - lead
                b.append(f'<rect x="{x-5}" y="{y0}" width="10" height="{lead}" rx="1.5" fill="{COPPER}"/>')
                ny = by + bh - 10 if side == "B" else by + 18
                b.append(t(x, ny, str(pin), 10, DIM, "middle"))
                ly = y0 + lead + gap if side == "B" else y0 - gap
                anchor = "end" if side == "B" else "start"
                b.append(f'<text x="{x+4}" y="{ly}" font-size="14" fill="{col}" text-anchor="{anchor}" '
                         f'transform="rotate(-90 {x+4} {ly})">{esc(name)}</text>')
            pin += 1
        # bank label inside the body edge
        pos = {"L": (bx + 34, by + bh / 2, -90), "R": (bx + bw - 34, by + bh / 2, 90),
               "T": (bx + bw / 2, by + 46, 0), "B": (bx + bw / 2, by + bh - 34, 0)}[side]
        b.append(f'<text x="{pos[0]}" y="{pos[1]}" font-size="10" fill="{GOLD}" text-anchor="middle" letter-spacing="3" '
                 f'transform="rotate({pos[2]} {pos[0]} {pos[1]})">{bank}</text>')
    write("pinout.svg", svg(W, H, "".join(b), "Pin configuration: skills drawn as the pins of a 24-pin chip"))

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
    segs = ["TAXSENSE", "ZENITH", "EXPLAIN", "PRICE·CMP", "WHATIF", "CVD STUDIO", "SLIDES", "ARGO"]
    sw = (x1 - x0) / len(segs); s = 7
    for i, name in enumerate(segs):
        a, z = x0 + i * sw, x0 + (i + 1) * sw
        last = i == len(segs) - 1
        b.append(f'<path d="M{a} {y} L{a+s} {y+hi} H{z-s} L{z} {y} L{z-s} {y+lo} H{a+s} Z" '
                 f'fill="{TEAL if last else "#14202a"}" fill-opacity="{.22 if last else 1}" stroke="{TEAL}" stroke-width="1.5"/>')
        b.append(t((a + z) / 2, y + 4, name, 11, TEXT, "middle", 'font-weight="600"' if last else ""))
    months = ["JUN", "JUL", "JUL", "AUG", "OCT", "OCT", "NOV", "DEC"]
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
    ("U1", "cvd-studio", "CVD Studio", "SILICON", "REPO",
     ["Scientific LPCVD workbench: precursor flux,", "regimes and temperature sweeps, 3D landing."],
     "Next.js · FastAPI · Python · TypeScript", "with Santosh Raj Murali"),
    ("U2", "cvd-slides", "CVD Slides", "SILICON", "REPO",
     ["Thin-film uniformity, told as an interactive", "deck: wafer picker, charts, speaker notes."],
     "HTML · CSS · JavaScript · zero build"),
    ("U3", "argo", "Argo", "DESKTOP AI", "NEW",
     ["A robot on your Windows desktop that finds", "AI skills by meaning. MiniLM in plain C#."],
     "C# · .NET 4.8 · on-device embeddings"),
    ("U4", "whatif", "WhatIf", "WEB", "LIVE",
     ["One decision, possible futures. Gemini writes", "the scenario; explicit equations simulate it."],
     "Vanilla JS · Node · Gemini · zero deps"),
    ("U5", "zenith", "Zenith", "SPACE", "LIVE",
     ["Real-time satellite tracking observatory:", "SGP4 orbits, polar radar, globe, AI logs."],
     "React 19 · TypeScript · Leaflet · Node"),
    ("U6", "taxsense", "TaxSense", "HACKATHON", "REPO",
     ["Conversational ITR filing copilot: Form 16", "import, old vs new regime, deduction finder."],
     "React 19 · TypeScript · Gemini · Zustand"),
]

def card(ref, slug, title, tag, status, lines, stack, collab=None):
    W, H = 480, 196
    scol = {"LIVE": TEAL, "NEW": GOLD, "WIP": GOLD, "REPO": MUTED}[status]
    acc = TEAL if tag == "SILICON" else GOLD
    b = [f'<style>.led{{animation:blink 1.4s ease-in-out infinite alternate}}@keyframes blink{{to{{opacity:.2}}}}</style>',
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{PANEL}" stroke="{LINE}" stroke-width="1.5"/>',
         f'<rect x="1" y="22" width="3" height="{H-44}" fill="{acc}"/>']
    for i in range(14):                          # decorative IC leads
        x = 34 + i * 30
        b += [f'<rect x="{x}" y="1" width="8" height="5" fill="{COPPER}" opacity=".5"/>',
              f'<rect x="{x}" y="{H-6}" width="8" height="5" fill="{COPPER}" opacity=".5"/>']
    b += [f'<circle cx="26" cy="30" r="4" fill="none" stroke="{GOLD}"/>',
          t(38, 34, ref, 11, GOLD, extra='font-weight="700"'),
          t(66, 34, tag, 10, acc, extra='letter-spacing="2"'),
          f'<rect x="{W-24-len(status)*8-26}" y="18" width="{len(status)*8+26}" height="22" rx="11" fill="none" stroke="{scol}" stroke-opacity=".6"/>',
          f'<circle{" class=" + chr(34) + "led" + chr(34) if status == "LIVE" else ""} cx="{W-24-len(status)*8-14}" cy="29" r="3.5" fill="{scol}"/>',
          t(W - 33, 33, status, 10, scol, "end", 'letter-spacing="1.5"'),
          t(24, 80, title, 26, TEXT, extra='font-weight="800"'),
          t(24 + len(title) * 16 + 14, 79, f"× {collab}", 12, TEAL) if collab else "",
          t(24, 110, lines[0], 13, MUTED), t(24, 129, lines[1], 13, MUTED),
          f'<line x1="24" y1="148" x2="{W-24}" y2="148" stroke="{LINE}"/>',
          t(24, 170, stack, 11, "#a8b3bf"), t(W - 24, 170, "↗", 14, acc, "end")]
    write(f"cards/{slug}.svg", svg(W, H, "".join(b), f"{title}: {' '.join(lines)}"))

hero(); pinout(); timing(); upcoming()
for c in CARDS:
    card(*c)
print("ok")
