from audit import *
import pickle
MO={m:i+1 for i,m in enumerate('Jan. Feb. Mar. Apr. May Jun. Jul. Aug. Sep. Oct. Nov. Dec.'.split())}
def iso(d): m,dd,y=d.replace(',','').split(); return f'{y}-{MO[m]:02d}-{int(dd):02d}'
def num(s):
    s=s.replace('$','').replace(',','').strip(); neg=s.startswith('('); s=s.strip('()% ')
    try: return -float(s) if neg else float(s)
    except: return None
L={};TOT={}
for b,fs in F.items():
    for fn,ds in fs:
        raw=open(R+fn,errors='ignore').read()
        txt=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',raw)))
        notes={}
        for m in re.finditer(r'\[(\d+)\] (?=[A-Z])(.*?)(?=\[\d+\] [A-Z]|X - Definition|$)',txt):
            notes.setdefault(m.group(1),m.group(2)) if len(m.group(2))<4000 else None
        na={n for n,t in notes.items() if re.search(r'non-?accrual',t,re.I) and not re.search('no longer|returned',t,re.I)}
        for h,i,l,v in rows(fn):
            hd=h[-1] if len(h)>1 else h[0]; off=len(h[0])-len(hd)
            row=set(re.findall(r'\[(\d+)\]',v[0][0])) if v and not v[0][1] else set()
            for d in ds:
                if row and i!='TOTAL' and len(ds)>=1:
                    L.setdefault((b,iso(d),i),{'n':set()}).setdefault('rown',set()).update(row)
                for k,(c,isfn) in enumerate(v):
                    if isfn or not c or c.startswith('['): continue
                    q=k+1-off
                    if q<0 or q>=len(hd): continue
                    H=hd[q]
                    if not H.startswith(d) or ('(' in H and 'USD' not in H): continue
                    x=l.lower(); f=None
                    if re.match(r'(fair value|investments at fair value|investment owned, at fair)',x): f='fv'
                    elif re.match(r'(amortized cost|cost|investment, cost|investment owned, at cost)\b',x): f='cost'
                    elif re.match(r'(principal|par\b|investment, principal|investment owned, balance, principal)',x): f='par'
                    if not f: 
                        nx=v[k+1][0] if k+1<len(v) and v[k+1][1] else ''
                        if i!='TOTAL': L.setdefault((b,iso(d),i),{'n':set()})['n']|=set(re.findall(r'\d+',nx))
                        continue
                    nx=v[k+1][0] if k+1<len(v) and v[k+1][1] else ''
                    if i=='TOTAL': TOT.setdefault((b,iso(d)),{}).setdefault(f,num(c)); continue
                    r=L.setdefault((b,iso(d),i),{'n':set()}); r['n']|=set(re.findall(r'\d+',nx)); r.setdefault(f,num(c)); r['na_ids']=na
for r in L.values(): r['na']=bool(r['n']&r.get('na_ids',set()))
SC={}
for (b,d),t in TOT.items(): SC[b,d]=1.0 if t['fv']<1e5 else 1e-3 if t['fv']<1e8 else 1e-6
pickle.dump((L,TOT,SC),open('lines.pkl','wb'))
P=json.load(open(ROOT+'e04/data/borrower_panel.json'))
for (b,d),t in sorted(TOT.items()):
    s=SC[b,d]; mine=[r for k,r in L.items() if k[:2]==(b,d)]
    pn=[r for r in P if r['bdc']==b and r['date']==d]
    print(b,d,'filing FV %.0f'%(t['fv']*s),'| my lines FV %.0f'%(s*sum(r.get('fv') or 0 for r in mine)),'par %.0f'%(s*sum(r.get('par') or 0 for r in mine)),'NApar %.0f'%(s*sum(r.get('par') or 0 for r in mine if r['na'])),'n',len(mine),'| panel FV %.0f'%sum(r['dfv']+r['efv'] for r in pn),'par %.0f'%sum(r['dpar'] for r in pn),'NA %.0f'%sum(r['dpar'] for r in pn if r['na']))
