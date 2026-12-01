"""LA Credit Files, Episode 3: Same loan, different price.
Builds a 1080x1350 LinkedIn carousel (PNG per slide + one PDF) from e03/data/shared_loans_q3_2026.json:
109 identical term loans held by two or more of six BDCs at Sep 30, 2026, with each lender's mark.
Usage: python3 e03/build.py   (run from repo root)
"""
import json, os, statistics as st
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
D = json.load(open(os.path.join(HERE, "data", "shared_loans_q3_2026.json")))
L = D["loans"]; MG = D["managers"]

INK, ACC, BG, MUTE, LINE, BODY, PANEL = "#EEF2F6", "#F2B33D", "#0D1B2A", "#8FA0B3", "#2A3B4F", "#C9D3DE", "#16273A"
RED, TEAL, PAPER, PAPERINK = "#F07A63", "#5DC6B0", "#F6F1E6", "#1B2530"
COL = {"ARCC": ACC, "OBDC": RED, "BXSL": "#7FA7E0", "OCSL": TEAL, "TCPC": "#C79BEA", "KBDC": "#DADFE5"}
SHORT = {"ARCC": "Ares", "OBDC": "Blue Owl", "BXSL": "Blackstone", "OCSL": "Oaktree", "TCPC": "BlackRock TCP", "KBDC": "Kayne"}
N = 11
SRC = "Source: Sep 30, 2026 schedules of investments, Forms 10-Q (ARCC, OBDC, BXSL, TCPC, KBDC) and 10-K (OCSL), SEC EDGAR."

# ---------------------------------------------------------------- numbers
gaps = [r["gap"] for r in L]
NL = len(L); PAR = sum(v["par"] for r in L for v in r["holders"].values())
MED = st.median(gaps)
B = [("Under 0.5¢", sum(g < 0.5 for g in gaps)), ("0.5 to 1¢", sum(0.5 <= g < 1 for g in gaps)), ("1 to 3¢", sum(1 <= g < 3 for g in gaps)),
     ("3 to 10¢", sum(3 <= g < 10 for g in gaps)), ("10¢ or more", sum(g >= 10 for g in gaps))]
SAME = sum(g < 0.05 for g in gaps); W1 = sum(g < 1 for g in gaps); W3 = sum(g < 3 for g in gaps)
CNT = {t: sum(t in r["marks"] for r in L) for t in MG}
SPAR = {t: sum(r["holders"][t]["par"] for r in L if t in r["holders"]) for t in MG}
DEV = {}; DEVD = {}
for t in MG:
    d = []; dd = 0
    for r in L:
        m = r["marks"]
        if t in m:
            o = st.mean([v for k, v in m.items() if k != t]); d.append(m[t] - o); dd += r["holders"][t]["par"] * (m[t] - o) / 100
    DEV[t] = st.mean(d) if d else 0; DEVD[t] = dd
AO = [r for r in L if "ARCC" in r["marks"] and "OCSL" in r["marks"]]
AO_A = sum(r["marks"]["ARCC"] > r["marks"]["OCSL"] + 0.05 for r in AO); AO_O = sum(r["marks"]["OCSL"] > r["marks"]["ARCC"] + 0.05 for r in AO); AO_T = len(AO) - AO_A - AO_O
STR = [r["gap"] for r in L if min(r["marks"].values()) < 95]; HEA = [r["gap"] for r in L if min(r["marks"].values()) >= 95]
def find(n, lien=None, sp=None):
    return [r for r in L if r["name"].startswith(n) and (lien is None or r["lien"] == lien) and (sp is None or r["spread"] == sp)][0]
CS = find("Cornerstone"); PV = find("PetVet"); PLZ = find("Pluralsight", sp=7.5); PL3 = find("Pluralsight", sp=3.0)
cs_a, cs_o = CS["holders"]["ARCC"], CS["holders"]["OBDC"]
cs_gap_usd = cs_o["par"] * (CS["marks"]["ARCC"] - CS["marks"]["OBDC"]) / 100
NICE = {"Balrog Acquisition": "Balrog (Bakemark)", "Cornerstone OnDemand": "Cornerstone OnDemand", "GI Ranger Intermediate LLC": "GI Ranger",
        "Align Precision Group": "Align Precision", "Essential Services Holding Cor": "Essential Services", "PetVet Care Centers": "PetVet Care Centers",
        "Monotype Imaging Holdings Inc.": "Monotype", "Crewline Buyer": "Crewline"}
