"""Parse an SEC XBRL viewer R page (schedule of investments) into long-format facts.
Output rows: ident, label, date, unit, value(str), fns(list[int]) ; plus footnote dict.
"""
import re, html
from bs4 import BeautifulSoup

MONTHS = {m: i for i, m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'], 1)}

def _txt(el):
    return re.sub(r'\s+', ' ', el.get_text(' ', strip=True)).strip()

def _date(s):
    m = re.search(r'([A-Z][a-z]{2})\.?\s+(\d{1,2}),\s+(\d{4})', s)
    if not m: return None
    return f"{m.group(3)}-{MONTHS[m.group(1)]:02d}-{int(m.group(2)):02d}"

def _fns(s):
    return [int(n) for n in re.findall(r'\[(\d+)\]', s or '')]

def parse(path):
    raw = open(path, encoding='utf-8', errors='replace').read()
    soup = BeautifulSoup(raw, 'lxml')
    tab = soup.find('table', class_='report')
    trs = tab.find_all('tr', recursive=False) or tab.find('tbody').find_all('tr', recursive=False)
    # header rows: first rows made of th
    hdr_rows = []
    for tr in trs:
        if tr.find('td'): break
        hdr_rows.append(tr)
    # build column list from last header row that has dates; handle two-row headers (period text + dates)
    cols = []
    if len(hdr_rows) == 1:
        ths = hdr_rows[0].find_all('th')[1:]
        for th in ths:
            span = int(th.get('colspan', 1)); t = _txt(th)
            cols.append(dict(date=_date(t), unit=t, span=span))
    else:
        # two header rows: first has period groups, second has dates; first th of row0 spans label cols
        ths = hdr_rows[-1].find_all('th')
        for th in ths:
            span = int(th.get('colspan', 1)); t = _txt(th)
            cols.append(dict(date=_date(t), unit=t, span=span))
    facts = []; ident = None; section = []
    for tr in trs[len(hdr_rows):]:
        tds = tr.find_all('td', recursive=False)
        if not tds: continue
        cls = ' '.join(tr.get('class') or [])
        label = _txt(tds[0])
        if cls == 'rh' or label.startswith('Investment, Identifier [Axis]:'):
            if label.startswith('Investment, Identifier [Axis]:'):
                ident = label.split(':', 1)[1].strip()
            else:
                ident = None; section = label
            continue
        if len(tds) < 2: continue
        lab_fn = _fns(_txt(tds[1]))
        cells = tds[2:]
        k = 0
        for c in cols:
            if k >= len(cells): break
            v = _txt(cells[k]); k += 1
            fn = []
            if c['span'] == 2 and k < len(cells) and 'fn' in (cells[k].get('class') or []):
                fn = _fns(_txt(cells[k])); k += 1
            elif c['span'] == 2:
                k += 0
            v = v.replace('\xa0', '').strip()
            if v and v != '':
                facts.append(dict(ident=ident, section=section if not ident else None, label=label, date=c['date'], unit=c['unit'], value=v, fns=sorted(set(lab_fn + fn))))
    # footnotes
    notes = {}
    ft = soup.find('table', class_='outerFootnotes')
    if ft:
        for tr in ft.find_all('tr'):
            tds = tr.find_all('td')
            if len(tds) >= 2:
                m = re.match(r'\[(\d+)\]', _txt(tds[0]))
                if m: notes[int(m.group(1))] = _txt(tds[1])
    return cols, facts, notes

def num(v):
    s = v.replace('$', '').replace('€', '').replace('£', '').replace(',', '').strip()
    neg = s.startswith('(') and s.endswith(')')
    s = s.strip('()').strip()
    pct = s.endswith('%')
    s = s.rstrip('%').strip()
    try:
        x = float(s)
    except ValueError:
        return None
    return -x if neg else x
