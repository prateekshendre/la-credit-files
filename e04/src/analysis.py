"""LA Credit Files, Episode 04: The mark moves last.
Builds the borrower-level panel, runs the nine-month backtest for two windows, maps today's tells,
and writes e04/data/summary.json + e04/data/positions.json.
Input: e04/data/borrower_panel.json (one row per lender, borrower and date, built by panel.py from the SEC R pages).
"""
import json, os, collections, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
PANEL = json.load(open(os.path.join(DATA, 'borrower_panel.json')))
A = {(r['bdc'], r['key'], r['date']): r for r in PANEL}
BD = ['ARCC', 'OCSL', 'TCPC', 'OBDC', 'KBDC']
WINDOWS = [('2024-12-31', '2025-09-30'), ('2025-12-31', '2026-09-30')]
EV = ('nonaccrual', 'markdown10')

def tells(x):
    return dict(below98=x['mark'] < 98, pik=bool(x['pik']), belowcost=(x['debt_vs_cost'] is not None and x['debt_vs_cost'] < 0.97))

def start_ok(x):
    return x['dpar'] >= 1 and x['mark'] is not None and not x['na'] and x['mark'] >= 50

def build_window(D0, D1):
    by_key = collections.defaultdict(list)
    for (b, k, d), x in A.items():
        if d == D0 and x['mark'] is not None and x['dpar'] >= 1:
            by_key[k].append((b, x['mark'], x['lien']))
    out = []
    for (b, k, d), x in A.items():
        if d != D0 or b not in BD or not start_ok(x): continue
        y = A.get((b, k, D1))
        xs = [m for (bb, m, l) in by_key.get(k, []) if l == x['lien']]
        rec = dict(window=D1[:4], bdc=b, borrower=x['names'][0], mark0=x['mark'], par0=round(x['dpar'], 2),
                   dvc0=(round(x['debt_vs_cost'], 4) if x['debt_vs_cost'] is not None else None), eq0=(round(x['eq_ratio'], 3) if x['eq_ratio'] is not None else None),
                   lien=x['lien'], disagree0=(round(max(xs) - min(xs), 2) if len(xs) >= 2 else None), **tells(x))
        if y is None:
            rec['status'] = 'exited'
        else:
            rec['mark1'] = y['mark']
            # chart-only fallback when par is not reported (some non-accrual lines): fair value / cost
            rec['mark1_chart'] = y['mark'] if y['mark'] is not None else (y['dfv'] / y['dcost'] * 100 if y['dcost'] else None)
            rec['par1'] = round(y['dpar'], 2)
            drop = (y['mark'] - x['mark']) if y['mark'] is not None else None
            if y['na']: rec['status'] = 'nonaccrual'
            elif y['dpar'] < 1 and y['ecost'] > x['ecost'] + 0.5: rec['status'] = 'restructured'
            elif drop is not None and drop <= -10: rec['status'] = 'markdown10'
            elif y['dpar'] < 1: rec['status'] = 'exited'
            else: rec['status'] = 'ok'
        out.append(rec)
    return out

POS = []
for D0, D1 in WINDOWS: POS += build_window(D0, D1)
S = [p for p in POS if p['status'] not in ('exited', 'restructured')]
bad = lambda p: p['status'] in EV

def rate(f, pop=S):
    g = [p for p in pop if f(p)]; e = sum(bad(p) for p in g)
    return dict(n=len(g), bad=e, rate=(e / len(g) if g else None))

def score(p): return int(p['below98']) + int(p['pik']) + int(p['belowcost'])

summary = {}
summary['universe'] = dict(lenders=BD, windows=[f'{a} to {b}' for a, b in WINDOWS], positions=len(S), bad=sum(bad(p) for p in S),
                           nonaccrual=sum(p['status'] == 'nonaccrual' for p in S), markdown10=sum(p['status'] == 'markdown10' for p in S),
                           exited=sum(p['status'] == 'exited' for p in POS), restructured=sum(p['status'] == 'restructured' for p in POS),
                           by_window={w: dict(positions=sum(p['window'] == w for p in S), bad=sum(bad(p) for p in S if p['window'] == w),
                                              nonaccrual=sum(p['status'] == 'nonaccrual' for p in S if p['window'] == w)) for w in ['2025', '2026']})
B = [('99 and up', 99, 1e9), ('98 to 99', 98, 99), ('97 to 98', 97, 98), ('95 to 97', 95, 97), ('90 to 95', 90, 95), ('Below 90', 0, 90)]
summary['buckets'] = [dict(label=l, lo=lo, hi=hi, **rate(lambda p, lo=lo, hi=hi: lo <= p['mark0'] < hi)) for l, lo, hi in B]
summary['ge98'] = rate(lambda p: p['mark0'] >= 98); summary['lt98'] = rate(lambda p: p['mark0'] < 98)
summary['b95_98'] = rate(lambda p: 95 <= p['mark0'] < 98); summary['b90_95'] = rate(lambda p: 90 <= p['mark0'] < 95)
summary['pik'] = rate(lambda p: p['pik']); summary['cash'] = rate(lambda p: not p['pik'])
summary['pik_grid'] = {'ge98_cash': rate(lambda p: p['mark0'] >= 98 and not p['pik']), 'ge98_pik': rate(lambda p: p['mark0'] >= 98 and p['pik']),
                       'lt98_cash': rate(lambda p: p['mark0'] < 98 and not p['pik']), 'lt98_pik': rate(lambda p: p['mark0'] < 98 and p['pik'])}
