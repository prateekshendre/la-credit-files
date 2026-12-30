"""LA Credit Files, Episode 06: A credit carol (Christmas edition)
Builds a 1080x1350 LinkedIn carousel (one PNG per slide + one PDF) from e06/data/carol.json.
House style: the LA Credit Files page logo, its navy and gold, IBM Plex, pen notes in Kalam. All art is drawn here in SVG.
Usage (from repo root):  python3 e06/src/carol.py && python3 e06/build.py
"""
import json, os, base64, math, random
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
C = json.load(open(os.path.join(HERE, "data", "carol.json")))
LOGO = "data:image/png;base64," + base64.b64encode(open(os.path.join(ROOT, "brand", "logo.png"), "rb").read()).decode()
N = 9
PAST, NOW, ODDS, SAVED, CALL = C["past"], C["present"], C["odds"], C["saved"], C["call"]

NAVY, NAVY2, GOLD = "#0D1B2A", "#16283B", "#F2B33D"
INK, SUB, MUTE, LINE, PAPER = "#14202E", "#4A5566", "#8A93A1", "#E3E6EA", "#F4F5F7"
RED, REDSOFT, HL = "#D64545", "#FBE3E1", "#FFE58A"
PINE, PINE2 = "#2F7D5B", "#1F5A41"
LCOL = {"ARCC": "#0D1B2A", "OBDC": "#3A6EA5", "TCPC": "#7A8696", "OCSL": "#2F8F6B", "KBDC": "#B07A1E"}
LSHORT = {"ARCC": "Ares", "OBDC": "Blue Owl", "TCPC": "BlackRock TCP", "OCSL": "Oaktree", "KBDC": "Kayne"}
FIVE = "Ares Capital, Blue Owl Capital Corp, BlackRock TCP Capital, Oaktree Specialty Lending and Kayne Anderson BDC"
rnd = random.Random(1843)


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



# ------------------------------------------------------------------ christmas art (original, drawn in code)
def star(cx, cy, r, fill=GOLD):
    p = " ".join(f"{cx + (r if k % 2 == 0 else r * .42) * math.sin(k * math.pi / 5):.1f},{cy - (r if k % 2 == 0 else r * .42) * math.cos(k * math.pi / 5):.1f}" for k in range(10))
    return f'<polygon points="{p}" fill="{fill}"/>'


def ghost(kind, x, y, s=1.0, card=None):
    """past: a pale spirit with a candle flame. present: a warm one with a holly crown. yet: a dark hood that points"""
    body = "M-62 130 L-62 -10 C-62 -62 -34 -92 0 -92 C34 -92 62 -62 62 -10 L62 130 C50 116 40 116 31 130 C21 144 10 144 0 130 C-10 116 -21 116 -31 130 C-40 144 -50 144 -62 130 Z"
    g = ""
    if kind == "past":
        g += f'<ellipse cx="0" cy="-110" rx="34" ry="44" fill="{GOLD}" opacity=".22"/>'
        g += f'<path d="{body}" fill="#DCE7F2" opacity=".9"/>'
        g += f'<path d="M0 -146 C15 -122 17 -108 0 -94 C-17 -108 -15 -122 0 -146 Z" fill="{GOLD}"/><path d="M0 -124 C6 -112 7 -104 0 -97 C-7 -104 -6 -112 0 -124 Z" fill="#FFF3CF"/>'
        g += '<ellipse cx="-20" cy="-24" rx="7" ry="10" fill="#33485E"/><ellipse cx="20" cy="-24" rx="7" ry="10" fill="#33485E"/><ellipse cx="0" cy="6" rx="8" ry="11" fill="#33485E"/>'
    elif kind == "present":
        g += f'<path d="{body}" fill="#FFFDF7" stroke="#C98F2B" stroke-width="3.5"/>'
        for k in range(9):
            a = math.pi * (1.06 + k * .11); px, py = 58 * math.cos(a), -24 + 64 * math.sin(a)
            g += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="16" ry="8" transform="rotate({math.degrees(a) + 90 + (28 if k % 2 else -28):.0f} {px:.0f} {py:.0f})" fill="{PINE if k % 2 else PINE2}"/>'
        for px, py in ((-8, -88), (8, -90), (0, -78)): g += f'<circle cx="{px}" cy="{py}" r="7" fill="{RED}"/>'
        g += f'<ellipse cx="-20" cy="-20" rx="7" ry="10" fill="{INK}"/><ellipse cx="20" cy="-20" rx="7" ry="10" fill="{INK}"/><path d="M-17 6 Q0 26 17 6" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
        g += f'<circle cx="-36" cy="2" r="8" fill="{RED}" opacity=".28"/><circle cx="36" cy="2" r="8" fill="{RED}" opacity=".28"/>'
    else:
        g += f'<path d="{body}" fill="#05090F" stroke="#5B7189" stroke-width="3.5"/>'
        g += '<path d="M-36 -8 C-36 -48 -18 -66 0 -66 C18 -66 36 -48 36 -8 C36 14 18 28 0 28 C-18 28 -36 14 -36 -8 Z" fill="#0B1420" stroke="#33485E" stroke-width="3"/>'
        g += f'<circle cx="-13" cy="-16" r="4.5" fill="{RED}"/><circle cx="13" cy="-16" r="4.5" fill="{RED}"/>'
    if card:
        g += f'<g transform="rotate(-4)"><rect x="-84" y="42" width="168" height="58" rx="4" fill="#FDFDFB" stroke="#C9D0D8" stroke-width="2"/><text x="0" y="80" text-anchor="middle" class="gc">{card}</text></g>'
        hand = {"past": "#DCE7F2", "present": "#FFF6E2", "yet": "#24384D"}[kind]
        g += f'<circle cx="-86" cy="77" r="13" fill="{hand}"/><circle cx="86" cy="65" r="13" fill="{hand}"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def snow(w, h, n, seed=7, o=(.35, .95), keep=()):
    """snowflakes, kept out of the text boxes in keep = [(x0, y0, x1, y1), ...]"""
    r = random.Random(seed); g = ""
    for _ in range(n):
        x, y, q, a = r.uniform(0, w), r.uniform(0, h), r.choice([1.6, 2.2, 3, 4.2]), r.uniform(*o)
        if not any(x0 < x < x1 and y0 < y < y1 for x0, y0, x1, y1 in keep): g += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{q}" fill="#fff" opacity="{a:.2f}"/>'
    return g


