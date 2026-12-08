"""LA Credit Files, Episode 04: The mark moves last
Builds a 1080x1350 LinkedIn carousel (one PNG per slide + one PDF) from e04/data/summary.json
Usage (from repo root):  python3 e04/src/analysis.py && python3 e04/build.py
"""
import json, os, math
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
S = json.load(open(os.path.join(HERE, "data", "summary.json")))
N = 14

# ------------------------------------------------------------------ palette
INK, SUB, MUTE, LINE, PANEL, WHITE = "#0E1220", "#454C5E", "#878D9C", "#E2E5EB", "#F2F4F8", "#FFFFFF"
RISK, RISKDK, RISKSOFT = "#FF4A3D", "#D92D20", "#FFE3DF"
SAFE, SAFESOFT, SAFEMID = "#3366FF", "#E2E9FF", "#9DB4FF"
DARK, DARK2, DLINE, DMUTE = "#0A0E19", "#151B2B", "#262E42", "#8E97AD"
HI = "#FFE066"

def pct(x, d=1):
    return f"{100 * x:.{d}f}%"

def comma(n):
    return f"{n:,}"

U = S["universe"]; L = S["lead"]; G = S["gray"]; SC = S["score"]; PG = S["pik_grid"]; BW = S["by_window"]; TS = S["tcpc_split"]
SRC = ("Source: schedules of investments in the Forms 10-Q and 10-K of Ares Capital, Oaktree Specialty Lending, BlackRock TCP Capital, "
       "Blue Owl Capital Corp and Kayne Anderson BDC, Dec 2024 to Sep 2026, SEC EDGAR. Went bad = put on non-accrual or marked down 10+ points within nine months")

# ------------------------------------------------------------------ helpers
def frame(i, body, src=SRC, dark=False):
    cls = "s dark" if dark else "s"
    ticks = "".join(f'<i class="{"on" if k == i else ""}"></i>' for k in range(1, N + 1))
    return f"""<section class="{cls}">
<header class="top"><div class="brand"><span class="logo">LA</span><span class="bt">Credit Files</span><span class="ep">No. 04</span></div><div class="ticks">{ticks}</div></header>
{body}
<footer><div class="src">{src}</div><div class="me">Prateek Shendre</div></footer>
</section>"""

def svg(w, h, inner, cls=""):
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'

