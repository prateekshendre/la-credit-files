from audit import *
import pickle
from lxml import html as LH
L,TOT,SC=pickle.load(open('lines.pkl','rb'))
MON='January February March April May June July August September October November December'.split()
def long(d): y,m,x=d.split('-'); return f'{MON[int(m)-1]} {int(x)}, {y}'
def iso(d):
    M={m:i+1 for i,m in enumerate('Jan. Feb. Mar. Apr. May Jun. Jul. Aug. Sep. Oct. Nov. Dec.'.split())}; m,dd,y=d.replace(',','').split(); return f'{y}-{M[m]:02d}-{int(dd):02d}'
NA={}
for b,fs in F.items():
    for fn,ds in fs:
        n={}; raw=open(R+fn,encoding='utf-8',errors='ignore').read()
        for blk in raw.split('class="outerFootnote"')[1:]:
            tx=' '.join(html.unescape(re.sub(r'<[^>]+>',' ',blk[:60000].split('</tr>')[0])).split()).lstrip('> ')
            m=re.match(r'\[(\d+)\] (.*)',tx)
            if m: n.setdefault(m.group(1),m.group(2))
        for d in ds:
            s=set()
            for k,x in n.items():
                if re.search(r'non-?accru',x,re.I) and not re.search('no longer|returned to accrual|were not on',x,re.I):
                    dates=re.findall(r'(?:%s) \d{1,2} ?, \d{4}'%'|'.join(MON),x); dates=[q.replace(' ,',',') for q in dates]
                    if not dates or long(iso(d)) in dates: s.add(k)
            NA[b,iso(d)]=s
            print(b,d,len(n),sorted(s,key=int),[n[k][:80] for k in list(s)[:1]])
I=json.load(open(ROOT+'e04/work/instruments.json'))
ins={(r['bdc'],r['date'],r['ident']):r for r in I}
diff=nad=0; nl=0
for k,r in L.items():
    if k not in ins: continue
    q=ins[k]; s=1e-3 if k[0]=='KBDC' and k[1] in('2024-12-31','2025-09-30') else SC[k[0],k[1]]
    if r.get('par') and r.get('fv') is not None and q['kind']=='debt':
        nl+=1
        if abs((r['par']*s)-(q['par'] or 0))>.006 or abs(r['fv']*s-(q['fv'] or 0))>.006:
            diff+=1
            if diff<14: print('DIFF',k,r['par']*s,q['par'],r['fv']*s,q['fv'])
        na=bool((r['n']|r.get('rown',set()))&NA[k[0],k[1]])
        if na!=q['nonaccrual']:
            nad+=1
            if nad<14: print('NA?',k[:2],k[2][:90],'mine',na,'theirs',q['nonaccrual'],sorted(r['n']))
missing=[k for k,q in ins.items() if q['kind']=='debt' and q['par'] and k not in L]
print('debt lines compared',nl,'value differences',diff,'non-accrual differences',nad,'only in pipeline',len(missing),missing[:3])
pickle.dump(NA,open('na.pkl','wb'))
