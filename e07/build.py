"""LA Credit Files, Episode 07: And the loan goes to... (the 2026 awards)
Builds a 1080x1350 LinkedIn carousel (one PNG per slide + one PDF) from e07/data/awards.json.
House style: the LA Credit Files page logo, its navy and gold, IBM Plex, headlines in Playfair Display. All art is drawn here in SVG.
Usage (from repo root):  python3 e07/src/awards.py && python3 e07/build.py
"""
import json, os, base64, math, random
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
D = json.load(open(os.path.join(HERE, "data", "awards.json")))
LOGO = "data:image/png;base64," + base64.b64encode(open(os.path.join(ROOT, "brand", "logo.png"), "rb").read()).decode()
N = 11

NAVY, NAVY2, GOLD = "#0D1B2A", "#16283B", "#D8B26A"
INK, SUB, MUTE, LINE, PAPER = "#14202E", "#4A5566", "#8A93A1", "#E3E6EA", "#F4F5F7"
RED, REDSOFT, HL = "#A93545", "#FBE3E1", "#FFE58A"
PINE = "#2F6B56"
VEL, VEL2, VEL3 = "#A92F36", "#8C242B", "#C2434A"      # velvet
FIVE = "Ares Capital, Blue Owl Capital Corp, BlackRock TCP Capital, Oaktree Specialty Lending and Kayne Anderson BDC"


def b(x):
    return f"${x / 1000:.1f}B" if x >= 1000 else f"${x:,.0f}M"


def svg(w, h, inner, cls="", style=""):
    return f'<svg class="{cls}" style="{style}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'


