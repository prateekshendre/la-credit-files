"""LA Credit Files, Episode 05: The watch list
Builds a 1080x1350 LinkedIn carousel (one PNG per slide + one PDF) from e05/data/watchlist.json.
House style from Episode 05 on: the LA Credit Files page logo (brand/logo.png), its navy and gold,
IBM Plex Sans / Mono / Serif, and pen notes in Kalam.
Usage (from repo root):  python3 e05/src/watchlist.py && python3 e05/build.py
"""
import json, os, base64, math, random
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
W = json.load(open(os.path.join(HERE, "data", "watchlist.json")))
LOGO = "data:image/png;base64," + base64.b64encode(open(os.path.join(ROOT, "brand", "logo.png"), "rb").read()).decode()
N = 10
WL, BT, ROWS, EX, FN = W["watch"], W["backtest"], W["rows"], W["example"], W["funnel"]

# ------------------------------------------------------------------ palette (from the page logo)
NAVY, NAVY2, GOLD = "#0D1B2A", "#16283B", "#F2B33D"
INK, SUB, MUTE, LINE, PAPER = "#14202E", "#4A5566", "#8A93A1", "#E3E6EA", "#F4F5F7"
RED, REDSOFT, HL = "#D64545", "#FBE3E1", "#FFE58A"
LCOL = {"ARCC": "#0D1B2A", "OBDC": "#3A6EA5", "TCPC": "#7A8696", "OCSL": "#2F8F6B", "KBDC": "#B07A1E"}
LSHORT = {x["lender"]: x["short"] for x in W["lenders"]}
SRC = ("Source: Sep 30, 2026 schedules of investments in the Forms 10-Q and 10-K of Ares Capital, Blue Owl Capital Corp, "
       "BlackRock TCP Capital, Oaktree Specialty Lending and Kayne Anderson BDC, SEC EDGAR")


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


def frame(i, body, src=SRC, dark=False):
    cls = "s dark" if dark else "s"
    return f"""<section class="{cls}">
{body}
<footer><img class="flogo" src="{LOGO}"><div class="src">{src}</div><div class="pg">{i}/{N}</div></footer>
</section>"""


# ------------------------------------------------------------------ 1 cover
def s1():
    names = [r for r in ROWS[:7]]
    rows = ""
    for k, r in enumerate(names, 1):
        nm = r["borrower"].split(" (")[0]
        rows += (f'<div class="fr"><span class="fk">{k:02d}</span><span class="fn">{nm}</span>'
                 f'<span class="fl">{LSHORT[r["lender"]]}</span><span class="fm"><i class="hlx">{r["mark"]:.1f}</i></span></div>')
    body = f"""<div class="cv-head">
 <img class="cv-logo" src="{LOGO}">
 <div class="cv-ep">Episode 05</div>
</div>
<h1 class="cv">41 private loans<br>are still paying<br><span class="g">Every sign says watch them</span></h1>
<div class="folder">
 <div class="tab">WATCH LIST · SEP 30, 2026</div>
 <div class="sheet">
  <div class="sh-top"><span>Borrower</span><span>Lender</span><span>Mark</span></div>
  {rows}
  <div class="more">+ 34 more inside</div>
  <div class="stamp">ALL 3<br>SIGNS</div>
 </div>
</div>
<div class="cv-foot"><b>$2.5B</b> · 38 companies · Ares, Blue Owl, BlackRock, Oaktree, Kayne Anderson</div>
<div class="note n-cover">is your borrower on it? swipe →</div>"""
    return frame(1, body, src="LA Credit Files · public SEC filings, read line by line · not investment advice", dark=True)