DESC = {"Balrog Acquisition": "Bakery ingredients", "Cornerstone OnDemand": "Talent management software", "GI Ranger Intermediate LLC": "Healthcare payments software",
        "Align Precision Group": "Precision defense parts", "Essential Services Holding Cor": "Plumbing and HVAC", "PetVet Care Centers": "Vet hospitals",
        "Monotype Imaging Holdings Inc.": "Application software", "Crewline Buyer": "Application software"}

def c(v):  # cents label
    return f"{v:.1f}¢"

def frame(i, body, src=SRC):
    return f"""<section class="s"><div class="top"><span class="brand">LA CREDIT FILES <b>/ 03</b></span><span class="pg">{i}/{N}</span></div>
{body}<div class="foot"><span>{src}</span><span class="me">Prateek Shendre</span></div></section>"""

def svg(W, H, inner):
    return f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'

# ---------------------------------------------------------------- slide 1: price tags
def tags_svg():
    W, H = 470, 700; s = ""
    s += f'<line x1="235" y1="0" x2="235" y2="40" stroke="{MUTE}" stroke-width="3"/>'
    def tag(y, color, who, val, rot):
        g = f'<g transform="rotate({rot} 235 {y})">'
        g += f'<line x1="235" y1="{y-90}" x2="235" y2="{y-30}" stroke="{MUTE}" stroke-width="3"/>'
        g += f'<path d="M95 {y-20} L235 {y-60} L375 {y-20} L375 {y+190} L95 {y+190} Z" fill="{color}"/>'
        g += f'<circle cx="235" cy="{y-22}" r="13" fill="{BG}"/>'
        g += f'<text x="235" y="{y+30}" text-anchor="middle" class="tg1">{who}</text>'
        g += f'<text x="235" y="{y+118}" text-anchor="middle" class="tg2">{val}</text>'
        g += f'<text x="235" y="{y+160}" text-anchor="middle" class="tg3">per $1 of loan</text>'
        return g + "</g>"
    s += tag(130, ACC, "ARES CAPITAL", c(CS["marks"]["ARCC"]), -4)
    s += tag(440, RED, "BLUE OWL", c(CS["marks"]["OBDC"]), 3)
    return svg(W, H, s)

# ---------------------------------------------------------------- slide 2: the ruler
def ruler_svg():
    W, H = 920, 330; x0, x1 = 40, 880
    X = lambda v: x0 + (x1 - x0) * v / 100
    s = ""
    zones = [(0, 50, RED, 0.85, "Expecting losses"), (50, 80, "#E8915A", 0.8, "Worried"), (80, 95, ACC, 0.85, "Some doubt"), (95, 100, TEAL, 0.95, "Healthy")]
    for a, b, col, op, lab in zones:
        s += f'<rect x="{X(a):.0f}" y="110" width="{X(b)-X(a):.0f}" height="56" fill="{col}" opacity="{op}"/>'
    for a, b, col, op, lab in zones:
        mid = (X(a) + X(b)) / 2
        y = 210 if lab != "Healthy" else 250
        s += f'<text x="{mid:.0f}" y="{y}" text-anchor="middle" class="zl">{lab}</text>'
    s += f'<line x1="{X(100)-28:.0f}" y1="232" x2="{X(97.5):.0f}" y2="172" stroke="{MUTE}" stroke-width="2"/>'
    for t in range(0, 101, 25):
        s += f'<line x1="{X(t):.0f}" x2="{X(t):.0f}" y1="166" y2="180" stroke="{MUTE}" stroke-width="2"/>'
        s += f'<text x="{X(t):.0f}" y="96" text-anchor="middle" class="rl">{t}¢</text>'
    s += f'<text x="{X(100):.0f}" y="300" text-anchor="end" class="rn">100¢ = "par", paid back in full</text>'
    return svg(W, H, s)

# ---------------------------------------------------------------- slide 3: the six
def cards_html():
    order = ["ARCC", "OCSL", "TCPC", "OBDC", "BXSL", "KBDC"]
    out = '<div class="cards">'
    for t in order:
        m = MG[t]
        out += f'''<div class="card{' la' if m['la'] else ''}"><div class="ct"><span class="dot" style="background:{COL[t]}"></span>{t}{'<span class="badge">LA</span>' if m['la'] else ''}</div>
<div class="cn">{m['name']}</div><div class="ch">{m['hq']}</div>
<div class="cs"><b>{CNT[t]}</b> shared loans<br><b>${SPAR[t]/1000:.1f}B</b> of their principal</div></div>''' if SPAR[t] >= 1000 else f'''<div class="card{' la' if m['la'] else ''}"><div class="ct"><span class="dot" style="background:{COL[t]}"></span>{t}{'<span class="badge">LA</span>' if m['la'] else ''}</div>
<div class="cn">{m['name']}</div><div class="ch">{m['hq']}</div>
<div class="cs"><b>{CNT[t]}</b> shared loans<br><b>${SPAR[t]:.0f}M</b> of their principal</div></div>'''
    return out + "</div>"