def pen(d, col=RED, w=4.5):
    """a hand-drawn stroke: the path gets a slight wobble"""
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, col=RED, bend=30, w=4.5):
    """curved pen arrow from (x1,y1) to (x2,y2)"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1
    cx, cy = mx - dy / L * bend, my + dx / L * bend
    ang = math.atan2(y2 - cy, x2 - cx); a = 0.5; s = 18
    h1 = (x2 - s * math.cos(ang - a), y2 - s * math.sin(ang - a)); h2 = (x2 - s * math.cos(ang + a), y2 - s * math.sin(ang + a))
    return pen(f"M{x1:.0f} {y1:.0f} Q{cx:.0f} {cy:.0f} {x2:.0f} {y2:.0f}", col, w) + pen(f"M{h1[0]:.0f} {h1[1]:.0f} L{x2:.0f} {y2:.0f} L{h2[0]:.0f} {h2[1]:.0f}", col, w)


def circle(cx, cy, rx, ry, col=RED, w=4):
    """loose hand-drawn ellipse that overshoots its start, like a pen circle"""
    pts = []
    for k in range(0, 47):
        t = -0.4 + k * (2 * math.pi + 0.7) / 46
        j = 1 + 0.04 * math.sin(3 * t + 1)
        pts.append((cx + rx * j * math.cos(t), cy + ry * j * math.sin(t)))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return pen(d, col, w)



# ------------------------------------------------------------------ black tie art (original, drawn in code)
def r0(v):
    """round to a whole number, halves up"""
    return str(math.floor(v + .5))


DEFS = f"""<svg width="0" height="0" style="position:absolute"><defs>
<linearGradient id="au" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F6E3B4"/><stop offset=".45" stop-color="#D8B26A"/><stop offset="1" stop-color="#A67C3A"/></linearGradient>
<linearGradient id="au2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EBD29A"/><stop offset="1" stop-color="#BE9450"/></linearGradient>
<linearGradient id="fold" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#060E18"/><stop offset=".42" stop-color="#1B324B"/><stop offset=".6" stop-color="#15283D"/><stop offset="1" stop-color="#060E18"/></linearGradient>
<radialGradient id="spot" cx=".5" cy=".42" r=".62"><stop offset="0" stop-color="#FFE9B8" stop-opacity=".30"/><stop offset=".55" stop-color="#FFE9B8" stop-opacity=".07"/><stop offset="1" stop-color="#000" stop-opacity=".45"/></radialGradient>
<linearGradient id="bm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE9B8"/><stop offset="1" stop-color="#FFE9B8" stop-opacity="0"/></linearGradient>
<radialGradient id="wax" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#B8404E"/><stop offset="1" stop-color="#6E1826"/></radialGradient>
<linearGradient id="glass" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset=".5" stop-color="#fff" stop-opacity=".25"/><stop offset="1" stop-color="#fff" stop-opacity=".7"/></linearGradient>
</defs></svg>"""


def laurel(x, y, s=1.0, text="", sub="", col="url(#au)", tc=None):
    """two laurel branches around a number"""
    g = ""
    for sd in (-1, 1):
        pts = []
        for k in range(10):
            a = math.radians(96 + k * 15.5); r = 62 - k * .4; px, py = sd * r * math.cos(a) * -1, r * math.sin(a); pts.append((px, py))
            tan = math.degrees(math.atan2(-math.cos(a), sd * math.sin(a) * -1 * -1)); L = 25 - k * 1.0
            for o_, w in ((-34, 1), (30, .92)):
                rot = (180 - (96 + k * 15.5) - 90) if sd == 1 else (96 + k * 15.5) - 90
                rot = -(96 + k * 15.5) + 180 if False else rot
                th = math.atan2(-r * math.cos(a) * -1 * -1, 1)
                # direction of travel along the branch, from the bottom to the top
                dx, dy = sd * math.sin(a), math.cos(a); ang = math.degrees(math.atan2(dy, dx)) + o_ * sd
                g += f'<path transform="translate({px:.1f} {py:.1f}) rotate({ang:.1f}) scale({w})" d="M0 0 Q{L * .45:.1f} {-L * .30:.1f} {L:.1f} 0 Q{L * .45:.1f} {L * .30:.1f} 0 0 Z" fill="{col}"/>'
        g += '<path d="M' + " L".join(f"{a:.1f} {b_:.1f}" for a, b_ in pts) + f'" fill="none" stroke="{col if col[0] == "#" else GOLD}" stroke-width="2.4" stroke-linecap="round"/>'
    g += f'<text x="0" y="{16 if not sub else 10}" text-anchor="middle" class="lt" fill="{tc or GOLD}">{text}</text>' + (f'<text x="0" y="33" text-anchor="middle" class="ls" fill="{tc or GOLD}">{sub}</text>' if sub else "")
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def deco(x, y, w, h, c=GOLD, k=26):
    """a thin double art deco frame with stepped corners"""
    p = lambda d, q: f"M{x + d + q} {y + d} H{x + w - d - q} V{y + d + q / 2} H{x + w - d - q / 2} V{y + d + q} H{x + w - d} V{y + h - d - q} H{x + w - d - q / 2} V{y + h - d - q / 2} H{x + w - d - q} V{y + h - d} H{x + d + q} V{y + h - d - q / 2} H{x + d + q / 2} V{y + h - d - q} H{x + d} V{y + d + q} H{x + d + q / 2} V{y + d + q / 2} H{x + d + q} Z"
    return f'<path d="{p(0, k)}" fill="none" stroke="{c}" stroke-width="2.6"/><path d="{p(9, k)}" fill="none" stroke="{c}" stroke-width="1.2"/>'


def velvet(h=1350):
    """a navy velvet curtain in soft folds"""
    g = '<rect width="1080" height="1350" fill="#0B1827"/>'; x = 0; r = random.Random(4)
    while x < 1080:
        w = r.choice([64, 78, 92, 70]); g += f'<rect x="{x}" y="0" width="{w + 1}" height="{h}" fill="url(#fold)"/>'; x += w
    return g + f'<rect width="1080" height="{h}" fill="url(#spot)"/>'


def seal(x, y, s=1, t="2026"):
    pts = " L".join(f"{(66 + 3.4 * math.sin(k * 2.1) + 2.2 * math.sin(k * 5.3)) * math.cos(math.radians(k * 9)):.1f} {(66 + 3.4 * math.sin(k * 2.1) + 2.2 * math.sin(k * 5.3)) * math.sin(math.radians(k * 9)):.1f}" for k in range(40))
    return f'<g transform="translate({x} {y}) scale({s})"><ellipse cx="3" cy="8" rx="66" ry="64" fill="#00000040"/><path d="M{pts} Z" fill="url(#wax)" stroke="#6E1826" stroke-width="3" stroke-linejoin="round"/><circle r="50" fill="none" stroke="#D88A92" stroke-opacity=".55" stroke-width="2"/><text y="12" text-anchor="middle" class="seal">{t}</text></g>'


def envelope(x, y, w, h, sealtext="2026", open_=False, s=1.0):
    """champagne envelope, closed or with its flap open. (x, y) is the top left of the body"""
    body = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#B08A4C"/>'
    front = f'<path d="M{x} {y} L{x + w / 2} {y + h * .56} L{x} {y + h} Z M{x + w} {y} L{x + w / 2} {y + h * .56} L{x + w} {y + h} Z" fill="#DDBE82" stroke="#B08A4C" stroke-width="1.5"/><path d="M{x} {y + h - 4} L{x + w * .46} {y + h * .50} Q{x + w / 2} {y + h * .455} {x + w * .54} {y + h * .50} L{x + w} {y + h - 4} V{y + h} H{x} Z" fill="url(#au2)" stroke="#B08A4C" stroke-width="1.5"/>'
    flap = f'<path d="M{x + 2} {y} L{x + w * .47} {y - h * .60} Q{x + w / 2} {y - h * .64} {x + w * .53} {y - h * .60} L{x + w - 2} {y} Z" fill="#8E6B34"/>'
    shut = f'<path d="M{x} {y} L{x + w * .46} {y + h * .56} Q{x + w / 2} {y + h * .61} {x + w * .54} {y + h * .56} L{x + w} {y} Z" fill="#E9CF97" stroke="#B08A4C" stroke-width="1.5"/>'
    return (flap + body, front) if open_ else body + front + shut + seal(x + w / 2, y + h * .56, s, sealtext)


STOPS = ["seats", 1, 2, 3, 4, 5, "vote", "clap", "star"]      # slides 3 to 11
STOPN = ["The audience", "Award 1 of 5", "Award 2 of 5", "Award 3 of 5", "Award 4 of 5", "Award 5 of 5", "Your vote", "Blooper reel", "The winners"]


def stop(x, y, k, state, s=1.0, on=GOLD, off="#5F7388"):
    """one stop of the evening: awards are numbered, the rest have a small line icon"""
    now = state == "now"; c = on if state != "next" else off; ic = NAVY if now else c
    g = f'<circle r="16" fill="{on if now else "none"}" stroke="{c}" stroke-width="1.8"/>'
    if isinstance(k, int): g += f'<text y="6" text-anchor="middle" class="sn1" fill="{ic}">{k}</text>'
    elif k == "seats": g += f'<path d="M-5 -7 h10 v8 h-10 Z M-7 0 v6 h14 v-6" fill="none" stroke="{ic}" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"/>'
    elif k == "vote": g += f'<path d="M-7 0 L-2 5 L7 -5" fill="none" stroke="{ic}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>'
    elif k == "clap": g += f'<path d="M-7 -1 h14 v7 h-14 Z M-7 -4 L6 -8" fill="none" stroke="{ic}" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"/>'
    else: g += f'<path d="M0 -8 L2.4 -2.6 L8 -2.4 L3.6 1.2 L5 7 L0 3.8 L-5 7 L-3.6 1.2 L-8 -2.4 L-2.4 -2.6 Z" fill="{ic}"/>'
    return f'<g transform="translate({x} {y}) scale({s * (1.14 if now else 1)})">{g}</g>'


def marquee(i):
    """the running order across the top: what you are watching and what is still to come"""
    g = f'<rect width="1080" height="72" fill="#091422"/><rect y="72" width="1080" height="1.6" fill="{GOLD}"/><rect y="77" width="1080" height=".8" fill="{GOLD}" opacity=".7"/>'; cur = i - 3; x0 = 1080 - 72 - 17 - 8 * 45
    g += f'<path d="M{x0} 36 H{x0 + 8 * 45}" stroke="#2B4057" stroke-width="1.5"/>' + "".join(f'<circle cx="{x0 + k * 45}" cy="36" r="17" fill="#091422"/>' for k in range(9))
    for k, kind in enumerate(STOPS): g += stop(x0 + k * 45, 36, kind, "now" if k == cur else "done" if k < cur else "next")
    g += f'<text x="72" y="45" class="mq">And the loan goes to...</text><text x="{x0 - 38}" y="44" text-anchor="end" class="mq2">{"Tonight" if cur < 0 else STOPN[cur]}</text>'
    return f'<svg class="ov" width="1080" height="80" viewBox="0 0 1080 80">{g}</svg>'


def star(x, y, s=1.0, mood="happy", arms="down", props=(), label="", tint="#FFFDF4", rot=0, legs=True, line=INK, halo=False):
    """the loan: a sheet of paper with a face. (x, y) is the ground between its feet"""
    W, H = 128, 150; b = -34 if legs else 0; g = ""; A = {"down": ((-64, -70, -98, -44, -84, -12), (64, -70, 98, -44, 84, -12)), "up": ((-64, -84, -104, -110, -96, -152), (64, -84, 104, -110, 96, -152)),
        "hip": ((-64, -78, -112, -64, -66, -36), (64, -78, 112, -64, 66, -36)), "wave": ((-64, -70, -98, -44, -84, -12), (64, -84, 108, -96, 104, -146)), "wide": ((-64, -80, -92, -92, -120, -74), (64, -80, 92, -92, 120, -74)),
        "hold": ((-64, -66, -96, -30, -46, -14), (64, -66, 96, -30, 46, -14)), "mic": ((-64, -84, -106, -96, -112, -140), (64, -66, 104, -52, 62, -46))}[arms]
    if legs: g += f'<path d="M-24 {b} V-8 M24 {b} V-8" stroke="{line}" stroke-width="8" stroke-linecap="round"/><path d="M-26 -4 h-18 M26 -4 h18" stroke="{line}" stroke-width="11" stroke-linecap="round"/>'
    arm = "".join(f'<path d="M{p[0]} {p[1] + b + 34 - 34} Q{p[2]} {p[3] + b} {p[4]} {p[5] + b}" fill="none" stroke="{line}" stroke-width="8" stroke-linecap="round"/><circle cx="{p[4]}" cy="{p[5] + b}" r="11" fill="#fff" stroke="{line}" stroke-width="4"/>' for p in A)
    front = arms in ("hold", "hip")
    if halo:   # a light rim so arms, legs and hat read on a dark set
        hc = "#E9DFC8"; g = "".join(f'<path d="M{p[0]} {p[1] + b} Q{p[2]} {p[3] + b} {p[4]} {p[5] + b}" fill="none" stroke="{hc}" stroke-width="14" stroke-linecap="round"/>' for p in A) + f'<path d="M-24 {b} V-8 M24 {b} V-8" stroke="{hc}" stroke-width="14" stroke-linecap="round"/><path d="M-26 -4 h-18 M26 -4 h18" stroke="{hc}" stroke-width="17" stroke-linecap="round"/>' + g
        if "tophat" in props: g += f'<g transform="translate(-14 {b - H}) rotate(-6)"><rect x="-37" y="-55" width="74" height="56" rx="6" fill="{hc}"/><rect x="-59" y="-11" width="118" height="19" rx="9" fill="{hc}"/></g>'
    if not front: g += arm
    if "sweat" in props: g += f'<path d="M84 {b - 132} q9 14 0 20 q-9 -6 0 -20 Z M-88 {b - 118} q8 12 0 18 q-8 -6 0 -18 Z" fill="#7CC0EA"/>'
    g += f'<path d="M-{W / 2} {b - H + 8} q0 -8 8 -8 H{W / 2 - 34} L{W / 2} {b - H + 34} V{b - 8} q0 8 -8 8 H-{W / 2 - 8} q-8 0 -8 -8 Z" fill="{tint}" stroke="{line}" stroke-width="4.5" stroke-linejoin="round"/><path d="M{W / 2 - 34} {b - H} V{b - H + 26} q0 8 8 8 H{W / 2} Z" fill="#E4D9BE" stroke="{line}" stroke-width="4.5" stroke-linejoin="round"/>'
    if label: g += f'<text x="-16" y="{b - H + 32}" text-anchor="middle" class="lb" style="font-size:{25 if len(label) < 7 else 18.5}px">{label}</text>'
    else: g += f'<path d="M-46 {b - H + 24} h48 M-46 {b - H + 38} h30" stroke="#D8CDB4" stroke-width="4" stroke-linecap="round"/>'
    ey = b - 78; dx = 23
    if "shades" in props:
        g += f'<path d="M-50 {ey - 12} H50" stroke="{line}" stroke-width="6"/><path d="M-47 {ey - 12} h40 q0 30 -20 30 q-20 0 -20 -30 Z M7 {ey - 12} h40 q0 30 -20 30 q-20 0 -20 -30 Z" fill="{line}"/><path d="M-38 {ey - 5} l12 0 l-9 14 Z M16 {ey - 5} l12 0 l-9 14 Z" fill="#fff" opacity=".35"/>'
    elif mood == "out": g += "".join(f'<path d="M{sx * dx - 10} {ey - 10} l20 20 m0 -20 l-20 20" stroke="{line}" stroke-width="6" stroke-linecap="round"/>' for sx in (-1, 1))
    else:
        look = {"scared": (0, 5), "sad": (0, 4), "smug": (5, 0)}.get(mood, (0, 0)); r = 15 if mood == "scared" else 13
        g += "".join(f'<circle cx="{sx * dx}" cy="{ey}" r="{r}" fill="#fff" stroke="{line}" stroke-width="4"/><circle cx="{sx * dx + look[0]}" cy="{ey + look[1]}" r="{6 if mood != "scared" else 4.5}" fill="{line}"/>' for sx in (-1, 1))
        if mood in ("sad", "scared"): g += f'<path d="M-40 {ey - 18} L-16 {ey - 27} M40 {ey - 18} L16 {ey - 27}" stroke="{line}" stroke-width="5" stroke-linecap="round"/>'
        if mood == "smug": g += f'<path d="M-38 {ey - 22} H-10 M10 {ey - 27} L38 {ey - 22}" stroke="{line}" stroke-width="5" stroke-linecap="round"/>'
    my = b - 40
    g += {"happy": f'<path d="M-22 {my - 4} Q0 {my + 26} 22 {my - 4} Z" fill="{RED}" stroke="{line}" stroke-width="4.5" stroke-linejoin="round"/>', "smile": f'<path d="M-20 {my} Q0 {my + 18} 20 {my}" fill="none" stroke="{line}" stroke-width="5.5" stroke-linecap="round"/>',
          "flat": f'<path d="M-18 {my + 6} H18" stroke="{line}" stroke-width="5.5" stroke-linecap="round"/>', "smug": f'<path d="M-16 {my + 8} Q6 {my + 10} 20 {my - 2}" fill="none" stroke="{line}" stroke-width="5.5" stroke-linecap="round"/>',
          "sad": f'<path d="M-18 {my + 14} Q0 {my - 6} 18 {my + 14}" fill="none" stroke="{line}" stroke-width="5.5" stroke-linecap="round"/>', "out": f'<path d="M-18 {my + 14} Q0 {my - 6} 18 {my + 14}" fill="none" stroke="{line}" stroke-width="5.5" stroke-linecap="round"/>',
          "scared": f'<ellipse cx="0" cy="{my + 8}" rx="11" ry="14" fill="{line}"/>'}[mood]
    if "cheek" in props: g += f'<circle cx="-46" cy="{my - 8}" r="8" fill="#F6B2A6" opacity=".8"/><circle cx="46" cy="{my - 8}" r="8" fill="#F6B2A6" opacity=".8"/>'
    if "bow" in props: g += f'<path d="M0 {b - 6} L-26 {b - 20} V{b + 8} Z M0 {b - 6} L26 {b - 20} V{b + 8} Z" fill="{RED}" stroke="{line}" stroke-width="4" stroke-linejoin="round"/><circle cx="0" cy="{b - 6}" r="7" fill="{RED}" stroke="{line}" stroke-width="4"/>'
    if "tophat" in props: g += f'<g transform="translate(-14 {b - H}) rotate(-6)"><rect x="-34" y="-52" width="68" height="50" rx="4" fill="{line}"/><rect x="-34" y="-20" width="68" height="12" fill="{RED}"/><rect x="-56" y="-8" width="112" height="13" rx="6" fill="{line}"/></g>'
    if "band" in props: g += f'<g transform="translate(-20 {b - H + 12}) rotate(-24)"><rect x="-34" y="-11" width="68" height="22" rx="11" fill="#F0B98D" stroke="{line}" stroke-width="3.5"/><rect x="-11" y="-11" width="22" height="22" fill="#FBE0C6"/></g>'
    if "heart" in props: g += f'<path transform="translate(40 {b - 14})" d="M0 16 C-30 -4 -18 -26 0 -12 C18 -26 30 -4 0 16 Z" fill="{RED}" stroke="{line}" stroke-width="4" stroke-linejoin="round"/><path transform="translate(40 {b - 14})" d="M-12 -1 h7 l4 -8 l5 14 l3 -6 h6" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>'
    if "chef" in props: g += f'<g transform="translate(-14 {b - H + 4})"><path d="M-36 0 V-18 q-24 -4 -18 -26 q8 -20 28 -12 q8 -18 26 -18 q18 0 26 18 q20 -8 28 12 q6 22 -18 26 V0 Z" fill="#fff" stroke="{line}" stroke-width="4.5" stroke-linejoin="round" transform="scale(.86)"/></g>'
    if "case" in props: g += f'<g transform="translate(-92 {b - 2})"><path d="M-14 0 v-9 h28 v9" fill="none" stroke="{line}" stroke-width="4.5"/><rect x="-32" y="0" width="64" height="44" rx="6" fill="#B4552D" stroke="{line}" stroke-width="4.5"/><path d="M-18 0 V44 M18 0 V44" stroke="{line}" stroke-width="3.5"/></g>'
    if "crown" in props: g += f'<path transform="translate(-12 {b - H - 2}) rotate(-6)" d="M-32 0 L-36 -34 L-16 -16 L0 -40 L16 -16 L36 -34 L32 0 Z" fill="{GOLD}" stroke="{line}" stroke-width="4.5" stroke-linejoin="round"/>'
    if front: g += arm
    if "mic" in props: g += f'<g transform="translate(-112 {b - 140}) rotate(14)"><rect x="-5" y="-4" width="10" height="40" rx="4" fill="#4A5566" stroke="{line}" stroke-width="3"/><circle cx="0" cy="-14" r="14" fill="#8FA3B7" stroke="{line}" stroke-width="4"/></g><circle cx="-112" cy="{b - 126}" r="11" fill="#fff" stroke="{line}" stroke-width="4"/>'
    return f'<g transform="translate({x} {y}) scale({s}) rotate({rot})">{g}</g>'


def beam(x, a, w=150, o=.16, y0=0, L=1150):
    """spotlight from the rig at the top"""
    r = math.radians(a); ex, ey = x + L * math.sin(r), y0 + L * math.cos(r); nx, ny = math.cos(r) * w, -math.sin(r) * w
    return f'<path d="M{x - 9} {y0} L{x + 9} {y0} L{ex + nx:.0f} {ey + ny:.0f} L{ex - nx:.0f} {ey - ny:.0f} Z" fill="url(#bm)" opacity="{min(1, o * 2.1):.2f}"/>'


def ov(inner, h=1350):
    return f'<svg class="ov" width="1080" height="{h}" viewBox="0 0 1080 {h}">{inner}</svg>'


def frame(i, body, src, kind="", back=""):
    """kind: '' ivory, or a dark set: 'night', 'green', 'wine', 'cover'"""
    return f"""<section class="s {'dark' if kind else 'ivory'} {kind}">
{DEFS if i == 1 else ''}{ov(back) if back else ''}{'' if i == 1 else marquee(i)}{body}
<footer><img class="flogo" src="{LOGO}"><div class="src">{src}</div><div class="pg">{i}/{N}</div></footer>
</section>"""


def short(t, top=1122):
    return f'<div class="short" style="top:{top}px"><i>In short</i><p>{t}</p></div>'


def award(n, cat, winner, dek):
    """award title: the category, the envelope line and the winner, with a numbered laurel top right"""
    return f"""<div class="aw"><div><h2>{cat}</h2><div class="env"><span>And the loan goes to</span> <b>{winner}</b></div></div>{svg(150, 150, laurel(75, 72, .98, n))}</div>