def t(x, y, s, cls="", anchor="start", extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" class="{cls}" {extra}>{s}</text>'

def waffle(k, size=300, col=RISK, off="#E4E7EE", n=10, r_frac=0.36):
    """10x10 grid of dots, k of them filled (reading order from top left)"""
    step = size / n; r = step * r_frac
    g = ""
    for i in range(n * n):
        cx = step / 2 + (i % n) * step; cy = step / 2 + (i // n) * step
        g += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{col if i < k else off}"/>'
    return svg(size, size, g)

def kick(txt, tone="risk"):
    return f'<div class="kick {tone}">{txt}</div>'

# ------------------------------------------------------------------ 1 cover
def s1():
    P = S["bad_paths"]; n = len(P); ge95 = sum(p["mark0"] >= 95 for p in P)
    W, H = 936, 380
    left, right, top, bot = 8, 928, 24, 370
    Y = lambda v: bot - (min(max(v, 0), 104) / 104) * (bot - top)
    step = (right - left) / (n - 1)
    g = f'<rect x="0" y="{Y(104):.1f}" width="{W}" height="{Y(95) - Y(104):.1f}" fill="#3A1717"/>'
    g += t(W - 6, Y(95) - 12, "95 and up", "cv-band", "end")
    for k, p in enumerate(P):
        x = left + k * step; y0 = Y(p["mark0"]); y1 = max(Y(p["mark1"] if p["mark1"] is not None else 0), y0)
        hot = p["mark0"] >= 95
        col = RISK if hot else "#4C5873"
        g += f'<line x1="{x:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y1:.1f}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>'
        g += f'<circle cx="{x:.1f}" cy="{y0:.1f}" r="5.5" fill="#FFFFFF"/>'
    art = svg(W, H, g)
    body = f"""<div class="cover-top">
 {kick('Private credit · early warning signs', 'risk')}
 <h1 class="cover">The mark<br>moves <span class="r">last</span></h1>
 <p class="cdek">Nearly half the private loans that went bad over the last two years still looked healthy nine months earlier. So what moves first?</p>
</div>
<div class="cstat"><b><span class="r">{ge95}</span> of {n}</b><span>bad loans were still marked 95 or higher nine months before they fell</span></div>
<div class="cover-art">{art}
 <div class="clegend"><span><i class="dot"></i>Mark nine months before</span><span><i class="bar r"></i>The fall</span><span class="sw">3 tells that moved first <svg width="44" height="20" viewBox="0 0 44 20"><path d="M2 10 H38 M29 2 L39 10 L29 18" fill="none" stroke="{RISK}" stroke-width="3.2"/></svg></span></div>
</div>"""
    src = f"Each line is one of the {n} loans that went bad at five BDCs, Dec 2024 to Sep 2026, sorted by its starting mark. Source: Forms 10-Q and 10-K, SEC EDGAR"
    return frame(1, body, src=src, dark=True)

# ------------------------------------------------------------------ 2 three prices
def s2():
    rows = [("What the lender's own marks say", 100, SAFE, "The fair value on the books, our yardstick"),
            ("What a buyer paid", 95, "#7F95D9", "Pantheon-managed funds bought most of a $523M slice (78 companies) in Aug 2026 at about 95% of the Dec 2025 marks"),
            ("What the share price implies", 77, RISK, "TCPC trades at 0.73x NAV. If the whole discount sat in the loans, they'd be worth about 77")]
    W = 936; lo, hi = 60, 100
    X = lambda v: (v - lo) / (hi - lo) * (W - 150)
    blocks = ""
    for lab, v, col, note in rows:
        g = f'<rect x="0" y="0" width="{W - 150}" height="70" rx="10" fill="{PANEL}"/>'
        g += f'<rect x="0" y="0" width="{X(v):.1f}" height="70" rx="10" fill="{col}"/>'
        g += t(X(v) + 18, 52, f"{v}", "pv", "start", f'fill="{col if col != "#7F95D9" else "#5A72C4"}"')
        blocks += f'<div class="prow"><div class="pl">{lab}</div>{svg(W, 70, g)}<div class="pn">{note}</div></div>'
    body = f"""{kick('Why this matters now')}
<h2>Three prices for<br>one LA loan book</h2>
<p class="dek">BlackRock TCP Capital, Santa Monica. Per $100 of its own marks, here's what three different judges think its private loans are worth</p>
<div class="prices">{blocks}</div>
<div class="callout"><b>23 points</b><span>between the marks and the market. Public BDCs trade at 0.72x NAV on average. Somebody is wrong about the marks, so which loans are actually at risk?</span></div>"""
    src = ("Source: BlackRock TCP Capital Form 8-K (Aug 6, 2026) and 10-Q (Sep 30, 2026); price/NAV from BDC Investor, Dec 2026. "
           "77 = Sep 30 investments at fair value ($543.5M) less the market's 27% discount on $471.0M of NAV")
    return frame(2, body, src)

# ------------------------------------------------------------------ 3 how to read a loan
def s3():
    body = f"""{kick('Start here · reading a 10-Q', 'safe')}
<h2>Every BDC shows you each loan, every quarter</h2>
<p class="dek">BDCs are listed funds that lend to mid-size companies, and each 10-Q lists every loan they hold. Here's one real line, from Ares Capital on Dec 31, 2025</p>
<div class="card">
 <div class="cardhead"><span>Ares Capital · schedule of investments · Dec 31, 2025</span></div>
 <div class="co">BVI Medical, Inc. and BVI Group Limited</div>
 <div class="in">First lien senior secured loan</div>
 <div class="fields">
  <div><span>Coupon</span><b>9.97%</b></div>
  <div class="hl"><span>PIK</span><b>5.00%</b><em class="tag">2</em></div>
  <div><span>Principal</span><b>$141.7M</b></div>
  <div class="hl"><span>Amortized cost</span><b>$141.7M</b><em class="tag">3</em></div>
  <div class="hl"><span>Fair value</span><b>$136.0M</b><em class="tag">1</em></div>
 </div>
</div>
<div class="reads">
 <div class="rd"><em class="tag">1</em><div><b>The mark: 136.0 / 141.7 = 96</b><p>Cents per dollar the lender thinks the loan is worth. Below 98: tell one</p></div></div>
 <div class="rd"><em class="tag">2</em><div><b>PIK 5.00%</b><p>Part of the interest is added to the loan instead of paid in cash: tell two</p></div></div>
 <div class="rd"><em class="tag">3</em><div><b>Fair value 4% under cost</b><p>The lender has already marked down what it paid: tell three</p></div></div>
</div>
<div class="after"><span>Nine months later</span><b>marked 82</b><p>Fair value $119.6M on $145.9M of principal, which kept growing as the PIK interest was added. At 96 in December, it sat above any watchlist that starts at 90</p></div>"""
    src = "Source: Ares Capital Forms 10-Q for Sep 30, 2026 (Dec 31, 2025 and Sep 30, 2026 columns), SEC EDGAR. One illustrative loan; the study covers 1,540"
    return frame(3, body, src)

# ------------------------------------------------------------------ 4 the test
def s4():
    bw = U["by_window"]
    def tl(a, b, n, bad):
        W, H = 936, 92
        g = f'<line x1="14" y1="26" x2="922" y2="26" stroke="{INK}" stroke-width="3"/>'
        g += f'<circle cx="14" cy="26" r="12" fill="{WHITE}" stroke="{SAFE}" stroke-width="5"/><circle cx="922" cy="26" r="12" fill="{RISK}"/>'
        g += t(14, 76, a, "tl-d") + t(922, 76, b, "tl-d", "end") + t(468, 76, "nine months", "tl-m", "middle")
        return svg(W, H, g)
    body = f"""{kick('How I tested it', 'safe')}
<h2>Freeze the books, wait nine months, repeat</h2>
<div class="tiles">
 <div><b>{comma(U['positions'])}</b><span>loan positions tracked</span></div>
 <div><b>2</b><span>years, run separately</span></div>
 <div class="hot"><b>{U['bad']}</b><span>went bad</span></div>
</div>
<div class="win"><div class="wl"><span class="yr">2025</span><span>{comma(bw['2025']['positions'])} loans</span><span class="r">{bw['2025']['bad']} went bad</span></div>{tl('Dec 31, 2024', 'Sep 30, 2025', 0, 0)}</div>
<div class="win"><div class="wl"><span class="yr">2026</span><span>{comma(bw['2026']['positions'])} loans</span><span class="r">{bw['2026']['bad']} went bad</span></div>{tl('Dec 31, 2025', 'Sep 30, 2026', 0, 0)}</div>
<div class="cols2">
 <div><div class="sub">The lenders</div>
  <ul class="lend"><li>Ares Capital <i>LA</i></li><li>Oaktree Specialty Lending <i>LA</i></li><li>BlackRock TCP Capital <i>LA</i></li><li>Blue Owl Capital Corp</li><li>Kayne Anderson BDC</li></ul></div>
 <div><div class="sub">The rules</div>
  <div class="rule"><b>In</b><span>every borrower not on non-accrual, with $1M+ of loans marked 50 or higher</span></div>
  <div class="rule r"><b>Bad</b><span>put on non-accrual ({U['nonaccrual']}) or marked down 10+ points ({U['markdown10']})</span></div>
  <div class="rule"><b>Out</b><span>loans repaid or sold before Sep 30 ({U['exited']}), so this tests the loans that stayed</span></div></div>
</div>"""
    return frame(4, body)

# ------------------------------------------------------------------ 5 the mark moves last
def s5():
    P = S["bad_paths"]
    W, H = 936, 530
    left, right, top, bot = 60, 930, 50, 490
    Y = lambda v: bot - (min(max(v, 0), 105) / 105) * (bot - top)
    step = (right - left) / (len(P) - 1)
    g = f'<rect x="{left - 10}" y="{Y(105):.1f}" width="{right - left + 16}" height="{Y(95) - Y(105):.1f}" rx="6" fill="{RISKSOFT}"/>'
    for v in [0, 25, 50, 75, 100]:
        g += f'<line x1="{left - 10}" y1="{Y(v):.1f}" x2="{right + 6}" y2="{Y(v):.1f}" stroke="{LINE}" stroke-width="1"/>' + t(left - 20, Y(v) + 8, v, "ax", "end")
    g += f'<line x1="{left - 10}" y1="{Y(90):.1f}" x2="{right + 6}" y2="{Y(90):.1f}" stroke="{INK}" stroke-width="2" stroke-dasharray="7 6"/>' + t(left - 20, Y(90) + 8, 90, "ax b", "end")
    for k, p in enumerate(P):
        x = left + k * step; y0 = Y(p["mark0"]); y1 = max(Y(p["mark1"] if p["mark1"] is not None else 0), y0)
        col = RISK if p["mark0"] >= 95 else "#9AA3B5"
        g += f'<line x1="{x:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y1:.1f}" stroke="{col}" stroke-width="3.4" stroke-linecap="round"/>'
        g += f'<circle cx="{x:.1f}" cy="{y0:.1f}" r="4.6" fill="{INK}"/>'
    n95 = sum(p["mark0"] >= 95 for p in P)
    g += t(left - 10, 22, f"Pink band: started at 95 or higher ({n95} of {len(P)})", "leg r")
    g += t(right + 6, 22, "Dashed: 90, a common watchlist cutoff", "leg", "end")
    body = f"""{kick('The problem')}
<h2>Most bad loans looked fine on paper</h2>
<p class="dek">All {len(P)} loans that went bad. Each line runs from the mark nine months before (dot) to where it ended. A dot alone stopped paying interest without a markdown</p>
<div class="fig">{svg(W, H, g)}</div>
<div class="pair">
 <div><b class="r">{L['bad_ge90']} of {L['bad']}</b><p>started at 90 or higher, so a watchlist that begins at 90 would have missed six in ten</p></div>
 <div><b>{L['na_ge95']} of {L['na']}</b><p>loans later put on non-accrual were marked 95 or higher nine months before</p></div>
</div>"""
    return frame(5, body)

# ------------------------------------------------------------------ 6 the 98 line
def s6():
    B = S["buckets"]; ge, lt = S["ge98"], S["lt98"]; b1, b2 = S["b95_98"], S["b90_95"]
    W, H = 936, 330
    rowh, top, bx, maxw = 54, 4, 170, 560
    mx = max(b["rate"] for b in B)
    g = ""
    for k, b in enumerate(B):
        y = top + k * rowh
        red = b["hi"] <= 98
        w = max(b["rate"] / mx * maxw, 4)
        g += t(0, y + 32, b["label"], "bl")
        g += f'<rect x="{bx}" y="{y + 8}" width="{w:.1f}" height="34" rx="5" fill="{RISK if red else SAFE}"/>'
        g += t(bx + w + 12, y + 35, pct(b['rate']), "bv" + (" r" if red else " blu"))
        g += t(bx + w + 12 + len(pct(b['rate'])) * 15 + 12, y + 35, f"of {comma(b['n'])}", "bn")
        if k == 1:
            yy = y + rowh + 2
            g += f'<line x1="0" y1="{yy}" x2="{W}" y2="{yy}" stroke="{RISK}" stroke-width="2.5" stroke-dasharray="9 6"/>' + t(W, yy - 9, "the 98 line", "redlab", "end")
    body = f"""{kick('Tell 1 · the mark')}
<h2>98 is the new 90</h2>
<p class="dek">Out of every 100 loans, how many went bad within nine months</p>
<div class="wpair">
 <div class="wcard bluc"><div class="wh">Marked 98 or higher</div>{waffle(round(100 * ge['rate']), 290, SAFE)}<div class="wn"><b class="blu">{pct(ge['rate'])}</b><span>{ge['bad']} of {comma(ge['n'])} · about 1 in {round(1 / ge['rate'])}</span></div></div>
 <div class="wcard redc"><div class="wh">Marked below 98</div>{waffle(round(100 * lt['rate']), 290, RISK)}<div class="wn"><b class="r">{pct(lt['rate'])}</b><span>{lt['bad']} of {lt['n']} · about 1 in {round(1 / lt['rate'])}</span></div></div>
</div>
<div class="sub2">By starting mark · loans at 95 to 98 failed about as often as loans at 90 to 95 ({pct(b1['rate'], 0)} vs {pct(b2['rate'], 0)})</div>
<div class="fig tight">{svg(W, H, g)}</div>"""
    return frame(6, body)

# ------------------------------------------------------------------ 7 PIK
def s7():
    def cell(k, col, hot=False):
        r = PG[k]
        return f'<div class="pc{" hot" if hot else ""}">{waffle(round(100 * r["rate"]), 210, col)}<div><b style="color:{col}">{pct(r["rate"])}</b><span>{r["bad"]} of {comma(r["n"])}</span></div></div>'
    ratio = PG['ge98_pik']['rate'] / PG['ge98_cash']['rate']
    body = f"""{kick('Tell 2 · paying in kind')}
<h2>PIK hides behind a clean mark</h2>
<p class="dek">PIK means part of the interest is added to the loan instead of paid in cash. Out of every 100 loans, how many went bad</p>
<div class="pgrid">
 <div></div><div class="gh">Pays cash</div><div class="gh r">Pays some PIK</div>
 <div class="rh">Marked<br>98+</div>{cell('ge98_cash', SAFE)}{cell('ge98_pik', RISK, True)}
 <div class="rh">Marked<br>below 98</div>{cell('lt98_cash', RISK)}{cell('lt98_pik', RISK)}
</div>
<div class="callout"><b>{ratio:.0f}x</b><span>Among loans that looked healthy, the ones paying in kind went bad {ratio:.0f}x as often. Once a loan slips below 98, PIK adds little: the mark has caught up</span></div>"""
    return frame(7, body)

# ------------------------------------------------------------------ 8 below cost
def s8():
    bc, ac = S["belowcost"], S["abovecost"]
    sh_all = bc["n"] / (bc["n"] + ac["n"]); sh_bad = bc["bad"] / (bc["bad"] + ac["bad"])
    W, H = 936, 330
    def bar(y, share, lab):
        s = f'<rect x="0" y="{y}" width="936" height="84" rx="12" fill="{PANEL}"/><rect x="0" y="{y}" width="{share * 936:.1f}" height="84" rx="12" fill="{RISK}"/>'
        s += t(0, y - 18, lab, "bl2")
        inside = share > 0.3
        s += t(share * 936 - 20 if inside else share * 936 + 18, y + 57, pct(share, 0), "bvbig" + (" w" if inside else " r"), "end" if inside else "start")
        return s
    g = bar(48, sh_all, "Share of all loans already 3%+ below cost") + bar(222, sh_bad, "Share of the loans that went bad")
    body = f"""{kick('Tell 3 · below cost')}
<h2>The first three points are the warning shot</h2>
<p class="dek">Every 10-Q lists fair value next to amortized cost. When fair value sits 3% or more under what the lender paid, it has already admitted a small loss</p>
<div class="fig">{svg(W, H, g)}</div>
<div class="pair">
 <div><b class="r">{pct(bc['rate'])}</b><p>of those loans went bad within nine months ({bc['bad']} of {bc['n']}), about one in four</p></div>
 <div><b class="blu">{pct(ac['rate'])}</b><p>of everything else did ({ac['bad']} of {comma(ac['n'])}). Ten times the risk, in plain sight</p></div>
</div>"""
    return frame(8, body)

# ------------------------------------------------------------------ 9 scorecard
def icon(kind, col):
    if kind == "mark":
        g = f'<path d="M8 40 A24 24 0 0 1 56 40" fill="none" stroke="{col}" stroke-width="6" stroke-linecap="round"/><line x1="32" y1="40" x2="48" y2="22" stroke="{INK}" stroke-width="5" stroke-linecap="round"/><circle cx="32" cy="40" r="5" fill="{INK}"/>'
    elif kind == "pik":
        g = f'<ellipse cx="26" cy="44" rx="16" ry="6" fill="{col}"/><ellipse cx="26" cy="36" rx="16" ry="6" fill="{col}" opacity=".75"/><ellipse cx="26" cy="28" rx="16" ry="6" fill="{col}" opacity=".5"/><path d="M50 12 V32 M40 22 H60" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
    else:
        g = f'<path d="M10 14 L28 30 L38 22 L56 44" fill="none" stroke="{col}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><path d="M44 44 H56 V32" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
    return svg(64, 56, g)

def s9():
    W, H = 580, 600
    mx = max(s["rate"] for s in SC)
    base, top = 500, 30
    cols = [SAFE, "#FFA49B", RISK, RISKDK]
    g = ""
    for k, s in enumerate(SC):
        x = 14 + k * 142; h = s["rate"] / mx * (base - top - 60)
        g += f'<rect x="{x}" y="{base - h:.1f}" width="108" height="{h:.1f}" rx="8" fill="{cols[k]}"/>'
        g += t(x + 54, base - h - 16, pct(s['rate']), "bv" + (" r" if k >= 2 else " blu" if k == 0 else ""), "middle")
        g += t(x + 54, base + 42, f"{s['tells']} tell" + ("" if s['tells'] == 1 else "s"), "bl", "middle")
        g += t(x + 54, base + 76, f"{comma(s['n'])} loans", "bn", "middle")
    g += f'<line x1="0" y1="{base}" x2="{W}" y2="{base}" stroke="{INK}" stroke-width="2"/>'
    any_bad = L["bad_any_tell"] / L["bad"]; any_good = L["good_any_tell"] / L["good"]
    body = f"""{kick('The scorecard · save this one', 'ink')}
<h2>Count the tells</h2>
<div class="score">
 <div>{svg(W, H, g)}<div class="cap">Share that went bad within nine months, by number of tells at the start</div></div>
 <div class="tells">
  <div class="tl1">{icon('mark', RISK)}<div><b>Marked below 98</b><p>Fair value / principal</p></div></div>
  <div class="tl1">{icon('pik', RISK)}<div><b>Pays some interest in kind</b><p>A PIK rate on the line</p></div></div>
  <div class="tl1">{icon('cost', RISK)}<div><b>3%+ below cost</b><p>Fair value vs amortized cost</p></div></div>
 </div>
</div>
<div class="callout"><b>{pct(any_bad, 0)}</b><span>of the loans that went bad showed at least one tell nine months earlier. Only {pct(any_good, 0)} of the loans that stayed healthy did</span></div>"""
    return frame(9, body)

# ------------------------------------------------------------------ 10 both years
def s10():
    W, H = 936, 500
    panels = [("Below 98 vs 98+", "lt98", "ge98"), ("PIK vs cash", "pik", "cash"), ("Below cost vs not", "belowcost", "abovecost")]
    mx = max(BW[w][k]["rate"] for w in BW for _, a, b in panels for k in (a, b))
    g = ""; pw = 300
    for i, (lab, a, b) in enumerate(panels):
        x0 = i * (pw + 18)
        g += f'<rect x="{x0}" y="0" width="{pw}" height="480" rx="14" fill="{PANEL}"/>'
        g += t(x0 + 20, 42, lab, "pl")
        for j, w in enumerate(["2025", "2026"]):
            xb = x0 + 24 + j * 136
            for m, (k, col) in enumerate([(a, RISK), (b, SAFE)]):
                r = BW[w][k]["rate"]; h = max(r / mx * 290, 3)
                x = xb + m * 58
                g += f'<rect x="{x}" y="{410 - h:.1f}" width="50" height="{h:.1f}" rx="5" fill="{col}"/>'
                g += t(x + 25, 410 - h - 12, f"{100 * r:.0f}%" if r >= 0.095 else f"{100 * r:.1f}%", "sv" + (" r" if m == 0 else " blu"), "middle")
            g += t(xb + 54, 450, w, "yl", "middle")
    d = S["disagree2"]
    body = f"""{kick('Did it hold up?', 'safe')}
<h2>Same tells, both years</h2>
<p class="dek">Share of loans that went bad within nine months. <span class="r">Red</span>: loans showing the tell. <span class="blu">Blue</span>: loans without it</p>
<div class="fig">{svg(W, H, g)}</div>
<p class="take">2025 was the quiet year ({U['by_window']['2025']['bad']} bad loans), 2026 the loud one ({U['by_window']['2026']['bad']}). The ranking never changed</p>
<div class="note"><b>One idea that failed</b> Lenders disagreeing on the same loan's mark (Episode 03) did not predict trouble: {d['bad']} of {d['n']} such loans went bad, about the same rate as everything else</div>"""
    return frame(10, body)

# ------------------------------------------------------------------ 11 what it missed
def s11():
    names = [("Kaseya", "Oaktree, second lien", "Kaseya Inc."), ("UserZoom", "Ares, first lien", "UserZoom Technologies, Inc."),
             ("Xactly", "BlackRock TCP, first lien", "Xactly Corporation"), ("Reveal", "BlackRock TCP, first lien", "e-Discovery Acquireco, LLC (Reveal)"),
             ("Applause", "BlackRock TCP, first lien", "Applause App Quality, Inc.")]
    M = {p["borrower"]: p for p in L["bad_no_tell"]}
    W, H = 936, 500
    x0, x1, lo, hi = 330, 906, 50, 102
    X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)
    rh = 84; yb = 24 + len(names) * rh
    g = ""
    for v in [50, 60, 70, 80, 90, 100]:
        g += f'<line x1="{X(v):.1f}" y1="18" x2="{X(v):.1f}" y2="{yb}" stroke="{LINE}" stroke-width="1"/>' + t(X(v), yb + 36, v, "ax", "middle")
    for k, (nm, who, key) in enumerate(names):
        p = M[key]; y = 62 + k * rh
        g += t(0, y - 2, nm, "nm") + t(0, y + 28, who, "nmw")
        g += f'<line x1="{X(p["mark1"]):.1f}" y1="{y}" x2="{X(p["mark0"]):.1f}" y2="{y}" stroke="{RISK}" stroke-width="6" stroke-linecap="round"/>'
        g += f'<circle cx="{X(p["mark0"]):.1f}" cy="{y}" r="11" fill="{SAFE}"/><circle cx="{X(p["mark1"]):.1f}" cy="{y}" r="11" fill="{RISK}"/>'
        g += t(X(p["mark1"]) - 22, y + 9, f"{p['mark1']:.0f}", "dv r", "end")
    nb = len(L["bad_no_tell"])
    body = f"""{kick('What it missed', 'ink')}
<h2>The tells catch slow decay, not sudden shocks</h2>
<p class="dek">{nb} of the {L['bad']} bad loans showed no tell at all. Five were software companies marked 98 to 101 at the start of 2026, the year AI fears hit software loans across the market</p>
<div class="fig">{svg(W, H, g)}</div>
<div class="callout soft"><b>19.6%</b><span>of the Cliffwater Direct Lending Index is software, marked at 97.0 on average. A sector shock needs a different screen: how much of the book sits in the sector, not how each loan looks</span></div>"""
    src = "Blue dot: mark on Dec 31, 2025. Red dot: Sep 30, 2026. Source: schedules of investments, SEC EDGAR; Cliffwater Direct Lending Index Q3 2026 review (Larry Swedroe, Dec 3, 2026)"
    return frame(11, body, src)

# ------------------------------------------------------------------ 12 the gray zone today
def s12():
    order = [("KBDC", "Kayne Anderson BDC"), ("OBDC", "Blue Owl Capital Corp"), ("ARCC", "Ares Capital"), ("OCSL", "Oaktree Specialty Lending"), ("TCPC", "BlackRock TCP Capital"), ("ALL", "All five")]
    a, b = G["2025-12-31"], G["2026-09-30"]
    W, H = 936, 540
    x0, x1, hi = 360, 900, 60
    X = lambda v: x0 + v / hi * (x1 - x0)
    rh = 80; yb = 14 + len(order) * rh
    g = ""
    for v in [0, 10, 20, 30, 40, 50, 60]:
        g += f'<line x1="{X(v):.1f}" y1="8" x2="{X(v):.1f}" y2="{yb}" stroke="{LINE}" stroke-width="1"/>' + t(X(v), yb + 36, f"{v}%", "ax", "middle")
    for k, (code, nm) in enumerate(order):
        y = 50 + k * rh
        v0, v1 = 100 * a[code]["lt98_share"], 100 * b[code]["lt98_share"]
        bold = code == "ALL"
        if bold:
            g += f'<rect x="-8" y="{y - 34}" width="{W + 8}" height="68" rx="10" fill="{RISKSOFT}"/>'
        g += t(0, y + 10, nm, "nm" + (" b" if bold else ""))
        g += f'<line x1="{X(v0):.1f}" y1="{y}" x2="{X(v1):.1f}" y2="{y}" stroke="{RISK}" stroke-width="{7 if bold else 5}" stroke-linecap="round"/>'
        g += f'<circle cx="{X(v0):.1f}" cy="{y}" r="11" fill="{SAFE}"/><circle cx="{X(v1):.1f}" cy="{y}" r="12" fill="{RISK}"/>'
        g += t(X(max(v0, v1)) + 22, y + 9, f"{v1:.0f}%", "dv r")
        g += t(X(min(v0, v1)) - 20, y + 9, f"{v0:.0f}", "dv0", "end")
    pa, pb = a["ALL"]["lt98_par"] / 1000, b["ALL"]["lt98_par"] / 1000
    body = f"""{kick('Where things stand · Sep 30, 2026')}
<h2>The gray zone just got bigger</h2>
<p class="dek">Share of each lender's performing loans marked below 98. <span class="blu">Blue</span>: Dec 31, 2025. <span class="r">Red</span>: Sep 30, 2026. Across all five, ${pa:.1f}B became ${pb:.1f}B</p>
<div class="fig">{svg(W, H, g)}</div>
<p class="take">If the last two years are a guide, about 1 in 5 of these loans gets marked down hard or stops accruing by mid-2027. BlackRock TCP's jump is partly its sale: it sold slices of loans marked about {TS['sold_mark_dec25']:.0f} and kept the ones marked about {TS['kept_mark_dec25']:.0f}</p>"""
    src = "Source: schedules of investments, Forms 10-Q and 10-K, SEC EDGAR. Performing = not on non-accrual, $1M+ of loans, marked 50 or higher. Shares by principal"
    return frame(12, body, src)

# ------------------------------------------------------------------ 13 what I'd do
def s13():
    W, H = 936, 150
    lo, hi = 84, 100
    X = lambda v: 24 + (v - lo) / (hi - lo) * (W - 48)
    g = f'<rect x="{X(84):.1f}" y="58" width="{X(98) - X(84):.1f}" height="26" rx="6" fill="{RISKSOFT}"/><rect x="{X(98):.1f}" y="58" width="{X(100) - X(98):.1f}" height="26" rx="6" fill="{SAFESOFT}"/>'
    for v in range(84, 101, 2):
        g += t(X(v), 118, v, "ax", "middle")
    g += f'<line x1="{X(90):.1f}" y1="44" x2="{X(90):.1f}" y2="96" stroke="{MUTE}" stroke-width="3" stroke-dasharray="6 5"/>' + t(X(90), 32, "old line: 90", "leg", "middle")
    g += f'<line x1="{X(98):.1f}" y1="44" x2="{X(98):.1f}" y2="96" stroke="{RISK}" stroke-width="5"/>' + t(X(98), 32, "new line: 98", "leg r", "middle")
    g += f'<path d="M{X(90) + 16:.1f} 71 H{X(98) - 18:.1f} M{X(98) - 30:.1f} 63 L{X(98) - 18:.1f} 71 L{X(98) - 30:.1f} 79" fill="none" stroke="{INK}" stroke-width="3"/>'
    body = f"""{kick('What I would do with this', 'safe')}
<h2>If you run money,<br>three moves</h2>
<div class="fig">{svg(W, H, g)}</div>
<div class="moves">
 <div class="mv"><span class="n">1</span><div><b>Move the watchlist line to 98</b><p>Lenders and credit PMs: treat a first 3-point markdown or a new PIK toggle as the alarm. Six in ten bad loans were still above 90 nine months before</p></div></div>
 <div class="mv"><span class="n">2</span><div><b>Track the gray zone every quarter</b><p>BDC investors: watch the share of the book marked 95 to 98, and the PIK inside the 98+ bucket. Here, both flagged trouble up to nine months early</p></div></div>
 <div class="mv"><span class="n">3</span><div><b>Ask for the bucket nobody shows you</b><p>Allocators and secondary buyers: standard reporting focuses on non-accruals and deep markdowns, so ask for 95 to 98. And assume a seller keeps its weakest loans</p></div></div>
</div>"""
    return frame(13, body, src="Not investment advice. A pattern in five lenders over two years, not a law of nature")

# ------------------------------------------------------------------ 14 method + close
def s14():
    body = f"""{kick('Method and limits', 'risk')}
<h2 class="w">How I did it</h2>
<div class="meth">
 <p><b>Data</b> Inline XBRL schedules of investments from the Forms 10-Q and 10-K of Ares Capital, Oaktree Specialty Lending, BlackRock TCP Capital, Blue Owl Capital Corp and Kayne Anderson BDC, Dec 2024 to Sep 2026</p>
 <p><b>Unit</b> One lender and one borrower. Mark = fair value / principal of that borrower's loans. Non-accrual from each filing's footnotes, PIK from the PIK rate on each line</p>
 <p><b>Limits</b> Loans repaid or sold mid-window drop out, so this describes loans that stayed. Two windows and {L['bad']} bad outcomes: a strong pattern, not a law. Funds and joint ventures excluded</p>
</div>
<div class="series"><div class="sub w2">The series so far</div>
 <div class="ep"><span>01</span>LA runs more credit than you think</div>
 <div class="ep"><span>02</span>Inside Ares Capital's loan book</div>
 <div class="ep"><span>03</span>Same loan, different price</div>
 <div class="ep now"><span>04</span>The mark moves last</div>
</div>
<div class="close">
 <div class="cl1">Data and code: <b>github.com/prateekshendre/la-credit-files</b></div>
 <div class="cl2">Run one of these books and see it differently? Tell me why in the comments</div>
 <div class="cl3">Follow for one LA credit file every Tuesday</div>
</div>"""
    return frame(14, body, src="LA Credit Files · Episode 04 · The mark moves last", dark=True)

# ------------------------------------------------------------------ css
def ff(fam, file, w, extra=""):
    return f"@font-face{{font-family:'{fam}';src:url('fonts/{file}') format('woff2');font-weight:{w};{extra}}}"
CSS = "".join([ff("Arch", "archivo-latin-400-normal.woff2", 400), ff("Arch", "archivo-latin-500-normal.woff2", 500), ff("Arch", "archivo-latin-600-normal.woff2", 600),
               ff("Arch", "archivo-latin-700-normal.woff2", 700), ff("Arch", "archivo-latin-800-normal.woff2", 800),
               ff("Wide", "archivo-var-wdth.woff2", "100 900", "font-stretch:62% 125%;"),
               ff("Narrow", "archivo-narrow-latin-400-normal.woff2", 400), ff("Narrow", "archivo-narrow-latin-500-normal.woff2", 500),
               ff("Narrow", "archivo-narrow-latin-600-normal.woff2", 600), ff("Narrow", "archivo-narrow-latin-700-normal.woff2", 700)]) + f"""
@page {{ size: 1080px 1350px; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ background: #777; }}
.s {{ width: 1080px; height: 1350px; position: relative; overflow: hidden; background: {WHITE}; color: {INK}; padding: 50px 72px 0; font-family: 'Arch'; page-break-after: always; }}
.s.dark {{ background: {DARK}; color: #EEF1F7; }}
.top {{ display: flex; justify-content: space-between; align-items: center; }}
.brand {{ display: flex; align-items: center; gap: 12px; }}
.logo {{ font-family: 'Wide'; font-stretch: 125%; font-weight: 800; font-size: 20px; color: #fff; background: {RISK}; width: 46px; height: 46px; border-radius: 12px; display: grid; place-items: center; letter-spacing: -.02em; }}
.bt {{ font-family: 'Wide'; font-stretch: 112%; font-weight: 700; font-size: 22px; letter-spacing: -.01em; }}
.ep {{ font-family: 'Narrow'; font-weight: 600; font-size: 20px; color: {MUTE}; margin-left: 4px; }}
.dark .ep {{ color: {DMUTE}; }}
.ticks {{ display: flex; gap: 5px; }}
.ticks i {{ width: 18px; height: 6px; border-radius: 3px; background: {LINE}; }}
.ticks i.on {{ background: {RISK}; width: 34px; }}
.dark .ticks i {{ background: {DLINE}; }} .dark .ticks i.on {{ background: {RISK}; }}
.kick {{ display: inline-block; font-family: 'Narrow'; font-weight: 700; font-size: 22px; letter-spacing: .1em; text-transform: uppercase; padding: 7px 14px 6px; border-radius: 8px; margin: 40px 0 18px; }}
.kick.risk {{ background: {RISKSOFT}; color: {RISKDK}; }} .kick.safe {{ background: {SAFESOFT}; color: #2147C9; }} .kick.ink {{ background: {INK}; color: #fff; }}
.dark .kick.risk {{ background: #3A1717; color: #FF7C72; }}
h1.cover {{ font-family: 'Wide'; font-stretch: 125%; font-weight: 800; font-size: 122px; line-height: .95; letter-spacing: -.035em; color: #fff; }}
h2 {{ font-family: 'Wide'; font-stretch: 112%; font-weight: 800; font-size: 62px; line-height: 1.02; letter-spacing: -.03em; max-width: 940px; }}
h2.w {{ color: #fff; }}
.r {{ color: {RISK}; }} .blu {{ color: {SAFE}; }}
.dek {{ font-size: 29px; line-height: 1.38; color: {SUB}; margin-top: 20px; max-width: 930px; }}
.cover-top {{ margin-top: 8px; }}
.cdek {{ font-size: 30px; line-height: 1.36; color: #C3C9D8; margin-top: 24px; max-width: 900px; }}
.cover-art {{ margin-top: 18px; }}
.cover-art svg {{ display: block; }}
.cv-band {{ font-family: 'Narrow'; font-weight: 700; font-size: 22px; fill: #FF7C72; letter-spacing: .06em; text-transform: uppercase; }}
.cstat {{ display: flex; align-items: center; gap: 22px; margin-top: 30px; border-top: 1px solid {DLINE}; padding-top: 22px; }}
.cstat b {{ font-family: 'Wide'; font-stretch: 112%; font-weight: 800; font-size: 76px; letter-spacing: -.03em; color: #fff; white-space: nowrap; line-height: 1; }}
.cstat span {{ font-size: 25px; color: #C3C9D8; line-height: 1.3; }}
.cstat b span {{ font-size: inherit; line-height: inherit; }}
.clegend {{ display: flex; gap: 28px; align-items: center; font-family: 'Narrow'; font-size: 21px; color: {DMUTE}; margin-top: 12px; }}
.clegend .sw {{ margin-left: auto; font-family: 'Wide'; font-stretch: 112%; font-weight: 700; font-size: 23px; color: #fff; display: flex; align-items: center; gap: 10px; }}
.dot {{ display: inline-block; width: 13px; height: 13px; border-radius: 50%; background: #fff; margin-right: 8px; vertical-align: -1px; }}
.bar.r {{ display: inline-block; width: 6px; height: 22px; border-radius: 3px; background: {RISK}; margin-right: 10px; vertical-align: -4px; }}
footer {{ position: absolute; left: 72px; right: 72px; bottom: 36px; display: flex; justify-content: space-between; gap: 40px; border-top: 1px solid {LINE}; padding-top: 14px; font-family: 'Narrow'; font-size: 17.5px; line-height: 1.35; color: {MUTE}; }}
footer .src {{ max-width: 760px; }} footer .me {{ white-space: nowrap; font-weight: 700; color: {INK}; }}
.dark footer {{ border-color: {DLINE}; color: {DMUTE}; }} .dark footer .me {{ color: #EEF1F7; }}
.fig {{ margin-top: 28px; }} .fig.tight {{ margin-top: 10px; }}
.ax {{ font-family: 'Narrow'; font-size: 22px; fill: {MUTE}; }} .ax.b {{ fill: {INK}; font-weight: 700; }}
.leg {{ font-family: 'Narrow'; font-size: 22px; fill: {SUB}; font-weight: 700; }} .leg.r {{ fill: {RISKDK}; }}
.pv {{ font-family: 'Wide'; font-stretch: 112%; font-weight: 800; font-size: 46px; }}
.prices {{ margin-top: 34px; }}
.prow {{ margin-bottom: 30px; }}
.pl {{ font-family: 'Wide'; font-stretch: 108%; font-weight: 700; font-size: 27px; margin-bottom: 12px; }}
.pn {{ font-size: 23px; line-height: 1.38; color: {SUB}; margin-top: 10px; max-width: 900px; }}
.callout {{ display: flex; gap: 26px; align-items: center; background: {INK}; color: #fff; border-radius: 18px; padding: 26px 30px; margin-top: 26px; }}
.callout b {{ font-family: 'Wide'; font-stretch: 112%; font-weight: 800; font-size: 58px; color: {RISK}; white-space: nowrap; letter-spacing: -.02em; }}
.callout span {{ font-size: 25px; line-height: 1.38; color: #DCE1EC; }}
.callout.soft {{ background: {PANEL}; color: {INK}; }} .callout.soft span {{ color: {SUB}; }}
.card {{ margin-top: 26px; background: {PANEL}; border-radius: 18px; padding: 24px 28px 22px; border: 2px solid {LINE}; }}
.cardhead {{ font-family: 'Narrow'; font-size: 21px; color: {MUTE}; font-weight: 600; }}
.co {{ font-family: 'Wide'; font-stretch: 108%; font-weight: 800; font-size: 31px; margin-top: 8px; letter-spacing: -.01em; }}
.in {{ font-size: 23px; color: {SUB}; margin-top: 4px; }}
.fields {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin-top: 18px; }}
.fields div {{ background: #fff; border-radius: 12px; padding: 12px 12px 12px; position: relative; }}
.fields span {{ display: block; font-family: 'Narrow'; font-size: 19px; color: {MUTE}; font-weight: 600; }}
.fields b {{ display: block; font-size: 27px; font-weight: 800; margin-top: 4px; white-space: nowrap; letter-spacing: -.01em; }}
.fields .hl {{ background: {HI}; }}
.fields .tag {{ position: absolute; top: -12px; right: -8px; }}
.tag {{ font-style: normal; font-family: 'Wide'; font-stretch: 110%; font-weight: 800; font-size: 20px; width: 34px; height: 34px; border-radius: 50%; background: {RISK}; color: #fff; display: inline-grid; place-items: center; flex: 0 0 auto; }}
.reads {{ margin-top: 22px; }}
.rd {{ display: flex; gap: 16px; padding: 14px 0; border-top: 1px solid {LINE}; align-items: flex-start; }}
.rd b {{ font-size: 26px; font-weight: 800; display: block; }}
.rd p {{ font-size: 22.5px; line-height: 1.35; color: {SUB}; margin-top: 4px; }}
.after {{ margin-top: 14px; background: {RISKSOFT}; border-radius: 16px; padding: 18px 24px; display: grid; grid-template-columns: auto auto 1fr; gap: 4px 18px; align-items: baseline; }}
.after span {{ font-family: 'Narrow'; font-weight: 700; font-size: 21px; color: {RISKDK}; text-transform: uppercase; letter-spacing: .08em; }}
.after b {{ font-family: 'Wide'; font-stretch: 112%; font-weight: 800; font-size: 40px; color: {RISKDK}; white-space: nowrap; }}
.after p {{ grid-column: 1 / -1; font-size: 22px; line-height: 1.36; color: {SUB}; }}
.tiles {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 30px; }}
.tiles div {{ background: {PANEL}; border-radius: 16px; padding: 20px 22px; }}
.tiles b {{ font-family: 'Wide'; font-stretch: 112%; font-weight: 800; font-size: 56px; letter-spacing: -.03em; display: block; line-height: 1; }}
.tiles span {{ font-size: 22px; color: {SUB}; display: block; margin-top: 8px; }}
.tiles .hot {{ background: {RISK}; color: #fff; }} .tiles .hot span {{ color: #fff; }}
.win {{ margin-top: 26px; }}
.wl {{ display: flex; gap: 22px; align-items: baseline; font-family: 'Narrow'; font-size: 26px; font-weight: 700; margin-bottom: 4px; }}
.wl .yr {{ font-family: 'Wide'; font-stretch: 112%; font-size: 36px; font-weight: 800; }}
.tl-d {{ font-family: 'Narrow'; font-size: 24px; fill: {INK}; font-weight: 600; }}
.tl-m {{ font-family: 'Narrow'; font-size: 24px; fill: {MUTE}; font-weight: 600; }}
.cols2 {{ display: grid; grid-template-columns: 380px 1fr; gap: 40px; margin-top: 28px; border-top: 1px solid {LINE}; padding-top: 22px; }}
.sub {{ font-family: 'Narrow'; font-weight: 700; font-size: 21px; letter-spacing: .12em; text-transform: uppercase; color: {MUTE}; margin-bottom: 12px; }}
.lend {{ list-style: none; font-size: 26px; line-height: 1.6; }}
.lend i {{ font-style: normal; font-family: 'Narrow'; font-weight: 700; font-size: 16px; letter-spacing: .08em; color: #fff; background: {RISK}; border-radius: 5px; padding: 1px 6px 2px; margin-left: 8px; vertical-align: 3px; }}
.rule {{ display: flex; gap: 14px; align-items: baseline; margin-bottom: 14px; font-size: 23.5px; line-height: 1.38; }}
.rule b {{ font-family: 'Narrow'; font-size: 19px; text-transform: uppercase; letter-spacing: .08em; background: {SAFESOFT}; color: #2147C9; border-radius: 6px; padding: 3px 8px; min-width: 58px; text-align: center; }}
.rule.r b {{ background: {RISKSOFT}; color: {RISKDK}; }}
.bl {{ font-family: 'Narrow'; font-size: 26px; font-weight: 700; fill: {INK}; }}
.bl2 {{ font-family: 'Narrow'; font-size: 26px; font-weight: 700; fill: {INK}; }}
.bv {{ font-family: 'Arch'; font-size: 28px; font-weight: 800; fill: {INK}; }}
.bv.r {{ fill: {RISK}; }} .bv.blu {{ fill: {SAFE}; }}
.bvbig {{ font-family: 'Wide'; font-stretch: 112%; font-size: 40px; font-weight: 800; }}
.bvbig.w {{ fill: #fff; }} .bvbig.r {{ fill: {RISK}; }}
.bn {{ font-family: 'Narrow'; font-size: 21px; fill: {MUTE}; }}
.redlab {{ font-family: 'Narrow'; font-size: 22px; font-weight: 700; fill: {RISKDK}; letter-spacing: .08em; text-transform: uppercase; }}
.pair {{ display: grid; grid-template-columns: 1fr 1fr; gap: 36px; margin-top: 22px; border-top: 1px solid {LINE}; padding-top: 22px; }}
.pair b {{ font-family: 'Wide'; font-stretch: 112%; font-weight: 800; font-size: 54px; line-height: 1; display: block; letter-spacing: -.03em; }}
.pair p {{ font-size: 24px; line-height: 1.38; color: {SUB}; margin-top: 10px; }}
.wpair {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; margin-top: 26px; }}
.wcard {{ border-radius: 18px; padding: 20px 24px 20px; }}
.wcard.bluc {{ background: #F1F5FF; }} .wcard.redc {{ background: #FFF3F1; }}
.wcard svg {{ display: block; margin: 12px auto 10px; }}
.wh {{ font-family: 'Wide'; font-stretch: 108%; font-weight: 800; font-size: 25px; }}
.wn b {{ font-family: 'Wide'; font-stretch: 112%; font-weight: 800; font-size: 46px; letter-spacing: -.03em; display: block; line-height: 1; }}
.wn b.blu {{ color: {SAFE}; }} .wn b.r {{ color: {RISK}; }}
.wn span {{ font-family: 'Narrow'; font-size: 21px; color: {SUB}; display: block; margin-top: 6px; }}
.sub2 {{ font-family: 'Narrow'; font-weight: 600; font-size: 22px; color: {SUB}; margin-top: 22px; }}
.pgrid {{ display: grid; grid-template-columns: 160px 1fr 1fr; gap: 14px; margin-top: 26px; }}
.gh {{ font-family: 'Wide'; font-stretch: 108%; font-weight: 800; font-size: 25px; padding: 0 6px; }}
.gh.r {{ color: {RISK}; }}
.rh {{ font-family: 'Wide'; font-stretch: 108%; font-weight: 800; font-size: 26px; line-height: 1.1; align-self: center; }}
.pc {{ background: {PANEL}; border-radius: 18px; padding: 18px; display: flex; gap: 18px; align-items: center; }}
.pc.hot {{ background: #FFF0EE; outline: 3px solid {RISK}; }}
.pc svg {{ flex: 0 0 auto; }}
.pc b {{ font-family: 'Wide'; font-stretch: 112%; font-weight: 800; font-size: 40px; display: block; letter-spacing: -.03em; }}
.pc span {{ font-family: 'Narrow'; font-size: 20px; color: {SUB}; display: block; margin-top: 4px; }}
.score {{ display: grid; grid-template-columns: 580px 1fr; gap: 30px; margin-top: 8px; }}
.cap {{ font-family: 'Narrow'; font-size: 21px; color: {MUTE}; margin-top: 4px; }}
.tells {{ padding-top: 50px; }}
.tl1 {{ display: flex; gap: 14px; align-items: center; background: {PANEL}; border-radius: 16px; padding: 16px 16px; margin-bottom: 14px; }}
.tl1 svg {{ flex: 0 0 auto; }}
.tl1 b {{ font-size: 24px; font-weight: 800; display: block; line-height: 1.2; }}
.tl1 p {{ font-size: 20px; color: {SUB}; margin-top: 4px; }}
.pl {{ font-family: 'Wide'; font-stretch: 108%; font-size: 23px; font-weight: 800; fill: {INK}; }}
.sv {{ font-family: 'Arch'; font-size: 23px; font-weight: 800; }}
.sv.r {{ fill: {RISK}; }} .sv.blu {{ fill: {SAFE}; }}
.yl {{ font-family: 'Narrow'; font-size: 23px; font-weight: 700; fill: {SUB}; }}
.take {{ font-size: 27px; line-height: 1.4; margin-top: 22px; max-width: 936px; font-weight: 500; }}
.note {{ font-size: 23px; line-height: 1.42; color: {SUB}; margin-top: 18px; background: {PANEL}; border-radius: 14px; padding: 16px 20px; }}
.note b {{ color: {INK}; margin-right: 8px; }}
.nm {{ font-family: 'Wide'; font-stretch: 108%; font-weight: 800; font-size: 30px; fill: {INK}; }}
.nm.b {{ font-size: 28px; fill: {RISKDK}; }}
.nmw {{ font-family: 'Narrow'; font-size: 21px; fill: {MUTE}; }}
.dv {{ font-family: 'Arch'; font-size: 26px; font-weight: 800; }} .dv.r {{ fill: {RISK}; }}
.dv0 {{ font-family: 'Narrow'; font-size: 22px; fill: {MUTE}; font-weight: 600; }}
.moves {{ margin-top: 14px; }}
.mv {{ display: flex; gap: 22px; background: {PANEL}; border-radius: 18px; padding: 24px 26px; margin-bottom: 16px; }}
.mv .n {{ font-family: 'Wide'; font-stretch: 112%; font-weight: 800; font-size: 30px; color: #fff; background: {RISK}; width: 54px; height: 54px; border-radius: 14px; display: grid; place-items: center; flex: 0 0 auto; }}
.mv b {{ font-family: 'Wide'; font-stretch: 108%; font-weight: 800; font-size: 32px; line-height: 1.1; display: block; letter-spacing: -.01em; }}
.mv p {{ font-size: 23.5px; line-height: 1.4; color: {SUB}; margin-top: 10px; }}
.meth {{ margin-top: 22px; }}
.meth p {{ font-size: 23.5px; line-height: 1.42; color: #C3C9D8; margin-bottom: 14px; max-width: 936px; }}
.meth b {{ color: #fff; margin-right: 8px; }}
.series {{ margin-top: 20px; background: {DARK2}; border-radius: 16px; padding: 18px 24px; }}
.sub.w2 {{ color: {DMUTE}; }}
.ep {{ font-size: 27px; color: #C3C9D8; line-height: 1.5; margin: 0; }}
.series .ep span {{ font-family: 'Narrow'; font-weight: 700; font-size: 21px; color: {DMUTE}; display: inline-block; width: 50px; }}
.series .ep.now {{ color: #fff; font-weight: 700; }} .series .ep.now span {{ color: {RISK}; }}
.close {{ margin-top: 24px; }}
.cl1 {{ font-size: 25px; color: #C3C9D8; }} .cl1 b {{ color: #fff; font-weight: 700; }}
.cl2 {{ font-family: 'Wide'; font-stretch: 112%; font-weight: 800; font-size: 40px; line-height: 1.12; color: #fff; margin-top: 18px; letter-spacing: -.02em; }}
.cl3 {{ display: inline-block; font-family: 'Narrow'; font-weight: 700; font-size: 23px; letter-spacing: .1em; text-transform: uppercase; color: #fff; background: {RISK}; border-radius: 8px; padding: 8px 14px; margin-top: 20px; }}
"""

SLIDES = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14]