BULBS = [RED, GOLD, PINE, "#3A6EA5"]


def lights():
    """string of lights across the top of every white slide"""
    g, xs = "", [-10, 262, 540, 818, 1090]
    for k in range(4):
        x0, x1 = xs[k], xs[k + 1]; m = (x0 + x1) / 2
        g += f'<path d="M{x0} 0 Q{m} 58 {x1} 0" fill="none" stroke="{INK}" stroke-width="2.5"/>'
        for j in range(1, 6):
            t = j / 6; x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * m + t * t * x1; y = 2 * (1 - t) * t * 58
            c = BULBS[(k * 5 + j) % 4]
            g += f'<rect x="{x - 4:.0f}" y="{y - 1:.0f}" width="8" height="7" fill="{INK}"/><ellipse cx="{x:.0f}" cy="{y + 15:.0f}" rx="7" ry="10" fill="{c}"/>'
    return f'<svg class="ov" width="1080" height="60" viewBox="0 0 1080 60">{g}</svg>'


def palm(x, y, h, lean=0, seed=1):
    """a palm trunk wrapped in string lights"""
    r = random.Random(seed); tx, ty = x + lean, y - h; g = ""
    g += f'<path d="M{x - 11} {y} Q{x - 9 + lean * .3} {y - h * .5} {tx - 6} {ty} L{tx + 6} {ty} Q{x + 9 + lean * .3} {y - h * .5} {x + 11} {y} Z" fill="#050B12"/>'
    for a in (-168, -146, -122, -96, -70, -44, -18, 4, 184):
        L = h * .36 + 34; ra = math.radians(a); ex, ey = tx + L * math.cos(ra), ty + L * .62 * math.sin(ra) + 44
        cx, cy = tx + L * .62 * math.cos(ra), ty + L * .95 * math.sin(ra) - 16
        g += f'<path d="M{tx} {ty} Q{cx:.0f} {cy:.0f} {ex:.0f} {ey:.0f} Q{cx + 4:.0f} {cy + 30:.0f} {tx} {ty + 8} Z" fill="#050B12"/>'
    n = int(h / 21)
    for k in range(n):
        t = (k + .6) / n; px = (1 - t) * x + t * tx + (7 if k % 2 else -7); py = y - t * h
        c = BULBS[k % 4]; g += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="10" fill="{c}" opacity=".28"/><circle cx="{px:.0f}" cy="{py:.0f}" r="5" fill="{c}"/>'
    return g


def skyline(y, w=1080, seed=5):
    """invented downtown silhouette with lit windows"""
    r = random.Random(seed); g = ""; x = -10
    hs = [70, 96, 60, 120, 84, 150, 188, 240, 205, 268, 176, 222, 150, 110, 164, 92, 128, 70, 98, 64, 84, 58]
    for h in hs:
        bw = r.randint(42, 62); g += f'<rect x="{x}" y="{y - h}" width="{bw}" height="{h}" fill="#08121D"/>'
        if h > 230: g += f'<rect x="{x + bw / 2 - 2:.0f}" y="{y - h - 36}" width="4" height="36" fill="#08121D"/>' + star(x + bw / 2, y - h - 44, 17)
        for wy in range(int(y - h + 14), int(y - 12), 17):
            for wx in range(int(x + 8), int(x + bw - 9), 12):
                if r.random() < .34: g += f'<rect x="{wx}" y="{wy}" width="5" height="8" fill="{GOLD}" opacity="{r.uniform(.45, .95):.2f}"/>'
        x += bw + r.choice([0, 0, 3])
    return g


def frame(i, body, src, dark=False):
    return f"""<section class="s {'dark' if dark else ''}">
{'' if dark else lights()}{body}
<footer><img class="flogo" src="{LOGO}"><div class="src">{src}</div><div class="pg">{i}/{N}</div></footer>
</section>"""


def short(t, top=1158):
    """the one-line takeaway at the foot of every slide"""
    return f'<div class="short" style="top:{top}px"><i>in short</i><p>{t}</p></div>'


def spirit(kind, label):
    return f'<div class="spirit">{svg(120, 200, ghost(kind, 60, 118, .56))}<span>{label}</span></div>'


# ------------------------------------------------------------------ 1 cover
def s1():
    art = '<defs><radialGradient id="moon" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FBE3A6"/><stop offset=".62" stop-color="#F3CC74"/><stop offset=".64" stop-color="#F2B33D" stop-opacity=".22"/><stop offset="1" stop-color="#F2B33D" stop-opacity="0"/></radialGradient></defs>'
    art += '<circle cx="540" cy="800" r="330" fill="url(#moon)"/>'
    art += skyline(1188) + '<rect x="0" y="1186" width="1080" height="170" fill="#08121D"/>'
    art += palm(70, 1206, 300, 16, 1) + palm(1012, 1206, 330, -16, 2)
    art += ghost("past", 252, 872, 1.24, "DEC 2024") + ghost("present", 540, 826, 1.5, "SEP 2026") + ghost("yet", 828, 872, 1.24, "JUN 2027")
    art += '<path d="M0 1212 Q180 1184 400 1206 T800 1202 T1080 1196 L1080 1350 L0 1350 Z" fill="#E9F0F6"/>'
    art += snow(1080, 1200, 230, keep=[(50, 60, 1010, 560), (150, 690, 930, 1140)])
    body = f"""<svg class="ov" width="1080" height="1350" viewBox="0 0 1080 1350">{art}</svg>
<div class="cv-head"><img class="cv-logo" src="{LOGO}"><div class="cv-ep">Episode 06 · the Christmas file</div></div>
<h1 class="cv">Scrooge was a<br>private lender<br><span class="g">So I asked his three ghosts:<br>can a shaky loan be saved?</span></h1>
<div class="cv-lab"><span style="left:132px">past</span><span style="left:420px">present</span><span style="left:708px">yet to come</span></div>"""
    return frame(1, body, "Ares · Blue Owl · BlackRock · Oaktree · Kayne Anderson. From public SEC filings. Not investment advice", dark=True)