<p class="dek">{dek}</p>"""


# ------------------------------------------------------------------ 1 cover
def s1():
    back, front = envelope(120, 716, 840, 380, open_=True)
    a = velvet(1240) + deco(34, 34, 1012, 1172)
    a += '<ellipse cx="540" cy="1104" rx="430" ry="20" fill="#000" opacity=".45"/>' + back
    a += '<rect x="182" y="196" width="716" height="800" rx="4" fill="#00000050" transform="translate(0 6)"/><rect x="182" y="196" width="716" height="800" rx="4" fill="#FBF7EC"/>' + deco(202, 216, 676, 770, "#C39B55", 20)
    a += laurel(540, 318, .92, "", "", "#B98F4A") + '<path transform="translate(540 316) scale(2.5)" d="M0 -8 L2.4 -2.6 L8 -2.4 L3.6 1.2 L5 7 L0 3.8 L-5 7 L-3.6 1.2 L-8 -2.4 L-2.4 -2.6 Z" fill="#B98F4A"/>'
    a += '<text x="540" y="524" text-anchor="middle" class="ch">And the loan</text><text x="540" y="646" text-anchor="middle" class="ch">goes to...</text><path d="M400 700 H520 M560 700 H680" stroke="#C39B55" stroke-width="2"/><path d="M540 692 l8 8 l-8 8 l-8 -8 Z" fill="#C39B55"/>'
    a += '<text x="540" y="762" text-anchor="middle" class="cs">The 2026 awards for private loans</text>' + front + seal(540, 936, 1.16)
    a += '<rect y="1240" width="1080" height="110" fill="#070F19"/><rect y="1240" width="1080" height="1.6" fill="#D8B26A"/>'
    return frame(1, f"""{ov(a)}
<div class="cv"><div class="cv-ep">LA Credit Files, Episode 07</div></div>
<div class="cv2"><b>Real winners, straight from SEC filings</b><p>Nominees include Spanx, Kaseya, BakeMark and OTG</p></div>""",
                 "Five awards, a vote with a trap, and one blooper. All nominees are loans, and every number comes from public SEC filings. Not investment advice", "cover")


# ------------------------------------------------------------------ 2 the program
def s2():
    gauge = f'<rect x="0" y="36" width="270" height="18" fill="{RED}"/><rect x="270" y="36" width="130" height="18" fill="{GOLD}"/><rect x="400" y="36" width="176" height="18" fill="{PINE}"/>'
    gauge += "".join(f'<path d="M{x} 28 V62" stroke="{INK}" stroke-width="2"/><text x="{x}" y="20" text-anchor="{a}" class="gn">{t}</text>' for x, t, a in ((270, "95", "middle"), (400, "98", "middle"), (575, "100", "end")))
    gauge += f'<text x="135" y="86" text-anchor="middle" class="gt">in trouble</text><text x="335" y="86" text-anchor="middle" class="gt">worried</text><text x="488" y="86" text-anchor="middle" class="gt">fine</text>'
    P = [("The audience", "935 loans take their seats"), ("Best comeback", "from 74 back to 99"), ("Best poker face", "they looked fine, until they weren't"), ("Longest tab", "interest? put it on the bill"),
         ("Best supporting role", "my favorite finding of the year"), ("Best drama", "two cakes, one collapses"), ("Your vote", "six loans, and one is a trap"), ("Blooper reel", "I accused an innocent loan"), ("The winners", "the whole evening on one page")]
    rows = "".join(f'<div class="pr">{svg(44, 40, stop(22, 20, STOPS[k], "done", 1.06, "#A67C3A"))}<b>{t}</b><span>{d}</span><i>{k + 3}</i></div>' for k, (t, d) in enumerate(P))
    return frame(2, f"""<div class="wl"><div><h2>Good evening, and welcome</h2><p>Funds lend money to companies. Five of these funds are public, so every quarter they must tell the SEC <b>what each loan is worth.</b> I read all of it. Tonight the loans get their awards</p></div>{svg(196, 250, star(98, 246, .98, "smile", "hip", ("bow", "tophat")))}</div>
<div class="pg1"><div class="pgh"><b>How to read a price</b><p>It is out of 100. At 100, the lender expects all its money back</p></div>{svg(578, 92, gauge)}</div>
<div class="pgm">{svg(936, 606, deco(2, 2, 932, 602, "#C39B55", 22), "pgd")}<h3>Tonight's program</h3>{rows}</div>""",
                 "In this show a loan went bad if it stopped paying interest (non-accrual) or its price fell 10 points or more. The bar at the top of every slide shows where you are")


# ------------------------------------------------------------------ 3 the house
def s3():
    h = D["house"]; seats = []; half = math.radians(40); R0, step, rows = 296, 20.8, 21
    raw = [2 * half * (R0 + k * step) for k in range(rows)]; per = [round(v * h["n"] / sum(raw)) for v in raw]; per[-1] += h["n"] - sum(per)
    for k, n in enumerate(per):
        R = R0 + k * step
        for j in range(n):
            t = -half + 2 * half * j / (n - 1)
            # the comfortable seats are front and center, the exits are at the back and the sides
            seats.append((k + abs(j / (n - 1) - .5) * 11, 468 + R * math.sin(t), R * math.cos(t) - R0 * math.cos(half) + 24, math.degrees(t)))
    order = sorted(range(len(seats)), key=lambda q: seats[q][0]); col = {}
    for z, q in enumerate(order): col[q] = "#F1E7D0" if z < h["healthy"] else "#D8A23F" if z < h["healthy"] + h["slipping"] else "#B8404E"
    assert len(seats) == h["n"] == h["healthy"] + h["slipping"] + h["trouble"]
    g = '<path d="M276 0 H660 V8 Q468 92 276 8 Z" fill="#091422" stroke="url(#au)" stroke-width="2.4"/><text x="468" y="34" text-anchor="middle" class="stg">Stage</text>'
    for q, (_, X, Y, t) in enumerate(seats):
        g += f'<g transform="translate({X:.1f} {Y + 34:.1f}) rotate({-t:.1f})"><path d="M-6.6 6.5 V-3 Q-6.6 -8 0 -8 Q6.6 -8 6.6 -3 V6.5 Q0 8.6 -6.6 6.5 Z" fill="{col[q]}"/></g>'
    g += "".join(f'<g transform="translate({x} 214)"><rect width="92" height="36" fill="none" stroke="{GOLD}" stroke-width="1.8"/><text x="46" y="26" text-anchor="middle" class="exi">Exit</text></g>' for x in (0, 844))
    leg = "".join(f'<div><b style="color:{c}">{n}</b><p><strong>{t}</strong>{d}</p></div>' for c, n, t, d in (
        ("#F1E7D0", h["healthy"], "sitting comfortably", "priced 98 or more"), ("#E3B04E", h["slipping"], "looking for the exit", "priced 95 to 98"), ("#E07A84", h["trouble"], "already in the lobby", "priced below 95")))
    return frame(3, f"""<h2 class="hs">A full house: 935 loans take their seats</h2>
<p class="dek">Each seat is one loan, colored by its price this September</p>
<div class="hs-w">{svg(936, 612, g)}</div>
<div class="hs-l">{leg}</div>
{short(f"The restless part of the room grew. Loans priced below 98 went from <b>{h['below98']['2025-12-31']}</b> last New Year's Eve to <b>{h['below98']['2026-09-30']}</b>")}""",
                 f"Price = fair value / principal x 100. Loans not on non-accrual, $1M+, priced 50+, Sep 30, 2026. Funds: {FIVE}", "night", beam(540, 0, 330, .09, 74, 760))


# ------------------------------------------------------------------ 4 best comeback
def s4():
    nm = D["comeback"]["nominees"]; w = nm[0]; W, H = 936, 604; X = [104, 440, 560, 846]
    Y = lambda v: 48 + (102 - v) * (H - 130) / (102 - 60)
    g = f'<rect width="{W}" height="{H}" fill="#0D1B2A"/><rect x="9" y="9" width="{W - 18}" height="{H - 18}" fill="none" stroke="{GOLD}" stroke-width="1.4"/>'
    g += "".join(f'<path d="M{x} 10 V{H - 10}" stroke="#1C3146" stroke-width="1"/>' for x in range(48, W - 10, 40)) + "".join(f'<path d="M10 {y} H{W - 10}" stroke="#1C3146" stroke-width="1"/>' for y in range(48, H - 10, 40))
    g += f'<rect x="10" y="{Y(102):.0f}" width="{W - 20}" height="{Y(98) - Y(102):.0f}" fill="{PINE}" opacity=".55"/><text x="440" y="{Y(100) + 7:.0f}" text-anchor="middle" class="mon" fill="#D8EADF">healthy: 98 or more</text>'
    for v in (100, 90, 80, 70): g += f'<text x="28" y="{Y(v) + 7:.0f}" class="mon" fill="#9DB0C2">{v}</text>'
    for o in nm[1:4]: g += '<path d="M' + " L".join(f"{X[i]} {Y(v):.0f}" for i, v in enumerate(o["path"])) + '" fill="none" stroke="#7E92A6" stroke-width="2.6" stroke-dasharray="2 9" stroke-linecap="round"/>'
    P = w["path"]; pts = [(X[i], Y(v)) for i, v in enumerate(P)]
    ln = "M" + " L".join(f"{x} {y:.0f}" for x, y in pts)
    g += f'<path d="{ln}" fill="none" stroke="{GOLD}" stroke-width="16" opacity=".16" stroke-linejoin="round" stroke-linecap="round"/><path d="{ln}" fill="none" stroke="#F0D294" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>'
    for i, (x, y) in enumerate(pts):
        g += f'<circle cx="{x}" cy="{y:.0f}" r="10" fill="#0D1B2A" stroke="#F0D294" stroke-width="4.5"/><text x="{x + (0 if i < 3 else 36)}" y="{y + (56 if i < 3 else 74):.0f}" text-anchor="middle" class="bigv" fill="#fff" style="{"font-size:58px;fill:#F0D294" if i == 3 else ""}">{r0(P[i])}</text>'
    for i, t in enumerate(("Dec 2024", "Sep 2025", "Dec 2025", "Sep 2026")): g += f'<text x="{X[i]}" y="{H - 28}" text-anchor="middle" class="mon" fill="#B9C8D6">{t}</text>'
    L = [("Laboratories Bidco", nm[1], ""), ("Ten-X", nm[3], ""), ("Spanx", nm[2], f"but the loan was cut from ${nm[2]['principal_start']:.0f}M to ${nm[2]['principal_end']:.0f}M and partly swapped for shares")]
    nom = "".join(f'<div><b>{n}</b><span>{r0(o["start"])} to {r0(o["end"])} in 2026{", " + t if t else ""}</span></div>' for n, o, t in L)
    B = D["comeback"]["below95"]
    return frame(4, award(1, "Best comeback", "Physician Partners", "A network of doctors. Last New Year's Eve its lender, Blue Owl, priced the loan at 74. By September it was back at 99") + f"""
<div class="ch3">{svg(W, H, g)}</div>
<div class="nom"><i>Also nominated (dotted)</i>{nom}</div>
{short(f"Enjoy it, comebacks are rare. Of {B['n']} loans that had fallen below 95, only <b>{B['back']}</b> climbed back to 98 within nine months")}""",
                 "Price = fair value / principal x 100. Physician Partners was restructured in early 2025: the Dec 2024 price is for the loan that was replaced. Recovery rate: two nine-month windows since Dec 2024. Blue Owl Capital Corp, Ares Capital and Oaktree Specialty Lending filings")


