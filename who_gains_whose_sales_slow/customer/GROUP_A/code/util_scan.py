import sys,re; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from extract import *; from screenlist import *
for c in cands:
    sic=int(float(c['sic_last']))
    if not (4900<=sic<5000): continue
    s=screening(c['cik']); t=load(c['cik'],s['adsh'])
    lines=[l.strip() for l in t.split('\n') if re.match(r'(?i)\s*\|?\s*residential\b',l) and re.search(r'\d',l)]
    sents=[x for x in sentences(t) if re.search(r'(?i)residential',x) and re.search(r'(?i)(percent|%)',x) and re.search(r'(?i)(revenue|sales|operating)',x)]
    print(f"[{c['cik']}] {c['name'][:25]} {sic} L:{(lines[0][:110] if lines else '-')} || S:{(sents[0][:170] if sents else '-')}")
