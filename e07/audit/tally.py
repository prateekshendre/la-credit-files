from audit import ROOT
import pickle,json,collections
L,TOT,SC=pickle.load(open('lines.pkl','rb')); NA=pickle.load(open('na.pkl','rb'))
I=json.load(open(ROOT+'e04/work/instruments.json')); K=[r for r in I]
g={}
for r in I:                      # only the borrower grouping comes from the pipeline
    if r['fund'] or r['kind'] not in('debt','equity'): continue
    k=(r['bdc'],r['date'],r['ident']); m=L.get(k); s=1e-3 if r['bdc']=='KBDC' and r['date'] in('2024-12-31','2025-09-30') else SC.get(k[:2])
    if m: v={a:(m.get(a) or 0)*s for a in('par','fv','cost')}; na=bool((m['n']|m.get('rown',set()))&NA[k[:2]]); hascost=m.get('cost') is not None
    else: v={a:r[a] or 0 for a in('par','fv','cost')}; na=r['nonaccrual']; hascost=r['cost'] is not None
    if 'Alcami' in r['ident'] and v['cost'] and v['fv']/v['cost']<.02: v['fv']*=1000
    x=g.setdefault((r['bdc'],r['key'],r['date']),dict(par=0,pfv=0,na=False,efv=0,ecost=0,pik=False,dc=0,df=0,name=r['name']))
    if r['kind']=='debt':
        if v['par']>0: x['par']+=v['par']; x['pfv']+=v['fv']; x['pik']|=bool(r['pik'])
        x['na']|=na; x['dc']+=v['cost']; x['df']+=v['fv']
    elif hascost: x['efv']+=v['fv']; x['ecost']+=v['cost']
for x in g.values(): x['m']=100*x['pfv']/x['par'] if x['par']>.05 else None
ok=lambda x:x and x['m'] is not None and not x['na'] and x['par']>=1 and x['m']>=50
D=('2024-12-31','2025-09-30','2025-12-31','2026-09-30')
for d in D:
    a=[x for k,x in g.items() if k[2]==d and ok(x)]
    print(d,len(a),'98+',sum(x['m']>=98 for x in a),'95-98',sum(95<=x['m']<98 for x in a),'<95',sum(x['m']<95 for x in a),'<98',sum(x['m']<98 for x in a),'par %.0f'%sum(x['par'] for x in a))
tot=bad=0;low=back=0;eq=collections.Counter();pk=[];lm=[0,0]
for a,b in((D[0],D[1]),(D[2],D[3])):
    for (bd,k,d),x in g.items():
        if d!=a or not ok(x): continue
        y=g.get((bd,k,b))
        if not y or (y['par']<1 and not y['na'] and (y['ecost']>x['ecost']+.5 or y['m'] is None or y['m']-x['m']>-10)): continue
        # still held; BlackRock TCP's sold slices compare price only
        z=y['na'] or (y['m'] is not None and y['m']-x['m']<=-10)
        tot+=1;bad+=z
        if x['m']<95: low+=1; back+= (not y['na'] and y['m'] is not None and y['m']>=98)
        if 95<=x['m']<98: lm[0]+=1; lm[1]+=(not y['na'] and y['m'] is not None and y['m']>=98)
        if x['ecost']>=1:
            q=x['efv']/x['ecost']; q='A' if q>=1 else 'B' if q>=.5 else 'C'; eq[q]+=1; eq[q+'bad']+=z
        if a==D[2] and x['m']>=98 and z: pk.append((x['name'][:30],bd,round(x['m'],2),y['m'] and round(y['m'],2),y['na'],x['pik'],round(x['df']/x['dc'],3)))
print('tested',tot,'bad',bad,'| <95:',low,back,'| 95-98:',lm,'| shares',dict(sorted(eq.items())))
for p in sorted(pk,key=lambda p:(p[3] or 0)-p[2]): print(p)
print('--- in my recount but not in the published test')
POS=json.load(open(ROOT+'e04/data/positions.json')); S={(p['bdc'],p['borrower'],p['window']):p['status'] for p in POS}
Pn={(r['bdc'],r['key'],r['date']):r['names'][0] for r in json.load(open(ROOT+'e04/data/borrower_panel.json'))}
for a,b in((D[0],D[1]),(D[2],D[3])):
    for (bd,k,d),x in g.items():
        if d!=a or not ok(x): continue
        y=g.get((bd,k,b))
        if not y or (y['par']<1 and not y['na'] and (y['ecost']>x['ecost']+.5 or y['m'] is None or y['m']-x['m']>-10)): continue
        st=S.get((bd,Pn.get((bd,k,d)),b[:4]))
        if st in(None,'exited','restructured'): print(bd,x['name'][:40],b,st,'par %.2f to %.2f'%(x['par'],y['par']),'mark',round(x['m'],1),y['m'] and round(y['m'],1),'shares cost %.1f'%x['ecost'])
