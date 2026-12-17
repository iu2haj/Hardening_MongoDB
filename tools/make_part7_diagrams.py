#!/usr/bin/env python3
"""Generate the Part VII chapter diagrams as SVG, in the book's house style.

The 15 chapter infographics (images/ch01.png ... ch15.png) share one visual
language: a dark-navy uppercase title, a red "VULNERABILITY" column on the
left and a green "HARDENING" column on the right, rounded white cards, pill
badges and simple iconography on a split pink/mint background. This script
reproduces that language as clean vector diagrams for ch16-ch21, so the new
Part VII reads as part of the same book.

Output: images/ch16.svg ... images/ch21.svg
A companion step (tools/render_svgs.py) rasterises them to PNG so every
edition (HTML, PDF, EPUB) and the lab notebook render identically to the
existing chapters.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "images"

W, H = 1376, 768

# ---- Palette (sampled from the existing infographics) ----------------------
NAVY = "#1f2d50"
INK = "#44524f"
MUTED = "#7b8a86"
BG_L = "#fdf1f0"   # light pink  (vulnerability side)
BG_R = "#edf7f1"   # light mint  (hardening side)
RED = "#ee5a4d"
RED_D = "#d84434"
GREEN = "#28a85a"
GREEN_D = "#1f8f4a"
AMBER = "#e8a13a"
CARD = "#ffffff"
STROKE = "#e3e8e6"
FONT = "'Helvetica Neue', 'Arial', sans-serif"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---- Icons (24x24 line icons, drawn with currentColor) ---------------------
ICONS = {
    "user": "<circle cx='12' cy='8' r='4'/><path d='M4 21c0-4.5 3.6-7 8-7s8 2.5 8 7'/>",
    "lock": "<rect x='5' y='11' width='14' height='9' rx='2'/><path d='M8 11V8a4 4 0 0 1 8 0v3'/>",
    "shield": "<path d='M12 2l8 3v6c0 5-4 9-8 11-4-2-8-6-8-11V5z'/><path d='M9 12l2 2 4-4'/>",
    "db": "<ellipse cx='12' cy='5' rx='8' ry='3'/><path d='M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5'/><path d='M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3'/>",
    "key": "<circle cx='7' cy='12' r='4'/><path d='M11 12h9m-3 0v4m-2-4v3'/>",
    "warn": "<path d='M12 3l10 18H2z'/><path d='M12 9v5m0 3h.01'/>",
    "cert": "<rect x='3' y='4' width='18' height='13' rx='2'/><circle cx='9' cy='10' r='2.4'/><path d='M14 8h4M14 12h4M7 19l2-2 2 2'/>",
    "eye": "<path d='M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z'/><circle cx='12' cy='12' r='3'/>",
    "chart": "<path d='M4 20V4'/><path d='M4 20h16'/><rect x='7' y='12' width='3' height='5'/><rect x='12' y='8' width='3' height='9'/><rect x='17' y='5' width='3' height='12'/>",
    "cpu": "<rect x='6' y='6' width='12' height='12' rx='2'/><path d='M9 6V3m6 3V3M9 21v-3m6 3v-3M6 9H3m3 6H3m18-6h-3m3 6h-3'/>",
    "clock": "<circle cx='12' cy='12' r='9'/><path d='M12 7v5l3 2'/>",
    "doc": "<path d='M6 2h8l4 4v16H6z'/><path d='M14 2v4h4M9 13h6M9 17h6'/>",
    "bug": "<ellipse cx='12' cy='13' rx='5' ry='6'/><path d='M12 7V5m-5 4L4 7m16 2l-3-2M6 13H3m18 0h-3M7 18l-2 2m12-2l2 2'/>",
    "coin": "<circle cx='12' cy='12' r='9'/><path d='M12 7v10M9.5 9.5h4a2 2 0 0 1 0 4H10'/>",
    "ban": "<circle cx='12' cy='12' r='9'/><path d='M6 6l12 12'/>",
    "net": "<circle cx='5' cy='12' r='2'/><circle cx='19' cy='6' r='2'/><circle cx='19' cy='18' r='2'/><path d='M7 11l10-4M7 13l10 4'/>",
    "gear": "<circle cx='12' cy='12' r='3.2'/><path d='M12 3v3m0 12v3M3 12h3m12 0h3M5.6 5.6l2.1 2.1m8.6 8.6l2.1 2.1m0-12.8l-2.1 2.1M7.7 16.3l-2.1 2.1'/>",
    "stack": "<path d='M12 3l9 5-9 5-9-5z'/><path d='M3 12l9 5 9-5M3 16l9 5 9-5'/>",
}


def icon(name, x, y, color, s=24):
    body = ICONS[name]
    sc = s / 24.0
    return (f"<g transform='translate({x},{y}) scale({sc})' fill='none' "
            f"stroke='{color}' stroke-width='1.9' stroke-linecap='round' "
            f"stroke-linejoin='round'>{body}</g>")


# ---- Primitives ------------------------------------------------------------
def defs():
    return f"""<defs>
  <linearGradient id='gRed' x1='0' y1='0' x2='0' y2='1'>
    <stop offset='0' stop-color='#f47a6d'/><stop offset='1' stop-color='{RED_D}'/>
  </linearGradient>
  <linearGradient id='gGreen' x1='0' y1='0' x2='0' y2='1'>
    <stop offset='0' stop-color='#35c66f'/><stop offset='1' stop-color='{GREEN_D}'/>
  </linearGradient>
  <linearGradient id='gAccent' x1='0' y1='0' x2='1' y2='0'>
    <stop offset='0' stop-color='#35c66f'/><stop offset='1' stop-color='{GREEN_D}'/>
  </linearGradient>
  <filter id='sh' x='-20%' y='-20%' width='140%' height='140%'>
    <feDropShadow dx='0' dy='3' stdDeviation='5' flood-color='#16321f' flood-opacity='0.12'/>
  </filter>
  <marker id='arrRed' markerWidth='10' markerHeight='10' refX='7' refY='3' orient='auto'>
    <path d='M0 0l7 3-7 3z' fill='{RED}'/></marker>
  <marker id='arrGreen' markerWidth='10' markerHeight='10' refX='7' refY='3' orient='auto'>
    <path d='M0 0l7 3-7 3z' fill='{GREEN}'/></marker>
