#!/usr/bin/env python3
"""Generate the in-chapter architecture diagrams as SVG, in the book's style.

Four chapters carried ASCII-art diagrams inside ```text blocks (an attack-
surface table in ch02 and flow diagrams in ch06, ch08, ch15). Character art
reflows and misaligns in EPUB, so this script redraws each as a clean vector
diagram that matches the Part VII look (navy labels, rounded nodes, labelled
arrows, red for attack / green for defence).

Output: images/ch02-surfaces.svg, ch06-csfle.svg, ch08-asym.svg,
        ch15-killchain.svg  (rasterised to PNG by tools/render_svgs.py)
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "images"
W = 1376

NAVY = "#1f2d50"
INK = "#44524f"
MUTED = "#7b8a86"
RED = "#ee5a4d"
RED_D = "#d84434"
GREEN = "#28a85a"
GREEN_D = "#1f8f4a"
CARD = "#ffffff"
STROKE = "#e3e8e6"
FONT = "'Helvetica Neue', 'Arial', sans-serif"

ICONS = {
    "user": "<circle cx='12' cy='8' r='4'/><path d='M4 21c0-4.5 3.6-7 8-7s8 2.5 8 7'/>",
    "lock": "<rect x='5' y='11' width='14' height='9' rx='2'/><path d='M8 11V8a4 4 0 0 1 8 0v3'/>",
    "shield": "<path d='M12 2l8 3v6c0 5-4 9-8 11-4-2-8-6-8-11V5z'/><path d='M9 12l2 2 4-4'/>",
    "db": "<ellipse cx='12' cy='5' rx='8' ry='3'/><path d='M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5'/><path d='M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3'/>",
    "key": "<circle cx='7' cy='12' r='4'/><path d='M11 12h9m-3 0v4m-2-4v3'/>",
    "net": "<circle cx='5' cy='12' r='2'/><circle cx='19' cy='6' r='2'/><circle cx='19' cy='18' r='2'/><path d='M7 11l10-4M7 13l10 4'/>",
    "bug": "<ellipse cx='12' cy='13' rx='5' ry='6'/><path d='M12 7V5m-5 4L4 7m16 2l-3-2M6 13H3m18 0h-3M7 18l-2 2m12-2l2 2'/>",
    "doc": "<path d='M6 2h8l4 4v16H6z'/><path d='M14 2v4h4M9 13h6M9 17h6'/>",
    "coin": "<circle cx='12' cy='12' r='9'/><path d='M12 7v10M9.5 9.5h4a2 2 0 0 1 0 4H10'/>",
    "scan": "<path d='M3 7V5a2 2 0 0 1 2-2h2M17 3h2a2 2 0 0 1 2 2v2M21 17v2a2 2 0 0 1-2 2h-2M7 21H5a2 2 0 0 1-2-2v-2'/><path d='M3 12h18'/>",
    "server": "<rect x='3' y='4' width='18' height='7' rx='2'/><rect x='3' y='13' width='18' height='7' rx='2'/><path d='M7 7.5h.01M7 16.5h.01'/>",
}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def icon(name, x, y, color, s=22):
    sc = s / 24.0
    return (f"<g transform='translate({x},{y}) scale({sc})' fill='none' stroke='{color}' "
            f"stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'>{ICONS[name]}</g>")


def defs():
    return f"""<defs>
  <filter id='sh' x='-20%' y='-20%' width='140%' height='140%'>
    <feDropShadow dx='0' dy='3' stdDeviation='5' flood-color='#16321f' flood-opacity='0.12'/>
  </filter>
  <marker id='aR' markerWidth='9' markerHeight='9' refX='6.5' refY='3' orient='auto'>
    <path d='M0 0l7 3-7 3z' fill='{RED}'/></marker>
  <marker id='aG' markerWidth='9' markerHeight='9' refX='6.5' refY='3' orient='auto'>
    <path d='M0 0l7 3-7 3z' fill='{GREEN}'/></marker>
  <marker id='aN' markerWidth='9' markerHeight='9' refX='6.5' refY='3' orient='auto'>
    <path d='M0 0l7 3-7 3z' fill='{NAVY}'/></marker>