# ------------------------------------------------------------------ 2 what a sign looks like
def s2():
    d, s = EX["dec_2025"], EX["sep_2026"]
    ring = '<svg class="ring" viewBox="0 0 100 40" preserveAspectRatio="none"><path vector-effect="non-scaling-stroke" d="M8 22 C6 8 40 3 62 4 C88 5 97 14 95 24 C93 35 60 38 40 37 C16 36 3 30 10 16 C14 9 24 6 34 5" fill="none" stroke="#D64545" stroke-width="4" stroke-linecap="round"/></svg>'
    tbl = f"""<div class="ex2"><div class="edgar">
 <div class="eg-t">CONSOLIDATED SCHEDULE OF INVESTMENTS - USD ($) $ in Millions</div>
 <table>
  <tr class="eg-h"><td></td><td>Sep. 30, 2026</td><td>Dec. 31, 2025</td></tr>
  <tr class="eg-ax"><td colspan="3">Huskies Parent, Inc., GI Insurity Parent LLC and GI Insurity TopCo LP | Senior subordinated loan</td></tr>
  <tr><td>Principal</td><td class="n"><span class="hl">{s['principal']}</span></td><td class="n">{d['principal']}</td></tr>
  <tr><td>Amortized Cost</td><td class="n"><span class="hl">{s['cost']}</span></td><td class="n">{d['cost']}</td></tr>
  <tr><td>Fair Value</td><td class="n"><span class="hl circ">$ {s['fair_value']}{ring}</span></td><td class="n">$ {d['fair_value']}</td></tr>
  <tr><td>Coupon, PIK</td><td class="n"><span class="hl">10.00%</span></td><td class="n">10.00%</td></tr>
 </table>
</div>
<div class="exn">
 <div class="note x1">owed went up<br>$10.3M. none of it<br>paid in cash</div>
 <div class="note x2">80 cents on<br>the dollar</div>
 <div class="note x3">interest paid<br>in more debt</div>
 {svg(250, 330, arrow(40, 62, -2, 72, RED, 10) + arrow(40, 186, -2, 176, RED, -8) + arrow(40, 262, -2, 266, RED, 6), "exa")}
</div></div>"""
    # mini chart: owed vs worth
    Wc, Hc = 410, 320; lo, hi = 100, 150
    Y = lambda v: 30 + (hi - v) / (hi - lo) * (Hc - 80)
    x0, x1 = 110, 300
    g = f'<line x1="{x0}" y1="{Hc - 40}" x2="{x1}" y2="{Hc - 40}" stroke="{LINE}" stroke-width="2"/>'
    g += f'<line x1="{x0}" y1="{Y(d["principal"]):.0f}" x2="{x1}" y2="{Y(s["principal"]):.0f}" stroke="{INK}" stroke-width="5"/>'
    g += f'<line x1="{x0}" y1="{Y(d["fair_value"]):.0f}" x2="{x1}" y2="{Y(s["fair_value"]):.0f}" stroke="{RED}" stroke-width="5"/>'
    for x, v, c in [(x0, d["principal"], INK), (x1, s["principal"], INK), (x0, d["fair_value"], RED), (x1, s["fair_value"], RED)]:
        g += f'<circle cx="{x}" cy="{Y(v):.0f}" r="8" fill="{c}"/>'
        g += f'<text x="{x + (-14 if x == x0 else 14)}" y="{Y(v) + 8:.0f}" text-anchor="{"end" if x == x0 else "start"}" class="mc" fill="{c}">{v}</text>'
    g += f'<text x="{x0}" y="{Hc - 8}" text-anchor="middle" class="mx">Dec 2025</text><text x="{x1}" y="{Hc - 8}" text-anchor="middle" class="mx">Sep 2026</text>'
    g += f'<text x="{(x0 + x1) / 2:.0f}" y="{Y(141) :.0f}" text-anchor="middle" class="ml">owed</text>'
    g += f'<text x="{(x0 + x1) / 2:.0f}" y="{Y(116.5):.0f}" text-anchor="middle" class="ml" fill="{RED}">worth</text>'
    chart = svg(Wc, Hc, g)
    signs = f"""<div class="signs">
 <div class="sg"><span class="sn">1</span><div><b>Marked below 98</b><p>Worth {s['fair_value']} on {s['principal']} owed: <b>{100 * s['fair_value'] / s['principal']:.0f} cents</b> on the dollar</p></div></div>
 <div class="sg"><span class="sn">2</span><div><b>Pays interest in kind</b><p>10% PIK: interest is added to the loan instead of paid in cash</p></div></div>
 <div class="sg"><span class="sn">3</span><div><b>3%+ below cost</b><p>Fair value {100 * (1 - s['fair_value'] / s['cost']):.0f}% under its cost on Ares's books</p></div></div>
</div>"""
    body = f"""<h2>Here's what a warning sign looks like in a 10-Q</h2>
<p class="dek">One real line from Ares Capital's filing: Insurity, an insurance software company, owes Ares a subordinated loan</p>
{tbl}
<div class="row2">{signs}<div class="mini">{chart}<div class="note n-mini">the IOU grows, the value shrinks</div></div></div>
"""
    src = "Source: " + EX["source"] + ". Rows copied from the filing; highlights and notes mine"
    return frame(2, body, src)


