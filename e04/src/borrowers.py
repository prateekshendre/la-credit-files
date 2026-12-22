import re, json, collections, sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rparse import parse

INSTR = r'(first lien|second lien|1st lien|2nd lien|senior secured|sr secured|senior subordinated|subordinated|unsecured|junior|mezzanine|unitranche|revolv|delayed draw|ddtl|term loan|incremental|promissory|note|notes|bond|loan|common|preferred|warrant|units?\b|membership|member interest|class [a-z]|series [a-z0-9]|equity|stock|shares|llc interest|partnership interest|limited partnership|lp interest|option|convertible|certificates|escrow|royalty|subscription|investment)'
EQ = re.compile(r'(common|preferred|warrant|\bunits?\b|membership|member interest|class [a-z] (?:common|preferred|units|interest|shares)|series [a-z0-9]+ (?:preferred|common|units)|equity|stock|shares|llc interest|partnership interest|limited partnership|lp interest|\boptions?\b|interests?$|common interest)', re.I)
DEBT = re.compile(r'(lien|senior secured|sr secured|subordinated|unsecured|junior|mezzanine|unitranche|revolv|delayed draw|ddtl|term loan|incremental|promissory|\bnotes?\b|\bbond|\bloan|debenture|facility|first out|last out|secured)', re.I)
FUNDS = re.compile(r'(ivy hill|senior direct lending program|senior loan fund|\bslf\b|kemper|\bjv\b|joint venture|blackrock dlf|dlf-c|glick|money market|treasury|crescent senior|structured credit vehicle|ocsi|first eagle|bain capital specialty|credit opportunities fund)', re.I)

def kind(instr):
    s = instr.lower()
    if DEBT.search(s) and not re.search(r'preferred (stock|units|shares|equity)|common', s):
        return 'debt'
    if EQ.search(s):
        return 'equity'
    if DEBT.search(s):
        return 'debt'
    return 'other'

def lien(instr):
    s = instr.lower()
    # second lien first: Ares Capital writes "Second lien senior secured loan" (fixed Dec 22, 2026)
    if re.search(r'second lien|2nd lien|last out', s): return '2L'
    if re.search(r'first lien|1st lien|sr secured|senior secured|unitranche|first out', s): return '1L'
    if re.search(r'subordinat|mezzanine|junior|unsecured|notes?|bond|debenture', s): return 'sub'
    return 'other'

def split_ident(bdc, ident, ind_list=()):
    """return (borrower, instrument, industry)"""
    s = ident.strip()
    if bdc in ('ARCC', 'OBDC', 'BXSL') and ' | ' not in s:
        k = s.rfind(', ')
        if k > 0:
            name, instr = s[:k].strip(), s[k + 2:].strip()
            if re.search(INSTR, instr, re.I):
                return name, instr, None
        return s, '__company_total__', None
    if bdc in ('ARCC', 'OBDC', 'BXSL'):
        parts = [p.strip() for p in s.split(' | ')]
        name = parts[0]; instr = parts[1] if len(parts) > 1 else ''
        if instr in ('Affiliated Issuer', 'Non-Affiliated', 'Controlled Affiliate', 'Non-Controlled Affiliate', 'Non-controlled/affiliate company investments', ''):
            return name, '__company_total__', None
        return name, instr, None
    if bdc == 'OCSL' and ' | ' not in s:
        for cand in sorted(ind_list, key=len, reverse=True):
            k = s.find(', ' + cand + ', ')
            if k > 0:
                return s[:k].strip(), s[k + len(cand) + 4:].strip(), cand
        parts = [p.strip() for p in s.split(', ')]
        if len(parts) >= 3: return ', '.join(parts[:-2]), parts[-1], parts[-2]
        return s, '__company_total__', None
    if bdc == 'OCSL':
        parts = [p.strip() for p in s.split(' | ')]
        name = parts[0]; ind = parts[1] if len(parts) > 2 else None; instr = parts[-1] if len(parts) > 1 else ''
        if len(parts) == 1: return name, '__company_total__', None
        return name, instr, ind
    if bdc == 'KBDC':
        parts = [p.strip() for p in re.split(r'\s+[-–]\s+', s)]
        if not re.match(r'^(debt|equity) investments?', parts[0], re.I):
            parts = ['Investments'] + parts
        typ = parts[0]
        ind = parts[1] if len(parts) > 2 else None
        idx = None
        for i in range(3, len(parts)):
            if re.search(r'^(first lien|second lien|senior|subordinated|unsecured|revolv|delayed|term|common|preferred|warrant|class|series|units|membership|equity|interest rate|spread|reference|maturity|llc units|lp units|partnership)', parts[i], re.I):
                idx = i; break
        if idx is None: idx = min(3, len(parts))
        name = ' - '.join(parts[2:idx]) if len(parts) > 2 else s
        instr = parts[idx] if idx < len(parts) else typ
        if typ.lower().startswith('equity') and not EQ.search(instr): instr = 'equity ' + instr
        return name, instr, ind
    if bdc == 'TCPC':
        m = re.match(r'^(Debt Investments|Equity Securities)\s+(.*)$', s)
        if not m:
            # e.g. 'Controlled Affiliates, 36th Street Capital Partners Holdings, LLC, Membership Units'
            parts = [p.strip() for p in s.split(',')]
            if len(parts) >= 3:
                return ', '.join(parts[1:-1]), parts[-1], None
            return s, '__company_total__', None
        typ, rest = m.group(1), m.group(2)
        ind = None
        for cand in sorted(ind_list, key=len, reverse=True):
            if rest.startswith(cand + ' '):
                ind = cand; rest = rest[len(cand) + 1:]; break
        mm = re.search(r'\s(First Lien|Second Lien|Sr Secured|Senior Secured|Senior Subordinated|Subordinated|Unsecured|Promissory|Convertible|Revolver|Delayed Draw|Term Loan|Incremental|Common|Preferred|Series [A-Z0-9]|Class [A-Z0-9]|Warrants?|Membership|Units|LLC Units|Partnership|Notes?|Senior Notes|Escrow|Royalty|Options)\b', rest)
        if mm:
            name = rest[:mm.start()].strip(); instr = rest[mm.start():].strip()
        else:
            name = rest; instr = typ
        if typ.startswith('Equity') and not EQ.search(instr): instr = 'equity ' + instr
        return name, instr, ind
    return s, '', None

SUFFIX = r'\b(inc|llc|l\.l\.c|corp|corporation|co|company|ltd|limited|lp|l\.p|plc|holdings?|holdco|topco|midco|bidco|buyer|parent|intermediate|acquisition|acquisitions|group|the|and|et al|s\.a\.r\.l|sarl|gmbh|bv|b\.v|ag|sa|na|us|usa|i|ii|iii|iv|new|newco|opco|borrower|purchaser|merger sub|investor|investors)\b'
def norm(name):
    s = name.lower()
    s = re.sub(r'\((f/k/a|fka|d/b/a|dba|aka|formerly)[^)]*\)', ' ', s)
    s = re.sub(r'\([^)]*\)', ' ', s)
    s = s.split(' and ')[0] if len(s.split(' and ')[0]) > 6 else s
    s = re.sub(r'[^a-z0-9 ]', ' ', s)
    s = re.sub(SUFFIX, ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s