# ---------------------------------------------------------------- slide 4: histogram
def hist_svg():
    W, H = 920, 470; mx = max(v for _, v in B); bw = 140; gap = (W - 5 * bw) / 4; base = 380
    s = ""
    for i, (lab, v) in enumerate(B):
        x = i * (bw + gap); h = 320 * v / mx
        col = TEAL if i < 2 else (ACC if i == 2 else RED)
        s += f'<rect x="{x:.0f}" y="{base-h:.0f}" width="{bw}" height="{h:.0f}" fill="{col}"/>'
        s += f'<text x="{x+bw/2:.0f}" y="{base-h-16:.0f}" text-anchor="middle" class="hv">{v}</text>'
        s += f'<text x="{x+bw/2:.0f}" y="{base+40}" text-anchor="middle" class="hl">{lab}</text>'
    s += f'<line x1="0" x2="{W}" y1="{base}" y2="{base}" stroke="{MUTE}" stroke-width="2"/>'
    s += f'<text x="0" y="{base+86}" class="hx">Gap between the highest and lowest mark on the same loan</text>'
    return svg(W, H, s)

# ---------------------------------------------------------------- slide 5: strip chart of top gaps
def strip_svg():
    rows = sorted(L, key=lambda r: -r["gap"])[:8]
    W, H = 920, 800; lab = 375; x0, x1 = lab + 24, W - 20; lo, hi = 55, 102
    X = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
    rh = (H - 60) / len(rows); s = ""
    for t in range(60, 101, 10):
        s += f'<line x1="{X(t):.0f}" x2="{X(t):.0f}" y1="0" y2="{H-50}" stroke="{LINE}"/><text x="{X(t):.0f}" y="{H-14}" text-anchor="middle" class="ax">{t}¢</text>'
    for i, r in enumerate(rows):
        y = i * rh + rh / 2
        s += f'<text x="{lab}" y="{y-6:.0f}" text-anchor="end" class="lab">{NICE.get(r["name"], r["name"])}</text>'
        s += f'<text x="{lab}" y="{y+22:.0f}" text-anchor="end" class="sub3">{DESC.get(r["name"], "")} · {"2nd lien" if r["lien"]=="2L" else "1st lien"}</text>'
        vs = sorted(r["marks"].items(), key=lambda kv: kv[1])
        s += f'<line x1="{X(vs[0][1]):.0f}" x2="{X(vs[-1][1]):.0f}" y1="{y:.0f}" y2="{y:.0f}" stroke="{MUTE}" stroke-width="5" opacity="0.5"/>'
        for k, v in vs:
            s += f'<circle cx="{X(v):.0f}" cy="{y:.0f}" r="13" fill="{COL[k]}" stroke="{BG}" stroke-width="3"/>'
        s += f'<text x="{X(vs[-1][1])+22:.0f}" y="{y+8:.0f}" class="gp">{r["gap"]:.1f}¢</text>' if X(vs[-1][1]) < x1 - 80 else f'<text x="{X(vs[0][1])-22:.0f}" y="{y+8:.0f}" text-anchor="end" class="gp">{r["gap"]:.1f}¢</text>'
    return svg(W, H, s)

def legend_html(keys):
    return '<div class="legend2">' + "".join(f'<span><i style="background:{COL[k]}"></i>{SHORT[k]}</span>' for k in keys) + "</div>"

# ---------------------------------------------------------------- slide 6: Cornerstone bars
def cs_svg():
    W, H = 920, 430; mx = 205; x0 = 0; xw = 920
    X = lambda v: xw * v / mx
    s = ""
    for j, (k, h, lab) in enumerate([("ARCC", cs_a, "ARES CAPITAL"), ("OBDC", cs_o, "BLUE OWL")]):
        y = 40 + j * 190
        m = h["fv"] / h["par"] * 100
        s += f'<text x="0" y="{y}" class="bh">{lab}</text>'
        s += f'<rect x="0" y="{y+20}" width="{X(h["par"]):.0f}" height="78" fill="none" stroke="{MUTE}" stroke-width="2" stroke-dasharray="7 6"/>'
        s += f'<rect x="0" y="{y+20}" width="{X(h["fv"]):.0f}" height="78" fill="{COL[k]}"/>'
        s += f'<text x="20" y="{y+72}" class="bv">${h["fv"]:.1f}M</text>'
        s += f'<text x="{X(h["par"])+14:.0f}" y="{y+56}" class="bp">${h["par"]:.1f}M</text><text x="{X(h["par"])+14:.0f}" y="{y+84}" class="bq">owed</text>'
        s += f'<text x="0" y="{y+136}" class="bm">Marked at <tspan fill="{COL[k]}" font-weight="700">{m:.1f}¢</tspan> on the dollar</text>'
    return svg(W, H, s)