# ------------------------------------------------------------------ 3 the odds
def waffle(k, n=100, cols=10, size=26, gap=6, on=RED, off="#DDE1E6"):
    g = ""
    for i in range(n):
        x = (i % cols) * (size + gap); y = (i // cols) * (size + gap)
        g += f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="5" fill="{on if i < k else off}"/>'
    w = cols * (size + gap) - gap; h = math.ceil(n / cols) * (size + gap) - gap
    return svg(w, h, g)


def s3():
    sc = BT["score"]
    big = [(0, "No signs"), (3, "All three signs")]
    cards = ""
    for t, lab in big:
        s = sc[t]; k = round(100 * s["rate"])
        cards += f"""<div class="wcard {'hot' if t == 3 else ''}"><div class="wl">{lab}</div>{waffle(k)}
<div class="wn"><b>{k} in 100</b><span>went bad within nine months ({s['bad']} of {s['n']})</span></div></div>"""
    mid = "".join(f'<div class="ms"><b>{round(100 * sc[t]["rate"])} in 100</b><span>{t} sign{"s" if t > 1 else ""}</span></div>' for t in (1, 2))
    body = f"""<h2>Three signs turn 1 in 100 into almost 1 in 3</h2>
<p class="dek">Episode 04 back test: I froze five BDC loan books at Dec 2024 and Dec 2025 and checked every loan nine months later</p>
<div class="wpair">{cards}</div>
<div class="mids"><span class="mlab">In between</span>{mid}<span class="mlab2">Each box = 1 loan in 100</span></div>
<div class="note n-odds">same rules, no tuning.<br>now run them on today's books</div>"""
    src = "Went bad = put on non-accrual or marked down 10+ points within nine months. 1,540 loan positions, 81 went bad. Data: github.com/prateekshendre/la-credit-files"
    return frame(3, body, src)


# ------------------------------------------------------------------ 4 the funnel
def s4():
    steps = [("Performing loans at the five lenders", FN["performing"], "#C9D0D8"),
             ("Show at least one sign", FN["one_plus"], "#E7B9B4"),
             ("Show two or more", FN["two_plus"], "#E07F75"),
             ("Show all three", FN["three"], RED)]
    mx = FN["performing"]
    rows = ""
    for k, (lab, v, c) in enumerate(steps):
        w = max(4, v / mx * 100)
        rows += f"""<div class="fu"><div class="fu-l"><b>{b(v)}</b><span>{lab}</span></div><div class="fu-b"><i style="width:{w:.1f}%;background:{c}"></i></div></div>"""
    sq = ""
    S = 560
    for k, (lab, v, c) in enumerate(steps):
        side = S * math.sqrt(v / mx)
        sq += f'<rect x="{S - side:.1f}" y="{S - side:.1f}" width="{side:.1f}" height="{side:.1f}" fill="{c}" stroke="#fff" stroke-width="3"/>'
    sq += f'<text x="{S - 14}" y="{S - 16}" text-anchor="end" class="sqt">41 loans</text>'
    body = f"""<h2>Of $36.3B still paying, $2.5B shows every sign</h2>
<p class="dek">Same five lenders, Sep 30, 2026: {W['performing_positions']} loan positions that are not on non-accrual, sorted by how many signs each one shows</p>
<div class="fun2"><div class="fu-list">{rows}</div><div class="sq">{svg(S, S, sq)}</div></div>
<div class="callnote">Area of each square = principal. Loans marked below 98 alone: {b(W['below98_principal'])}, up from $6.7B at the start of the year</div>
<div class="note n-fun">this is the list ↓</div>"""
    return frame(4, body, src=SRC + ". Debt principal, $")


# ------------------------------------------------------------------ 5-6 the list
def table(rows, start):
    mxp = max(r["principal"] for r in ROWS)
    tr = ""
    for k, r in enumerate(rows, start):
        sw = '<i class="sw">software</i>' if r["software"] else ""
        bw = max(2, r["principal"] / mxp * 100)
        mpos = (r["mark"] - 60) / 40 * 100
        tr += f"""<div class="lr"><span class="lk">{k}</span><span class="ln2">{r['borrower'].split(' (')[0]}{sw}</span>
<span class="lc" style="background:{LCOL[r['lender']]}">{LSHORT[r['lender']]}</span>
<span class="lp"><i style="width:{bw:.1f}%"></i><em>{r['principal']:,.1f}</em></span>
<span class="lm"><span class="trk"><i class="tr"></i><i class="l98"></i><i class="dot" style="left:{mpos:.1f}%"></i></span><em>{r['mark']:.1f}</em></span></div>"""
    head = """<div class="lh"><span></span><span>Borrower</span><span>Lender</span><span>Principal, $M</span><span>Mark (60 to 100, line at 98)</span></div>"""
    return f'<div class="lt">{head}{tr}</div>'


def s5():
    body = f"""<h2 class="t2">The watch list, 1 to 20</h2>
{table(ROWS[:20], 1)}
<div class="note n-list">the biggest ones are<br>mostly Ares</div>"""
    return frame(5, body, src="Mark = fair value / principal of the lender's debt in that company. Every loan here also pays some PIK and sits 3%+ below cost. " + SRC)


def s6():
    body = f"""<h2 class="t2">The watch list, 21 to {len(ROWS)}</h2>
{table(ROWS[20:], 21)}"""
    return frame(6, body, src="Full list with fair value, cost and PIK share for every loan: e05/data/watchlist.json on GitHub. " + SRC)


# ------------------------------------------------------------------ 7 lenders
def s7():
    L = W["lenders"]; mx = max(x["share"] for x in L)
    bars = ""
    for x in L:
        bars += f"""<div class="lb"><span class="lbn"><b>{x['short']}</b><em>{x['n']} loans · {b(x['par'])}</em></span>
<span class="lbb"><i style="width:{x['share'] / mx * 100:.1f}%;background:{LCOL[x['lender']]}"></i><em>{100 * x['share']:.1f}%</em></span></div>"""
    g = BT["by_lender_group"]
    wa = waffle(g["ARCC"]["bad"], n=g["ARCC"]["n"], cols=7, size=40, gap=9, on=RED)
    wo = waffle(g["others"]["bad"], n=g["others"]["n"], cols=6, size=40, gap=9, on=RED)
    body = f"""<h2>Ares holds most of the list. Its signs mean less</h2>
<p class="dek">Share of each lender's performing loans that shows all three signs</p>
<div class="lbs">{bars}</div>
<div class="cmp">
 <div><div class="cmh">Ares loans with all 3 signs</div>{wa}<p><b>{g['ARCC']['bad']} of {g['ARCC']['n']}</b> went bad in the back test</p></div>
 <div class="vs">vs</div>
 <div><div class="cmh">The other four lenders</div>{wo}<p><b>{g['others']['bad']} of {g['others']['n']}</b> went bad</p></div>
</div>
<div class="note n-ares">my guess: Ares writes PIK in<br>at the start of more deals,<br>so the signs fire more often</div>"""
    src = "Back test from Episode 04: loans with all three signs at Dec 31, 2024 or Dec 31, 2025, checked nine months later. BlackRock TCP's book is small after its Aug 2026 loan sale. " + SRC
    return frame(7, body, src)


# ------------------------------------------------------------------ 8 software and shared names
def s8():
    S = W["software"]; tot = WL["principal"]; sw = S["principal"]
    # donut
    R, r0 = 150, 92; cx = cy = 165
    a = sw / tot * 2 * math.pi
    def arc(a0, a1, col):
        x0, y0 = cx + R * math.sin(a0), cy - R * math.cos(a0); x1, y1 = cx + R * math.sin(a1), cy - R * math.cos(a1)
        xi1, yi1 = cx + r0 * math.sin(a1), cy - r0 * math.cos(a1); xi0, yi0 = cx + r0 * math.sin(a0), cy - r0 * math.cos(a0)
        lg = 1 if a1 - a0 > math.pi else 0
        return f'<path d="M{x0:.1f} {y0:.1f} A{R} {R} 0 {lg} 1 {x1:.1f} {y1:.1f} L{xi1:.1f} {yi1:.1f} A{r0} {r0} 0 {lg} 0 {xi0:.1f} {yi0:.1f} Z" fill="{col}"/>'
    dn = arc(0, a, RED) + arc(a, 2 * math.pi - 0.0001, "#C9D0D8")
    dn += f'<text x="{cx}" y="{cy - 2}" text-anchor="middle" class="dnb">{100 * sw / tot:.0f}%</text><text x="{cx}" y="{cy + 30}" text-anchor="middle" class="dns">software</text>'
    donut = svg(330, 330, dn)
    # network of shared names
    lend = {"ARCC": (110, 250), "OBDC": (560, 110), "OCSL": (560, 390)}
    cos = [("PowerSchool", (330, 70), [("ARCC", 95.0), ("OBDC", 95.6)]),
           ("PDI TA", (330, 250), [("ARCC", 93.0), ("OBDC", 94.2)]),
           ("Optimizely", (330, 430), [("ARCC", 94.3), ("OCSL", 94.8)])]
    g = ""
    for nm, (x, y), links in cos:
        for l, m in links:
            lx, ly = lend[l]
            g += f'<line x1="{x}" y1="{y}" x2="{lx}" y2="{ly}" stroke="#B9C1CB" stroke-width="3"/>'
            tx, ty = x + (lx - x) * 0.55, y + (ly - y) * 0.55
            g += f'<rect x="{tx - 34:.0f}" y="{ty - 20:.0f}" width="68" height="34" rx="8" fill="#fff" stroke="{LINE}"/><text x="{tx:.0f}" y="{ty + 6:.0f}" text-anchor="middle" class="nm">{m}</text>'
    for l, (x, y) in lend.items():
        g += f'<circle cx="{x}" cy="{y}" r="52" fill="{LCOL[l]}"/><text x="{x}" y="{y + 8}" text-anchor="middle" class="nl">{LSHORT[l]}</text>'
    for nm, (x, y), _ in cos:
        g += f'<rect x="{x - 92}" y="{y - 26}" width="184" height="52" rx="26" fill="{REDSOFT}" stroke="{RED}" stroke-width="2.5"/><text x="{x}" y="{y + 8}" text-anchor="middle" class="nc">{nm}</text>'
    net = svg(640, 490, g)
    swn = sorted({r["borrower"].split(" (")[0] for r in ROWS if r["software"]})
    chips = "".join(f"<span>{n}</span>" for n in swn)
    body = f"""<h2>A third of the money is software, and three names show up twice</h2>
<div class="sw2">
 <div class="dnw">{donut}<p><b>{S['borrowers']} of {WL['borrowers']}</b> companies on the list sell software: {b(sw)} of {b(tot)}</p></div>
 <div class="netw">{net}<p>Flagged at two lenders each. Numbers are each lender's mark</p></div>
</div>
<div class="swl"><div class="swh">The 14 software companies</div><div class="chips">{chips}</div></div>
<div class="note n-sw">two lenders, same quarter,<br>same worry</div>"""
    return frame(8, body)


# ------------------------------------------------------------------ 9 the call
def s9():
    ex = round(BT["expected_bad"]); n = WL["positions"]
    g = ""; cols = 11; sz = 68; gp = 12
    for i in range(n):
        x = (i % cols) * (sz + gp); y = (i // cols) * (sz + gp)
        if i < ex:
            g += f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" rx="8" fill="{REDSOFT}" stroke="{RED}" stroke-width="3" stroke-dasharray="7 5"/>'
            g += f'<text x="{x + sz / 2}" y="{y + sz / 2 + 13}" text-anchor="middle" class="q">?</text>'
        else:
            g += f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" rx="8" fill="#DDE1E6"/>'
    grid = svg(cols * (sz + gp) - gp, math.ceil(n / cols) * (sz + gp) - gp, g)
    tl = [("Sep 30, 2026", "The list", True), ("Late Feb 2027", "Dec 31 10-Ks: first check", False), ("Aug 2027", "June 30 10-Qs: the scorecard", False)]
    tline = "".join(f'<div class="tp {"on" if on else ""}"><i></i><b>{d}</b><span>{t}</span></div>' for d, t, on in tl)
    body = f"""<h2>My call: about {ex} of these {n} go bad by June 30, 2027</h2>
<p class="dek">If the next nine months look like the last two years, the back test lands at 12, whether I use all five lenders together (29% of 41) or Ares and the rest separately (about 4 + 8)</p>
<div class="grid">{grid}</div>
<div class="tl">{tline}</div>
<p class="fine">Not a forecast for any one company: most of these will be fine. Marks are each lender's own judgment, and loans that get repaid or refinanced drop off the list. Nothing here is investment advice</p>
<div class="note n-call">hold me to it.<br>hits and misses, in public</div>"""
    src = "Went bad = put on non-accrual or marked down 10+ points. Back test: Episode 04, positions frozen at Dec 31, 2024 and Dec 31, 2025 and checked nine months later"
    return frame(9, body, src)


# ------------------------------------------------------------------ 10 method + close
def s10():
    eps = [("01", "LA runs more credit than you think"), ("02", "Inside Ares Capital's loan book"), ("03", "Same loan, different price"),
           ("04", "The mark moves last"), ("05", "The watch list")]
    series = "".join(f'<div class="ep {"now" if k == "05" else ""}"><span>{k}</span>{t}</div>' for k, t in eps)
    body = f"""<div class="cl-top"><img class="cl-logo" src="{LOGO}"><div><div class="cl-h">How I built the list</div>
<p class="cl-p">Schedules of investments from the Sep 30, 2026 10-Q and 10-K filings of five BDCs. One lender and one borrower per row, debt lines summed. Performing = not on non-accrual, $1M+ of principal, marked 50 or higher: {W['performing_positions']} positions, {b(W['performing_principal'])}. Signs: mark below 98, any PIK, fair value 3%+ below amortized cost. Same rules as Episode 04, no new tuning. Nothing here is investment advice</p></div></div>
<div class="series">{series}</div>
<div class="cl-ask">Know one of these credits?<br><span class="g">Tell me what the filings miss</span></div>
<div class="cl-gh">Full list, data and code: <b>github.com/prateekshendre/la-credit-files</b></div>
<div class="cl-f">Follow for one LA credit file every Tuesday</div>"""
    return frame(10, body, src="LA Credit Files · Episode 05 · The watch list · Prateek Shendre", dark=True)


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

/* 1 cover */
.cv-head {{ display: flex; align-items: center; gap: 18px; }}
.cv-logo {{ width: 74px; height: 74px; border-radius: 8px; }}
.cv-ep {{ font-family: Mono; font-weight: 600; font-size: 24px; color: {GOLD}; }}
h1.cv {{ font-weight: 700; font-size: 84px; line-height: 1.02; letter-spacing: -.03em; color: #fff; margin-top: 34px; }}
h1.cv .g {{ font-size: 64px; display: inline-block; margin-top: 10px; }}
.folder {{ position: absolute; left: 96px; right: 70px; top: 530px; height: 620px; background: #E8D3A0; border-radius: 6px 14px 14px 14px; transform: rotate(-2.2deg); box-shadow: 0 30px 60px rgba(0,0,0,.45); }}
.tab {{ position: absolute; top: -46px; left: 0; background: #E8D3A0; border-radius: 12px 12px 0 0; padding: 12px 22px 10px; font-family: Mono; font-weight: 600; font-size: 21px; color: #5B4518; }}
.sheet {{ position: absolute; left: 28px; right: 28px; top: 26px; bottom: 26px; background: #FDFDFB; border-radius: 4px; padding: 26px 30px; transform: rotate(1.6deg); box-shadow: 0 6px 18px rgba(0,0,0,.18); color: {INK}; }}
.sh-top {{ display: grid; grid-template-columns: 1fr 150px 110px; font-family: Mono; font-size: 18px; color: {MUTE}; border-bottom: 2px solid {INK}; padding: 0 0 8px 54px; }}
.sh-top span:last-child {{ text-align: right; }}
.fr {{ display: grid; grid-template-columns: 54px 1fr 150px 110px; align-items: baseline; padding: 8px 0; border-bottom: 1px solid {LINE}; font-size: 26px; }}
.fk {{ font-family: Mono; color: {MUTE}; font-size: 20px; }} .fn {{ font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.fl {{ font-size: 21px; color: {SUB}; }} .fm {{ text-align: right; font-family: Mono; font-weight: 600; color: {RED}; font-size: 24px; }}
.hlx {{ font-style: normal; background: linear-gradient(transparent 18%, {HL} 18%, {HL} 88%, transparent 88%); padding: 0 4px; }}
.more {{ font-family: Pen; font-weight: 700; font-size: 28px; color: {SUB}; margin-top: 12px; padding-left: 54px; }}
.stamp {{ position: absolute; right: 34px; bottom: 18px; border: 6px solid {RED}; color: {RED}; font-family: Mono; font-weight: 600; font-size: 34px; line-height: 1.05; padding: 10px 16px; text-align: center; transform: rotate(-11deg); opacity: .88; border-radius: 6px; letter-spacing: .04em; }}
.cv-foot {{ position: absolute; left: 72px; right: 72px; bottom: 102px; font-size: 25px; color: #C9D3DE; }}
.cv-foot b {{ color: #fff; }}
.n-cover {{ right: 72px; bottom: 150px; font-size: 34px; transform: rotate(-3deg); }}

/* 2 filing */
.edgar {{ margin-top: 30px; border: 1px solid #C8CDD3; font-family: Serif; background: #fff; box-shadow: 0 2px 0 #E9ECEF; }}
.eg-t {{ background: #E7EBEF; font-weight: 600; font-size: 19px; padding: 10px 14px; border-bottom: 1px solid #C8CDD3; }}
.edgar table {{ width: 100%; border-collapse: collapse; font-size: 23px; }}
.edgar td {{ padding: 9px 14px; border-bottom: 1px solid #EEF0F2; }}
.edgar td.n {{ text-align: right; width: 170px; font-variant-numeric: tabular-nums; }}
.eg-h td {{ font-weight: 600; font-size: 19px; text-align: right; color: #333; }}
.eg-ax td {{ font-size: 18.5px; color: #333; background: #F6F7F9; }}
.hl {{ background: linear-gradient(transparent 12%, {HL} 12%, {HL} 90%, transparent 90%); padding: 0 6px; }}
.row2 {{ display: grid; grid-template-columns: 1fr 420px; gap: 26px; margin-top: 30px; }}
.sg {{ display: flex; gap: 16px; align-items: flex-start; padding: 14px 0; border-top: 1px solid {LINE}; }}
.sn {{ flex: none; width: 42px; height: 42px; border-radius: 50%; border: 3px solid {RED}; color: {RED}; font-family: Pen; font-weight: 700; font-size: 28px; display: grid; place-items: center; }}
.sg b {{ font-size: 25px; }} .sg p {{ font-size: 21.5px; color: {SUB}; line-height: 1.35; margin-top: 2px; }} .sg p b {{ font-size: inherit; color: {INK}; }}
.mini {{ position: relative; background: {PAPER}; border-radius: 12px; padding: 10px 0 0; }}
.mc {{ font-family: Mono; font-weight: 600; font-size: 22px; }} .mx {{ font-family: Plex; font-size: 18px; fill: {MUTE}; }} .ml {{ font-family: Pen; font-weight: 700; font-size: 24px; fill: {INK}; }}
.n-mini {{ position: static; display: block; text-align: center; font-size: 26px; padding: 0 10px 14px; transform: rotate(-2deg); }}
.ex2 {{ display: grid; grid-template-columns: 690px 1fr; gap: 0; margin-top: 28px; }}
.ex2 .edgar {{ margin-top: 0; }}
.exn {{ position: relative; }}
.exn .note {{ font-size: 24px; left: 46px; transform: rotate(-2deg); }}
.exn .x1 {{ top: 112px; }} .exn .x2 {{ top: 214px; }} .exn .x3 {{ top: 282px; }}
svg.exa {{ position: absolute; left: 0; top: 40px; overflow: visible; }}
.circ {{ position: relative; }}
.ring {{ position: absolute; left: -22px; top: -12px; width: calc(100% + 44px); height: calc(100% + 24px); overflow: visible; }}

/* 3 odds */
.wpair {{ display: grid; grid-template-columns: 1fr 1fr; gap: 28px; margin-top: 40px; }}
.wcard {{ background: {PAPER}; border-radius: 16px; padding: 26px 28px; }}
.wcard.hot {{ background: #FFF4F2; }}
.wl {{ font-weight: 700; font-size: 28px; margin-bottom: 18px; }}
.wn {{ margin-top: 18px; }} .wn b {{ font-family: Mono; font-weight: 600; font-size: 46px; display: block; }} .hot .wn b {{ color: {RED}; }}
.wn span {{ font-size: 21px; color: {SUB}; }}
.mids {{ display: flex; align-items: center; gap: 26px; margin-top: 28px; border-top: 1px solid {LINE}; padding-top: 20px; }}
.mlab {{ font-size: 21px; color: {MUTE}; }} .mlab2 {{ margin-left: auto; font-size: 19px; color: {MUTE}; }}
.ms b {{ font-family: Mono; font-weight: 600; font-size: 30px; display: block; }} .ms span {{ font-size: 19px; color: {SUB}; }}
.n-odds {{ right: 76px; top: 1010px; font-size: 30px; text-align: right; }}

/* 4 funnel */
.fun2 {{ display: grid; grid-template-columns: 1fr 560px; gap: 34px; margin-top: 34px; align-items: end; }}
.fu {{ padding: 16px 0; border-top: 1px solid {LINE}; }}
.fu-l b {{ font-family: Mono; font-weight: 600; font-size: 40px; display: block; }} .fu-l span {{ font-size: 21px; color: {SUB}; }}
.fu-b {{ height: 14px; background: {PAPER}; border-radius: 7px; margin-top: 10px; overflow: hidden; }} .fu-b i {{ display: block; height: 100%; }}
.sqt {{ font-family: Plex; font-weight: 700; font-size: 22px; fill: #fff; }}
.callnote {{ font-size: 22px; color: {SUB}; margin-top: 26px; max-width: 900px; }}
.n-fun {{ left: 600px; top: 1040px; font-size: 30px; }}

/* 5-6 list */
.lt {{ font-size: 21px; }}
.lh, .lr {{ display: grid; grid-template-columns: 38px minmax(0, 1fr) 122px 160px 210px; gap: 12px; align-items: center; }}
.lh {{ font-size: 15.5px; color: {MUTE}; border-bottom: 2px solid {INK}; padding-bottom: 8px; }}
.lr {{ padding: 8.5px 0; border-bottom: 1px solid {LINE}; }}
.lk {{ font-family: Mono; color: {MUTE}; font-size: 18px; }}
.ln2 {{ font-weight: 600; font-size: 22px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.sw {{ font-style: normal; font-family: Pen; font-weight: 700; font-size: 18px; color: {RED}; margin-left: 8px; }}
.lc {{ color: #fff; font-size: 15.5px; font-weight: 600; border-radius: 5px; padding: 3px 8px; text-align: center; white-space: nowrap; }}
.lp {{ position: relative; height: 26px; display: flex; align-items: center; }}
.lp i {{ display: block; height: 14px; background: #B9C1CB; border-radius: 3px; }}
.lp em {{ font-style: normal; font-family: Mono; font-size: 17px; margin-left: 8px; }}
.lm {{ display: grid; grid-template-columns: 1fr 58px; gap: 8px; align-items: center; height: 28px; }}
.trk {{ position: relative; height: 28px; }}
.trk .tr {{ position: absolute; left: 0; right: 0; top: 13px; height: 3px; background: #E3E6EA; }}
.trk .l98 {{ position: absolute; left: 95%; top: 4px; width: 2px; height: 21px; background: {MUTE}; }}
.trk .dot {{ position: absolute; top: 7px; width: 15px; height: 15px; margin-left: -7px; border-radius: 50%; background: {RED}; }}
.lm em {{ font-style: normal; font-family: Mono; font-weight: 600; font-size: 19px; color: {RED}; text-align: right; }}
.n-list {{ right: 74px; top: 76px; font-size: 25px; text-align: right; }}

/* 7 lenders */
.lbs {{ margin-top: 22px; }}
.lb {{ display: grid; grid-template-columns: 300px 1fr; gap: 18px; align-items: center; padding: 11px 0; border-top: 1px solid {LINE}; }}
.lbn b {{ font-size: 26px; display: block; }} .lbn em {{ font-style: normal; font-size: 19px; color: {SUB}; }}
.lbb {{ display: flex; align-items: center; gap: 14px; }} .lbb i {{ display: block; height: 30px; border-radius: 4px; }}
.lbb em {{ font-style: normal; font-family: Mono; font-weight: 600; font-size: 26px; }}
.cmp {{ display: grid; grid-template-columns: auto 70px auto; gap: 20px; align-items: center; justify-content: start; margin-top: 30px; border-top: 1px solid {LINE}; padding-top: 22px; }}
.cmh {{ font-weight: 700; font-size: 22px; margin-bottom: 12px; }}
.cmp p {{ font-size: 21px; color: {SUB}; margin-top: 12px; }} .cmp p b {{ font-family: Mono; color: {RED}; font-size: 26px; }}
.vs {{ font-family: Pen; font-weight: 700; font-size: 40px; color: {MUTE}; text-align: center; }}
.n-ares {{ right: 66px; top: 1130px; font-size: 25px; text-align: left; }}

/* 8 software */
.sw2 {{ display: grid; grid-template-columns: 330px 1fr; gap: 26px; margin-top: 40px; align-items: start; }}
.dnw p, .netw p {{ font-size: 21px; color: {SUB}; margin-top: 12px; line-height: 1.35; }} .dnw p b {{ color: {INK}; }}
.dnb {{ font-family: Mono; font-weight: 600; font-size: 54px; fill: {RED}; }} .dns {{ font-family: Plex; font-size: 22px; fill: {SUB}; }}
.nm {{ font-family: Mono; font-weight: 600; font-size: 19px; fill: {INK}; }}
.nl {{ font-family: Plex; font-weight: 700; font-size: 21px; fill: #fff; }}
.nc {{ font-family: Plex; font-weight: 700; font-size: 22px; fill: {INK}; }}
.n-sw {{ left: 84px; top: 760px; font-size: 27px; }}
.swl {{ margin-top: 150px; border-top: 1px solid {LINE}; padding-top: 22px; }}
.swh {{ font-weight: 700; font-size: 24px; margin-bottom: 14px; }}
.chips {{ display: flex; flex-wrap: wrap; gap: 10px; }}
.chips span {{ font-size: 22px; font-weight: 600; background: {REDSOFT}; color: #9E2B2B; border-radius: 6px; padding: 6px 12px; }}

/* 9 call */
.grid {{ margin-top: 40px; }}
.q {{ font-family: Pen; font-weight: 700; font-size: 38px; fill: {RED}; }}
.tl {{ display: grid; grid-template-columns: repeat(3, 1fr); margin-top: 40px; position: relative; }}
.tl:before {{ content: ""; position: absolute; left: 12px; right: 12px; top: 11px; height: 3px; background: {LINE}; }}
.tp {{ position: relative; padding-top: 34px; }}
.tp i {{ position: absolute; top: 0; left: 0; width: 25px; height: 25px; border-radius: 50%; background: #fff; border: 4px solid {MUTE}; }}
.tp.on i {{ background: {RED}; border-color: {RED}; }}
.tp b {{ display: block; font-family: Mono; font-weight: 600; font-size: 24px; }} .tp span {{ font-size: 20px; color: {SUB}; }}
.fine {{ font-size: 22px; color: {MUTE}; margin-top: 44px; line-height: 1.4; max-width: 920px; }}
.n-call {{ right: 76px; top: 1090px; font-size: 32px; text-align: right; }}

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
"""

SLIDES = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]


def main():
    html = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>" + "".join(f() for f in SLIDES) + "</body></html>"
    assert "—" not in html, "em dash found"
    path = os.path.join(HERE, "e05_carousel.html")
    open(path, "w").write(html)
    for f in os.listdir(OUT):
        if f.startswith("e05_slide"): os.remove(os.path.join(OUT, f))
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
            s.screenshot(path=os.path.join(OUT, f"e05_slide{i}.png"))
        pg.pdf(path=os.path.join(OUT, "LA_Credit_Files_E05.pdf"), width="1080px", height="1350px", print_background=True)
        br.close()
    print("built", len(SLIDES), "slides")


if __name__ == "__main__":
    main()
