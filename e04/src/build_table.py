import sys, json, re, collections, os
HERE = os.path.dirname(os.path.abspath(__file__)); E04 = os.path.dirname(HERE); WORK = os.path.join(E04, 'work')
sys.path.insert(0, HERE)
from borrowers import split_ident, kind, lien, norm, FUNDS
R = json.load(open(os.path.join(WORK, 'instruments_raw.json')))
TC_IND = json.load(open(os.path.join(E04, 'data', 'tcpc_industries.json'))) + ['Aerospace & Defence', 'Technology Hardware, Storage & Peripherals', 'Wireless Telecommunication Services', 'Construction & Engineering', 'Diversified Consumer', 'Energy Equipment and Services', 'Household Durables', 'Internet Software and Service', 'Pharmaceuticals', 'Trading Companies & Distributors', 'Diversified Telecommunication Services', 'Chemicals', 'Leisure Products', 'Health Care Equipment & Supplies', 'Food Products', 'Entertainment', 'Communications Equipment', 'Industrial Conglomerates', 'Air Freight & Logistics', 'Airlines', 'Personal Products', 'Beverages', 'Biotechnology', 'Banks', 'Real Estate']
OC_IND = sorted({r['ident'].split(' | ')[1] for r in R if r['bdc'] == 'OCSL' and r['ident'].count(' | ') >= 2})

rows = []
for r in R:
    b = r['bdc']
    name, instr, ind = split_ident(b, r['ident'], TC_IND if b == 'TCPC' else OC_IND if b == 'OCSL' else ())
    if instr == '__company_total__': continue
    k = kind(instr)
    sc = r.get('scale', 1.0)
    fv = r.get('fv'); cost = r.get('cost'); par = r.get('par')
    fv = fv * sc if fv is not None else None
    cost = cost * sc if cost is not None else None
    par = par * sc if par is not None else None
    # Filing typo guard (added Dec 29, 2026). Kayne Anderson BDC's Sep 30, 2026 filing tags three Alcami fair values
    # without their thousands ($6,439 for a $6,439,000 loan). Restore them when value x 1,000 lands back on cost.
    if k == 'debt' and fv and cost and cost > 0.05 and fv / cost < 0.02 and 0.65 < fv * 1000 / cost < 1.35:
        print('   scale typo fixed:', b, r['date'], r['ident'][:90], fv, '->', fv * 1000); fv = fv * 1000
    pik = ((r.get('pik') or 0) > 0) or bool(re.search(r'\bPIK\b', r['ident']))
    rows.append(dict(bdc=b, date=r['date'], ident=r['ident'], name=name, key=norm(name), instr=instr, kind=k, lien=lien(instr) if k == 'debt' else None,
                     industry=ind, fv=fv, cost=cost, par=par, pik=pik, pik_rate=r.get('pik'), rate=r.get('rate'), spread=r.get('spread'),
                     maturity=r.get('maturity'), nonaccrual=r['nonaccrual'], fund=bool(FUNDS.search(name))))
# Double-listing guard (added Dec 29, 2026). Affiliate roll-forward tables repeat a share position with a value but no cost.
# Drop the repeat when the same borrower already has that position with a cost.
seen = {(x['bdc'], x['date'], x['key'], round(x['fv'], 3)) for x in rows if x['kind'] == 'equity' and x['cost'] is not None and x['fv']}
rows = [x for x in rows if not (x['kind'] == 'equity' and x['cost'] is None and x['fv'] and (x['bdc'], x['date'], x['key'], round(x['fv'], 3)) in seen)]
json.dump(rows, open(os.path.join(WORK, 'instruments.json'), 'w'))
c = collections.Counter((x['bdc'], x['date'], x['kind']) for x in rows)
for k in sorted(c): print(k, c[k])