# ---------------------------------------------------------------- slide 7: Ares vs Oaktree scatter
def ao_svg():
    W, H = 920, 640; m0, m1 = 82, 102; pad = 70
    X = lambda v: pad + (W - pad - 20) * (v - m0) / (m1 - m0)
    Y = lambda v: (H - pad) - (H - pad - 20) * (v - m0) / (m1 - m0)
    s = f'<rect x="{pad}" y="20" width="{W-pad-20}" height="{H-pad-20}" fill="{PANEL}"/>'
    for t in range(85, 101, 5):
        s += f'<line x1="{X(t):.0f}" x2="{X(t):.0f}" y1="20" y2="{H-pad}" stroke="{LINE}"/><text x="{X(t):.0f}" y="{H-pad+32}" text-anchor="middle" class="ax">{t}¢</text>'
        s += f'<line x1="{pad}" x2="{W-20}" y1="{Y(t):.0f}" y2="{Y(t):.0f}" stroke="{LINE}"/><text x="{pad-12}" y="{Y(t)+6:.0f}" text-anchor="end" class="ax">{t}¢</text>'
    s += f'<line x1="{X(m0):.0f}" y1="{Y(m0):.0f}" x2="{X(m1):.0f}" y2="{Y(m1):.0f}" stroke="{MUTE}" stroke-width="2" stroke-dasharray="8 7"/>'
    s += f'<text x="{X(89.2):.0f}" y="{Y(85.6):.0f}" class="zn" fill="{ACC}">Ares higher</text><text x="{X(84):.0f}" y="{Y(97.6):.0f}" class="zn" fill="{TEAL}">Oaktree higher</text>'
    s += f'<text x="{X(98.2):.0f}" y="{Y(100.6):.0f}" text-anchor="end" class="ax">same price</text>'
    for r in AO:
        a, o = r["marks"]["ARCC"], r["marks"]["OCSL"]
        col = ACC if a > o + 0.05 else (TEAL if o > a + 0.05 else INK)
        s += f'<circle cx="{X(a):.0f}" cy="{Y(o):.0f}" r="11" fill="{col}" stroke="{BG}" stroke-width="2" opacity="0.95"/>'
    a, o = PV["marks"]["ARCC"], PV["marks"]["OCSL"]
    s += f'<text x="{X(a)+20:.0f}" y="{Y(o)+8:.0f}" class="pt">PetVet</text>'
    s += f'<text x="{(W+pad)/2:.0f}" y="{H-6}" text-anchor="middle" class="axt">Ares Capital mark</text>'
    s += f'<text transform="rotate(-90 18 {(H-pad)/2:.0f})" x="18" y="{(H-pad)/2:.0f}" text-anchor="middle" class="axt">Oaktree mark</text>'
    return svg(W, H, s)

# ---------------------------------------------------------------- slide 8: who is the optimist
def dev_svg():
    keys = [k for k in ["ARCC", "OBDC", "BXSL", "OCSL"]]
    W, H = 920, 470; mid = 560; sc = 420
    s = f'<line x1="{mid}" x2="{mid}" y1="10" y2="{H-50}" stroke="{MUTE}" stroke-width="2"/>'
    s += f'<text x="{mid}" y="{H-14}" text-anchor="middle" class="ax">same as the other lenders</text>'
    rh = (H - 70) / len(keys)
    for i, k in enumerate(sorted(keys, key=lambda k: -DEV[k])):
        y = 20 + i * rh; v = DEV[k]; w = abs(v) * sc
        x = mid if v >= 0 else mid - w
        s += f'<rect x="{x:.0f}" y="{y+18:.0f}" width="{w:.0f}" height="58" fill="{COL[k]}"/>'
        s += f'<text x="20" y="{y+46:.0f}" class="lab">{MG[k]["name"]}</text><text x="20" y="{y+74:.0f}" class="sub3">{CNT[k]} shared loans</text>'
        tx = mid + w + 16 if v >= 0 else mid + 16
        s += f'<text x="{tx:.0f}" y="{y+57:.0f}" class="dv">{v:+.2f}¢</text>'
    return svg(W, H, s)

