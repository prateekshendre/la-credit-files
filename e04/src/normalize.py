import sys, re, json, collections, os
HERE = os.path.dirname(os.path.abspath(__file__)); E04 = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from rparse import parse, num

RAW = os.path.join(E04, 'raw') + os.sep   # R pages saved from SEC EDGAR, see e04/data/sources.json
WORK = os.path.join(E04, 'work'); os.makedirs(WORK, exist_ok=True)
SRC = {  # bdc: list of (file, dates to take)
    'ARCC': [('ARCC_soi.htm', ['2026-09-30', '2025-12-31']), ('ARCC25_soi.htm', ['2025-09-30', '2024-12-31'])],
    'OBDC': [('OBDC_soi.htm', ['2026-09-30', '2025-12-31']), ('OBDC25_soi.htm', ['2025-09-30', '2024-12-31'])],
    'TCPC': [('TCPC_soi.htm', ['2026-09-30', '2025-12-31']), ('TCPC25_soi.htm', ['2025-09-30', '2024-12-31'])],
    'KBDC': [('KBDC_soi.htm', ['2026-09-30', '2025-12-31']), ('KBDC25_soi.htm', ['2025-09-30', '2024-12-31'])],
    'OCSL': [('OCSL_soi.htm', ['2026-09-30']), ('OCSL_DEC25_soi.htm', ['2025-12-31']), ('OCSL25K_soi.htm', ['2025-09-30']), ('OCSL24Q_soi.htm', ['2024-12-31'])],
}
LAB = {  # canonical label -> regexes
    'fv': r'^(fair value|investments at fair value|investment owned, at fair value)',
    'cost': r'^(amortized cost|cost|investment, cost|investment owned, at cost)',
    'par': r'^(principal|par|principal / par|investment, principal|principal/shares|investment owned, balance, principal amount)',
    'shares': r'^(shares/units|units|number of shares|investment owned, balance \(in shares\))',
    'pik': r'^(coupon, pik|pik|interest, pik|pik interest rate|investment, interest rate, paid in kind)',
    'rate': r'^(coupon|interest|interest rate|total coupon|investment, interest rate \(as a percent\))$',
    'spread': r'^(spread|spread interest rate|investment, basis spread)',
    'maturity': r'^(maturity|maturity date)',
}
NONACC = re.compile(r'non-?accru', re.I)

def canon(label):
    l = label.lower().replace(' (in dollars)', '').replace(' | shares', '').strip()
    for k, rx in LAB.items():
        if re.match(rx, l):
            return k
    return None

def usd_col(unit):
    u = unit or ''
    return ('USD' in u) or not re.search(r'(GBP|EUR|CAD|AUD|SEK|JPY|NZD|CHF|NOK|DKK)', u)

def load(bdc):
    out = []
    for fname, dates in SRC[bdc]:
        try:
            cols, facts, notes = parse(RAW + fname)
        except FileNotFoundError:
            print('missing', fname); continue
        na_notes = {}
        for n, t in notes.items():
            if NONACC.search(t) and not re.search(r'returned to accrual|no longer|were not on', t, re.I):
                ds = set()
                for mo, d, y in re.findall(r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),\s+(\d{4})', t):
                    mm = ['January','February','March','April','May','June','July','August','September','October','November','December'].index(mo) + 1
                    ds.add(f"{y}-{mm:02d}-{int(d):02d}")
                na_notes[n] = ds
        pik_notes = {n for n, t in notes.items() if re.search(r'\bPIK\b|paid.in.kind', t, re.I)}
        rec = collections.OrderedDict()
        for f in facts:
            if not f['ident'] or f['date'] not in dates: continue
            k = canon(f['label'])
            if not k: continue
            key = (f['ident'], f['date'])
            r = rec.setdefault(key, {'bdc': bdc, 'ident': f['ident'], 'date': f['date'], 'fns': set(), 'cur': None})
            r['fns'].update(f['fns'])
            if k in ('fv', 'cost', 'par'):
                if not usd_col(f['unit']):
                    if k == 'par' and 'par' not in r: r['par_fx'] = num(f['value']); r['cur'] = f['unit']
                    continue
                if k not in r:
                    r[k] = num(f['value'])
            elif k in ('pik', 'rate', 'spread'):
                if k not in r: r[k] = num(f['value'])
            elif k == 'maturity':
                if k not in r: r[k] = f['value']
            elif k == 'shares':
                if k not in r: r[k] = num(f['value'])
        pars = sorted(v['par'] for v in rec.values() if v.get('par') and v['par'] > 0)
        med = pars[len(pars)//2] if pars else 0
        scale = 1e-6 if med > 2e5 else (1e-3 if med > 200 else 1.0)
        print('   ', fname, 'median par', med, 'scale', scale)
        for r in rec.values():
            r['scale'] = scale; r['file'] = fname
            r['nonaccrual'] = any((n in na_notes) and (not na_notes[n] or r['date'] in na_notes[n]) for n in r['fns']) or bool(NONACC.search(r['ident']))
            r['pik_note'] = bool(r['fns'] & pik_notes)
            r['fns'] = sorted(r['fns'])
            out.append(r)
    return out

if __name__ == '__main__':
    allr = []
    for b in SRC:
        rs = load(b)
        print(b, len(rs), collections.Counter(r['date'] for r in rs), 'nonacc', sum(r['nonaccrual'] for r in rs))
        allr += rs
    json.dump(allr, open(os.path.join(WORK, 'instruments_raw.json'), 'w'), default=list)
