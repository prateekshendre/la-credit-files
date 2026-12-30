"""Second, independent read of the raw SEC pages. Shares no code with the e04 pipeline."""
import re,html,json,collections,sys
from lxml import html as LH
import os
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'
R=ROOT+'e04/raw/'
F={'ARCC':[('ARCC_soi.htm',['Sep. 30, 2026','Dec. 31, 2025']),('ARCC25_soi.htm',['Sep. 30, 2025','Dec. 31, 2024'])],
'OBDC':[('OBDC_soi.htm',['Sep. 30, 2026','Dec. 31, 2025']),('OBDC25_soi.htm',['Sep. 30, 2025','Dec. 31, 2024'])],
'TCPC':[('TCPC_soi.htm',['Sep. 30, 2026','Dec. 31, 2025']),('TCPC25_soi.htm',['Sep. 30, 2025','Dec. 31, 2024'])],
'KBDC':[('KBDC_soi.htm',['Sep. 30, 2026','Dec. 31, 2025']),('KBDC25_soi.htm',['Sep. 30, 2025','Dec. 31, 2024'])],
'OCSL':[('OCSL_soi.htm',['Sep. 30, 2026']),('OCSL_DEC25_soi.htm',['Dec. 31, 2025']),('OCSL25K_soi.htm',['Sep. 30, 2025']),('OCSL24Q_soi.htm',['Dec. 31, 2024'])]}
def rows(fn):
    t=LH.fromstring(open(R+fn,'rb').read(),parser=LH.HTMLParser(encoding='utf-8')).xpath('//table[contains(@class,"report")]')[0]
    hdr=[];ident='TOTAL'
    for tr in t.iterchildren('tr') if t.find('tbody') is None else t.iter('tr'):
        ths=tr.xpath('./th')
        if ths:
            c=[]
            for th in ths:
                x=' '.join(th.text_content().split()); c+= [x]*int(th.get('colspan') or 1)
            hdr.append(c); continue
        tds=tr.xpath('./td'); 
        if not tds: continue
        lab=' '.join(tds[0].text_content().split())
        if 'Investment, Identifier [Axis]' in lab: ident=lab.split(':',1)[1].strip(); continue
        vals=[]
        for td in tds[1:]:
            vals.append((' '.join(td.text_content().split()),'fn' in (td.get('class') or '')))
        yield hdr,ident,lab,vals
if __name__=='__main__':
    for f in ('ARCC_soi.htm','OCSL_soi.htm','KBDC_soi.htm','OBDC_soi.htm','TCPC_soi.htm'):
        n=0
        for h,i,l,v in rows(f):
            if n==0: print('=====',f,[x[:14] for x in h])
            if n<9: print(i[:80],'|',l[:50],'|',v[:12])
            n+=1
        print(n)