# ------------------------------------------------------------------ 5 best poker face
WHAT = {"Kaseya": ("Kaseya", "IT software", 1), "Terraboost": ("Terraboost", "ads on hand-sanitizer stands", 0), "Flinn": ("Flinn Scientific", "school science kits", 0), "NAS": ("Nationwide Marketing Group", "helps local appliance stores", 0),
        "UserZoom": ("UserZoom", "software", 1), "ATI": ("ATI Restoration", "cleans up after disasters", 0), "Speedstar": ("Speedstar", "car parts", 0), "e-Disc": ("Reveal", "software for lawyers", 1),
        "Applause": ("Applause", "app testing", 1), "Xactly": ("Xactly", "sales software", 1)}


def s5():
    cards = ""; soft = 0; CW, CH = 174, 290; r = random.Random(5)
    for i, p in enumerate(D["poker"]):
        n, d, sw = next(v for k, v in WHAT.items() if p["borrower"].startswith(k)); soft += sw; x = 9 + (i % 5) * 186; y = 6 + (i // 5) * 312; out = p["stopped_paying"]; blk = i % 2; sc = INK if blk else RED
        nl = {"Nationwide Marketing Group": ["Nationwide", "Marketing"], "Flinn Scientific": ["Flinn", "Scientific"], "ATI Restoration": ["ATI", "Restoration"]}.get(n, [n]); d = {"ads on hand-sanitizer stands": "ads on sanitizer|stands", "helps local appliance stores": "helps local|appliance stores", "cleans up after disasters": "cleans up after|disasters", "school science kits": "school science|kits", "software for lawyers": "software for|lawyers"}.get(d, d).split("|")
        suit = '<path d="M0 -11 C10 -3 13 3 8 8 Q4 11 1 7 L4 14 H-4 L-1 7 Q-4 11 -8 8 C-13 3 -10 -3 0 -11 Z"/>' if blk else '<path d="M0 -13 L9 0 L0 13 L-9 0 Z"/>'
        c = f'<rect x="2" y="6" width="{CW}" height="{CH}" rx="10" fill="#00000055"/><rect width="{CW}" height="{CH}" rx="10" fill="#FBF7EC"/><rect x="8" y="8" width="{CW - 16}" height="{CH - 16}" rx="5" fill="none" stroke="#CFB27A" stroke-width="1.2"/>'
        c += f'<text x="19" y="43" class="c98" fill="{sc}">{r0(p["start"])}</text><g transform="translate({CW - 31} 35) scale(1.05)" fill="{sc}">{suit}</g><g transform="translate({CW / 2} 190) scale(5.4)" fill="{sc}" opacity=".06">{suit}</g>'
        c += "".join(f'<text x="{CW / 2}" y="{96 + k * 25 + (12 if len(nl) == 1 else 0)}" text-anchor="middle" class="cn">{t}</text>' for k, t in enumerate(nl)) + "".join(f'<text x="{CW / 2}" y="{148 + k * 20}" text-anchor="middle" class="cd">{t}</text>' for k, t in enumerate(d))
        c += f'<text x="{CW / 2}" y="{CH - 52}" text-anchor="middle" class="c57">{r0(p["end"])}</text>'
        c += f'<text x="{CW / 2}" y="{CH - 22}" text-anchor="middle" class="stp">stopped paying</text>' if out else f'<text x="{CW / 2}" y="{CH - 22}" text-anchor="middle" class="stq">down {int(r0(p["start"])) - int(r0(p["end"]))} points</text>'
        cards += f'<g transform="translate({x} {y}) rotate({r.uniform(-1.5, 1.5):.1f} {CW / 2} {CH / 2})">{c}</g>'
    none = sum(p["signs"] == 0 for p in D["poker"]); assert soft == 5 and none == 9 and len(D["poker"]) == 10
    return frame(5, award(2, "Best poker face", "all ten of them", "Ten loans walked into 2026 priced at 98 or more. Nothing to see here. By September, every one had gone bad") + f"""
<div class="ch4">{svg(936, 620, cards)}</div>
<div class="pk">Corner: price last New Year's Eve. Center: price in September</div>
{short(f"A price near 100 is not a promise. Half of the ten make software, and <b>nine of them</b> showed none of the warning signs I track")}""",
                 "Went bad = stopped paying interest (non-accrual) or price down 10+ points between Dec 31, 2025 and Sep 30, 2026. Warning signs: price below 98, interest paid in more debt, value 3%+ below cost (Episode 04). Source: fund 10-Q and 10-K filings", "green",
                 '<ellipse cx="540" cy="700" rx="700" ry="396" fill="#14503F"/><ellipse cx="540" cy="700" rx="668" ry="366" fill="none" stroke="#D8B26A" stroke-opacity=".55" stroke-width="1.8"/>')


# ------------------------------------------------------------------ 6 longest tab
def flap(t, n, w=23, cls="fl"):
    t = t[:n].ljust(n); return "".join(f'<g transform="translate({k * (w + 2)} 0)"><rect width="{w}" height="36" rx="3" fill="#22303F"/><path d="M0 18 H{w}" stroke="#0B141E" stroke-width="1.6"/><text x="{w / 2}" y="27" text-anchor="middle" class="{cls}">{c if c != " " else ""}</text></g>' for k, c in enumerate(t))


def plane(x, y, s=1, rot=0):
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><path d="M-52 -4 Q-56 -30 -66 -34 L-54 -36 L-34 -12 H30 Q60 -10 66 4 Q58 14 30 14 H-34 Q-50 12 -52 -4 Z" fill="#fff"/><path d="M-6 4 L-34 36 H-20 L18 6 Z" fill="#C9D2DB"/><path d="M-4 -12 L-20 -30 H-10 L12 -12 Z" fill="#DDE3E9"/><path d="M44 -6 q10 1 14 6 h-14 Z" fill="#3A6EA5"/>' + "".join(f'<circle cx="{k}" cy="-2" r="3.2" fill="#3A6EA5"/>' for k in range(-26, 36, 10)) + "</g>"


def s6():
    t = D["tab"]; P = t["principal"]; S = t["shares_value"]; add = [P[i + 1] - P[i] for i in range(3)]; up = P[3] / P[0] - 1; dn = 1 - S[3] / S[0]; z = t["second_lien"]
    m = lambda v: f"{v:.2f}M"; assert abs(P[0] + sum(add) - P[3]) < 1e-9 and z["non_accrual"] and r0(z["price"]) == "75"
    rows = [("Opening balance, Dec 2024", "$" + m(P[0])), ("Interest, put it on the tab", "+ " + m(add[0])), ("Interest, put it on the tab", "+ " + m(add[1])), ("Interest, put it on the tab", "+ " + m(add[2]))]
    X = [40, 226, 290, 408]; Y = lambda v: 276 - v / 11.6 * 206; g = f'<rect x="0" y="278" width="456" height="24" fill="#22364B"/>' + "".join(f'<rect x="{k}" y="288.5" width="26" height="3" fill="{GOLD}" opacity=".8"/>' for k in range(10, 430, 48))
    pts = [(X[i], Y(v)) for i, v in enumerate(S)]; g += '<path d="M' + " L".join(f"{x} {y:.0f}" for x, y in pts) + '" fill="none" stroke="#E9DFC8" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round"/>'
    for i, (x, y) in enumerate(pts):
        g += f'<circle cx="{x}" cy="{y:.0f}" r="6.5" fill="{GOLD if i < 3 else "#E07A84"}"/>'
        if i < 3: g += f'<text x="{x + (2 if i == 0 else 0)}" y="{y - (18 if i != 2 else 16):.0f}" text-anchor="{"start" if i == 0 else "middle" if i == 1 else "start"}" class="bv">${S[i]:.1f}M</text>'
        g += f'<text x="{x if i else 6}" y="330" text-anchor="{"start" if i == 0 else "end" if i == 1 else "middle"}" class="ax2">{("Dec 24", "Sep 25", "Dec 25", "Sep 26")[i]}</text>'
    g += plane(392, 236, .92, 24) + f'<text x="452" y="192" text-anchor="end" class="bv" style="fill:#E99AA2;font-size:27px">${S[3]:.1f}M</text><text x="456" y="56" text-anchor="end" class="ntx">down {dn * 100:.0f}% since Dec 2024</text>'
    line = lambda y, no, name, price, c, st: f'<g transform="translate(0 {y})"><text x="16" y="27" class="gl">{no}</text><g transform="translate(42 0)">{flap(name, 12)}</g><g transform="translate(346 0)">{flap(price, 4, 23, "fl g")}</g><text x="42" y="59" class="gs" fill="{c}">{st}</text></g>'
    bd = f'<rect width="456" height="300" fill="#070F19" stroke="{GOLD}" stroke-width="1.6"/><text x="18" y="42" class="gh">Who gets paid first?</text><text x="438" y="41" text-anchor="end" class="gl">price</text>'
    bd += line(62, 1, "OAKTREE LOAN", " " + r0(t["price"][3]), "#B9C8D6", "interest added to the loan, every quarter") + line(140, 2, "ARES NOTES", "  " + r0(z["price"]), "#B9C8D6", "second lien notes, interest no longer counted") + line(218, 3, "OTG SHARES", f"-{dn * 100:.0f}%", "#B9C8D6", f"Oaktree owns some too, at a cost of ${t['shares_cost']:.0f}M")
    return frame(6, award(3, "Longest tab", "OTG Management", "It runs restaurants in airports. For almost two years it has paid the interest on its Oaktree loan by adding it to the loan") + f"""
<div class="tb"><div class="rc"><div class="rc-h">The Airport Bar &amp; Grill</div><div class="rc-s">Table: OTG Management<br>Server: Oaktree Specialty Lending</div>
{"".join(f'<div class="rl"><span>{a}</span><b>{v}</b></div>' for a, v in rows)}
<div class="rl tot"><span>Balance, Sep 2026</span><b>${m(P[3])}</b></div><div class="rl"><span>Interest paid in cash</span><b>$0</b></div><div class="rl"><span>Lender's price</span><b>100.0</b></div><div class="rc-f">Thank you, please come again</div></div>
<div class="tr">{svg(456, 302, bd)}<h3>What Oaktree says its shares are worth</h3>{svg(456, 338, g)}</div></div>
{short("The loan says 100. The layer below says 75, the shares almost zero. All three can be right, but the cushion is thin")}""",
                 "Oaktree Specialty Lending, first lien term loan (all interest paid in kind, 12.24%) and common stock, Dec 31, 2024 to Sep 30, 2026. Ares Capital, second lien notes, on non-accrual at Sep 30, 2026. Principal at Oaktree up " + f"{up * 100:.0f}% from interest alone", "night")


# ------------------------------------------------------------------ 7 best supporting role
def coupe(x, y, s=1, full=True, rot=0):
    """a champagne coupe. (x, y) is the foot"""
    g = '<ellipse cx="0" cy="-1.5" rx="13" ry="3" fill="#C9B88F"/><path d="M0 -3 V-22" stroke="#A8935F" stroke-width="2.6"/>'
    if full: g += '<path d="M-19.5 -40 H19.5 Q16 -23 0 -21.5 Q-16 -23 -19.5 -40 Z" fill="url(#au)"/>'
    g += '<path d="M-22 -47 Q-20 -22 0 -21 Q20 -22 22 -47 Z" fill="#fff" fill-opacity=".22" stroke="#A8935F" stroke-width="2.2" stroke-linejoin="round"/><path d="M-15 -42 Q-13 -30 -6 -26" stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round" opacity=".9"/>'
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{g}</g>'


def loancard(x, y, rot=0):
    return f'<g transform="translate({x} {y}) rotate({rot})"><rect x="-54" y="-40" width="108" height="40" fill="#0D1B2A"/><rect x="-49" y="-35" width="98" height="30" fill="none" stroke="{GOLD}" stroke-width="1.2"/><text x="0" y="-13" text-anchor="middle" class="ml">loan</text></g>'


def s7():
    G = D["supporting"]; seq = [("at_least_cost", "Shares worth what<br>the lender paid, or more", 17), ("half_to_cost", "Shares down,<br>but over half left", 7), ("under_half", "Less than<br>half left", 4)]
    cols = ""; base = 204
    for key, lab, per in seq:
        q = G[key]; n, bad = q["n"], q["bad"]; rows = math.ceil(n / per); w = per * 28; cell = [RED if k < bad else "#D5C8A8" for k in range(n)]
        dots = "".join(f'<circle cx="{13 + (k % per) * 28}" cy="{(rows - 1 - k // per) * 26 + 13}" r="{10.5 if k >= bad else 12}" fill="{cell[k]}"/>' for k in range(n)); assert len(cell) == n
        tower = lambda x, y, F: "".join(coupe(x + (k - r_ / 2) * 46, y - (2 - r_) * 47, 1, F(r_, k)) for r_ in (2, 1, 0) for k in range(r_ + 1))
        if key == "at_least_cost": sc = tower(84, base, lambda r_, k: True) + loancard(84, base - 141); W = 200
        elif key == "half_to_cost": sc = "".join(coupe(28 + k * 46, base, 1, k != 2) for k in range(3)) + coupe(51, base - 47, 1, True) + coupe(97, base - 47, 1, False, 5) + loancard(76, base - 93, 4); W = 196
        else: sc = coupe(60, base, 1, False) + coupe(142, base - 12, 1, False, 96) + '<path d="M20 204 l10 -9 l5 7 l9 -5 l2 7 Z M166 204 l6 -8 l8 8 Z" fill="#fff" stroke="#A8935F" stroke-width="1.8" stroke-linejoin="round"/>' + loancard(76, base - 46, 17); W = 188
        cols += f'<div class="sp" style="width:{max(w, 188)}px">{svg(W, 208, sc)}<strong>{lab}</strong><div class="sn"><b>{bad}</b><span>of {n} loans<br>went bad</span></div><div class="sd">{svg(w, rows * 26, dots)}</div></div>'
    tot = sum(q["n"] for q in G.values()); assert tot == 308
    return frame(7, award(4, "Best supporting role", "the shares", "Lenders often own a few shares in the company too. If trouble comes, shares lose money first, so they hold the loan up") + f"""
<div class="sps">{cols}</div>
<div class="fav">My favorite finding<br>of the year</div>
{short("Look past the loan's price to the shares under it. Where they held their value, only <b>1 loan in 211</b> went bad")}""",
                 f"Each dot is a loan, red if it went bad. {tot} loans where the same fund also held $1M+ of the company's equity (at cost), over two nine-month windows (Dec 2024 to Sep 2025, Dec 2025 to Sep 2026); a loan can appear in both. The last group is small. Went bad = non-accrual or price down 10+ points")


# ------------------------------------------------------------------ 8 best drama
def cake(x, base, price, ok=True, lean=0):
    """a two-tier cake as tall as the price"""
    s = price / 100; H = 178 * s; h1, h2 = H * .5, H * .36; w1, w2 = 150, 100; ic = "#EBC9C4" if ok else "#CFC6BA"; sp = "#FFF6E8" if ok else "#EADFCF"
    g = f'<ellipse cx="0" cy="4" rx="96" ry="12" fill="#E9DFC8"/>'
    g += f'<rect x="{-w1 / 2}" y="{-h1:.0f}" width="{w1}" height="{h1:.0f}" rx="7" fill="{sp}" stroke="#D8C7AE" stroke-width="2"/><path d="M{-w1 / 2} {-h1 + 6:.0f} q0 -8 9 -8 H{w1 / 2 - 9} q9 0 9 8 v{h1 * .22:.0f} q-9 16 -19 0 q-9 -10 -19 2 q-9 18 -19 0 q-9 -10 -18 0 q-9 16 -19 0 q-9 -12 -19 2 q-9 14 -19 0 q-9 -8 -18 -2 Z" fill="{ic}"/>'
    top = f'<rect x="{-w2 / 2}" y="{-h2:.0f}" width="{w2}" height="{h2:.0f}" rx="6" fill="{sp}" stroke="#D8C7AE" stroke-width="2"/><path d="M{-w2 / 2} {-h2 + 5:.0f} q0 -7 8 -7 H{w2 / 2 - 8} q8 0 8 7 v{h2 * .24:.0f} q-8 13 -17 0 q-8 -9 -17 1 q-8 14 -16 0 q-8 -9 -17 1 q-8 13 -17 0 q-8 -9 -16 -2 Z" fill="{ic}"/>'
    r = random.Random(int(price * 10) + 3)
    if ok:
        for _ in range(15):
            sx, sy = r.uniform(-40, 40), r.uniform(-h2 * .5, -7); top += f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="2.8" fill="{GOLD}"/>'
        top += f'<rect x="-3" y="{-h2 - 30:.0f}" width="6" height="29" fill="{GOLD}"/><path d="M0 {-h2 - 52:.0f} q8 13 0 20 q-8 -7 0 -20 Z" fill="#F6E3B4"/>'
    elif price > 90: top += f'<rect x="-3.5" y="{-h2 - 26:.0f}" width="7" height="25" fill="{RED}"/><path d="M0 {-h2 - 45:.0f} q8 11 0 17 q-8 -6 0 -17 Z" fill="{GOLD}"/>'
    else: top += f'<path d="M4 {-h2 - 1:.0f} q2 -12 14 -17" stroke="{RED}" stroke-width="7" fill="none"/><path d="M20 {-h2 - 26:.0f} q-9 -8 0 -15 q7 -8 -2 -15" stroke="#AEB7C2" stroke-width="3" fill="none"/>'
    g += f'<g transform="translate({lean * .5:.0f} {-h1 + 1:.0f}) rotate({lean * .55:.1f})">{top}</g>'
    return f'<g transform="translate({x} {base})">{g}</g>'


def s8():
    d = D["drama"]; a, b2 = d["decopac"]["path"], d["bakemark"]["path"]; dates = ("Dec 2024", "Sep 2025", "Dec 2025", "Sep 2026"); X = [330, 500, 670, 838]; c = d["critics"]; assert all(v == 100 for v in a)
    tb = lambda y: f'<rect x="224" y="{y}" width="712" height="9" fill="url(#au2)"/><rect x="224" y="{y + 9}" width="712" height="3" fill="#7A5A2A"/>'
    g = tb(264) + tb(586)
    for i in range(4):
        g += cake(X[i], 262, a[i], True) + f'<text x="{X[i]}" y="318" text-anchor="middle" class="bigv s" fill="#fff">{r0(a[i])}</text>'
        g += cake(X[i], 584, b2[i], b2[i] >= 99, 0 if b2[i] > 99 else {1: 3, 2: 10, 3: 22}[i]) + f'<text x="{X[i]}" y="640" text-anchor="middle" class="bigv s" fill="{"#F0A6AE" if b2[i] < 95 else "#fff"}">{r0(b2[i])}</text><text x="{X[i]}" y="672" text-anchor="middle" class="ax" style="fill:#E5CDB0">{dates[i]}</text>'
    return frame(8, award(5, "Best drama", "a tale of two cakes", "Two companies, both selling to bakeries. Same customers, same two years, opposite endings") + f"""
<div class="ck">{svg(936, 684, g)}<div class="cl" style="top:96px"><b>DecoPac</b><span>cake decorations, from Minnesota. Lender: Ares</span></div><div class="cl" style="top:420px"><b>BakeMark</b><span>baking ingredients, from Pico Rivera, in LA County. Lender: Blue Owl</span></div></div>
<div class="crit"><i>Even the critics disagree</i><span>BakeMark loan, same day:</span><b>Ares {r0(c['ARCC'])}</b><b>Blue Owl {r0(c['OBDC'])}</b></div>
{short("The industry label tells you very little. Two cakes in the same aisle, 40 points apart. Read the loan, not the category")}""",
                 "Loan price = fair value / principal x 100; cake height is drawn to the price. DecoPac: all Ares Capital loans to the company, refinanced during 2026. BakeMark (Balrog Acquisition): second lien loan held by Blue Owl Capital Corp, and the same loan at Ares Capital on Sep 30, 2026 (Episode 03)", "wine",
                 beam(640, 0, 330, .10, 74, 1100))


# ------------------------------------------------------------------ 9 audience award
def icon(k):
    if k == "A":   # a bag of ice
        g = '<path d="M-52 -34 Q-60 60 -46 70 H46 Q60 60 52 -34 Q20 -48 0 -34 Q-20 -48 -52 -34 Z" fill="#EAF4FB" stroke="#fff" stroke-width="4"/><path d="M-20 -40 Q0 -64 20 -40 L30 -66 Q0 -84 -30 -66 Z" fill="#EAF4FB"/><path d="M-22 -40 H22" stroke="#D64545" stroke-width="8" stroke-linecap="round"/>'
        for x, y, r in ((-24, -4, 12), (8, -8, -9), (28, 20, 14), (-8, 24, -6), (-28, 46, 8), (12, 50, 10)): g += f'<rect x="{x - 13}" y="{y - 13}" width="26" height="26" rx="5" fill="#A9D3EE" stroke="#fff" stroke-width="3" transform="rotate({r} {x} {y})"/>'
        return g
    if k == "B":   # gum and a bubble
        return '<circle cx="14" cy="-14" r="52" fill="#F58FB0"/><path d="M-10 -40 Q0 -56 22 -54" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round" opacity=".8"/><g transform="rotate(-18 -20 56)"><rect x="-62" y="38" width="86" height="34" rx="5" fill="#FFF6E8"/><path d="M-62 38 l-22 -10 v54 l22 -10 Z M24 38 l22 -10 v54 l-22 -10 Z" fill="#D64545"/><path d="M-40 38 V72 M-12 38 V72 M6 38 V72" stroke="#D64545" stroke-width="6"/></g>'
    if k == "C":   # a chess pawn
        b = "".join(f'<rect x="{-72 + (i % 6) * 24}" y="{44 + (i // 6) * 18}" width="24" height="18" fill="{"#fff" if (i + i // 6) % 2 else "#7A8696"}"/>' for i in range(12))
        return b + '<circle cx="0" cy="-46" r="25" fill="#14202E"/><path d="M-22 -20 H22 L14 -8 Q18 26 38 44 H-38 Q-18 26 -14 -8 Z" fill="#14202E"/>'
    if k == "D":   # a trout
        return '<path d="M-66 0 Q-20 -46 40 -8 L74 -36 Q66 0 74 36 L40 8 Q-20 46 -66 0 Z" fill="#F2B33D"/><circle cx="-40" cy="-6" r="6" fill="#14202E"/><path d="M-22 -20 Q-10 0 -22 20" stroke="#C98F2B" stroke-width="5" fill="none"/><circle cx="4" cy="-10" r="4" fill="#C98F2B"/><circle cx="20" cy="4" r="4" fill="#C98F2B"/><circle cx="2" cy="12" r="4" fill="#C98F2B"/><path d="M-84 60 q14 -12 28 0 t28 0 t28 0 t28 0 t28 0 t28 0" stroke="#fff" stroke-width="6" fill="none"/>'
    if k == "E":   # two rings
        return '<circle cx="-22" cy="18" r="40" fill="none" stroke="#F2B33D" stroke-width="13"/><circle cx="26" cy="18" r="40" fill="none" stroke="#FFE3A6" stroke-width="13"/><path d="M-22 -24 l-17 -16 9 -14 h16 l9 14 Z" fill="#EAF4FB" stroke="#A9D3EE" stroke-width="3"/>'
    return '<path d="M-34 -58 L-72 -34 L-56 0 L-42 -10 V64 H42 V-10 L56 0 L72 -34 L34 -58 Q0 -34 -34 -58 Z" fill="#fff"/><path d="M-18 -47 Q0 -36 18 -47" stroke="#D64545" stroke-width="7" fill="none"/><text x="0" y="40" text-anchor="middle" class="jer">10</text>'


def s9():
    v = D["vote"]; L = {"ARCC": "Ares", "OBDC": "Blue Owl", "KBDC": "Kayne Anderson"}; assert sum(x["non_accrual"] for x in v.values()) == 1
    T = {"A": ("Bagged ice", "Reddy Ice", "#1F4463"), "B": ("Bubble gum", "Bazooka Candy Brands", "#4B2542"), "C": ("Online chess", "Chess.com", "#C9A562"),
         "D": ("Fish hatcheries", "Jones Fish Hatcheries", "#174A50"), "E": ("Weddings", "Wedgewood Weddings", "#641C29"), "F": ("Soccer kits", "SCORE, Wilmington, LA", "#1E5342")}
    c = "".join(f'<div class="po"><div class="pic" style="background:{T[k][2]}"><svg class="ray" viewBox="0 0 296 232" width="296" height="232"><rect x="8" y="8" width="280" height="216" fill="none" stroke="#F1E7D0" stroke-opacity=".55" stroke-width="1.2"/></svg>{svg(200, 172, f"""<g transform="translate(100 88) scale(1.02)">{icon(k)}</g>""")}</div><div class="pt"><em>{k}</em><div><b>{T[k][0]}</b><span>{T[k][1]}</span><span>${v[k]["principal"]:.0f}M from {L[v[k]["lender"]]}</span></div></div></div>' for k in "ABCDEF")
    return frame(9, f"""<div class="aw"><div><h2>Audience award: which loan would you make?</h2></div>{svg(150, 150, laurel(84, 62, .84, "?"))}</div>
<p class="dek dv">Six real loans from this September, and you are the jury. But careful, one is a <b>trap</b>: it has already stopped paying interest</p>
<div class="pos">{c}</div>
{short("Comment your pick, A to F, and the one you think is the trap. I will open the envelope next Tuesday")}""",
                 "One of the six is on non-accrual in its lender's filing. Principal at Sep 30, 2026, from the 10-Qs of Ares Capital, Blue Owl Capital Corp and Kayne Anderson BDC. Also filed as Blast Bidco (Bazooka), Eternal Buyer (Wedgewood) and American Soccer Company (SCORE)")


# ------------------------------------------------------------------ 10 bloopers
def s10():
    z = D["blooper"]; f = lambda v: f"$ {v:,}"; assert z["went_bad"] == [81, 80] and z["below98_today"] == [231, 230]
    wall = f'<rect width="336" height="366" fill="#DDE1E0"/>' + "".join(f'<path d="M0 {y} H336" stroke="#AEB6B8" stroke-width="{1.8 if k % 2 == 0 else 1}"/>' + (f'<text x="10" y="{y - 7}" class="hgt">{t}</text>' if t else "") for k, (y, t) in enumerate(((44, "6 ft"), (104, ""), (164, "5 ft"), (224, ""), (284, "4 ft"))))
    wall += star(178, 356, 1.38, "sad", "hold", (), line=INK) + f'<g transform="translate(178 278) rotate(-3)"><rect x="-92" y="-36" width="184" height="80" fill="{INK}"/><rect x="-86" y="-30" width="172" height="68" fill="none" stroke="{GOLD}" stroke-width="1.2"/><text x="0" y="-1" text-anchor="middle" class="plc">Alcami</text><text x="0" y="26" text-anchor="middle" class="pln">not guilty</text></g><circle cx="86" cy="286" r="13" fill="#fff" stroke="{INK}" stroke-width="4.5"/><circle cx="270" cy="276" r="13" fill="#fff" stroke="{INK}" stroke-width="4.5"/>'
    stripes = "".join(f'<path d="M{k * 78} 0 h39 l-20 34 h-39 Z" fill="#F7F1E5"/>' for k in range(1, 13))
    return frame(10, f"""<div class="aw"><div><h2>Blooper reel: I accused an innocent loan</h2></div>{svg(150, 150, laurel(84, 62, .84, "oops").replace('class="lt"', 'class="lt sm"'))}</div>
<p class="dek" style="margin-top:12px">Rechecking the filings for this show, I found a mistake in my own Episodes 4 to 6. Here is the line that fooled me</p>
<div class="mug">{svg(336, 366, wall)}
<div class="fx"><div class="fx-t">Kayne Anderson BDC, 10-Q data, Sep 30, 2026<br><b>Alcami Corporation</b>, first lien delayed draw loan</div>
<div class="fr"><span>Principal</span><b>{f(z['principal'])}</b></div><div class="fr"><span>Amortized cost</span><b>{f(z['cost'])}</b></div><div class="fr hot"><span>Fair value</span><b>{f(z['fair_value_tag'])}</b></div>
<svg class="ov" width="576" height="366" viewBox="0 0 576 366">{circle(492, 233, 78, 29, RED, 2.6)}{arrow(278, 306, 420, 260, RED, 26, 2.6)}</svg><div class="miss">three zeros<br>went missing</div></div></div>
<div class="clap">{svg(936, 34, f'<rect width="936" height="34" fill="{NAVY}"/>' + stripes)}<div class="ct"><span></span><i>Take one</i><i>Take two</i><span>Loans that went bad in my two-year test</span><s>{z['went_bad'][0]}</s><b>{z['went_bad'][1]}</b><span>Loans priced below 98 today</span><s>{z['below98_today'][0]}</s><b>{z['below98_today'][1]}</b><span>What I concluded</span><b class="w">no change</b></div></div>
{short("My code read a $6.4M loan as worth $6,439. Alcami never went bad. The data is fixed on GitHub, and I now check for this")}""",
                 "The XBRL tag for this fair value (and two smaller Alcami lines) is missing three zeros; Alcami's other lines are at full price. All 12 filings behind Episodes 04 to 07, 7,494 loan lines, were then re-read with a second, separate program: no other line was affected")


# ------------------------------------------------------------------ 11 the winners
def s11():
    G = D["supporting"]; B = D["comeback"]["below95"]
    W = [("Best comeback", "Physician Partners", f"74 to 99. Only {B['back']} of {B['n']} managed it"), ("Best poker face", "ten loans at once", "98 or better, then all went bad"), ("Longest tab", "OTG Management", "interest paid with more loan"),
         ("Best supporting role", "the shares", f"{G['at_least_cost']['bad']} in {G['at_least_cost']['n']} went bad above them"), ("Best drama", "two cakes", "same aisle, 40 points apart")]
    rows = "".join(f'<div class="wr">{svg(86, 86, laurel(43, 41, .56, k + 1))}<div><i>{a}</i><b>{w}</b></div><span>{l}</span></div>' for k, (a, w, l) in enumerate(W))
    a = velvet(1350) + '<rect width="1080" height="1350" fill="#091422" opacity=".52"/>' + f'<g transform="rotate(-3 220 1000)">{envelope(84, 916, 262, 158, "2027", False, .56)}</g>' + star(918, 1088, .82, "smile", "wave", ("bow", "tophat"), line="#0A1420", halo=True)
    return frame(11, f"""<h2 class="fin">And the winners are</h2>
<div class="win">{rows}</div>
<div class="nx"><b>One envelope is still sealed</b><p>Next Tuesday: the trap, the winner of your vote, and my calls for 2027. The ones I am willing to be wrong about, in public</p></div>
<div class="cr3"><span class="fb">Follow for one LA credit file every Tuesday</span><p>Every number and all the code: <b>github.com/prateekshendre/la-credit-files</b></p></div>""",
                 "Written, directed and fact-checked twice by Prateek Shendre. Prices are the lenders' own marks. Awards are for fun, the numbers are not. Nothing here is investment advice", "cover", a)


def ff(fam, file, w, style="normal"):
    return f"@font-face{{font-family:'{fam}';src:url('fonts/{file}') format('woff2');font-weight:{w};font-style:{style}}}"


CSS = "".join([ff("Play", "playfair-display-latin-700-normal.woff2", 700), ff("Play", "playfair-display-latin-600-normal.woff2", 600),
               ff("Play", "playfair-display-latin-500-italic.woff2", 500, "italic"), ff("Play", "playfair-display-latin-600-italic.woff2", 600, "italic"),
               ff("Plex", "ibm-plex-sans-latin-400-normal.woff2", 400), ff("Plex", "ibm-plex-sans-latin-400-italic.woff2", 400, "italic"),
               ff("Plex", "ibm-plex-sans-latin-500-normal.woff2", 500), ff("Plex", "ibm-plex-sans-latin-600-normal.woff2", 600),
               ff("Plex", "ibm-plex-sans-latin-700-normal.woff2", 700), ff("Mono", "ibm-plex-mono-latin-400-normal.woff2", 400),
               ff("Mono", "ibm-plex-mono-latin-500-normal.woff2", 500), ff("Mono", "ibm-plex-mono-latin-600-normal.woff2", 600),
               ff("Serif", "ibm-plex-serif-latin-400-normal.woff2", 400), ff("Serif", "ibm-plex-serif-latin-600-normal.woff2", 600),
               ff("Pen", "kalam-latin-400-normal.woff2", 400), ff("Pen", "kalam-latin-700-normal.woff2", 700)]) + f"""
@page {{ size: 1080px 1350px; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ background: #777; }}
.s {{ width: 1080px; height: 1350px; position: relative; overflow: hidden; background: #fff; color: {INK}; padding: 70px 72px 0; font-family: Plex; page-break-after: always; }}
.s.dark {{ background: {NAVY}; color: #EEF2F6; }}
h2 {{ font-weight: 700; font-size: 58px; line-height: 1.06; letter-spacing: -.02em; max-width: 936px; text-wrap: balance; }}
h2.t2 {{ font-size: 50px; margin-bottom: 22px; }}
.dek {{ font-size: 27px; line-height: 1.4; color: {SUB}; margin-top: 18px; max-width: 920px; }}
.g {{ color: {GOLD}; }}
footer {{ position: absolute; left: 72px; right: 72px; bottom: 32px; display: flex; align-items: center; gap: 18px; border-top: 1px solid {LINE}; padding-top: 14px; font-size: 16.5px; line-height: 1.35; color: {MUTE}; }}
footer .flogo {{ width: 46px; height: 46px; border-radius: 6px; flex: none; }}
footer .src {{ flex: 1; }} footer .pg {{ font-family: Mono; font-size: 20px; color: {INK}; font-weight: 600; }}
.dark footer {{ border-color: #24384D; color: #8FA0B3; }} .dark footer .pg {{ color: #fff; }}
.note {{ position: absolute; font-family: Pen; font-weight: 700; font-size: 31px; line-height: 1.12; color: {RED}; transform: rotate(-3deg); }}
.dark .note {{ color: {GOLD}; }}
svg.ov {{ position: absolute; left: 0; top: 0; pointer-events: none; }}



.s {{ padding-top: 116px; }}
.s.ivory {{ background: #F7F1E5; }} .s.cover {{ background: #0B1827; }} .s.green {{ background: #0D372C; }} .s.night {{ background: linear-gradient(#0D1B2A, #152A40); }} .s.wine {{ background: linear-gradient(#3A0D16, #54141F 60%, #3F0F18); }}
.s > * {{ position: relative; }} .s > svg.ov, .s > footer, .s > .short, .s > .note, .s > .cr3 {{ position: absolute; }}
h2 {{ font-family: Play; font-weight: 700; letter-spacing: -.012em; font-size: 58px; line-height: 1.08; font-variant-numeric: lining-nums; }} .dark h2 {{ color: #FBF7EC; }}
.dek {{ font-size: 25px; line-height: 1.4; color: #55503F; }} .dark .dek {{ color: #DCE3EA; }}
footer, .s.dark footer, .s.ivory footer {{ border-color: transparent !important; }} .s.ivory footer {{ color: #857A62; }} .s.dark footer {{ border-color: #4A5A5A; color: #B4BFC9; }} .s.green footer {{ border-color: #3D6B5C; }} .s.wine footer {{ border-color: #7A3A42; color: #DDC3C0; }} .s.cover footer {{ border-color: transparent; }}
.ax {{ font-family: Mono; font-weight: 500; font-size: 19px; }} .ax2 {{ font-family: Mono; font-weight: 500; font-size: 17px; fill: #B9C6D3; }}
.lt {{ font-family: Play; font-weight: 700; font-size: 50px; font-variant-numeric: lining-nums; }} .lt.sm {{ font-size: 32px; font-style: italic; font-weight: 600; }} .ls {{ font-family: Plex; font-size: 16px; }}
.mq {{ font-family: Play; font-style: italic; font-weight: 500; font-size: 26px; fill: {GOLD}; }} .mq2 {{ font-family: Plex; font-weight: 600; font-size: 21px; fill: #FBF7EC; }} .sn1 {{ font-family: Plex; font-weight: 600; font-size: 17px; }}
.lb {{ font-family: Plex; font-weight: 700; }}
.short {{ position: absolute; left: 72px; right: 72px; display: grid; grid-template-columns: 118px 1fr; align-items: center; gap: 18px; border-top: 1.6px solid {GOLD}; border-bottom: 1.6px solid {GOLD}; padding: 13px 0 14px; }}
.short i {{ font-family: Play; font-style: italic; font-weight: 600; font-size: 27px; color: #9A7434; white-space: nowrap; }} .short p {{ font-weight: 500; font-size: 25px; line-height: 1.34; color: {INK}; }} .short p b {{ font-weight: 700; }} .dark .short p {{ color: #FBF7EC; }} .dark .short i, .dark .short p b {{ color: #EBCB8B; }} .ivory .short p b {{ color: {RED}; }}
.aw {{ display: grid; grid-template-columns: 1fr 150px; gap: 20px; align-items: start; }} .aw > svg {{ margin: 0 0 -40px; }} .aw h2 {{ font-size: 58px; }}
.env {{ margin-top: 10px; line-height: 1.2; }} .env span {{ font-family: Play; font-style: italic; font-weight: 500; font-size: 28px; color: #9A7434; margin-right: 8px; }} .env b {{ font-weight: 700; font-size: 34px; white-space: nowrap; }} .dark .env span {{ color: {GOLD}; }} .dark .env b {{ color: #fff; }}
.aw + .dek {{ max-width: 780px; margin-top: 14px; }}

/* 1 */
.cv {{ position: relative; text-align: center; margin-top: 4px; }} .cv-ep {{ font-weight: 600; font-size: 25px; color: #EBCB8B; }}
.ch {{ font-family: Play; font-weight: 700; font-size: 112px; letter-spacing: -.02em; fill: {INK}; }} .cs {{ font-family: Play; font-style: italic; font-weight: 600; font-size: 37px; fill: #7A1F2C; font-variant-numeric: lining-nums; }}
.cv2 {{ position: absolute !important; left: 90px; right: 90px; top: 1118px; text-align: center; }} .cv2 b {{ font-size: 29px; font-weight: 600; color: #FBF7EC; }} .cv2 p {{ font-size: 21px; color: #D9C79E; margin-top: 3px; }}
.seal {{ font-family: Play; font-weight: 700; font-size: 34px; fill: #F3D9C4; font-variant-numeric: lining-nums; }}

/* 2 */
.wl {{ display: grid; grid-template-columns: 1fr 196px; gap: 34px; align-items: end; }} .wl h2 {{ font-size: 50px; }} .wl p {{ font-size: 25.5px; line-height: 1.42; margin-top: 14px; color: #4C4A40; }} .wl p b {{ color: {INK}; }}
.pg1 {{ display: grid; grid-template-columns: 1fr 578px; gap: 30px; align-items: center; margin-top: 42px; }} .pgh b {{ font-size: 26px; }} .pgh p {{ font-size: 20.5px; line-height: 1.34; color: #5B5140; margin-top: 4px; }}
.gn {{ font-family: Mono; font-weight: 600; font-size: 22px; fill: {INK}; }} .gt {{ font-family: Plex; font-weight: 500; font-size: 20px; fill: {INK}; }}
.pgm {{ background: #FDFAF2; margin-top: 42px; padding: 26px 48px 0; height: 606px; }} .pgm .pgd {{ position: absolute; left: 0; top: 0; }} .pgm h3 {{ text-align: center; font-family: Play; font-weight: 700; font-size: 38px; margin-bottom: 4px; }}
.pr {{ display: grid; grid-template-columns: 60px 300px 1fr 40px; align-items: center; border-top: 1px solid #E8DBBD; padding: 6.5px 0; }} h3 + .pr {{ border-top: 0; }} .pr b {{ font-family: Play; font-weight: 600; font-size: 26px; }} .pr span {{ font-size: 21.5px; color: #5B5140; }} .pr i {{ font-family: Play; font-weight: 600; font-style: normal; font-size: 25px; text-align: right; color: #9A7434; font-variant-numeric: lining-nums; }}

/* 3 */
.hs {{ font-size: 47px; max-width: none; white-space: nowrap; }} .hs + .dek {{ margin-top: 10px; font-size: 27px; }}
.hs-w {{ margin-top: 72px; }} .stg {{ font-family: Play; font-style: italic; font-weight: 500; font-size: 26px; fill: {GOLD}; }} .hs-w svg {{ overflow: visible; }} .exi {{ font-family: Play; font-style: italic; font-weight: 500; font-size: 23px; fill: {GOLD}; }}
.hs-l {{ display: grid; grid-template-columns: repeat(3, auto); justify-content: space-between; margin-top: 48px; }} .hs-l div {{ display: flex; gap: 11px; align-items: center; }}
.hs-l b {{ font-family: Mono; font-weight: 600; font-size: 50px; letter-spacing: -.03em; }} .hs-l strong {{ display: block; font-size: 22px; white-space: nowrap; color: #fff; }} .hs-l p {{ font-size: 20px; line-height: 1.25; color: #B9C6D3; }}

/* 4 */
.ch3 {{ margin-top: 26px; }} .ch3 svg {{ overflow: visible; }} .bigv {{ font-family: Mono; font-weight: 600; font-size: 38px; }} .bigv.s {{ font-size: 32px; }} .mon {{ font-family: Mono; font-weight: 500; font-size: 19px; }}
.nom {{ display: grid; grid-template-columns: 150px 1fr .8fr 2fr; gap: 20px; margin-top: 24px; align-items: start; }} .nom i {{ font-family: Play; font-style: italic; font-weight: 500; font-size: 22px; line-height: 1.2; color: #9A7434; }}
.nom b {{ display: block; font-size: 23px; line-height: 1.2; }} .nom span {{ font-size: 20px; line-height: 1.3; color: {SUB}; display: block; margin-top: 3px; }}

/* 5 */
.ch4 {{ margin-top: 44px; }} .ch4 svg {{ overflow: visible; }} .c98 {{ font-family: Play; font-weight: 700; font-size: 29px; font-variant-numeric: lining-nums; }} .c57 {{ font-family: Play; font-weight: 700; font-size: 66px; fill: {INK}; font-variant-numeric: lining-nums; }}
.cn {{ font-family: Plex; font-weight: 600; font-size: 21.5px; fill: {INK}; }} .cd {{ font-family: Plex; font-size: 17px; fill: {SUB}; }} .stp {{ font-family: Plex; font-weight: 700; font-size: 18px; fill: {RED}; }} .stq {{ font-family: Plex; font-size: 17.5px; fill: {SUB}; }}
.pk {{ margin-top: 22px; font-size: 21px; color: #D5E4DB; text-align: center; }}

/* 6 */
.tb {{ display: grid; grid-template-columns: 440px 456px; gap: 40px; margin-top: 50px; align-items: start; }}
.rc {{ position: relative; background: #FBF7EC; color: {INK}; box-shadow: 0 10px 22px rgba(0,0,0,.35); padding: 32px 30px 30px; font-family: Mono; outline: 1.2px solid #CFB27A; outline-offset: -9px; }}
.rc-h {{ font-family: Play; font-weight: 700; font-size: 31px; text-align: center; }} .rc-s {{ font-size: 18px; line-height: 1.45; text-align: center; color: {SUB}; margin: 8px 0 16px; }}
.rl {{ display: flex; justify-content: space-between; gap: 12px; font-size: 17.5px; padding: 18px 0; border-top: 1.5px dashed #CFC6B2; }} .rl b {{ font-weight: 600; white-space: nowrap; }}
.rl.tot {{ font-weight: 600; font-size: 24px; border-top: 3px solid {INK}; }} .rl.tot b {{ color: {RED}; }}
.rc-f {{ text-align: center; font-family: Play; font-style: italic; font-weight: 500; font-size: 23px; margin-top: 14px; color: #7A5A2A; }} .zig {{ position: absolute; left: 0; bottom: -17px; }}
.ly {{ display: grid; grid-template-columns: 34px 1fr auto; gap: 12px; align-items: center; margin-top: 12px; padding: 12px 18px; min-height: 84px; }} .ly i {{ font-family: Mono; font-style: normal; font-weight: 600; font-size: 24px; opacity: .75; }} .tr .ly p {{ margin: 0; font-size: 24px; font-weight: 600; line-height: 1.2; color: inherit; }} .ly small {{ display: block; font-size: 18.5px; font-weight: 400; margin-top: 3px; }} .ly b {{ font-family: Mono; font-weight: 600; font-size: 44px; line-height: 1; }}
.ly.a {{ background: {NAVY}; color: #fff; }} .ly.b {{ background: {GOLD}; color: {NAVY}; }} .ly.c {{ background: #EDF0F3; color: {INK}; margin-bottom: 20px; }}
.tr {{ position: relative; }} .tr h3 {{ font-size: 23px; font-weight: 600; line-height: 1.2; margin: 24px 0 4px; color: #fff; }} .tr svg {{ display: block; overflow: visible; }} .gh {{ font-family: Play; font-weight: 600; font-size: 27px; fill: {GOLD}; }} .gl {{ font-family: Plex; font-weight: 600; font-size: 19px; fill: #9FB1C3; }} .ntx {{ font-family: Play; font-style: italic; font-weight: 500; font-size: 24px; fill: #E9C6C9; font-variant-numeric: lining-nums; }} .gs {{ font-family: Plex; font-weight: 500; font-size: 18.5px; }} .fl {{ font-family: Mono; font-weight: 600; font-size: 24px; fill: #fff; }} .fl.g {{ fill: {GOLD}; }} .tr p {{ font-size: 23px; line-height: 1.4; color: {SUB}; margin: 12px 0 16px; }} .bv {{ font-family: Mono; font-weight: 600; font-size: 21px; fill: #fff; }} .night .ax2 {{ fill: #B9C6D3; }}

/* 7 */
.sps {{ display: flex; justify-content: space-between; margin-top: 48px; }} .fav {{ position: absolute !important; right: 72px; top: 1050px; text-align: right; font-family: Play; font-style: italic; font-weight: 500; font-size: 25px; line-height: 1.15; color: #9A7434; }} .sp svg {{ overflow: visible; display: block; }} .sp {{ display: flex; flex-direction: column; }}
.ml {{ font-family: Play; font-style: italic; font-weight: 600; font-size: 23px; fill: #EBCB8B; }} .ms {{ font-family: Plex; font-weight: 600; font-size: 21px; fill: {NAVY}; }}
.sp strong {{ font-size: 22.5px; line-height: 1.2; margin-top: 12px; min-height: 54px; border-top: 2px solid {GOLD}; padding-top: 9px; }} .sn {{ display: flex; align-items: center; gap: 12px; margin: 6px 0 10px; }} .sn b {{ font-family: Play; font-weight: 700; font-variant-numeric: lining-nums; font-size: 66px; line-height: 1; color: {RED}; }} .sn span {{ font-size: 21px; line-height: 1.2; color: {SUB}; }}

/* 8 */
.ck {{ position: relative; margin-top: 40px; display: block; }} .ck svg {{ overflow: visible; }} .cl {{ position: absolute; left: 0; width: 216px; }} .cl b {{ display: block; font-family: Play; font-weight: 700; font-size: 34px; }} .cl span {{ display: block; font-size: 20px; line-height: 1.32; color: #F0CFCF; margin-top: 4px; }}
.crit {{ display: flex; align-items: center; gap: 20px; margin-top: 12px; font-size: 22px; }} .crit i {{ font-family: Play; font-style: italic; font-weight: 500; font-size: 27px; color: {GOLD}; }} .crit span {{ color: #F0CFCF; }} .crit b {{ font-size: 24px; font-weight: 600; background: none; border: 1.4px solid {GOLD}; color: #fff; padding: 5px 14px; }}

/* 8 */
.dv {{ max-width: none !important; }} .dv b {{ color: {RED}; }} .pos {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px 24px; margin-top: 34px; }} .po {{ background: #FDFAF2; border: 1px solid #DCCBA3; padding: 7px 7px 12px; }} .pt {{ display: grid; grid-template-columns: 42px 1fr; gap: 9px; padding: 10px 4px 0; }} .pt em {{ font-family: Play; font-style: normal; font-weight: 700; font-size: 50px; line-height: 1; color: #A67C3A; text-align: center; }} .po b {{ display: block; font-family: Play; font-weight: 700; font-size: 26px; line-height: 1.15; }} .po span {{ display: block; font-size: 18px; line-height: 1.34; color: #5B5140; white-space: nowrap; letter-spacing: -.01em; }}
.pic {{ position: relative; height: 238px; display: grid; place-items: center; overflow: hidden; }} .pic svg.ray {{ position: absolute; left: 0; top: 0; width: 100%; height: 100%; }}
.jer {{ font-family: Plex; font-weight: 700; font-size: 48px; fill: {PINE}; }}

/* 9 */
.mug {{ display: grid; grid-template-columns: 336px 576px; gap: 24px; margin-top: 34px; }} .mug > svg {{ display: block; }}
.hgt {{ font-family: Mono; font-weight: 500; font-size: 17px; fill: #6B7F8E; }} .plc {{ font-family: Play; font-weight: 700; font-size: 37px; fill: #FBF7EC; }} .pln {{ font-family: Play; font-style: italic; font-weight: 500; font-size: 25px; fill: #EBCB8B; }} .miss {{ position: absolute; left: 112px; top: 282px; font-family: Play; font-style: italic; font-weight: 600; font-size: 27px; line-height: 1.15; color: {RED}; }}
.fx {{ position: relative; font-family: 'Serif'; background: #FDFCF8; border: 1px solid #DDD6C6; padding: 20px 28px 18px; height: 366px; }} .fx-t {{ font-size: 21px; line-height: 1.4; color: {SUB}; margin-bottom: 14px; }} .fx-t b {{ color: {INK}; }}
.fr {{ display: flex; justify-content: space-between; font-size: 28px; padding: 9px 0; border-top: 1px solid #DDD6C6; }} .fr b {{ font-weight: 600; }} .fr.hot b {{ color: {RED}; }}
.clap {{ margin-top: 38px; }} .clap svg {{ display: block; }} .ct {{ background: {NAVY}; color: #fff; display: grid; grid-template-columns: 1fr 150px 150px; align-items: center; padding: 18px 34px 22px; row-gap: 14px; font-size: 25px; }}
.ct i {{ font-family: Play; font-style: italic; font-weight: 500; font-size: 26px; color: {GOLD}; text-align: center; }} .ct s, .ct b {{ font-family: Mono; font-weight: 600; font-size: 44px; text-align: center; }} .ct s {{ color: #8FA0B3; text-decoration: line-through; text-decoration-color: {RED}; text-decoration-thickness: 4px; }} .ct b.w {{ font-size: 27px; grid-column: 2 / 4; color: {GOLD}; }}

/* 11 */
.fin {{ font-size: 60px; max-width: none; text-align: center; }}
.win {{ margin-top: 22px; }} .wr {{ display: grid; grid-template-columns: 104px 1fr 372px; align-items: center; border-top: 1.2px solid #B08A4C88; padding: 15px 0; }} .wr:last-child {{ border-bottom: 1.2px solid #B08A4C88; }} .wr svg {{ display: block; }}
.wr i {{ font-family: Play; font-style: italic; font-weight: 500; font-size: 25px; color: {GOLD}; display: block; line-height: 1.2; }} .wr b {{ font-family: Play; font-weight: 700; font-size: 36px; line-height: 1.15; color: #fff; }} .wr span {{ font-size: 22px; line-height: 1.3; color: #C9D5E0; text-align: right; }}
.nx {{ position: absolute !important; left: 384px; width: 430px; top: 896px; }} .nx b {{ font-family: Play; font-size: 31px; color: #EBCB8B; line-height: 1.15; display: block; }} .nx p {{ font-size: 23.5px; line-height: 1.36; color: #fff; margin-top: 8px; }}
.cr3 {{ left: 72px; right: 72px; top: 1118px; text-align: center; }} .fb {{ display: inline-block; background: linear-gradient(#EBD29A, #C79C55); color: {NAVY}; font-weight: 600; font-size: 25px; padding: 12px 28px; }} .cr3 p {{ font-size: 20.5px; color: #B9C6D3; margin-top: 13px; }} .cr3 p b {{ font-family: Mono; font-weight: 500; color: #fff; }}
"""

SLIDES = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11]


