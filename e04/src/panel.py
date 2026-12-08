import json, collections, statistics as st, os
HERE = os.path.dirname(os.path.abspath(__file__)); E04 = os.path.dirname(HERE)
I = json.load(open(os.path.join(E04, 'work', 'instruments.json')))
WINDOWS = [('2024-12-31', '2025-09-30'), ('2025-12-31', '2026-09-30')]
D0, D1 = WINDOWS[1]

def agg(rows):
    g = collections.defaultdict(lambda: dict(dpar=0, dfv_p=0, dfv=0, dcost=0, efv=0, ecost=0, pik=False, pik_par=0, na=False, n_debt=0, n_eq=0, liens=collections.Counter(), names=set(), inds=set(), spread=[], idents=[]))
    for r in rows:
        if r['fund']: continue
        if r['kind'] not in ('debt', 'equity'): continue
        k = (r['bdc'], r['key'], r['date'])
        x = g[k]; x['names'].add(r['name']); x['idents'].append(r['ident'])
        if r['industry']: x['inds'].add(r['industry'])
        if r['kind'] == 'debt':
            x['n_debt'] += 1
            if r['fv'] is not None: x['dfv'] += r['fv']
            if r['cost'] is not None: x['dcost'] += r['cost']
            if r['par'] and r['par'] > 0 and r['fv'] is not None:
                x['dpar'] += r['par']; x['dfv_p'] += r['fv']; x['liens'][r['lien']] += r['par']
                if r['spread']: x['spread'].append(r['spread'])
                if r['pik']: x['pik_par'] += r['par']
            x['pik'] |= bool(r['pik']) and (r['par'] or 0) > 0
            x['na'] |= bool(r['nonaccrual'])
        else:
            x['n_eq'] += 1
            if r['fv'] is not None: x['efv'] += r['fv']
            if r['cost'] is not None: x['ecost'] += r['cost']
    out = {}
    for k, x in g.items():
        x['mark'] = 100 * x['dfv_p'] / x['dpar'] if x['dpar'] > 0.05 else None
        x['eq_ratio'] = x['efv'] / x['ecost'] if x['ecost'] > 0.05 else None
        x['lien'] = x['liens'].most_common(1)[0][0] if x['liens'] else None
        x['debt_vs_cost'] = x['dfv'] / x['dcost'] if x['dcost'] > 0.05 else None
        x['names'] = sorted(x['names']); x['inds'] = sorted(x['inds']); x['liens'] = dict(x['liens'])
        out[k] = x
    return out

A = agg(I)
if __name__ == '__main__':
    rows = []
    for (b, k, d), x in A.items():
        r = {kk: v for kk, v in x.items() if kk != 'idents'}; r.update(bdc=b, key=k, date=d); rows.append(r)
    json.dump(rows, open(os.path.join(E04, 'data', 'borrower_panel.json'), 'w'))
    for b in ['ARCC', 'OBDC', 'TCPC', 'KBDC', 'OCSL']:
        for d in ['2024-12-31', '2025-09-30', '2025-12-31', '2026-09-30']:
            xs = [v for (bb, kk, dd), v in A.items() if bb == b and dd == d]
            print(b, d, 'borrowers', len(xs), 'w/debt', sum(1 for v in xs if v['dpar'] > 0.05), 'debtFV $M', round(sum(v['dfv'] for v in xs)), 'eqFV', round(sum(v['efv'] for v in xs)), 'NA', sum(v['na'] for v in xs), 'PIK', sum(v['pik'] for v in xs))