</defs>"""


def background(split=True):
    if split:
        return (f"<rect width='{W}' height='{H}' fill='{BG_L}'/>"
                f"<rect x='{W/2}' width='{W/2}' height='{H}' fill='{BG_R}'/>"
                f"<line x1='{W/2}' y1='150' x2='{W/2}' y2='{H-40}' "
                f"stroke='#cfd9d5' stroke-width='2' stroke-dasharray='2 8'/>")
    return f"<rect width='{W}' height='{H}' fill='#f3f6f5'/>"


def title(text):
    t = esc(text.upper())
    return (f"<text x='{W/2}' y='78' text-anchor='middle' font-family=\"{FONT}\" "
            f"font-size='46' font-weight='800' letter-spacing='1.5' "
            f"fill='{NAVY}'>{t}</text>"
            f"<rect x='{W/2-70}' y='100' width='140' height='6' rx='3' fill='url(#gAccent)'/>")


def badge(cx, y, text, kind):
    grad = "url(#gRed)" if kind == "red" else "url(#gGreen)"
    w = max(300, 96 + len(text) * 14.5)   # widen to fit long labels + left icon
    x = cx - w / 2
    ic = ("<path d='M12 3l10 18H2z' /><path d='M12 9v5m0 3h.01'/>" if kind == "red"
          else "<path d='M12 2l8 3v6c0 5-4 9-8 11-4-2-8-6-8-11V5z'/><path d='M9 12l2 2 4-4'/>")
    icon_g = (f"<g transform='translate({x+26},{y+13}) scale(1.0)' fill='none' "
              f"stroke='#fff' stroke-width='2' stroke-linecap='round' "
              f"stroke-linejoin='round'>{ic}</g>")
    return (f"<rect x='{x}' y='{y}' width='{w}' height='50' rx='25' fill='{grad}' "
            f"filter='url(#sh)'/>{icon_g}"
            f"<text x='{cx+18}' y='{y+32}' text-anchor='middle' font-family=\"{FONT}\" "
            f"font-size='22' font-weight='800' letter-spacing='1' fill='#fff'>{esc(text)}</text>")


def card(x, y, w, h, accent, ic, head, lines, ink=INK, head_fill=NAVY):
    out = [f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='14' fill='{CARD}' "
           f"stroke='{STROKE}' stroke-width='1' filter='url(#sh)'/>",
           f"<rect x='{x}' y='{y}' width='6' height='{h}' rx='3' fill='{accent}'/>"]
    tx = x + 60
    if ic:
        out.append(f"<rect x='{x+20}' y='{y+18}' width='34' height='34' rx='9' "
                   f"fill='{accent}' opacity='0.12'/>")
        out.append(icon(ic, x + 25, y + 23, accent, s=24))
    out.append(f"<text x='{tx}' y='{y+34}' font-family=\"{FONT}\" font-size='21' "
               f"font-weight='800' fill='{head_fill}'>{esc(head)}</text>")
    ly = y + 60
    for ln in lines:
        bold = ln.startswith("*")
        txt = ln[1:] if bold else ln
        out.append(f"<text x='{tx}' y='{ly}' font-family=\"{FONT}\" font-size='16.5' "
                   f"font-weight='{'700' if bold else '400'}' "
                   f"fill='{NAVY if bold else ink}'>{esc(txt)}</text>")
        ly += 25
    return "".join(out)


def stat(x, y, big, small, color):
    out = [f"<text x='{x}' y='{y}' font-family=\"{FONT}\" font-size='40' "
           f"font-weight='800' fill='{color}'>{esc(big)}</text>"]
    out.append(f"<text x='{x}' y='{y+24}' font-family=\"{FONT}\" font-size='15' "
               f"fill='{INK}'>{esc(small)}</text>")
    return "".join(out)


def tag(text):
    w = 10 + len(text) * 8.0
    x = W - w - 26
    return (f"<rect x='{x}' y='{H-42}' width='{w}' height='24' rx='12' fill='{NAVY}' "
            f"opacity='0.9'/><text x='{x+w/2}' y='{H-25}' text-anchor='middle' "
            f"font-family=\"{FONT}\" font-size='13' font-weight='700' fill='#fff' "
            f"letter-spacing='1'>{esc(text)}</text>")


def svg(body):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' "
            f"width='{W}' height='{H}' font-family=\"{FONT}\">{defs()}{body}</svg>")


def two_col(title_text, left_badge, right_badge, left, right, tagtext):
    b = [background(True), title(title_text),
         badge(W * 0.25, 128, left_badge, "red"),
         badge(W * 0.75, 128, right_badge, "green")]
    cols = [(60, left, RED, "arrRed"), (728, right, GREEN, "arrGreen")]
    for x0, items, accent, mk in cols:
        n = len(items)
        top, gap = 205, 18
        ch = (H - 70 - top - gap * (n - 1)) / n
        y = top
        for it in items:
            b.append(card(x0, y, 588, ch, accent, it[0], it[1], it[2]))
            y += ch + gap
    b.append(tag(tagtext))
    return svg("".join(b))


# ---- ch16: Privileged credentials -----------------------------------------
def ch16():
    left = [
        ("key", "Stolen privileged credential", ["*22% of breaches start here — the top initial vector",
                                                  "DBA / service passwords, rarely rotated"]),
        ("user", "Attacker simply logs in", ["No exploit, no crash, no signature",
                                             "A valid login looks like legitimate work"]),
        ("db", "Full reach into the database", ["Reads every collection, can disable auditing",
                                                "Reaches keyfiles and keys (Ch. 17)"]),
    ]
    right = [
        ("shield", "MFA for humans (OIDC)", ["Phishing-resistant, time-bound sessions",
                                            "A stolen password alone is not enough"]),
        ("cert", "X.509 for machines", ["Certificate, not a connection-string secret",
                                        "Has an expiry — caps the replay window"]),
        ("lock", "Least privilege + detection", ["RBAC and per-field encryption shrink blast radius",
                                                 "Behavioural monitoring flags the one login"]),
    ]
    return two_col("Privileged Credentials in Modern Breaches",
                   "VULNERABILITY", "HARDENING", left, right, "CH16")


# ---- ch17: Keyfile vs X.509 membership ------------------------------------
def ch17():
    left = [
        ("key", "Keyfile — static shared secret", ["*Identical on every node · never expires",
                                                    "Root reads it, authenticates as __system"]),
        ("warn", "One leak is cluster-wide & permanent", ["No revocation — must regenerate & roll all nodes",
                                                          "Bypasses RBAC and encryption at rest"]),
    ]
    right = [
        ("cert", "X.509 member certificate", ["*Per-host key · built-in expiry (notAfter)",
                                              "Chains to a separate cluster CA"]),
        ("shield", "Revocable & pin-able", ["CRL / OCSP revokes one node in minutes",
                                           "Pin exact subject / extension (MongoDB 9.0)"]),
    ]
    b = [background(True), title("Membership Authentication: Keyfile vs X.509"),
         badge(W * 0.25, 128, "WEAKER: KEYFILE", "red"),
         badge(W * 0.75, 128, "STRONGER: X.509", "green")]
    top, gap, n = 205, 18, 2
    ch = (H - 150 - top - gap * (n - 1)) / n
    y = top
    for it in left:
        b.append(card(60, y, 588, ch, RED, it[0], it[1], it[2])); y += ch + gap
    y = top
    for it in right:
        b.append(card(728, y, 588, ch, GREEN, it[0], it[1], it[2])); y += ch + gap
    # bottom attack strip
    sy = H - 118
    b.append(f"<rect x='60' y='{sy}' width='1256' height='70' rx='14' fill='{CARD}' "
             f"stroke='{STROKE}' filter='url(#sh)'/>")
    b.append(f"<text x='84' y='{sy+28}' font-family=\"{FONT}\" font-size='16' "
             f"font-weight='800' fill='{NAVY}'>POST-COMPROMISE PATH (attacker already root on host):</text>")
    steps = ["Read config", "Read keyfile / member.pem", "Authenticate as __system", "Full cluster access"]
    sx = 90
    for i, s in enumerate(steps):
        col = RED if i < 3 else NAVY
        b.append(f"<text x='{sx}' y='{sy+54}' font-family=\"{FONT}\" font-size='15' "
                 f"font-weight='700' fill='{col}'>{esc(s)}</text>")
        sx += len(s) * 8.6 + 18
        if i < len(steps) - 1:
            b.append(f"<text x='{sx-14}' y='{sy+54}' font-family=\"{FONT}\" font-size='15' "
                     f"fill='{MUTED}'>&#8594;</text>")
    b.append(tag("CH17"))
    return svg("".join(b))


# ---- ch18: Patch velocity --------------------------------------------------
def ch18():
    b = [background(True), title("Patch Velocity: CVE Response & Org Size"),
         badge(W * 0.25, 128, "THE PATCH GAP", "red"),
         badge(W * 0.75, 128, "WOODGROVE SLA", "green")]
    # left stats
    lx = 60
    b.append(card(lx, 205, 588, 232, RED, "clock", "Even actively-exploited flaws lag",
                  ["*Only 26% of KEV-listed vulns fully patched in 2025",
                   "Median time to fully patch a KEV: 43 days",
                   "Average overall fix time: 252 days (+47% since 2020)",
                   "~10% of open vulnerabilities closed per month"]))
    # right SLA tiers
    tiers = [("KEV / exploited", "48–72h", GREEN_D), ("Critical (CVSS ≥ 9)", "14 days", GREEN),
             ("High", "30 days", "#4CAF50"), ("Medium", "90 days", "#7cc47f")]
    ty = 205
    for name, val, col in tiers:
        b.append(f"<rect x='728' y='{ty}' width='588' height='38' rx='10' fill='{CARD}' "
                 f"stroke='{STROKE}' filter='url(#sh)'/>")
        b.append(f"<rect x='728' y='{ty}' width='6' height='38' rx='3' fill='{col}'/>")
        b.append(f"<text x='756' y='{ty+25}' font-family=\"{FONT}\" font-size='17' "
                 f"font-weight='700' fill='{NAVY}'>{esc(name)}</text>")
        b.append(f"<text x='1296' y='{ty+25}' text-anchor='end' font-family=\"{FONT}\" "
                 f"font-size='17' font-weight='800' fill='{col}'>{esc(val)}</text>")
        ty += 48
    b.append(f"<text x='734' y='{ty+10}' font-family=\"{FONT}\" font-size='15' "
             f"fill='{INK}'>Risk-tiered, not a single deadline — the KEV tier is where industry does worst.</text>")
    # bottom U-curve: remediation days vs org size
    band_y = 470
    b.append(f"<rect x='60' y='{band_y}' width='1256' height='{H-48-band_y}' rx='14' fill='{CARD}' "
             f"stroke='{STROKE}' filter='url(#sh)'/>")
    b.append(f"<text x='84' y='{band_y+36}' font-family=\"{FONT}\" font-size='17' font-weight='800' "
             f"fill='{NAVY}'>Remediation time rises with complexity, then recovers — the U-curve of org size</text>")
    pts = [("<50", 16, 180), ("~500", 28, 430), ("1–5k", 44, 690), ("5–10k", 56, 950),
           (">10k", 30, 1210)]
    axis_y = H - 92
    def py(d): return axis_y - (d / 60.0) * 150
    path = "M " + " L ".join(f"{x} {py(d):.0f}" for _, d, x in pts)
    b.append(f"<path d='{path}' fill='none' stroke='{RED}' stroke-width='3'/>")
    for name, d, x in pts:
        col = RED_D if d >= 44 else (GREEN if d <= 20 else AMBER)
        b.append(f"<circle cx='{x}' cy='{py(d):.0f}' r='6' fill='{col}'/>")
        b.append(f"<text x='{x}' y='{py(d)-14:.0f}' text-anchor='middle' font-family=\"{FONT}\" "
                 f"font-size='14' font-weight='800' fill='{col}'>{d}d</text>")
        b.append(f"<text x='{x}' y='{axis_y+18}' text-anchor='middle' font-family=\"{FONT}\" "
                 f"font-size='13' fill='{MUTED}'>{esc(name)}</text>")
    b.append(f"<text x='1300' y='{axis_y+18}' text-anchor='end' font-family=\"{FONT}\" "
             f"font-size='12' fill='{MUTED}'>employees</text>")
    b.append(tag("CH18"))
    return svg("".join(b))


# ---- ch19: Breach outcomes -------------------------------------------------
def ch19():
    b = [background(False), title("Breach Outcomes: Theft, Ransom & Denial")]
    outs = [
        ("doc", "DATA THEFT", RED, ["77% of ransomware", "intrusions also steal", "data — irreversible"]),
        ("coin", "RANSOM", AMBER, ["49% pay · 54% restore", "median $1M", "backup reliance falling"]),
        ("ban", "DENIAL", "#c0564a", ["Delete / wiper / DoS", "NotPetya: no decryptor", "rare, high-impact"]),
        ("eye", "INFERENCE", "#8e6abf", ["Secrets without", "plaintext (Ch. 20)", "frequency / volume"]),
    ]
    x = 48
    cw = 310
    for ic, name, col, lines in outs:
        b.append(f"<rect x='{x}' y='170' width='{cw}' height='250' rx='16' fill='{CARD}' "
                 f"stroke='{STROKE}' filter='url(#sh)'/>")
        b.append(f"<rect x='{x}' y='170' width='{cw}' height='54' rx='16' fill='{col}'/>")
        b.append(f"<rect x='{x}' y='200' width='{cw}' height='24' fill='{col}'/>")
        b.append(icon(ic, x + 20, 185, "#fff", s=26))
        b.append(f"<text x='{x+60}' y='{205}' font-family=\"{FONT}\" font-size='22' "
                 f"font-weight='800' fill='#fff'>{esc(name)}</text>")
        ly = 266
        for ln in lines:
            b.append(f"<text x='{x+cw/2}' y='{ly}' text-anchor='middle' font-family=\"{FONT}\" "
                     f"font-size='16.5' fill='{INK}'>{esc(ln)}</text>")
            ly += 30
        x += cw + 16
    # bottom control-mapping band (green)
    sy = 452
    b.append(f"<rect x='48' y='{sy}' width='1280' height='270' rx='16' fill='{BG_R}' "
             f"stroke='{STROKE}'/>")
    b.append(badge(W / 2, sy + 18, "WOODGROVE CONTROLS", "green"))
    maps = [
        ("shield", "Encryption (Ch. 6–8)", "defeats theft & inference — exfiltrated ciphertext is harmless"),
        ("stack", "Immutable WORM backups (Ch. 13)", "defeats ransom & destruction — attacker cannot reach them"),
        ("cpu", "cgroup limits (Ch. 21)", "contains resource-exhaustion denial of service"),
        ("net", "Behavioural detection (Ch. 14)", "flags the bulk read that precedes theft"),
    ]
    my = sy + 92
    for ic, h, d in maps:
        b.append(f"<rect x='78' y='{my}' width='1220' height='36' rx='9' fill='{CARD}' "
                 f"stroke='{STROKE}'/>")
        b.append(icon(ic, 90, my + 7, GREEN_D, s=22))
        b.append(f"<text x='126' y='{my+23}' font-family=\"{FONT}\" font-size='16' "
                 f"font-weight='800' fill='{NAVY}'>{esc(h)}</text>")
        b.append(f"<text x='430' y='{my+23}' font-family=\"{FONT}\" font-size='15.5' "
                 f"fill='{INK}'>{esc(d)}</text>")
        my += 44
    b.append(tag("CH19"))
    return svg("".join(b))


# ---- ch20: Statistical inference ------------------------------------------
def ch20():
    left = [
        ("doc", "Deterministic ciphertext", ["*Same value → same ciphertext, every time",
                                             "Needed for equality queries (CSFLE, Ch. 6)"]),
        ("chart", "Frequency analysis + public data", ["Count each ciphertext, match to known rates",
                                                       "'F' = 51% of rows = 51% census → identified"]),
        ("eye", "Values recovered without the key", ["Naveed–Kamara–Wright (CCS'15): 80% of",
                                                     "patient records; sex / race / age exposed"]),
    ]
    right = [
        ("lock", "Randomized by default", ["Different ciphertext each time — nothing to count",
                                           "Defeats the frequency attack outright"]),
        ("key", "Deterministic only for high-cardinality", ["Reserve it for near-unique IDs (tax_id)",
                                                            "Never for sex / smoker / blood_type"]),
        ("shield", "Queryable Encryption for ranges", ["QE replaces order-preserving encryption",
                                                       "Minimizes access-pattern & volume leakage"]),
    ]
    return two_col("Statistical Inference Against Encrypted Data",
                   "VULNERABILITY", "HARDENING", left, right, "CH20")


# ---- ch21: Linux host hardening -------------------------------------------
def ch21():
    left = [
        ("doc", "Flat host, loose permissions", ["*Keyfile / keys readable beyond mongod",
                                                 "Any compromised service reads the secret"]),
        ("warn", "No resource isolation", ["A runaway query exhausts host memory / CPU",
                                           "One service takes the whole host down"]),
        ("bug", "mongod RCE = host compromise", ["Nothing confines the service account",
                                                "Code as mongod escalates for free"]),
    ]
    right = [
        ("lock", "Dedicated account, 0400 secrets", ["mongodb:mongodb, nologin, keys owner-only",
                                                     "Other services cannot read the keyfile"]),
        ("cpu", "cgroup v2 limits (Ubuntu 24.04+)", ["MemoryMax / CPUQuota / TasksMax via systemd",
                                                     "DoS becomes a contained restart"]),
        ("shield", "systemd sandbox", ["ProtectSystem=strict · NoNewPrivileges",
                                       "SystemCallFilter · MemoryDenyWriteExecute"]),
    ]
    return two_col("Linux Host Hardening — Ubuntu 24.04+",
                   "VULNERABILITY", "HARDENING", left, right, "CH21")


def main():
    IMG.mkdir(exist_ok=True)
    diagrams = {"ch16": ch16, "ch17": ch17, "ch18": ch18,
                "ch19": ch19, "ch20": ch20, "ch21": ch21}
    for name, fn in diagrams.items():
        (IMG / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print(f"wrote images/{name}.svg")


if __name__ == "__main__":
    main()