def main():
    html = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>" + "".join(f() for f in SLIDES) + "</body></html>"
    assert "—" not in html, "em dash found"
    path = os.path.join(HERE, "e07_carousel.html")
    open(path, "w").write(html)
    for f in os.listdir(OUT):
        if f.startswith("e07_slide"): os.remove(os.path.join(OUT, f))
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
        pg = br.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        pg.goto("file://" + path); pg.wait_for_timeout(800)
        pg.evaluate("document.fonts.ready")
        bad = pg.evaluate("""() => [...document.querySelectorAll('section.s')].map((s, i) => {
            const f = s.querySelector('footer').getBoundingClientRect().top;
            let m = 0; s.querySelectorAll('*').forEach(e => { if (e.closest('footer') || e.closest('svg.ov') || e.classList.contains('ov') || e.classList.contains('folder') || e.closest('.folder') || e.classList.contains('note') || e.classList.contains('cv-foot')) return;
              const r = e.getBoundingClientRect(); if (r.height > 0 && r.bottom > m) m = r.bottom; });
            return [i + 1, Math.round(f - m)]; }).filter(x => x[1] < 12)""")
        if bad: print("OVERFLOW (slide, gap px):", bad)
        for i, s in enumerate(pg.query_selector_all("section.s"), 1):
            s.screenshot(path=os.path.join(OUT, f"e07_slide{i}.png"))
        # LinkedIn's converter misdraws soft gradients in vector PDFs, so each page is one flat 2x image
        import io
        from PIL import Image
        hd = br.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
        hd.goto("file://" + path); hd.wait_for_timeout(800); hd.evaluate("document.fonts.ready")
        ims = [Image.open(io.BytesIO(e.screenshot())).convert("RGB") for e in hd.query_selector_all("section.s")]
        ims[0].save(os.path.join(OUT, "LA_Credit_Files_E07.pdf"), save_all=True, append_images=ims[1:], resolution=192, quality=95, subsampling=0, title="And the loan goes to... | LA Credit Files 07", author="Prateek Shendre")
        br.close()
    print("built", len(SLIDES), "slides")


if __name__ == "__main__":
    main()