# ---------------------------------------------------------------- slide 9: stress
def pv_svg():
    W, H = 420, 210; lo, hi = 80, 92; X = lambda v: 20 + (W - 40) * (v - lo) / (hi - lo)
    s = f'<line x1="20" x2="{W-20}" y1="110" y2="110" stroke="{LINE}" stroke-width="3"/>'
    for t in (80, 84, 88, 92):
        s += f'<text x="{X(t):.0f}" y="190" text-anchor="middle" class="ax">{t}¢</text><line x1="{X(t):.0f}" x2="{X(t):.0f}" y1="104" y2="116" stroke="{MUTE}"/>'
    for j, (k, v) in enumerate(sorted(PV["marks"].items(), key=lambda kv: kv[1])):
        s += f'<circle cx="{X(v):.0f}" cy="110" r="15" fill="{COL[k]}" stroke="{PANEL}" stroke-width="3"/>'
        s += f'<text x="{X(v):.0f}" y="{70 if j%2==0 else 160}" text-anchor="middle" class="pk">{SHORT[k]} {v:.1f}</text>'
    return svg(W, H, s)

def cheat_html():
    why = [("Different valuers", "Lenders use different outside valuation firms, models and comparable deals."),
           ("Different information", "A lead lender may see monthly numbers. A smaller holder may see less."),
           ("Different timing", "A mark can lean on the last trade or quote, which may be weeks old."),
           ("Different position", "A big holder may weigh control and recovery differently from a small one.")]
    care = [("NAV is the sum of marks", "When you buy a BDC share, you are buying its marks."),
            ("Fees follow assets", "Base management fees are charged on asset values."),
            ("Watch the stressed loans", "Healthy loans barely differ. The gaps show up in trouble.")]
    s = '<div class="ch2">Why the same loan gets different prices</div><div class="tiles">' + "".join(f'<div class="tile"><div class="tv2">{a}</div><div class="tl">{b}</div></div>' for a, b in why) + "</div>"
    s += '<div class="ch2" style="margin-top:34px">Why you should care</div><div class="tiles t3">' + "".join(f'<div class="tile alt"><div class="tv2">{a}</div><div class="tl">{b}</div></div>' for a, b in care) + "</div>"
    return s