summary['belowcost'] = rate(lambda p: p['belowcost']); summary['abovecost'] = rate(lambda p: not p['belowcost'])
summary['equity_half'] = rate(lambda p: p['eq0'] is not None and p['eq0'] < 0.5)
summary['disagree2'] = rate(lambda p: p['disagree0'] is not None and p['disagree0'] >= 2)
summary['score'] = [dict(tells=s, **rate(lambda p, s=s: score(p) == s)) for s in range(4)]
summary['by_window'] = {w: dict(lt98=rate(lambda p: p['mark0'] < 98, [p for p in S if p['window'] == w]), ge98=rate(lambda p: p['mark0'] >= 98, [p for p in S if p['window'] == w]),
                                pik=rate(lambda p: p['pik'], [p for p in S if p['window'] == w]), cash=rate(lambda p: not p['pik'], [p for p in S if p['window'] == w]),
                                belowcost=rate(lambda p: p['belowcost'], [p for p in S if p['window'] == w]), abovecost=rate(lambda p: not p['belowcost'], [p for p in S if p['window'] == w]),
                                score=[rate(lambda p, s=s: score(p) == s, [p for p in S if p['window'] == w]) for s in range(4)]) for w in ['2025', '2026']}
badp = [p for p in S if bad(p)]; good = [p for p in S if not bad(p)]
summary['lead'] = dict(bad=len(badp), bad_ge95=sum(p['mark0'] >= 95 for p in badp), bad_ge90=sum(p['mark0'] >= 90 for p in badp), bad_ge98=sum(p['mark0'] >= 98 for p in badp),
                       na=sum(p['status'] == 'nonaccrual' for p in badp), na_ge95=sum(p['status'] == 'nonaccrual' and p['mark0'] >= 95 for p in badp),
                       na_median_mark0=st.median([p['mark0'] for p in badp if p['status'] == 'nonaccrual']),
                       bad_any_tell=sum(score(p) >= 1 for p in badp), good_any_tell=sum(score(p) >= 1 for p in good), good=len(good),
                       bad_no_tell=[dict(window=p['window'], bdc=p['bdc'], borrower=p['borrower'], mark0=p['mark0'], mark1=p.get('mark1'), status=p['status']) for p in badp if score(p) == 0])
summary['bad_paths'] = sorted([dict(bdc=p['bdc'], window=p['window'], borrower=p['borrower'], mark0=p['mark0'], mark1=p.get('mark1_chart'), status=p['status']) for p in badp], key=lambda d: -d['mark0'])

# today's map (Sep 30, 2026) and Dec 2025 for comparison
def gray(D):
    out = {}
    for b in BD + ['ALL']:
        xs = [x for (bb, k, d), x in A.items() if (bb == b or (b == 'ALL' and bb in BD)) and d == D and start_ok(x)]
        par = sum(x['dpar'] for x in xs)
        t = [tells(x) for x in xs]
        out[b] = dict(positions=len(xs), par=round(par, 1), lt98_par=round(sum(x['dpar'] for x in xs if x['mark'] < 98), 1), lt98_n=sum(1 for x in xs if x['mark'] < 98),
                      lt98_share=sum(x['dpar'] for x in xs if x['mark'] < 98) / par, pik_share=sum(x['dpar'] for x in xs if x['pik']) / par,
                      two_plus_n=sum(1 for tt in t if sum(tt.values()) >= 2), two_plus_par=round(sum(x['dpar'] for x, tt in zip(xs, t) if sum(tt.values()) >= 2), 1))
    return out
summary['gray'] = {D: gray(D) for D in ['2024-12-31', '2025-12-31', '2026-09-30']}

# TCPC: what it sold vs what it kept (par ratio Sep 26 / Dec 25)
sold, kept = [], []
for (b, k, d), x in A.items():
    if b != 'TCPC' or d != '2025-12-31' or x['dpar'] < 1 or x['mark'] is None: continue
    y = A.get((b, k, '2026-09-30'))
    if not y or y['dpar'] < 0.2 or y['mark'] is None: continue
    r = y['dpar'] / x['dpar']
    if 0.2 <= r <= 0.5: sold.append((x['mark'], y['mark']))
    elif r > 0.8: kept.append((x['mark'], y['mark']))
summary['tcpc_split'] = dict(sold_n=len(sold), sold_mark_dec25=st.median(a for a, b in sold), sold_mark_sep26=st.median(b for a, b in sold),
                             kept_n=len(kept), kept_mark_dec25=st.median(a for a, b in kept), kept_mark_sep26=st.median(b for a, b in kept))
json.dump(summary, open(os.path.join(DATA, 'summary.json'), 'w'), indent=1)
json.dump(POS, open(os.path.join(DATA, 'positions.json'), 'w'), indent=0)
print(json.dumps({k: summary[k] for k in ['universe', 'ge98', 'lt98', 'pik', 'cash', 'belowcost', 'abovecost', 'equity_half', 'disagree2', 'score', 'tcpc_split']}, indent=1))
print({k: v for k, v in summary['lead'].items() if k != 'bad_no_tell'})
for D, g in summary['gray'].items(): print(D, {b: (round(v['lt98_share'] * 100, 1), v['lt98_par'], v['two_plus_n']) for b, v in g.items()})