def main():
    html = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>" + "".join(f() for f in SLIDES) + "</body></html>"
    assert "—" not in html, "em dash found"
    path = os.path.join(HERE, "e04_carousel.html")
    open(path, "w").write(html)
    for f in os.listdir(OUT):
        if f.startswith("e04_slide"): os.remove(os.path.join(OUT, f))
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        pg.goto("file://" + path); pg.wait_for_timeout(800)
        pg.evaluate("document.fonts.ready")
        bad = pg.evaluate("""() => [...document.querySelectorAll('section.s')].map((s, i) => {
            const f = s.querySelector('footer').getBoundingClientRect().top;
            let m = 0; s.querySelectorAll('*').forEach(e => { if (e.closest('footer') || e.closest('header')) return;
              const r = e.getBoundingClientRect(); if (r.height > 0 && r.bottom > m) m = r.bottom; });
            return [i + 1, Math.round(f - m)]; }).filter(x => x[1] < 12)""")
        if bad: print("OVERFLOW (slide, gap px):", bad)
        for i, s in enumerate(pg.query_selector_all("section.s"), 1):
            s.screenshot(path=os.path.join(OUT, f"e04_slide{i}.png"))
        pg.pdf(path=os.path.join(OUT, "LA_Credit_Files_E04.pdf"), width="1080px", height="1350px", print_background=True)
        b.close()
    print("built", len(SLIDES), "slides")

if __name__ == "__main__":
    main()