# ------------------------------------------------------------------ 2 the book
def s2():
    H = lambda t: f'<span class="hl">{t}</span>'
    page = f"""<div class="book">
<div class="bk-t">A CHRISTMAS CAROL · STAVE FOUR</div>
<p class="bk-s">A young couple hears that their lender is dead. The husband had just tried to see him.</p>
<p>“… when I tried to see him and obtain {H("a week's delay")} …”</p>
<p>“{H("To whom will our debt be transferred?")}”</p>
<p>“I don't know. But before that time {H("we shall be ready with the money")}; and even though we were not, it would be a bad fortune indeed to find {H("so merciless a creditor in his successor")}.”</p>
</div>"""
    notes = f"""<div class="bkn">
<div class="note b1">he needs more time</div><div class="note b2">the loan gets sold.<br>who owns it now?</div>
<div class="note b3">hoping to<br>pay it off</div><div class="note b4">anyone but<br>Scrooge</div>
{svg(250, 640, arrow(26, 156, -34, 172, RED, 10) + arrow(26, 292, -100, 288, RED, -8) + arrow(26, 402, -34, 400, RED, 8) + arrow(26, 556, -34, 542, RED, -10), "bka")}</div>"""
    qs = [("past", "Past", "Did the shaky loans of 2024 recover?"), ("present", "Present", "How many are shaky right now?"),
          ("yet", "Yet to come", "How many will be saved?")]
    q = "".join(f'<div class="gq">{svg(96, 150, ghost(k, 48, 88, .44))}<div><b>{t}</b><span>{d}</span></div></div>' for k, t, d in qs)
    body = f"""<h2>In 1843, Dickens wrote<br>about a loan in trouble</h2>
<p class="dek">Scrooge lent people money. This is what happens to one of his loans, and it still happens today</p>
<div class="bk2">{page}{notes}</div>
<div class="gqs">{q}</div>"""
    return frame(2, body, "Charles Dickens, A Christmas Carol (1843), Stave Four, Project Gutenberg eBook 46. Highlights and notes mine. Loan data on the next slides: SEC EDGAR")


# ------------------------------------------------------------------ 3 how to read it
def s3():
    q, hi, lo = NOW["by_price"], ODDS["from95to98"], ODDS["below95"]
    assert sum(q.values()) == NOW["n"]
    one_in = round(1 / lo["back_rate"])
    Z = [("healthy", "98 or more", "Healthy", "The lender expects its money back", PINE, "#EAF4EE", 0, 210, "back", None),
         ("slipping", "95 to 98", "Slipping", "Something is a little off", "#C98A12", "#FFF6DF", 210, 250, "still", f"about {round(10 * hi['back_rate'])} in 10 recover in 9 months"),
         ("trouble", "below 95", "In trouble", "The lender doubts it gets it all back", RED, "#FCEBE9", 460, 300, "bad", f"about 1 in {one_in} recover in 9 months")]
    zones = ""
    for k, rng, t, d, c, bg, y, h, cd, odds in Z:
        zones += f"""<div class="z" style="top:{y}px;height:{h - 10}px;background:{bg}"><div class="zr" style="color:{c}">{rng}</div>
<div class="zt"><b>{t}</b><span>{d}</span>{f'<em style="background:{c}">{odds}</em>' if odds else ""}</div>
<div class="zn"><b>{q[k]}</b><span>loans today</span></div></div>"""
    cane = '<defs><pattern id="cg" width="30" height="30" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="30" height="30" fill="#fff"/><rect width="15" height="30" fill="#D64545"/></pattern></defs>'
    cane += f'<path d="M35 740 L35 62 C35 8 108 8 108 62" fill="none" stroke="{INK}" stroke-width="42" stroke-linecap="round"/><path d="M35 740 L35 62 C35 8 108 8 108 62" fill="none" stroke="url(#cg)" stroke-width="35" stroke-linecap="round"/>'
    body = f"""<h2>One thing to know first: every loan has a price out of 100</h2>
<p class="dek">Lenders publish it each quarter. 100 means the loan is worth every dollar they lent. The lower it goes, the more worried they are</p>
<div class="zw">{svg(150, 780, cane, "zc")}{zones}</div>
{short(f"A small slip can heal. Below 95, it rarely does")}"""
    return frame(3, body, "Recover = price back to 98 or more nine months later, among loans still held. Loans today = Sep 30, 2026. The three names are mine; filings call the price fair value. Source: SEC filings of five public lenders")


# ------------------------------------------------------------------ 4 past
def s4():
    order = [("back", "recovered", "price back to 98 or more", PINE), ("still", "still shaky", "price still below 98", GOLD),
             ("bad", "went bad", "stopped paying interest, or fell 10+ more points", RED), ("gone", "gone", "repaid, sold or turned into shares", "#AEB7C2")]
    Hh, gap, k = 580, 24, 580 / PAST["n"]
    g = f'<rect x="0" y="36" width="46" height="{Hh}" rx="4" fill="{INK}"/>'
    y0, y1 = 36, 0; labs = ""
    for s, t, d, c in order:
        h = PAST[s] * k; x0, x1 = 46, 440
        g += f'<path d="M{x0} {y0:.1f} C{x0 + 190} {y0:.1f} {x1 - 190} {y1:.1f} {x1} {y1:.1f} L{x1} {y1 + h:.1f} C{x1 - 190} {y1 + h:.1f} {x0 + 190} {y0 + h:.1f} {x0} {y0 + h:.1f} Z" fill="{c}" opacity=".42"/>'
        g += f'<rect x="{x1}" y="{y1:.1f}" width="22" height="{h:.1f}" rx="3" fill="{c}"/>'
        labs += f'<div class="sk" style="top:{y1 + h / 2:.0f}px"><b style="color:{c if s != "gone" else SUB}">{PAST[s]}</b><div><strong>{t}</strong><span>{d}</span></div></div>'
        y0 += h; y1 += h + gap
    body = f"""{spirit("past", "the ghost of<br>loans past")}
<h2 class="gh">{PAST['n']} loans were shaky in 2024. One in five recovered</h2>
<p class="dek">Every loan priced below 98 at five public lenders at the end of 2024, checked again 21 months later</p>
<div class="skw">{svg(470, 656, g, style="overflow:visible")}<div class="skt">{PAST['n']}<br>loans</div>{labs}</div>
{short("A shaky loan was about as likely to go bad as to get better")}"""
    return frame(4, body, "Shaky = price below 98. Went bad = on non-accrual at Sep 30, 2026, or down 10+ points. Lenders: the public funds (BDCs) run by Ares, Blue Owl, BlackRock TCP, Oaktree and Kayne Anderson")