slides = [
frame(1, f"""<div class="cover2"><div class="cl">
<div class="kick">Episode 03 &nbsp;/&nbsp; Dec 2026</div>
<h1 class="h1c">Same loan.<br>Different price.</h1>
<p class="sub">On Sep 30, Ares Capital and Blue Owl owned the exact same loan to Santa Monica's Cornerstone OnDemand. They valued it <b class="a">{CS["marks"]["ARCC"]-CS["marks"]["OBDC"]:.1f} cents</b> apart.</p>
<p class="sub">On Blue Owl's ${cs_o["par"]:.0f}M slice, that gap is worth</p>
<div class="hero">${cs_gap_usd:.0f}M</div>
</div><div class="cr">{tags_svg()}</div></div>
<div class="byline"><b>Prateek Shendre</b><br>Structured credit risk &amp; analytics</div>
<div class="swipe">swipe: I checked 109 loans like this</div>"""),
frame(2, f"""<h2>First, what is a "mark"?</h2>
<p class="lede">Private loans almost never trade on a screen. So every quarter, each lender estimates what every loan is worth, in cents per dollar owed. It is a Zestimate for a loan: an educated estimate, overseen by the fund's board.</p>
<div class="chart" style="margin-top:56px">{ruler_svg()}</div>
<p class="lede small">A BDC's share value (NAV) is basically the sum of these marks. So when two lenders own the same loan, you can check whether they agree.</p>""",
"BDCs report fair value under ASC 820. Most private loans are Level 3: valued from models and inputs, not market prices."),
frame(3, f"""<h2>The test: six lenders, one date</h2>
<p class="lede">I took every loan in the Sep 30, 2026 schedules of six BDCs, three run from LA, and matched the ones they <b class="a">share</b>.</p>
{cards_html()}
<div class="method"><b>Same loan means</b> same borrower, same lien, same interest spread over SOFR and same maturity month. Term loans only; revolvers left out.</div>""",
SRC + " LA tag: managed from Los Angeles."),
frame(4, f"""<h2>Mostly, they agree to the penny</h2>
<p class="lede"><b class="a">{NL}</b> identical loans, <b class="a">${PAR/1000:.1f}B</b> of principal, each held by two to four of these lenders. The typical gap between their prices: <b class="a">{MED:.1f}¢</b>.</p>
<div class="chart" style="margin-top:40px">{hist_svg()}</div>
<p class="lede small"><b class="a">{SAME}</b> loans carry the exact same price. <b class="a">{W3} of {NL}</b> are within 3 cents.</p>""",
SRC + " Gap = highest minus lowest mark (fair value / principal) among holders."),
frame(5, f"""<h2>The 8 biggest disagreements</h2>
<p class="lede">Same borrower, same lien, same spread, same maturity. Each dot is one lender's price.</p>
<div class="chart" style="margin-top:30px">{strip_svg()}</div>
{legend_html(["ARCC","OBDC","BXSL","OCSL","TCPC"])}""",
SRC + " Business descriptions as given in the filings."),
frame(6, f"""<h2>Close to home: Cornerstone OnDemand</h2>
<p class="lede">A Santa Monica talent management software company, and the biggest markdown in Ares Capital's book in Episode 02. Both lenders hold the same second-lien loan: SOFR + {CS["spread"]:.2f}%, due {['','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][int(CS["maturity"][5:])]} {CS["maturity"][:4]}.</p>
<div class="chart" style="margin-top:50px">{cs_svg()}</div>
<div class="method"><b>If Blue Owl used Ares's price,</b> its loan would be worth <b class="a">${cs_gap_usd:.1f}M</b> more. Same company, same paper, same day.</div>""",
SRC + " Bars: principal owed (dashed) vs fair value (filled)."),
frame(7, f"""<h2>LA vs LA: Ares vs Oaktree</h2>
<p class="lede">The two LA giants share <b class="a">{len(AO)}</b> identical loans. Ares prices higher on <b class="a">{AO_A}</b>, Oaktree on <b class="a">{AO_O}</b>, {AO_T} tie. Basically a coin flip.</p>
<div class="chart" style="margin-top:34px">{ao_svg()}</div>""",
SRC + " Dots on the dashed line would mean the exact same price."),
frame(8, f"""<h2>So who is the optimist?</h2>
<p class="lede">Average gap between each lender's price and the other holders of the same loan:</p>
<div class="chart" style="margin-top:40px">{dev_svg()}</div>
<p class="lede small">Ares sits about half a cent above its peers. Across its <b class="a">${SPAR["ARCC"]/1000:.1f}B</b> of shared principal, that adds up to <b class="a">${DEVD["ARCC"]:.0f}M</b> of extra value on its books. Small, but not zero.</p>""",
SRC + " BlackRock TCP and Kayne left out: under 10 shared loans each."),
frame(9, f"""<h2>Trouble is where prices split</h2>
<div class="two2"><div class="big"><div class="bn">{st.mean(HEA):.1f}¢</div><div class="bl">average gap when every holder<br>marks the loan at 95¢ or more<br><span>{len(HEA)} loans</span></div></div>
<div class="big red"><div class="bn">{st.mean(STR):.1f}¢</div><div class="bl">average gap when anyone marks<br>it below 95¢<br><span>{len(STR)} loans</span></div></div></div>
<div class="two">
<div class="panel"><div class="ph">PetVet: three prices</div><div class="pt2">Vet hospitals, from Episode 02. One first-lien loan, ${sum(v["par"] for v in PV["holders"].values()):.0f}M across three lenders.</div>{pv_svg()}</div>
<div class="panel"><div class="ph">Pluralsight: total agreement</div><div class="pt2">After its restructuring, one slice of this online learning company's debt is marked at</div><div class="zero">0¢</div><div class="pt2">by all three holders: Blue Owl, Oaktree and BlackRock TCP. When a loan is gone, nobody argues.</div></div>
</div>""", SRC + " 95¢ cut is mine. Pluralsight slice: SOFR + 7.50%, due Aug 2029."),
frame(10, f"""<h2>The cheat sheet</h2>
{cheat_html()}""", "Save this for your next private credit conversation."),
frame(11, f"""<h2>What I take from this</h2>
<ol class="take">
<li><b>Marks are tighter than the skeptics say.</b> Half of {NL} shared loans are priced within {MED:.1f}¢ of each other.</li>
<li><b>Stress is where judgment shows.</b> Gaps triple once a loan slips below 95¢, and one reaches 10.9¢.</li>
<li><b>LA's two giants agree.</b> Ares vs Oaktree is {AO_A} to {AO_O}. Ares runs about half a cent above peers overall.</li></ol>
<div class="method"><b>Method.</b> Inline XBRL from each Sep 30, 2026 schedule of investments, USD term loans with at least $1M principal per holder. Mark = fair value / principal. Names matched by hand-checked rules; a few genuine matches may be missed. Not investment advice.</div>
<div class="next">Next Tuesday: another LA credit file</div>
<div class="cta">Know someone who values private loans? Send this to them.<br>Follow me for a new file every Tuesday.</div>""", "Data and code: github.com/prateekshendre/la-credit-files"),
]