</defs>"""


def svg(h, body):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {h}' width='{W}' "
            f"height='{h}' font-family=\"{FONT}\">{defs()}"
            f"<rect width='{W}' height='{h}' fill='#f7faf9'/>{body}</svg>")


def title(text, accent, h_x=W / 2):
    return (f"<text x='{h_x}' y='52' text-anchor='middle' font-family=\"{FONT}\" font-size='30' "
            f"font-weight='800' letter-spacing='1' fill='{NAVY}'>{esc(text)}</text>"
            f"<rect x='{h_x-60}' y='66' width='120' height='5' rx='2.5' fill='{accent}'/>")


def node(x, y, w, h, accent, ic, lines, sub=None):
    out = [f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='13' fill='{CARD}' "
           f"stroke='{accent}' stroke-width='2' filter='url(#sh)'/>"]
    cx = x + w / 2
    if ic:
        out.append(f"<rect x='{cx-19}' y='{y+16}' width='38' height='38' rx='10' "
                   f"fill='{accent}' opacity='0.12'/>")
        out.append(icon(ic, x + w / 2 - 11, y + 24, accent, s=22))
    ty = y + 78
    for ln in lines:
        out.append(f"<text x='{cx}' y='{ty}' text-anchor='middle' font-family=\"{FONT}\" "
                   f"font-size='18' font-weight='800' fill='{NAVY}'>{esc(ln)}</text>")
        ty += 23
    if sub:
        out.append(f"<text x='{cx}' y='{ty+2}' text-anchor='middle' font-family=\"{FONT}\" "
                   f"font-size='14.5' fill='{MUTED}'>{esc(sub)}</text>")
    return "".join(out)


def label_chip(cx, cy, text, color):
    w = 24 + len(text) * 8.1
    return (f"<rect x='{cx-w/2}' y='{cy-15}' width='{w}' height='30' rx='15' fill='{CARD}' "
            f"stroke='{color}' stroke-width='1.3'/>"
            f"<text x='{cx}' y='{cy+5}' text-anchor='middle' font-family=\"{FONT}\" "
            f"font-size='14.5' font-weight='700' fill='{color}'>{esc(text)}</text>")


def harrow(x1, x2, y, color, mk):
    return (f"<line x1='{x1}' y1='{y}' x2='{x2}' y2='{y}' stroke='{color}' stroke-width='2.4' "
            f"marker-end='url(#{mk})'/>")


# ---- ch02: Attack-surface table -------------------------------------------
def ch02():
    H = 520
    b = [title("ATTACK SURFACES", RED)]
    x0, y0 = 60, 100
    tw = W - 120
    cols = [("Threat Actor", 0.30), ("Primary Vector", 0.34), ("Target Domain", 0.36)]
    xs = [x0]
    for _, frac in cols:
        xs.append(xs[-1] + tw * frac)
    rh = 66
    # header
    b.append(f"<rect x='{x0}' y='{y0}' width='{tw}' height='{rh}' rx='12' fill='{NAVY}'/>")
    b.append(f"<rect x='{x0}' y='{y0+rh-12}' width='{tw}' height='12' fill='{NAVY}'/>")
    for i, (name, _) in enumerate(cols):
        b.append(f"<text x='{xs[i]+22}' y='{y0+41}' font-family=\"{FONT}\" font-size='18' "
                 f"font-weight='800' fill='#fff'>{esc(name)}</text>")
    rows = [
        ("user", "1. Insider Threat", "Direct SSH / Root DB", "Raw .wt files / RAM cache"),
        ("bug", "2. Microservice Compromise", "SSRF / RCE on KYC portal", "Plaintext driver connection"),
        ("net", "3. Infrastructure Thief", "Network sniffing / MitM", "Unencrypted TCP port 27017"),
        ("doc", "4. Application Attacker", "BSON injection / NoSQL", "Application API endpoints"),
    ]
    y = y0 + rh + 10
    for j, (ic, a, v, t) in enumerate(rows):
        fill = "#ffffff" if j % 2 == 0 else "#fdf1f0"
        b.append(f"<rect x='{x0}' y='{y}' width='{tw}' height='{rh}' rx='10' fill='{fill}' "
                 f"stroke='{STROKE}'/>")
        b.append(f"<rect x='{x0}' y='{y}' width='5' height='{rh}' rx='2.5' fill='{RED}'/>")
        b.append(f"<rect x='{xs[0]+16}' y='{y+rh/2-16}' width='32' height='32' rx='8' "
                 f"fill='{RED}' opacity='0.12'/>")
        b.append(icon(ic, xs[0] + 21, y + rh / 2 - 11, RED_D, s=22))
        b.append(f"<text x='{xs[0]+58}' y='{y+rh/2+6}' font-family=\"{FONT}\" font-size='16.5' "
                 f"font-weight='800' fill='{NAVY}'>{esc(a)}</text>")
        b.append(f"<text x='{xs[1]+22}' y='{y+rh/2+6}' font-family=\"{FONT}\" font-size='16' "
                 f"fill='{INK}'>{esc(v)}</text>")
        b.append(f"<text x='{xs[2]+22}' y='{y+rh/2+6}' font-family=\"{FONT}\" font-size='16' "
                 f"fill='{INK}'>{esc(t)}</text>")
        y += rh + 10
    return svg(H, "".join(b))


# ---- ch06: CSFLE architecture flow ----------------------------------------
def ch06():
    H = 430
    b = [title("CSFLE ARCHITECTURE FLOW", GREEN)]
    y, nh = 150, 110
    nodes = [
        (60, "doc", ["Python App", "(PyMongo)"], None),
        (528, "key", ["crypt_shared /", "pymongocrypt"], "Encrypts with DEK"),
        (996, "db", ["MongoDB Engine"], "Stores ciphertext only"),
    ]
    nw = 320
    for x, ic, lines, sub in nodes:
        b.append(node(x, y, nw, nh, GREEN, ic, lines, sub))
    b.append(harrow(380, 528, y + nh / 2, GREEN, "aG"))
    b.append(label_chip(454, y + nh / 2, "Plaintext", GREEN_D))
    b.append(harrow(848, 996, y + nh / 2, GREEN, "aG"))
    b.append(label_chip(922, y + nh / 2, "BinData 6", GREEN_D))
    b.append(f"<text x='{W/2}' y='{y+nh+54}' text-anchor='middle' font-family=\"{FONT}\" "
             f"font-size='15.5' fill='{INK}'>Encryption happens in the client library — the database "
             f"engine never sees plaintext.</text>")
    return svg(H, "".join(b))


# ---- ch08: Asymmetric architecture isolation ------------------------------
def ch08():
    H = 450
    b = [title("ASYMMETRIC ARCHITECTURE ISOLATION", GREEN)]
    y, nh, nw = 140, 112, 360
    b.append(node(60, y, nw, nh, RED, "doc", ["Web Front-End"], "Encrypts only — cannot decrypt"))
    b.append(node(508, y, nw, nh, NAVY, "db", ["MongoDB Storage"], "Holds ciphertext"))
    b.append(node(956, y, nw, nh, GREEN, "shield", ["Back-Office (HSM)"], "Holds RSA private key"))
    b.append(harrow(420, 508, y + nh / 2, RED, "aR"))
    b.append(label_chip(464, y + nh / 2 - 26, "RSA public key", RED_D))
    b.append(harrow(956, 868, y + nh / 2, GREEN, "aG"))
    b.append(label_chip(912, y + nh / 2 - 26, "RSA private key", GREEN_D))
    b.append(f"<text x='{W/2}' y='{y+nh+56}' text-anchor='middle' font-family=\"{FONT}\" "
             f"font-size='15.5' fill='{INK}'>A compromised front-end can add data but cannot read "
             f"history — only the back-office HSM decrypts.</text>")
    return svg(H, "".join(b))


# ---- ch15: Simulated attack kill chain ------------------------------------
def ch15():
    H = 450
    b = [title("SIMULATED ATTACK KILL CHAIN", RED)]
    nw, nh = 352, 92
    row1_y, row2_y = 120, 290
    xs = [60, 512, 964]
    top = [("net", "1. Network Recon"), ("scan", "2. Port Scan"), ("bug", "3. Compromise App")]
    # Bottom row is a snake: node 4 sits under node 3 (right), flowing leftward to 6.
    bot = [("coin", "6. Data Exfiltration"), ("server", "5. Dump Files"), ("db", "4. DB Access")]
    for i, (ic, t) in enumerate(top):
        b.append(node(xs[i], row1_y, nw, nh, RED, ic, [t]))
    for i, (ic, t) in enumerate(bot):
        b.append(node(xs[i], row2_y, nw, nh, RED, ic, [t]))
    # row 1 left -> right
    for i in range(2):
        b.append(harrow(xs[i] + nw, xs[i + 1], row1_y + nh / 2, RED, "aR"))
    # elbow down from node 3 to node 4 (both in the right column)
    x3c = xs[2] + nw / 2
    b.append(f"<path d='M{x3c} {row1_y+nh} V{row2_y-18}' fill='none' stroke='{RED}' "
             f"stroke-width='2.4' marker-end='url(#aR)'/>")
    b.append(label_chip(x3c, (row1_y + nh + row2_y) / 2, "foothold", RED_D))
    # row 2 right -> left : 4 -> 5 -> 6
    b.append(harrow(xs[2], xs[1] + nw, row2_y + nh / 2, RED, "aR"))
    b.append(harrow(xs[1], xs[0] + nw, row2_y + nh / 2, RED, "aR"))
    return svg(H, "".join(b))


def main():
    IMG.mkdir(exist_ok=True)
    out = {"ch02-surfaces": ch02, "ch06-csfle": ch06,
           "ch08-asym": ch08, "ch15-killchain": ch15}
    for name, fn in out.items():
        (IMG / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print(f"wrote images/{name}.svg")


if __name__ == "__main__":
    main()