# ------------------------------------------------------------------ 5 present: the tree
def tree(w, h, n):
    """n points inside a three-tier tree, on a jittered hex grid sized so exactly n fit"""
    tiers = [(0, .40, .02, .44), (.24, .70, .16, .72), (.52, 1.0, .30, 1.0)]
    inside = lambda x, y: any(a <= y / h <= c and abs(x - w / 2) <= w / 2 * (l + (r - l) * (y / h - a) / (c - a)) for a, c, l, r in tiers)
    lo, hi = 8, 40
    for _ in range(40):
        s = (lo + hi) / 2
        pts = [(x * s + (s / 2 if j % 2 else 0), j * s * .87) for j in range(int(h / s / .87) + 1) for x in range(int(w / s) + 1) if inside(x * s + (s / 2 if j % 2 else 0), j * s * .87)]
        if len(pts) > n: lo = s
        else: hi = s
    s = lo; pts = [(x * s + (s / 2 if j % 2 else 0), j * s * .87) for j in range(int(h / s / .87) + 1) for x in range(int(w / s) + 1) if inside(x * s + (s / 2 if j % 2 else 0), j * s * .87)]
    last = [p for p in pts if p[1] == pts[-1][1]]; pts = [p for p in pts if p[1] != last[0][1]]; last.sort(key=lambda p: abs(p[0] - w / 2)); pts += last[:n - len(pts)]  # trim the bottom row evenly
    assert len(pts) == n
    return pts, s


def s5():
    W, H = 760, 690; pts, s = tree(W, H, NOW["n"]); idx = list(range(len(pts))); rnd.shuffle(idx)
    q = NOW["by_price"]; lvl = {}; reds = []
    # red lights are spread out so none touch; the rest fall at random
    for i in idx:
        if len(reds) < q["trouble"] and all(math.dist(pts[i], pts[j]) > s * 1.8 for j in reds): reds.append(i)
    assert len(reds) == q["trouble"]
    for i in reds: lvl[i] = "trouble"
    rest = [i for i in idx if i not in lvl]
    for k, i in enumerate(rest): lvl[i] = "slipping" if k < q["slipping"] else "healthy"
    col = {"healthy": PINE, "slipping": GOLD, "trouble": "#FF5A52"}; rad = {"healthy": s * .36, "slipping": s * .44, "trouble": s * .5}
    g = f'<rect x="{W / 2 - 38}" y="{H + 4}" width="76" height="60" fill="#5B3D22"/>'
    for t in col:
        for i, (x, y) in enumerate(pts):
            if lvl[i] != t: continue
            if t == "trouble": g += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{s * .95:.1f}" fill="#FF5A52" opacity=".22"/>'
            g += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad[t]:.1f}" fill="{col[t]}"/>'
    g += f'<circle cx="{W / 2}" cy="-34" r="54" fill="{GOLD}" opacity=".18"/>' + star(W / 2, -34, 36)
    a, z = NOW["below98"]["2025-12-31"]["n"], NOW["below98"]["2026-09-30"]["n"]
    leg = "".join(f'<div><i style="background:{col[t]}"></i><b>{q[t]}</b><span>{l}</span></div>' for t, l in (("healthy", "healthy<br>(98 or more)"), ("slipping", "slipping<br>(95 to 98)"), ("trouble", "in trouble<br>(below 95)")))
    body = f"""<svg class="ov" width="1080" height="1350" viewBox="0 0 1080 1350">{snow(1080, 1110, 130, 11, (.12, .5), [(50, 60, 1020, 330), (60, 400, 300, 760), (790, 420, 1020, 610), (225, 310, 1040, 1110)])}
<path d="M0 1138 Q240 1102 540 1130 T1080 1122 L1080 1350 L0 1350 Z" fill="#E9F0F6"/><g transform="translate(228 384)">{g}</g></svg>
{spirit("present", "the ghost of<br>loans present")}
<h2 class="gh wh">{NOW['n']} loans on the tree<br>{q['trouble']} of them burn red</h2>
<p class="dek dk">Every light is one real loan, colored by its price on Sep 30, 2026</p>
<div class="leg">{leg}</div>
<div class="rise"><b>{a} → {z}</b><span>loans priced below 98, start of 2026 to now</span></div>
{short(f"3 in 4 are fine, but the shaky pile grew by a third")}"""
    assert round(4 * q["healthy"] / NOW["n"], 1) == 3.0 and .3 < z / a - 1 < .37
    return frame(5, body, "Performing loans of $1M or more at the public funds (BDCs) run by Ares, Blue Owl, BlackRock TCP, Oaktree and Kayne Anderson. Source: Sep 30, 2026 filings, SEC EDGAR", dark=True)