CSS = f"""@font-face{{font-family:'Plex';src:url('../fonts/ibm-plex-sans-latin-400-normal.woff2');font-weight:400}}@font-face{{font-family:'Plex';src:url('../fonts/ibm-plex-sans-latin-500-normal.woff2');font-weight:500}}@font-face{{font-family:'Plex';src:url('../fonts/ibm-plex-sans-latin-600-normal.woff2');font-weight:600}}@font-face{{font-family:'Plex';src:url('../fonts/ibm-plex-sans-latin-700-normal.woff2');font-weight:700}}@font-face{{font-family:'PlexMono';src:url('../fonts/ibm-plex-mono-latin-400-normal.woff2');font-weight:400}}@font-face{{font-family:'PlexMono';src:url('../fonts/ibm-plex-mono-latin-500-normal.woff2');font-weight:500}}@font-face{{font-family:'PlexMono';src:url('../fonts/ibm-plex-mono-latin-600-normal.woff2');font-weight:600}}@page{{size:1080px 1350px;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}
h1,h2{{text-wrap:balance}}
body{{font-family:Plex,sans-serif;background:{BG};color:{INK}}}
.s{{width:1080px;height:1350px;padding:64px 80px;position:relative;background:{BG};page-break-after:always;overflow:hidden;border-top:14px solid {ACC}}}
.top{{display:flex;justify-content:space-between;font-family:PlexMono;font-size:21px;letter-spacing:1px;color:{MUTE};font-weight:500}}.brand b{{color:{ACC};font-weight:600}}
h1{{font-size:80px;line-height:1.04;font-weight:700;letter-spacing:-1.5px;margin-top:30px}}
h2{{font-size:56px;line-height:1.1;font-weight:700;letter-spacing:-0.8px;margin-top:40px}}
.lede{{font-size:28px;line-height:1.4;color:{BODY};margin-top:22px;max-width:910px}}.lede.small{{font-size:25px;margin-top:30px}}
.a{{color:{ACC};font-weight:600}}
.kick{{margin-top:56px;font-family:PlexMono;font-size:24px;font-weight:500;color:{ACC};text-transform:uppercase;letter-spacing:1px}}
.cover2{{display:flex;gap:10px}}.cl{{flex:1.15}}.cr{{flex:0.85;margin-top:90px;margin-right:-40px}}
.h1c{{font-size:92px;letter-spacing:-2.5px}}.sub{{font-size:29px;line-height:1.42;margin-top:30px;color:{BODY}}}
.hero{{font-size:150px;font-weight:700;color:{ACC};letter-spacing:-4px;line-height:1;margin-top:10px}}
.byline{{position:absolute;left:80px;bottom:110px;font-size:24px;line-height:1.45;color:{MUTE};border-left:4px solid {ACC};padding-left:18px}}.byline b{{color:{INK}}}
.swipe{{position:absolute;left:80px;bottom:215px;font-family:PlexMono;font-size:26px;font-weight:500;color:{ACC}}}
.foot{{position:absolute;left:80px;right:80px;bottom:36px;display:flex;justify-content:space-between;gap:40px;font-family:PlexMono;font-size:17px;color:{MUTE};line-height:1.4;border-top:1px solid {LINE};padding-top:14px}}
.me{{font-family:Plex;font-size:17px;font-weight:600;color:{INK};white-space:nowrap}}
.tg1{{font-family:PlexMono;font-size:24px;font-weight:600;fill:{BG};letter-spacing:2px}}.tg2{{font-family:Plex;font-size:76px;font-weight:700;fill:{BG};letter-spacing:-2px}}.tg3{{font-family:PlexMono;font-size:18px;fill:{BG}}}
.zl{{font-family:Plex;font-size:24px;font-weight:600;fill:{INK}}}.rl{{font-family:PlexMono;font-size:22px;fill:{MUTE}}}.rn{{font-family:PlexMono;font-size:20px;fill:{MUTE}}}
.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:36px}}.card{{background:{PANEL};padding:22px 22px 20px;border-top:4px solid {LINE}}}.card.la{{border-top-color:{ACC}}}
.ct{{font-family:PlexMono;font-size:22px;font-weight:600;color:{INK};display:flex;align-items:center;gap:10px}}.dot{{width:16px;height:16px;border-radius:50%;display:inline-block}}.badge{{margin-left:auto;font-size:15px;background:{ACC};color:{BG};padding:2px 8px;letter-spacing:1px}}
.cn{{font-size:24px;font-weight:600;margin-top:14px;line-height:1.25;min-height:60px}}.ch{{font-family:PlexMono;font-size:17px;color:{MUTE};margin-top:6px}}.cs{{font-size:20px;color:{BODY};margin-top:16px;line-height:1.5}}.cs b{{color:{INK}}}
.method{{margin-top:30px;font-size:23px;line-height:1.5;color:{BODY};background:{PANEL};padding:20px 24px}}.method b{{color:{INK}}}
.hv{{font-family:Plex;font-size:52px;font-weight:700;fill:{INK}}}.hl{{font-family:PlexMono;font-size:21px;fill:{BODY}}}.hx{{font-family:PlexMono;font-size:19px;fill:{MUTE}}}
.lab{{font-family:Plex;font-size:25px;font-weight:600;fill:{INK}}}.sub3{{font-family:Plex;font-size:19px;fill:{MUTE}}}.ax{{font-family:PlexMono;font-size:18px;fill:{MUTE}}}.gp{{font-family:PlexMono;font-size:22px;font-weight:600;fill:{INK}}}
.legend2{{display:flex;flex-wrap:wrap;gap:30px;font-family:PlexMono;font-size:20px;color:{BODY};margin-top:14px}}.legend2 i{{display:inline-block;width:16px;height:16px;border-radius:50%;margin-right:8px;vertical-align:-2px}}
.bh{{font-family:PlexMono;font-size:22px;font-weight:600;fill:{MUTE};letter-spacing:2px}}.bv{{font-family:PlexMono;font-size:34px;font-weight:600;fill:{BG}}}.bp{{font-family:PlexMono;font-size:26px;font-weight:600;fill:{INK}}}.bq{{font-family:PlexMono;font-size:18px;fill:{MUTE}}}.bm{{font-family:Plex;font-size:26px;fill:{BODY}}}
.zn{{font-family:PlexMono;font-size:21px;font-weight:600}}.pt{{font-family:Plex;font-size:21px;font-weight:600;fill:{INK}}}.axt{{font-family:PlexMono;font-size:19px;fill:{BODY}}}
.dv{{font-family:PlexMono;font-size:30px;font-weight:600;fill:{INK}}}
.two2{{display:flex;gap:20px;margin-top:34px}}.big{{flex:1;background:{PANEL};padding:24px 26px;border-top:4px solid {TEAL}}}.big.red{{border-top-color:{RED}}}.bn{{font-size:84px;font-weight:700;letter-spacing:-2px}}.bl{{font-size:22px;line-height:1.4;color:{BODY};margin-top:6px}}.bl span{{font-family:PlexMono;font-size:18px;color:{MUTE}}}
.two{{display:flex;gap:20px;margin-top:22px}}.panel{{flex:1;background:{PANEL};padding:24px 24px 18px}}.ph{{font-family:PlexMono;font-size:19px;font-weight:600;color:{ACC};text-transform:uppercase;letter-spacing:1px;margin-bottom:10px}}
.pt2{{font-size:21px;line-height:1.42;color:{BODY}}}.pk{{font-family:PlexMono;font-size:18px;font-weight:600;fill:{INK}}}.zero{{font-size:110px;font-weight:700;color:{RED};line-height:1;margin:10px 0 6px;letter-spacing:-3px}}
.ch2{{font-family:PlexMono;font-size:21px;font-weight:600;color:{ACC};text-transform:uppercase;letter-spacing:1px;margin-top:34px}}
.tiles{{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-top:16px}}.tiles.t3{{grid-template-columns:repeat(3,1fr)}}.tile{{background:{PANEL};padding:22px 22px;border-top:4px solid {ACC}}}.tile.alt{{border-top-color:{TEAL}}}.tv2{{font-size:28px;font-weight:700;color:{INK};line-height:1.2}}.tl{{font-size:20px;color:{BODY};margin-top:10px;line-height:1.4}}
.take{{margin:44px 0 0 36px;font-size:30px;line-height:1.42}}.take li{{margin-bottom:26px}}
.next{{margin-top:40px;font-size:31px;font-weight:600;color:{ACC}}}.cta{{margin-top:24px;font-size:27px;line-height:1.45;color:{INK};border-left:4px solid {ACC};padding-left:18px}}
"""

html = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(slides)}</body></html>"
open(os.path.join(OUT, "e03_carousel.html"), "w").write(html)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
    pg.goto("file://" + os.path.join(OUT, "e03_carousel.html")); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
    for i, el in enumerate(pg.query_selector_all("section.s"), 1):
        el.screenshot(path=os.path.join(OUT, f"e03_slide{i}.png"))
    pg.pdf(path=os.path.join(OUT, "LA_Credit_Files_E03.pdf"), width="1080px", height="1350px", print_background=True)
    b.close()
print("built", len(slides), "slides")