# ------------------------------------------------------------------ 6 candles
def candle(x, y, st):
    wax = {"back": "#FFFFFF", "still": "#FFFFFF", "bad": "#C2C9D1"}[st]
    g = f'<rect x="{x + 7}" y="{y + 18}" width="14" height="22" rx="2" fill="{wax}" stroke="{INK if st == "back" else "#AEB7C2"}" stroke-width="2"/>'
    if st == "back":
        g += f'<circle cx="{x + 14}" cy="{y + 9}" r="13" fill="{GOLD}" opacity=".3"/><path d="M{x + 14} {y - 3} C{x + 22} {y + 8} {x + 21} {y + 14} {x + 14} {y + 17} C{x + 7} {y + 14} {x + 6} {y + 8} {x + 14} {y - 3} Z" fill="{GOLD}"/>'
    elif st == "bad":
        g = f'<rect x="{x + 7}" y="{y + 18}" width="14" height="22" rx="2" fill="{RED}"/><path d="M{x + 14} {y + 15} q-5 -5 0 -9 q5 -4 0 -9" fill="none" stroke="#8A93A1" stroke-width="2.2" stroke-linecap="round"/>'
    else:
        g += f'<path d="M{x + 14} {y + 18} v-6" stroke="#8A93A1" stroke-width="2.4"/>'
    return g


def candles(o, cols=14):
    seq = ["back"] * o["back"] + ["still"] * o["still"] + ["bad"] * o["bad"]
    g = "".join(candle((i % cols) * 30, (i // cols) * 53 + 4, s) for i, s in enumerate(seq))
    return svg(cols * 30, math.ceil(len(seq) / cols) * 53 + 4, g)


def s6():
    hi, lo = ODDS["from95to98"], ODDS["below95"]
    assert round(10 * hi["back_rate"]) == 4 and round(1 / lo["back_rate"]) == 12 and 3 < lo["bad"] / lo["back"] < 4
    pan = lambda t, o, c: f"""<div class="cp {c}"><div class="cpt">{t}</div>
<div class="cpn"><b>{100 * o['back_rate']:.0f}%</b><span>recovered<br>({o['back']} of {o['n']})</span><b class="r">{100 * o['bad_rate']:.0f}%</b><span>went bad<br>({o['bad']} of {o['n']})</span></div>{candles(o)}</div>"""
    body = f"""<h2>A small slip: 4 in 10 recover<br>A big slip: 1 in 12</h2>
<p class="dek">Every loan priced below 98, and where it stood nine months later. One candle is one loan</p>
<div class="cps">{pan("Slipping: 95 to 98", hi, "")}{pan("In trouble: below 95", lo, "lo")}</div>
<div class="ck"><span>{svg(28, 42, candle(0, 2, "back"))}recovered</span><span>{svg(28, 42, candle(0, 2, "still"))}still shaky</span><span>{svg(28, 42, candle(0, 2, "bad"))}went bad</span></div>
{short("Below 95, going bad was 3 times as likely as recovering")}"""
    return frame(6, body, f"Two nine-month stretches: Dec 2024 to Sep 2025, Dec 2025 to Sep 2026. {ODDS['all']['gone']} loans that were repaid, sold or swapped are not shown. Went bad = non-accrual, or down 10+ points")


# ------------------------------------------------------------------ 7 the twelve
def s7():
    lo, hi = 70, 100; X = lambda v: (v - lo) / (hi - lo) * 500
    rows = ""
    for r in SAVED:
        x0, x1 = X(r["mark0"]), X(r["mark1"]); me = r["borrower"] == "Pelican Products"
        fill = "url(#cane2)" if r["restructured"] else "url(#cane)"
        g = f'<line x1="0" y1="23" x2="500" y2="23" stroke="{LINE}" stroke-width="2"/><line x1="{X(95):.0f}" y1="0" x2="{X(95):.0f}" y2="46" stroke="{MUTE}" stroke-width="2" stroke-dasharray="4 5"/>'
        g += f'<rect x="{x0:.0f}" y="13" width="{x1 - x0:.0f}" height="20" rx="10" fill="{fill}" stroke="{"#8A93A1" if r["restructured"] else RED}" stroke-width="2.5"/>'
        g += f'<text x="{x0 - 9:.0f}" y="30" text-anchor="end" class="cm">{r["mark0"]:.1f}</text>'
        rows += f"""<div class="tw"><span class="twn">{f'<i class="hlx">{r["borrower"]}</i>' if me else r["borrower"]}</span>
<span class="lc" style="background:{LCOL[r['lender']]}">{LSHORT[r['lender']]}</span>{svg(500, 46, g, style="overflow:visible")}<b>{r['mark1']:.1f}</b></div>"""
    defs = f'<svg width="0" height="0" style="position:absolute"><defs><pattern id="cane" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="22" height="22" fill="#fff"/><rect width="11" height="22" fill="{RED}"/></pattern><pattern id="cane2" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="22" height="22" fill="#fff"/><rect width="11" height="22" fill="#C2C9D1"/></pattern></defs></svg>'
    n = ODDS["below95"]["n"]; sp = next(r for r in SAVED if r["borrower"] == "Spanx")
    body = f"""{defs}<h2>The 12 loans of Christmas: the only ones back from below 95</h2>
<p class="dek">{len(SAVED)} out of {n}. Each candy cane is the climb: the price at the start on the left, nine months later on the right</p>
<div class="tws">{rows}</div>
<div class="twf"><div class="note t1">Pelican is from Torrance.<br>one for the home team</div>
<p><b>Spanx is gray for a reason.</b> Its lender, Oaktree, cut a ${sp['principal0']:.1f}M loan to ${sp['principal1']:.1f}M and took shares instead. Less debt, better price</p></div>
{short("Coming back from deep trouble happens. It's just rare")}"""
    return frame(7, body, f"{sum(r['from'] == '2024-12-31' for r in SAVED)} of the 12 are from the Dec 2024 to Sep 2025 window, {sum(r['from'] == '2025-12-31' for r in SAVED)} from Dec 2025 to Sep 2026. Dashed line = 95. Small tag = the lender. Price = fair value / principal. Source: SEC filings")


# ------------------------------------------------------------------ 8 yet to come
def gift(x, y, c, r, sz=36):
    m = x + sz / 2
    return (f'<rect x="{x}" y="{y + 8}" width="{sz}" height="{sz - 8}" rx="3" fill="{c}"/><rect x="{m - 3}" y="{y + 8}" width="6" height="{sz - 8}" fill="{r}"/>'
            f'<path d="M{m} {y + 8} C{m - 14} {y - 5} {m - 15} {y + 8} {m} {y + 8} C{m + 14} {y - 5} {m + 15} {y + 8} {m} {y + 8}" fill="none" stroke="{r if r != "#fff" else c}" stroke-width="3"/>')


def s8():
    E = CALL["expected"]; bk, bd = round(E["back"]), round(E["bad"]); n = CALL["n"]; cols = 21
    g = ""
    for i in range(n):
        c, r = (PINE, GOLD) if i < bk else ((RED, "#fff") if i < bk + bd else ("#D5DAE0", "#AEB7C2"))
        g += gift((i % cols) * 44.6, (i // cols) * 50 + 6, c, r)
    tl = [("Late Feb 2027", "Year-end reports: a first peek"), ("Aug 2027", "June reports: open every box")]
    body = f"""{spirit("yet", "the ghost of loans<br>yet to come")}
<h2 class="gh">My guess for June 2027:<br>{bk} saved, {bd} gone bad</h2>
<p class="dek">{n} loans are priced below 98 today. If they behave like the last two years' did, this is what's in the boxes</p>
<div class="gf">{svg(int(cols * 44.6), math.ceil(n / cols) * 50 + 6, g)}</div>
<div class="gk"><div><b style="color:{PINE}">{bk}</b><span>recover<br>(back to 98+)</span></div><div><b style="color:{RED}">{bd}</b><span>go bad</span></div>
<div><b style="color:{SUB}">{n - bk - bd}</b><span>still shaky,<br>repaid or sold</span></div></div>
<div class="tl2"><div class="tp on"><i></i><b>Today</b><span>{CALL['from95to98']} slipping, {CALL['below95']} in trouble</span></div>{"".join(f'<div class="tp"><i></i><b>{a}</b><span>{t}</span></div>' for a, t in tl)}</div>
{short("About as many rescues as failures. I'll check in August")}"""
    return frame(8, body, "Past recovery and failure rates for each price group, applied to today's loans. An average, not a view on any company. Last week's call (about 12 of 41 go bad) still stands")


# ------------------------------------------------------------------ 9 close
def s9():
    eps = [("01", "LA runs more credit than you think"), ("02", "Inside Ares Capital's loan book"), ("03", "Same loan, different price"),
           ("04", "The mark moves last"), ("05", "The watch list"), ("06", "A credit carol")]
    series = "".join(f'<div class="ep {"now" if k == "06" else ""}"><span>{k}</span>{t}</div>' for k, t in eps)
    art = palm(872, 1192, 240, -14, 4) + palm(990, 1172, 180, 8, 6) + '<path d="M0 1212 Q240 1186 540 1206 T1080 1150 L1080 1350 L0 1350 Z" fill="#E9F0F6"/>' + snow(1080, 1160, 150, 21, (.12, .5), [(50, 60, 1020, 860), (50, 960, 690, 1160)])
    body = f"""<svg class="ov" width="1080" height="1350" viewBox="0 0 1080 1350">{art}</svg>
<div class="cl-top"><img class="cl-logo" src="{LOGO}"><div><div class="cl-h">How I ran it</div>
<p class="cl-p">Five public lenders (called BDCs) must list every loan and its price in their SEC filings. I followed the same loans through four reports, from Dec 2024 to Sep 2026. I found the 95 line in this data, so treat it as a clue, not a law. The 12 recoveries were checked line by line against the filings. Nothing here is investment advice</p></div></div>
<div class="series">{series}</div>
<div class="cl-ask">Which loan gets saved in 2027?<br><span class="g">Name one in the comments</span></div>
<div class="cl-gh">Every loan, with the code: <b>github.com/prateekshendre/la-credit-files</b></div>
<div class="cl-f">Follow for one LA credit file every Tuesday</div>
<div class="note n8">merry Christmas from LA Credit Files.<br>next file: Dec 29, the year in five charts</div>"""
    return frame(9, body, "LA Credit Files · Episode 06 · A credit carol · Prateek Shendre", dark=True)


# ------------------------------------------------------------------ css
def ff(fam, file, w, style="normal"):
    return f"@font-face{{font-family:'{fam}';src:url('fonts/{file}') format('woff2');font-weight:{w};font-style:{style}}}"


CSS = "".join([ff("Plex", "ibm-plex-sans-latin-400-normal.woff2", 400), ff("Plex", "ibm-plex-sans-latin-400-italic.woff2", 400, "italic"),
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
h2 {{ font-weight: 700; font-size: 58px; line-height: 1.06; letter-spacing: -.02em; max-width: 936px; }}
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


.s.dark footer {{ border-color: #C3CFDA; color: #55677A; }} .s.dark footer .pg {{ color: {INK}; }}
.gc {{ font-family: Mono; font-weight: 600; font-size: 25px; fill: {INK}; }}
.gh {{ padding-right: 200px; font-size: 54px; }} .gh + .dek {{ max-width: 730px; }} .gh.wh {{ color: #fff; }} .dek.dk {{ color: #B9C6D3; font-size: 25px; }}
.spirit {{ position: absolute; right: 62px; top: 58px; width: 200px; text-align: center; }}
.spirit span {{ display: block; font-family: Pen; font-weight: 700; font-size: 23px; line-height: 1.05; color: {RED}; margin-top: -14px; transform: rotate(-3deg); }}
.dark .spirit span {{ color: {GOLD}; }} .spirit svg {{ width: 108px; height: 180px; }}
.lc {{ color: #fff; font-size: 15.5px; font-weight: 600; border-radius: 5px; padding: 3px 8px; text-align: center; white-space: nowrap; }}
.hlx {{ font-style: normal; background: linear-gradient(transparent 12%, {HL} 12%, {HL} 92%, transparent 92%); padding: 0 6px; margin-left: -6px; }}
.hl {{ background: linear-gradient(transparent 14%, {HL} 14%, {HL} 90%, transparent 90%); padding: 0 4px; }}

.short {{ position: absolute; left: 72px; right: 72px; display: flex; align-items: center; gap: 20px; }}
.short i {{ font-family: Pen; font-weight: 700; font-style: normal; font-size: 30px; color: {RED}; white-space: nowrap; transform: rotate(-4deg); }}
.short p {{ font-weight: 600; font-size: 27px; line-height: 1.3; color: {INK}; background: {HL}; padding: 9px 18px 10px; }}
/* guide */
.zw {{ position: relative; margin-top: 34px; height: 770px; }} svg.zc {{ position: absolute; left: 0; top: 0; }}
.z {{ position: absolute; left: 150px; right: 0; display: grid; grid-template-columns: 206px minmax(0, 1fr) 118px; gap: 14px; align-items: center; padding: 0 26px 0 28px; border-radius: 6px; }}
.zr {{ font-family: Mono; font-weight: 600; font-size: 33px; white-space: nowrap; }}
.zt b {{ display: block; font-size: 38px; letter-spacing: -.01em; }} .zt span {{ display: block; font-size: 22px; line-height: 1.3; color: {SUB}; margin-top: 4px; }}
.zt em {{ display: inline-block; font-style: normal; font-weight: 600; font-size: 21.5px; color: #fff; padding: 5px 12px 6px; border-radius: 5px; margin-top: 14px; white-space: nowrap; }}
.zn {{ text-align: right; }} .zn b {{ font-family: Mono; font-weight: 600; font-size: 48px; }} .zn span {{ display: block; font-size: 19px; color: {SUB}; }}

/* 1 */
.cv-head {{ position: relative; display: flex; align-items: center; gap: 18px; }}
.cv-logo {{ width: 74px; height: 74px; border-radius: 8px; }} .cv-ep {{ font-family: Mono; font-weight: 600; font-size: 24px; color: {GOLD}; }}
h1.cv {{ position: relative; font-weight: 700; font-size: 122px; line-height: .98; letter-spacing: -.035em; color: #fff; margin-top: 22px; }}
h1.cv .g {{ font-size: 54px; line-height: 1.1; letter-spacing: -.02em; display: inline-block; margin-top: 16px; }}
.cv-lab span {{ position: absolute; top: 1070px; width: 240px; text-align: center; font-family: Pen; font-weight: 700; font-size: 38px; color: #fff; text-shadow: 0 0 14px #0D1B2A, 0 0 8px #0D1B2A, 0 0 4px #0D1B2A; }}

/* 2 */
.gq span {{ max-width: 190px; }}
.bk2 {{ display: grid; grid-template-columns: 640px 1fr; margin-top: 30px; }}
.book {{ background: #FBF5E6; border: 1px solid #E4D9BC; border-left: 14px solid #7A2E2E; box-shadow: 0 10px 26px rgba(20,32,46,.14); padding: 28px 38px 30px 36px; font-family: 'Serif'; color: #2B2419; transform: rotate(-.6deg); }}
.bk-t {{ font-size: 17px; font-weight: 600; text-align: center; color: #7A6B4C; margin-bottom: 18px; }}
.book p {{ font-size: 30px; line-height: 1.5; margin-top: 20px; }} .book p.bk-s {{ font-family: Plex; font-style: italic; font-size: 20px; color: #7A6B4C; margin-top: 0; }}
.bkn {{ position: relative; }} .bkn .note {{ left: 34px; font-size: 27px; transform: rotate(-2deg); white-space: nowrap; }}
.b1 {{ top: 134px; }} .b2 {{ top: 250px; }} .b3 {{ top: 366px; }} .b4 {{ top: 526px; }}
svg.bka {{ position: absolute; left: 0; top: 0; overflow: visible; }}
.gqs {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; margin-top: 44px; border-top: 2px solid {INK}; padding-top: 22px; }}
.gq {{ display: flex; gap: 8px; align-items: center; }} .gq svg {{ flex: none; }}
.gq b {{ font-size: 27px; display: block; }} .gq span {{ font-size: 21px; line-height: 1.3; color: {SUB}; display: block; margin-top: 4px; }}

/* 3 */
.skw {{ position: relative; margin-top: 34px; height: 656px; padding-left: 96px; }}
.skt {{ position: absolute; left: 0; top: 292px; font-family: Mono; font-weight: 600; font-size: 25px; line-height: 1.2; }}
.sk {{ position: absolute; left: 584px; transform: translateY(-50%); display: flex; align-items: center; gap: 18px; }}
.sk b {{ font-family: Mono; font-weight: 600; font-size: 62px; width: 82px; }} .sk strong {{ display: block; font-size: 27px; }} .sk span {{ display: block; font-size: 19.5px; line-height: 1.25; color: {SUB}; max-width: 240px; }}
.rel {{ margin-top: 12px; border-top: 1px solid {LINE}; padding-top: 16px; font-size: 22.5px; color: {SUB}; }} .rel b {{ color: {INK}; }} .rel svg {{ margin-top: 12px; display: block; }}
.relk {{ display: flex; gap: 34px; margin-top: 10px; font-size: 20.5px; color: {INK}; }} .relk i {{ display: inline-block; width: 15px; height: 15px; border-radius: 3px; margin-right: 9px; }}

/* 4 */
.leg {{ position: absolute; left: 72px; top: 440px; }}
.leg div {{ display: grid; grid-template-columns: 24px auto; column-gap: 10px; align-items: center; margin-bottom: 14px; }}
.leg i {{ width: 19px; height: 19px; border-radius: 50%; }} .leg b {{ font-family: Mono; font-weight: 600; font-size: 34px; color: #fff; }} .leg span {{ grid-column: 2; font-size: 19px; line-height: 1.25; color: #B9C6D3; margin-top: -4px; }}
.rise {{ position: absolute; right: 72px; top: 452px; width: 210px; text-align: right; }} .rise b {{ font-family: Mono; font-weight: 600; font-size: 33px; color: {GOLD}; white-space: nowrap; }} .rise span {{ display: block; font-size: 19px; line-height: 1.3; color: #B9C6D3; margin-top: 4px; }}

/* 5 */
.cps {{ display: grid; grid-template-columns: 1fr 1fr; gap: 26px; margin-top: 30px; }}
.cp {{ background: {PAPER}; border-radius: 10px; padding: 20px 14px 14px 18px; min-width: 0; }} .cp.lo {{ background: #FDF3F1; }}
.cpt {{ font-weight: 700; font-size: 27px; }}
.cpn {{ display: grid; grid-template-columns: auto 1fr auto 1fr; gap: 9px; align-items: center; margin: 8px 0 14px; }}
.cpn b {{ font-family: Mono; font-weight: 600; font-size: 45px; color: {PINE}; }} .cpn b.r {{ color: {RED}; font-size: 30px; }} .cpn span {{ font-size: 17px; line-height: 1.2; color: {SUB}; }}
.ck {{ display: flex; gap: 22px; margin-top: 18px; font-size: 20px; color: {SUB}; }} .ck span {{ display: flex; align-items: center; gap: 6px; }}
.n5 {{ right: 74px; top: 1098px; font-size: 27px; text-align: right; }}

/* 6 */
.tws {{ margin-top: 20px; }}
.tw {{ display: grid; grid-template-columns: 256px 88px 500px 1fr; gap: 10px; align-items: center; border-bottom: 1px solid {LINE}; padding: 5px 0; }}
.twn {{ font-weight: 600; font-size: 22px; white-space: nowrap; }} .tw > b {{ font-family: Mono; font-weight: 600; font-size: 22px; text-align: right; }}
.cm {{ font-family: Mono; font-weight: 600; font-size: 20px; fill: {SUB}; }}
.twf {{ display: grid; grid-template-columns: 1fr 490px; gap: 10px; margin-top: 24px; }} .twf p {{ font-size: 20px; line-height: 1.4; color: {SUB}; }} .twf p b {{ color: {INK}; }}
.t1 {{ position: relative; font-size: 29px; transform: rotate(-2deg); padding: 8px 0 0 6px; }}

/* 7 */
.gf {{ margin-top: 28px; }}
.gk {{ display: flex; gap: 48px; margin-top: 24px; }} .gk div {{ display: flex; gap: 14px; align-items: center; }} .gk b {{ font-family: Mono; font-weight: 600; font-size: 56px; }} .gk span {{ font-size: 20px; line-height: 1.25; color: {SUB}; }}
.tl2 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; margin-top: 44px; position: relative; max-width: 936px; }}
.tl2:before {{ content: ""; position: absolute; left: 12px; right: 12px; top: 11px; height: 3px; background: {LINE}; }}
.tp {{ position: relative; padding-top: 34px; }} .tp i {{ position: absolute; top: 0; left: 0; width: 25px; height: 25px; border-radius: 50%; background: #fff; border: 4px solid {MUTE}; }}
.tp.on i {{ background: {RED}; border-color: {RED}; }} .tp b {{ display: block; font-family: Mono; font-weight: 600; font-size: 24px; }} .tp span {{ font-size: 19px; color: {SUB}; }}
.n7 {{ right: 74px; top: 1158px; font-size: 29px; text-align: right; }}

/* 10 close */
.cl-top {{ display: grid; grid-template-columns: 150px 1fr; gap: 30px; }}
.cl-logo {{ width: 150px; height: 150px; border-radius: 10px; }}
.cl-h {{ font-weight: 700; font-size: 44px; color: #fff; }}
.cl-p {{ font-size: 21.5px; line-height: 1.45; color: #B9C6D3; margin-top: 12px; }}
.series {{ margin-top: 64px; border-top: 1px solid #24384D; padding-top: 18px; }}
.ep {{ font-size: 31px; color: #9FB0C1; line-height: 1.8; }}
.ep span {{ font-family: Mono; font-weight: 600; color: #6F8296; display: inline-block; width: 56px; }}
.ep.now {{ color: #fff; font-weight: 600; }} .ep.now span {{ color: {GOLD}; }}
.cl-ask {{ font-weight: 700; font-size: 60px; line-height: 1.08; color: #fff; margin-top: 80px; letter-spacing: -.02em; }}
.cl-gh {{ font-size: 25px; color: #B9C6D3; margin-top: 34px; }} .cl-gh b {{ color: #fff; font-family: Mono; font-weight: 500; }}
.cl-f {{ display: inline-block; margin-top: 40px; background: {GOLD}; color: {NAVY}; font-weight: 700; font-size: 24px; padding: 12px 20px; border-radius: 8px; }}

.cl-top, .series, .cl-ask, .cl-gh, .cl-f {{ position: relative; }} .cl-f {{ position: absolute; left: 72px; top: 984px; margin: 0; }}
.cl-p {{ font-size: 20.5px; }} .series {{ margin-top: 36px; }} .ep {{ line-height: 1.62; font-size: 29px; }} .cl-ask {{ margin-top: 40px; font-size: 56px; }} .cl-gh {{ margin-top: 24px; }}
.n8 {{ left: 78px; top: 1082px; font-size: 27px; transform: rotate(-1.5deg); }}
"""

SLIDES = [s1, s2, s3, s4, s5, s6, s7, s8, s9]


def main():
    html = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>" + "".join(f() for f in SLIDES) + "</body></html>"
    assert "—" not in html, "em dash found"
    path = os.path.join(HERE, "e06_carousel.html")
    open(path, "w").write(html)
    for f in os.listdir(OUT):
        if f.startswith("e06_slide"): os.remove(os.path.join(OUT, f))
    with sync_playwright() as p:
        br = p.chromium.launch()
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
            s.screenshot(path=os.path.join(OUT, f"e06_slide{i}.png"))
        # LinkedIn's converter misdraws soft gradients in vector PDFs, so each page is one flat 2x image
        import io
        from PIL import Image
        hd = br.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
        hd.goto("file://" + path); hd.wait_for_timeout(800); hd.evaluate("document.fonts.ready")
        ims = [Image.open(io.BytesIO(e.screenshot())).convert("RGB") for e in hd.query_selector_all("section.s")]
        ims[0].save(os.path.join(OUT, "LA_Credit_Files_E06.pdf"), save_all=True, append_images=ims[1:], resolution=192, quality=95, subsampling=0, title="Scrooge was a private lender | LA Credit Files 06", author="Prateek Shendre")
        br.close()
    print("built", len(SLIDES), "slides")


if __name__ == "__main__":
    main()

